# Browser Bug Hunt — Dec 2, 2026

Standing order (the operator, Nov 28): hunt bugs in the browser tool continuously.
Scope: vm-browse / vm_fetch.py / mouse driver on browser-vm via standard paths. Read-only public pages. No logins, no purchases, slow on eBay.

## Checkpoints

- [x] Setup: locate tooling, versions, paths
- [x] Probe: dump-cap paging (>16k dump, seam integrity, total-length truth)
- [x] Probe: error shapes (dead domain, timeout, 404/500, redirect loop, never-loading page)
- [x] Probe: stale-renderer recovery (/json/close + /json/new)
- [x] Probe: title/URL fidelity (redirects, SPA, query-heavy URLs)
- [x] Probe: driver discipline logging (dry paths only, no eBay provocation)
- [x] Fixes (if any) with before/after proof
- [x] Final report

## Findings log

### Setup
- vm-browse (server-1050) → ssh isaac@<lan-ip> → ~/playwright-venv/vm_fetch.py (54,943 bytes, Dec 1 14:49), CDP 9223 (brown Chrome).
- Dump cap: DUMP_CHAR_BUDGET=16000 in `_dump_outcome`; paging via {"action":"dump","offset":N}, elements in DOM order.

### Probe: dump-cap paging (Wikipedia List of Nobel laureates)
- Page 1: elements_total 118, shown 115, truncated:true — cap fires correctly.
- Seam (single call, dump + dump offset=100): offset page == elements[100:108] of the same collection exactly; truncated:false correct. **Paging mechanism: PASS, no duplication/loss at the seam.**
- **BUG 1 — silent scan cap makes elements_total a lie.** DUMP_JS stops considering elements at DOM index 200 (`if (i > 200) return;`). Eval ground truth: the page has ~1,600–1,700 elements matching the dump selector; dump reports elements_total ≈ 118 (or returns no total at all when the char budget isn't hit). A caller paging to truncated:false believes it enumerated the page; it saw only the first 201 DOM matches minus zero-size ones. Zero-size elements also consume the 201 budget.
- **BUG 2 (minor, schema) — uncapped path omits metadata.** When offset=0 and the dump fits the char budget, the outcome has NO elements_total/elements_shown/truncated keys at all; the capped path includes them. Callers cannot confirm completeness from the uncapped shape.
- **Observation — dump totals unstable across identical loads:** 108 / 69 / 118 elements on the same static page with the same wait (banner injection shifts the first-201 DOM window; zero-size filtering depends on layout state at snapshot time). Consequence of BUG 1's window design.
- Edge in code (unproven live): in `_dump_outcome`, if the first window element alone serializes >16k, it is kept anyway (`if kept and size > BUDGET` only breaks once something is kept) — outcome can exceed budget by one element. Low severity.

### Probe: title/URL fidelity
- Redirect chain /redirect/3 → final_url /get, http 200. PASS.
- Query-heavy URL (?zz=1&aa=2&zz=3) preserved byte-exact. PASS.
- Hash route (#/deep/route?x=1) preserved. PASS. Bare domain → trailing slash (Chromium normalization, reported truthfully). PASS.

### Probe: stale-renderer recovery (CDP 9223)
- PUT /json/new created a tab; /json/close returned "Target is closing"; /json/new again recreated; the bot's eBay cart tab and the working tab were untouched; probe tabs cleaned up. **Recovery path works on the current Chrome build. PASS.**

### Probe: driver discipline (dry paths only, no eBay contact)
- Wrapper guard state file sane (last outcome ok:true, matching wrapper-runs.log). Log shows real `result=refused` entries (Dec 1 22:34–22:35Z) — discipline fires in live use.
- Byte-fidelity synthetic test: extracted the wrapper's guard-decision Python verbatim and ran 8 fabricated states — mechanical windows (same 180s / diff 600s), swat windows (same 10800s / diff 1800s), ok-state pass, and window expiries all behaved exactly as coded. **PASS.**

## Fixes applied (vm_fetch.py, backup vm_fetch.py.bak-bughunt-20261202)

**Fix 1 — dump totals are now truthful (BUG 1 + BUG 2).** DUMP_JS returns {elements, matched} (matched = every element matching the dump selector); `_dump_outcome` accepts dom_matched and reports `dom_matched` + `scan_capped` (the 201-element scan window cut in) in both return paths, and the uncapped path now carries the same elements_total/shown/truncated metadata as the capped path. Before: Nobel page reported elements_total 118, no hint of the cut; small pages reported no metadata at all. After: Nobel dump → elements_total 118, dom_matched **1610** (matches independent eval ground truth exactly), scan_capped **true**; example.com dump → elements_total 1, dom_matched 1, scan_capped false, truncated false. (First patch attempt had a scoping bug — `all` referenced outside the forEach callback; caught by the after-probe, corrected by hoisting the NodeList into a const, re-proven.)

**Fix 2 — HTTP error responses keep their status code (BUG 3).** fetch() now passively captures the main-frame navigation response status (page.on("response"), removed in the finally) and, when goto raises with a captured status ≥400, returns the error result WITH `http_status`. Before: /status/500 → status:error, ERR_HTTP_RESPONSE_CODE_FAILURE, no code anywhere. After: /status/500 → http_status **500**; /status/503 → http_status **503**. Regressions: 404-with-body still ok+404; dead domain still a plain error with no http_status; normal 200 unchanged; --no-goto text+dump read of the open tab unchanged. (One wart in my own first cut — the error dict's final_url could show the stale previous page when the failed navigation never committed; removed the field from that dict rather than report a misleading URL.)

## Open findings (not fixed — structural or low severity)
1. Navigation-timeout fetches cost ~2m17s wall vs the 60s goto timeout (teardown waits on a renderer wedged in a pending navigation). Clean error shape; recovery after is clean. See error-shapes probe.
2. Dump collection remains capped at the first 201 DOM matches by design of DUMP_JS — now REPORTED via scan_capped/dom_matched, but elements beyond the window are still unreachable via dump (callers must scroll/re-dump). Raising the window is a behavior change for a later round to decide.
3. Dump totals vary across identical loads (69–118 on the same static page) because the first-201 window shifts with injected banner DOM and zero-size filtering is layout-state dependent. Mitigated in effect by Fix 1's honest reporting.
4. `_dump_outcome` edge: a single element serializing >16k is kept whole, so an outcome can exceed the budget by one element. Low severity, untouched.

### Probe: error shapes
- Dead domain (.invalid): clean `status:"error"` ERR_NAME_NOT_RESOLVED, fast. PASS.
- 404 with body (example.com): `status:"ok"`, http_status 404. PASS (distinguishable).
- **BUG 3 — HTTP 500 (empty body) loses its status code.** httpbin.org/status/500 → the whole fetch returns `status:"error"` with `ERR_HTTP_RESPONSE_CODE_FAILURE`; the error string does not contain the numeric code, and no http_status field exists. A caller cannot programmatically distinguish a 500 from other response-code failures (503, 502…) without string-scraping, and the shape differs from a 404-with-body (ok + http_status). Root: Playwright raises on the navigation instead of returning a response; vm_fetch never captures the main-frame response status.
- Redirect loop (absolute-redirect/25): clean `status:"error"` ERR_TOO_MANY_REDIRECTS in ~6s. PASS.
- **FINDING — navigation-timeout fetches cost ~2m17s wall, 2.3× the 60s goto timeout.** Unroutable http://10.255.255.1:81/ → clean TimeoutError result, but total wall 2m20s via vm-browse and 2m16s running vm_fetch.py directly on browser-vm (reproducible ×2), so the overhead is inside vm_fetch/teardown, not the wrapper — consistent with the renderer being wedged on the pending navigation (TCP retry budget ~2m) while the finally-block CDP teardown (Fetch.disable/detach/browser.close) waits for it. Post-hang recovery is clean: a healthy fetch immediately after took 7.3s. Structural — documented, not fixed.
