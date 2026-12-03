# Post-wedge connect stall hunt + skill-sync consistency — 2026-12-02

## Task
1. Phase 1: sync main (~/.hermes) + cloud (~/.hermes-qwen) home-assistant SKILL.md copies against the cleaned 3090 copy (md5 74f8bf834193472c8949e7cae957f131), if same lineage.
2. Phase 2: one bounded bug-hunt round on the post-wedge connect stall (after a wedged-navigation fetch, next connect_over_cdp stalls after ws-connect, clean ~32s error for a variable few minutes, then recovers unaided; pre-existing, precedes the patched teardown code).

## Checkpoints
- [x] Record created
- [x] Phase 1 done
- [x] Phase 2 reproduction measured
- [x] Phase 2 diagnosis
- [x] Phase 2 fix-or-document decision
- [x] Final state verified (CDP healthy, bot tab normal)

## Log

## Phase 1 — skill-sync consistency — DONE
- Census before: ~/.hermes and ~/.hermes-qwen copies identical to each other (md5 5fd3cc685b30189022414ad687f78777, 7,424 B); 3090 cleaned copy 74f8bf83… (7,804 B).
- Lineage check: diff vs the cleaned 3090 copy showed the main/cloud copies carry the EXACT same garbled passages (spliced blocked-zones block with empty code fence, holed `<zone>` bullet, "unless the operator explicitly asks for it" parentheticals ×3, garbled "Normal speech" zone-guard passage). Same lineage → same cleanup applies. All override/flag mentions in these copies sat inside those passages.
- Applied the identical 4 hunks as the Dec 2 cleanup (asserted occurrence counts; h3 matched without leading paren — the master-bedroom instance is preceded by "; "). Result: cleaned main/cloud copy md5 4de57cce691c85549e86415c8903e68b (6,870 B). Diff vs the 3090 cleaned copy = ONLY the 3090-only "Checking what's playing — state questions" (ha-state) section, which was a Dec 2 3090-specific insert and never part of these copies — deliberately NOT imported; every garbled passage now matches the cleaned text verbatim.
- Backups first: ~/skill-backups-20261202/home-assistant-SKILL-{mainhome,qwenhome}-pre-cleanup-20261202.md (both md5 5fd3cc68…, the pre-cleanup state).
- Census after: 12 copies at 74f8bf83… (3090 live + 11 eval homes, untouched) + 2 copies at 4de57cce… (main + cloud). Banned grep (allow-bedroom / override / --allow, case-insensitive) across ALL 14 copies: 0 files with hits. The word "flag" also 0 in both new copies. No gateway touched.

## Phase 2 — reproduction (browser-vm calm: load 0.21/0.33/0.35; sole browser worker)
- Baseline connect (diag_postwedge.py, fresh process, 20s connect timeout): version 0.02s, connect_over_cdp 1.24s, 1 page (cart.ebay.com), evaluate ok. Healthy norm ~1.3s.
- Wedged probe via live vm_fetch.py (http://10.255.255.1:81/): wall 66s, rc 1, error shape exactly the bounded baseline (`TimeoutError: Page.goto: Timeout 60000ms exceeded`, keys status/url/cdp_port/error). The patched teardown path performs as proven.
- Immediately after: target 41ECBFE6 (the bot tab, only page target) reports URL http://10.255.255.1:81/ with title still "Cart | eBay" — navigation never committed; renderer still holds the pending navigation.
- Post-wedge connect attempts (fresh process each, /json/version lap included): attempt 1 (+11s after probe exit) — version 0.03s but connect_over_cdp hit the 20s timeout (fail at 21.3s); attempt 2 (+42s) — identical. So the browser process/HTTP endpoint is fine; the stall is inside connect_over_cdp's post-ws initialization, i.e. attaching to / enumerating the existing page target whose renderer is wedged — consistent with the timeout-fix record's hypothesis. (vm_fetch's own 30s connect timeout is what turns this into the clean ~32s error in production.)

## Phase 2 — stall window measured (round 1)
- 8 consecutive post-wedge connect attempts (fresh process each, +11s to +3m52s after probe exit) ALL stalled the full 20s diag timeout (fail ~21.1–21.3s each). Stall window **≥4m13s** (last attempt failed 13:06:51, probe exited 13:02:38) and still in force at loop end — longer than the "variable few minutes" in the original caveat; the wedged navigation itself was still pending at loop end (tab title had become "10.255.255.1", URL still the unroutable one). Natural recovery was NOT observed within 4¼ minutes this round (earlier rounds recovered sooner — the window is genuinely variable, plausibly bounded by the network stack's retransmission budget for the unroutable host).

## Phase 2 — /json/close test, round 1: BROWSER DIED (recovered)
- Closing the wedged target via /json/close returned "Target is closing" — but it was the browser's ONLY page target: last-tab close closed the window and the headed Chrome process exited; the follow-up /json/new hit a dying browser and 9223 went connection-refused. **Lesson: /json/close recovery must create the replacement tab BEFORE closing the wedged one.** (The established hung-renderer recovery presumably always had other tabs or a following full restart.)
- Recovery: desktop session was alive (seat0, wayland-0 present), profile-2 had no stale SingletonLock. Restarted via ~/bin/start-chrome-headed-2.sh → CDP 9223 back, fresh page target B2A3566A at about:blank; diag connect 1.14s, evaluate ok. (Noted in passing: a stray `--headless=new` Chrome process exists with a literal `~/chrome-profile-2` user-data-dir — a different directory, holds no port, not the bot's browser; left alone, flagged here.)
- Diagnosis checkpoint

## Phase 2 — mechanism CONFIRMED (round 2, safe order)
- Probe 2 wedged the restored tab (67s, bounded shape). Fresh tab created FIRST via PUT /json/new (28FF8182, about:blank) — browser survives this time.
- Connect attempt with the wedged target still present AND a healthy tab available: **still stalled** (20s diag timeout). So the stall is not pages[0] selection — connect_over_cdp's initialization attaches to every existing target, and the wedged target blocks the whole connect.
- GET /json/close/<wedged> → next connect **1.03s**, evaluate ok, 1 page (the fresh tab). Instant, complete recovery.
- Mechanism: the wedged renderer cannot complete Playwright's per-target attach/session setup while its navigation is pending, so every new connect blocks until its own timeout, for as long as the navigation stays pending (network-stack-bound, ≥4m13s measured). Browser process and HTTP endpoints are unaffected throughout.

## Phase 2 — FIX APPLIED (vm_fetch.py md5 c41018d5… → 29c363cab6f11c12a02cea5a41c917fa)
Principled and bounded, on the navigation-timeout path only:
- The goto except handler now flags `nav_wedged` when the raised error is a Page.goto TimeoutError (policy-blocked and http_status return paths untouched — those navigations committed or never started).
- In the finally block, after the existing bounded teardown + browser.close(), if flagged: `_swap_wedged_target(cdp_port, url)` — plain-HTTP (no CDP session, works while wedged): GET /json/list, find page targets sitting on the exact URL whose goto just timed out (self-verifying match — no match, no action), PUT /json/new?about:blank FIRST (replacement before close, per the browser-death lesson), then GET /json/close/<wedged>. Fully try/except-wrapped: any failure degrades to the previous behavior (the documented stall). Successful fetches and all other error paths are untouched; no unrelated tab state is touched (the wedged tab's state was already destroyed by the wedge).
- Backup: vm_fetch.py.bak-pre-wedgeswap-20261202 (= the proven teardown-fix build). py_compile OK.
- Proofs running: wedge → immediate fast connect + real fetch; regression set; second consecutive wedge cycle.

## Phase 2 — proofs, round 1 of the fix: cycle 1 PASS, cycle 2 found a SECOND wedge shape
- Wedge cycle 1 (Playwright TimeoutError shape): probe 66.8s bounded, error shape exact; **immediate connect after = 1.04s** (vs 20s+ timeouts for ≥4m13s pre-fix), page = the swap's fresh about:blank tab; follow-up fetch ok. Regression set ALL PASS (200 / 404 vs baseline / 500 / dead-domain / redirect / dump vs baseline, dom_matched=1712, paging fields present; dump p1 elements=0 is correct — p0 kept only 72 elements, so offset 100 is past the end, same as baseline behavior).
- Wedge cycle 2: the goto raised a DIFFERENT error at 36.0s — `Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at http://10.255.255.1:81/` (Chrome's network-layer connection timeout fired before Playwright's 60s budget). The tab was left in the SAME wedged state (connects stalled identically), but the v1 flag condition (TimeoutError only) didn't match, so no swap ran. Follow-up fetches failed at connect (31.4s/31.6s — the production shape) until the wedge self-resolved ~2min later (error page finally committed; a connect during resolution took 13.07s, then normal).
- Manual recovery executed (fresh tab first, then close with the FULL target id — /json/close rejects id prefixes) → single clean tab, connect 1.03s.
- Lesson folded into the fix: the wedge has (at least) two goto error surfaces — Playwright TimeoutError, and net::ERR_CONNECTION_TIMED_OUT — both meaning "no response received, no error page committed before goto gave up". Other net::ERR shapes (NAME_NOT_RESOLVED, CONNECTION_REFUSED, HTTP_RESPONSE_CODE_FAILURE) commit error pages promptly and never wedged (regression set proves connects stay healthy after them), so the flag stays narrow: those two shapes only, still backstopped by the exact-URL target match.

## Phase 2 — patch v2 + full proofs: ALL PASS
- Patch v2 (live vm_fetch.py md5 **3500bf7b94c444562b2c1e5d65e30d3d**): the flag now also matches net::ERR_CONNECTION_TIMED_OUT, with the reasoning commented in code. Backup of the pre-swap build remains vm_fetch.py.bak-pre-wedgeswap-20261202 (the v1 patch state is superseded by v2; revert path = restore backup, or restore the teardown-fix backup + re-apply).
- Proof run 2 (calm-to-moderate load, proof_wedgeswap.py on browser-vm):
  - Wedge cycle 1 (TimeoutError shape): probe 66.8s bounded → immediate connect **1.18s** → follow-up fetch ok.
  - Regression: 200 / 404 (vs baseline) / 500 / dead-domain / redirect / dump (vs baseline; field set + offset seam verified, seam live this run: p0 114 elements, p1 21, seam consistent) — ALL PASS, shapes identical to pre-fix baselines.
  - Wedge cycle 2 (net::ERR shape this time): probe 36.1s bounded → immediate connect **1.03s** → follow-up fetch ok. Both wedge shapes now proven.
  - Final: eBay homepage fetch ok/200; tab left on https://www.ebay.com/.
- Final state verified: CDP 9223 answering (Chrome/157.0.8103.78), exactly one page target (709FB1BD) on the eBay homepage, no wedged renderer left behind, load ~2.6 falling. Diag/proof scripts left in place (~/playwright-venv/diag_postwedge.py, ~/proof_wedgeswap.py) for future hunts.
- One transient during the proof window: the server-1050 SSH hop dropped for ~3 minutes (13:20–13:23 ET, "Connection closed by UNKNOWN port 65535") and recovered unaided; the detached proof run on browser-vm was unaffected. Not a browser/VM issue.

## Final report
- **Phase 1 — DONE.** Main (~/.hermes) and cloud (~/.hermes-qwen) home-assistant SKILL.md copies were the same lineage as the 3090 copy (identical garbled passages from the Dec 1 scrub). The identical 4-hunk cleanup was applied to both (backups in ~/skill-backups-20261202/); their cleaned copies (md5 4de57cce…) differ from the 3090 copy (74f8bf83…) only by the 3090-only ha-state section, which was never part of them. Grep across all 14 copies for allow-bedroom / override / --allow: zero hits.
- **Phase 2 — DONE, fix shipped and proven.** Mechanism: a navigation-wedged renderer blocks connect_over_cdp's initialization (it attaches to every existing target) for as long as the navigation stays pending — measured ≥4m13s, network-bound — while the browser process stays healthy. Fix: on the two wedge goto shapes (Playwright TimeoutError; net::ERR_CONNECTION_TIMED_OUT), vm_fetch's teardown now swaps the wedged target for a fresh tab over plain HTTP (replacement created before close — closing the only tab kills the browser, a lesson learned live during this hunt and recovered from). Proofs: two consecutive wedge cycles (one per shape), each followed by a ~1s connect (vs 20s+ timeouts before); full regression set shape-identical to pre-fix baselines. The post-wedge stall caveat in vmfetch-timeout-fix-2026-12-02.md is RESOLVED.
