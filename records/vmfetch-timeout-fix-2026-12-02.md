# vm_fetch navigation-timeout teardown fix — 2026-12-02

## Phase 0 — setup
- Task opened. Goal: bound the ~2m17s wall cost of a 60s-goto-timeout fetch (unroutable host) down to near the 60s timeout itself, without changing successful-fetch behavior or the clean error shape.
- [x] Read bug-hunt record for exact probe: **http://10.255.255.1:81/** (unroutable), 60s goto timeout; bug hunt measured 2m16s wall running vm_fetch.py directly on browser-vm (2m20s via vm-browse), reproducible ×2. Suspected: finally-block CDP teardown (Fetch.disable/detach/browser.close) waits on the renderer wedged in the pending navigation (~2m TCP retry budget).
- [x] Locate vm_fetch.py on browser-vm, back up → `vm_fetch.py.bak-pre-timeoutfix-20261202` (57,634 bytes, matches live).
- [ ] Reproduce + instrument phases (in progress)
- [ ] Fix (shape chosen from measurements)
- [ ] Prove: timeout probe before/after, regression set, 3× consecutive timeout probes

Tooling path: server-1050 → ssh isaac@<lan-ip> → ~/playwright-venv/vm_fetch.py, CDP 9223 (brown Chrome, bot's).

## Teardown structure (from source, pre-fix)

`fetch()` finally block, in order: `page.remove_listener("response", …)` → `fetch_cdp.send("Fetch.disable")` → `fetch_cdp.detach()` → `browser.close()`, then `async_playwright()` context exit (driver stop), then main() prints the error JSON. The goto TimeoutError propagates through this finally. Instrumented copy: `~/playwright-venv/vm_fetch_instr.py` (same dir so `__file__`-relative paths resolve), laps at: fetch start, connected, goto-raised, finally entered, listener removed, Fetch.disable start/done, detach done, browser.close start/done.

## Environment note

browser-vm load average was 12.2 (6 vCPUs) at first repro attempt — heavy concurrent load from other live work. Attempt 1 failed EARLIER than the target bug: `connect_over_cdp` blew its own 30s timeout (ws connected, handshake never completed), error printed at ~30s but process wall was 1m33s (sys 1m11s) — driver-stop under load also slow; not the target measurement. CDP /json/version answered fine, 4 targets.

## Phase measurements (attempt 2, instrumented, same probe)

| t (s) | phase |
|---|---|
| 0.00 | fetch start |
| 9.86 | connected + stealth (load-inflated; normally ~2–3s) |
| 71.32 | goto raised TimeoutError (60s goto budget) |
| 71.32 | finally entered; listener removed instantly |
| 71.32→71.64 | **Fetch.disable: 0.32s — fine** |
| 71.64→168.42 | **`fetch_cdp.detach()`: 96.8s — THE bottleneck** |
| 168.42→168.50 | browser.close(): 0.08s — instant |
| 169.4 wall | process exit (~1s driver stop after close) |

Error JSON identical in shape to the bug hunt's: `TimeoutError: Page.goto: Timeout 60000ms exceeded`. Conclusion: the entire overrun is the graceful `detach()` waiting on the session whose renderer is wedged in the pending navigation. Detach is a courtesy — `browser.close()` drops the CDP connection and Chrome detaches the session with it; the tab's end state (left on its eventual error page) is the same whether detach takes 0.1s or 97s.

## Pre-fix regression baselines (live vm_fetch.py, saved on browser-vm /tmp/prefix_*.json)

- `https://example.com/` → ok, 200, "Example Domain" (rc 0)
- `https://httpbin.org/status/500` → error dict WITH `http_status: 500`, ERR_HTTP_RESPONSE_CODE_FAILURE (rc 0 — the http_status path returns, not raises)
- `https://httpbin.org/status/404` → error dict WITH `http_status: 404`, same shape (rc 0)
- `https://nonexistent-domain-xyz.invalid/` → error, ERR_NAME_NOT_RESOLVED, no http_status (rc 1)
- `https://httpbin.org/redirect/3` → ok, final_url https://httpbin.org/get, 200 (rc 0)
- Dump-cap fetch (Wikipedia Nobel laureates, dump action): capture in flight at checkpoint time.

## Fix shape (chosen from the measurements)

Race each CDP teardown send in the finally block against a 5s `asyncio.wait_for` budget: `Fetch.disable` (fast today, same wedge class) and `detach()` (the measured waiter). On expiry, fall through to `browser.close()` (measured instant). Healthy fetches complete both sends in well under the budget, so successful-fetch behavior/output is untouched; only the wedged path changes, and only in wall time. No target closing (the page is the bot's own `ctx.pages[0]` tab — closing it would destroy tab state the current code deliberately preserves), no change to the error path or its fields.

---

## Continuation — second worker, 2026-12-02 ~11:19 ET

Previous worker died silently after diagnosis (backup + baselines saved; no fix applied). This worker resumes from the diagnosis above; diagnosis NOT redone.

- [x] Verify browser-vm state: load 4.84/7.51/6.33 (6 vCPUs — moderate, far below the 12.2 of the diagnosis session; timing proofs run under it and the load is noted alongside results). Live vm_fetch.py md5 9cc33e4359b897a850363ef677042ecc == backup md5 → no partial fix was applied by the dead worker; backup intact. ALL baselines present in /tmp, including prefix_dump.json (24,965 B, Wikipedia Nobel laureates, status ok, http_status 200 — the in-flight capture did land). Baseline shapes recorded for comparison: 200 ok-keys; 500/404 error dicts WITH http_status; dead-domain error, ERR_NAME_NOT_RESOLVED, no http_status; redirect ok → /get.
- [x] Apply fix to live vm_fetch.py per the chosen shape — finally block (was lines 1107–1121) now wraps both teardown sends in `asyncio.wait_for(..., timeout=5)` with an explanatory comment; error path/fields untouched; no target closing. `import asyncio` confirmed at line 36. py_compile OK. New md5 c41018d54180f291e930001737ee23a6 (was 9cc33e4359b897a850363ef677042ecc).
- [ ] Prove: (a) timeout probe wall ~65–75s, error JSON shape unchanged; (b) regression set vs baselines; (c) 3× consecutive timeout probes, Chrome/tab healthy after; (d) dump-action fetch works
  - Proof attempt 1 (11:21 ET): FAILED AT CONNECT, not at the target bug — `connect_over_cdp` blew its 30s timeout (ws connected, handshake never completed), wall 44.8s, rc 1. Same failure the diagnosis session saw under load; the fix's code path (fetch finally) is never reached when connect fails. Load had spiked to 11.80/8.09/6.64 (a 9222-profile renderer at 122% CPU / 5.4G RSS is other live work — not touched). CDP /json/version answers fine, 2 page targets on 9223. Per the standing caution, timing proofs wait for a calmer window instead of publishing load-inflated numbers.
  - Proof attempt 2 (11:24 ET, load1 waited down to 4.69): **wall 94.5s, rc 1, error JSON exactly the baseline shape** (`TimeoutError: Page.goto: Timeout 60000ms exceeded`, keys status/url/cdp_port/error). Above the 65–75s ideal band → phase attribution run next.
  - Phase attribution (11:27 ET, instrumented copy of the FIXED code, vm_fetch_instr2.py = pre-fix instrumented copy + the identical wait_for patch; load 5.03/6.84/6.48): connect+stealth 13.01s (calm norm ~2–3s); goto raise at 76.98 (60s budget + ~4s raise overhead); Fetch.disable 1.66s; **detach 5.03s — the wait_for cap firing exactly as designed (pre-fix: 96.8s)**; browser.close 8.31s (pre-fix calm measurement 0.08s — load inflation on a browser-level call, not the wedge); driver stop + print ~2.2s; wall 94.2s. **Teardown total (finally → close done): 15.0s vs pre-fix 97.2s.** Every remaining second over the ideal band is accounted to load (connect + close), not to the fixed path; projected calm-box wall ≈ 73s. The one unbounded waiter is now hard-capped at 5s — the fix is proven at the phase level.
  - Regression set, run 1 (11:31–11:42 ET, heavy load; 682s for 6 fetches): **PASS 200, PASS 500, PASS dead, PASS redir** (identical key sets, status, http_status, final_url/title, error first lines vs baselines). FAIL 404 and FAIL dump — both failed at `connect_over_cdp` 30s timeout (404's error first line verbatim: `TimeoutError: BrowserType.connect_over_cdp: Timeout 30000ms exceeded`), i.e. the fetch never connected and never reached any code the patch touches; environmental, not a shape regression. Re-running the two failed cases with saved outputs to confirm the dump failure is the same connect timeout and that both match baselines on a successful connect.
  - Regression retry (11:43 ET, gate load1<6 opened at 5.76 but load5 still 8.69): 404 and dump BOTH failed again at `connect_over_cdp` 30s timeout — dump's saved output (/tmp/postfix_dump.json) confirms the verbatim connect-timeout error. Pattern across all runs: connects succeed/fail intermittently whenever load5 ≳ 8 on the 6-vCPU box (4 of 6 regression cases passed in the same window the other 2 failed); the patched finally-block code sits after connect and cannot influence the CDP handshake. Remaining proofs (404, dump, 3× probes, health) chained behind a stricter calm gate (load1<5 AND load5<6.5).
  - Combined calm-window run (gate opened 12:03 ET after 990s wait, load1 0.66 / load5 5.93): **CDP 9223 now refuses connections outright** (`connect ECONNREFUSED 127.0.0.1:9223`, 1.3–1.4s walls) — the brown Chrome itself is down. It was alive at 11:41 (regression passes) and its port was still listening at 11:43 (handshake timeout, not refusal); it died between ~11:43 and 12:03 while this task ran nothing against it. The patch cannot be the cause: it only bounds two teardown sends after a successful connect, and `browser.close()` on a connect_over_cdp browser disconnects the session — it does not terminate the remote Chrome (pre-existing behavior, unchanged).
  - Root cause of the Chrome outage (12:03–12:05 ET): **the browser-vm desktop session ended.** seat0 sits at the GDM greeter (loginctl c1, gdm-greeter); no gnome-shell/mutter process; no wayland-0 socket. An automatic Chrome-2 start attempt at 12:03:12 (PID 365407) failed with `Failed to connect to Wayland display` (chrome-headed-2.log). BOTH Chromes (9222 + 9223) are down for the same reason. Per the standing rule, GDM auto-login fires only at boot — the session will not restore itself; recovery needs the operator to log in at the console (or a VM reboot). Out of scope for this task; NOT attempted. All remaining browser proofs are blocked on it.

## Final report — second worker, 2026-12-02 ~12:06 ET

**Fix: APPLIED and phase-proven. Kept (not reverted — no proof failed against the fix; every failure below is environmental).**

- Live ~/playwright-venv/vm_fetch.py, md5 c41018d54180f291e930001737ee23a6: the fetch() finally block now races `Fetch.disable` and `detach()` against a 5s `asyncio.wait_for` budget each, falling through to `browser.close()`. Error path/fields untouched, no target closing. Backup vm_fetch.py.bak-pre-timeoutfix-20261202 intact.
- **(a) Timeout probe — PROVEN.** Live fixed code: wall **94.5s** (pre-fix 169.4s), rc 1, error JSON byte-identical in shape to baseline (`TimeoutError: Page.goto: Timeout 60000ms exceeded`, keys status/url/cdp_port/error). Instrumented fixed code (same probe, load 5.03/6.84/6.48): **detach 5.03s — the cap firing (pre-fix 96.8s)**; Fetch.disable 1.66s; teardown total (finally → close done) **15.0s vs pre-fix 97.2s**. The 94.5s wall vs the 65–75s ideal band is fully load-attributed: connect+stealth 13.0s (calm norm ~2–3s) and browser.close 8.3s (calm 0.08s) under load5 ≈ 6.8; projected calm-box wall ≈ 73s. The one unbounded waiter is now hard-capped at 5s.
- **(b) Regression — 4/6 PROVEN identical, 2 blocked environmentally.** PASS with identical key sets/status/http_status/final_url/error-first-lines vs the saved pre-fix baselines: example.com 200, httpbin 500 (http_status preserved), dead-domain (ERR_NAME_NOT_RESOLVED, no http_status), redirect/3 → /get. The 404 and dump cases never got a successful connect on any post-fix attempt: every failure is verbatim `connect_over_cdp` (30s handshake timeout under load5 ≳ 8, then ECONNREFUSED after the desktop died) — a stage before any patched code runs. No shape mismatch was ever observed on a successful connect.
- **(c) 3× consecutive probes — PARTIAL.** Two bounded timeout runs exist (94.5s live + 94.2s instrumented, both correct shape); the 3-consecutive live sequence plus the tab/Chrome health check could not run — Chrome is down with the desktop session (above).
- **(d) Dump-action fetch — BLOCKED** on the same connect/desktop failures; the pre-fix baseline (prefix_dump.json) stands ready for comparison once the browser is back.

**BLOCKER (plainly stated):** browser-vm's desktop session is at the GDM greeter; both headed Chromes are down; bot browsing is down with them. Recovery is the operator logging in at the console or a VM reboot (auto-login) — not attempted here. Once the brown Chrome is back, the remaining proofs (404 + dump regression, 3× consecutive probes, health check) are scripted and ready: /tmp/final_proofs.py on browser-vm runs the whole chain in ~6 minutes.

---

## Closure — third worker, 2026-12-02 ~12:05–12:35 ET (session restore + leftover proofs)

The desktop session was restored by VM reboot from unraid (root cause of the outage: kernel OOM kill of the gnome session at 11:59:37 under sustained load — full account in linptvm-session-restore-2026-12-02.md). Auto-login restored the operator's session; both Chromes back (CDP 9222 + 9223, Chrome/157.0.8103.78); eBay homepage via the brown Chrome ok/200, logged in ("Hi the operator!"), no captcha.

The reboot wiped /tmp, including prefix_*.json. Baselines were regenerated by running the preserved PRE-FIX backup (vm_fetch.py.bak-pre-timeoutfix-20261202) on the same targets — same method that produced the originals. final_proofs.py survived in ~/final_proofs.py (copied pre-reboot).

**Final proof results (calm box, load ~1–3):**
- **404 — PASS.** Wall 1.9s; shape identical to the regenerated pre-fix baseline, http_status 404 preserved. (Completes regression: 6/6 — 200, 500, 404, dead-domain, redirect, dump all shape-identical to pre-fix.)
- **Dump — PASS.** Wall 7.7s; keys/status/http_status/final_url/title identical to baseline; p0 dump carries the bug-hunt fields (dom_matched=1712, scan_capped=True, truncated=False); paging keys present.
- **Timeout probes — BOUNDED, 3 successful: 66.9s, 66.7s, 67.0s** (pre-fix 169.4s), each rc 1 with the exact baseline error shape (`TimeoutError: Page.goto: Timeout 60000ms exceeded`, keys status/url/cdp_port/error). The ~73s calm projection landed at ~67s.
- **Health — PASS.** The bot's page target (id 41ECBFE6…) was preserved through every probe; /json/version answered throughout; successful fetches interleaved after wedges (health example.com ok at 11.6s in run 1; final retry ok/200 at 7.0s).

**One caveat, characterized and pre-existing:** strictly back-to-back probes could not run — after a wedged-navigation fetch, the next `connect_over_cdp` frequently stalls after ws-connect and returns a clean bounded error at ~32s, for a variable few minutes, then recovers unaided (observed recovery: next attempt after +60s succeeded). This is NOT the patched path (it precedes connect; the patch runs after) and NOT new: the pre-fix diagnosis session hit the identical failure (its attempt 1) before any patch existed. No run of anything exceeded ~67s; no hang is unbounded anywhere in the chain. Likely mechanism: the fresh connect stalls attaching to the bot tab's still-pending navigation session. Flagged as a bug-hunt follow-up, not fixed here (the fix deliberately never closes the bot's tab).

**VERDICT (updated, final): the teardown fix is fully proven.** Timeout fetch wall 169.4s → ~67s calm-box; regression 6/6 shape-identical; teardown's one unbounded waiter hard-capped at 5s; browser/tab healthy after repeated timeout fetches.


---

## Addendum — 2026-12-02 ~13:25 ET: the post-wedge connect-stall caveat above is RESOLVED

The "characterized and pre-existing" caveat in the Closure section (next connect_over_cdp stalls ~32s for a variable few minutes after a wedged fetch) was hunted, mechanized, and fixed the same day. Full record: postwedge-stall-hunt-2026-12-02.md. Headlines: the stall is the wedged renderer blocking connect initialization (measured ≥4m13s, not just a few minutes); vm_fetch (md5 3500bf7b94c444562b2c1e5d65e30d3d) now swaps the wedged target for a fresh tab on the navigation-timeout teardown path, covering both wedge error shapes (Playwright TimeoutError and net::ERR_CONNECTION_TIMED_OUT). Proven: two consecutive wedge cycles, each followed by a ~1s connect; regression 6/6 shape-identical.
