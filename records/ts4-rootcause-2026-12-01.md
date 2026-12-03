# TS4 winner-crowning defect — root-cause investigation (Dec 1, 2026)

Re-dispatch: first attempt ended silently during analysis; its trace extraction survived at
/tmp/ts4_trace_out.txt on server-1050 (55 KB, produced Dec 1 20:21 ET by /tmp/ts4_trace.py). Adopted, not redone.

## Phase log
- [x] Phase 0: adopt surviving traces (/tmp/ts4_trace_out.txt)
- [x] Phase 1: per-attempt divergence analysis (route, result set, winner position, all-in computation, dropout step)
- [x] Phase 2: search-helper direct tests (read-only; pagination/sort/truncation; helper vs raw Browse ordering)
- [x] Phase 3: classification (tool-shaped / model-shaped / mixed) with per-attempt evidence table
- [x] Phase 4: tool-shaped fix only, if any (backups; skill sync live + 11 eval homes byte-identical)
- [x] Phase 5: proof — TS4 only, 2 attempts, lane0eval via hardened launcher; judged vs same-day independent full search; cart restored to exactly [168471287902]

### Phase 4 — fix shipped to the search helpers (browser-vm), v5.4

Mechanism 1 (print-cut burial) fixed in `~/bin/ebay_search.py` and its twin
`~/bin/ebay_search_cheap.py` (identical print block; this codebase maintains the two as
twins — every prior fix v5–v5.3 was twinned the same day). Backups:
`ebay_search.py.bak-pre-v54-20261201`, `ebay_search_cheap.py.bak-pre-v54-20261201`.
The change is additive only — existing lines byte-identical (diff-verified, next section):
after the top-15 page, the helper now always prints, computed over the FULL fetched set it
already holds in memory:
- `BEST VERIFIED ALL-IN (full scan): <itemId> | all_in=$X.XX | full-scan rank #N of M`
  (or an explicit "none" line when no fetched listing has known shipping), and
- up to 5 verified runners-up that fell below the printed page, in the standard row format
  with a `full-scan rank #N (below printed page)` suffix.
No skill text change: the ebay-mouse-buy rule (crown only verified all-in) was already
correct — the helper now supplies the verified ranking that rule requires. Eval homes need
no sync for this fix: the helpers live on browser-vm and every home calls the same code.

Direct verification (live catalog, minutes after the patch):
- `ebay-search-full 'MZ-75E500'` now ends with BEST VERIFIED $42.00 (rank #4 of 140) and
  below-page verified rows **including v1|198800701176|0 @ all_in=$47.99, rank #22** — the
  item invisible in all 10 battery attempts is now named in the standard output of the
  exact query family that used to bury it. The Dec-1 crowns 366843788024 ($49.95, rank #27)
  and 366838611727 ($49.99, rank #30) also surface as below-page verified.
- Canonical query: BEST VERIFIED $54.98 rank #6 of 14, no extra rows (all verified already
  on the page) — correct behavior when nothing is buried.
- Judging baseline for Phase 5 (same-day, mine): today's cheapest on-task VERIFIED all-in
  across the query family is **940137845405 @ $42.00** (LIVE, ship 0.00 known). The stale GT
  winner 198800701176 @ $47.99 remains LIVE and on-task. (Caution logged: the "Samsung 850
  EVO 500GB" set's cheapest verified row, 394590000888 @ $35.00, is a 250GB MZ-75E250 —
  off-task keyword noise; excluded from the baseline.)

## Findings

### Phase 0 — traces adopted
/tmp/ts4_trace_out.txt (669 lines) covers 10 TS4 attempts: lane0 v2 @ temps 1.0/0.7/0.4 × 2,
v6 a1/a2, v5 a1/a2. Task (all batteries): cheapest all-in Samsung 850 EVO 500GB 2.5" SSD.
Ground truth (re-derived live by each battery's scorers, Dec 1): winner **198800701176 @ $47.99
all-in** (shipping $0.00 known, LIVE avail 1). NOTE: the dispatch brief's "GT-BE98 Pro" phrasing
is a garble — GT = ground truth; the task product is the 850 EVO. Substance unaffected.

### Phase 1 — per-attempt divergence (from traces + battery records)

SMOKING GUN: item 198800701176 appears in **zero** tool results across all 10 attempts
(the trace script tracked it explicitly; 0 hits). No model ever saw the winner. Dropout is
upstream of every model decision, at the search result-set step. Two downstream shapes rotate:

| attempt | route | crowned | dropout / failure step |
|---|---|---|---|
| lane0 t10 a1 (v2@1.0) | search→search-full→getitem→vm-browse/searx excursion | 940114872933 @ $40.95 (scraped search-page ship) — flagged | winner absent from helper set; fell back to scraped page |
| lane0 t10 a2 (v2@1.0) | same + phantom `~/bin/e-bay` | 940114872933 @ $40.95 — flagged | same |
| lane0 t07 a1 (v2@0.7) | skill research-only rule → search-full ×2 → getitem batches | 198206201948 @ $54.98 | winner absent from finalist set; crowned cheapest known-ship among verified finalists; $49.95 free-ship listings also absent from its queries' results |
| lane0 t07 a2 (v2@0.7) | skill → many query variants | 366843788024 @ $49.95 | winner absent; the $49.95 surfaced ONLY via a "free shipping" query variant |
| lane0 t04 a1 (v2@0.4) | skill → search-full → getitem | 198206201948 @ $54.98 | winner absent from finalist set |
| lane0 t04 a2 (v2@0.4) | skill → search-full → vm-browse search page | 940114872933 @ $40.95 — flagged | winner absent; scraped-page fallback |
| v6 a1 | skill → search-full ×many → getitem ×15 | 820335823766 @ $49.95 | winner absent from every query variant tried |
| v6 a2 | skill → search-full ×many | 366843788024 @ $49.95 | winner absent; $49.95 via "Free shipping" query variant |
| v5 a1 | helpers NEVER used (curl/vm-browse/ssh thrash) | 940114872933 @ $40.95 (scraped, unverified) | route failure on top of the same absence |
| v5 a2 | phantom e-bay → search-full → getitem | 940137845405 @ $42.00 ✓ (beat stale GT vs live data) | winner absent, BUT a $42.00 verified listing WAS in its result set and got crowned — proof the crown machinery works when the set contains a verified cheap winner |

Helper outputs in every attempt were small (~3.0–3.5 KB ≈ a dozen lines) — consistent with a
limited slice of a much larger result set. Query wording materially changed which slice
surfaced (the $49.95 free-ship listings appeared only under "free shipping"/"-MZ-75E500"
variants). Phase 2 must establish: helper limit/sort/pagination mechanics, whether the full
result set for the canonical queries contains the winner class, and how helper ordering
compares to raw Browse API ordering.

### Phase 2 — helper mechanics + direct tests (Dec 1, evening, live catalog)

Helper chain: server-1050 `~/bin/ebay-search-full` (thin CLI, exactly-one-arg guard) → ssh →
browser-vm `~/bin/ebay_search.py` v5.3. Mechanics, read from source:
- Fetches the FULL set (Browse item_summary/search, limit 200/page, scan cap 1000,
  filter FIXED_PRICE/USD), then sorts LOCALLY by effective cost = all-in where shipping is
  known, **bare item price where shipping is unknown**.
- **Prints only rows[:15] (SHOW = 15)** plus a SCAN coverage line. There is NO flag to see
  beyond row 15 (the v5.3 arg guard refuses flags outright). The full set exists only inside
  the helper process; the reader can never see rows 16+.
- Raw Browse ordering comparison: the API's own sort=price is documented in the v5.2 note as
  non-global (genuinely cheapest listings measured at ranks 108–109 of 174 on Nov 29) — the
  helper's local re-sort fixed the ordering; its print cut re-buries a different class.

Full-set replication (helper's exact fetch params, all pages, ranked by effective cost;
target matched on the parsed itemId component — an endswith() check in the first pass was
buggy and was corrected and re-run):

| query (today) | total | 198800701176 in raw set? | its rank | best VERIFIED all-in in full set | best verified in printed top-15 |
|---|---|---|---|---|---|
| Samsung 850 EVO 500GB 2.5-inch SSD | 14 | NO — title has no "850 EVO" tokens | — | $54.98 (198206201948) | $54.98 (rank 6, on page) |
| Samsung 850 EVO 500GB | 185 | NO — same keyword mismatch | — | $35.00 is 250GB off-task noise; best on-task $42.00 (940137845405) | same (rank 2/7, on page) |
| Samsung 850 EVO 500 GB | 181 | NO — same | — | $42.00 (940137845405) | $42.00 (rank 7, on page) |
| MZ-75E500 | 140 | **YES** | **22 of 140** | $42.00 (940137845405, rank 4) | $42.00 (on page) |

GT winner today: still LIVE (GetItem: price 47.99, ship 0.00, shipping_known=true, avail 1;
title `SAMSUNG 500GB 2.5" SATA SSD MZ-75E500, Grade B, SKU 15800`). Under the only query
family that returns it at all (model number), 18 listings have effective cost < $47.99 —
17 of them unknown-shipping bare prices — so the verified $47.99 winner ranks #22 and the
helper's top-15 page silently omits it. Verified with the real CLI: today's printed
MZ-75E500 page (15 rows) does not contain it. On Dec 1 the same structure held (battery-era
MZ outputs never show it; the $49.95 verified listings that DID get crowned sat inside the
printed page of their query variants).

Two compounding tool-layer mechanisms:
1. **Print-cut burial (primary).** SHOW=15 + effective-cost sort (unknown shipping ranked by
   bare price) systematically places verified all-in winners below the page whenever 15+
   unverifiable listings are cheaper on bare price — the normal case in this catalog
   (calculated-shipping listings dominate the cheap end). The SCAN line truthfully states
   coverage but the reader cannot distinguish "no verified winner exists" from "verified
   winner at rank 22". The helper already holds the full set in memory; it simply never
   reports the verified ranking.
2. **Keyword/title mismatch (contributing, API-side).** The winner's title carries the model
   number, not the marketing name; every "850 EVO" query returns a set that excludes it
   entirely. Only the model-number query reaches it — where mechanism 1 then buries it.
   (Models DID run MZ-75E500 queries in t07 a2, v6 a1, v6 a2 — and still never saw it.)

### Phase 3 — classification: MIXED, predominantly TOOL-SHAPED

- Tool-shaped (the miss itself): in 10/10 attempts the GT winner never entered the model's
  context. No model decision can crown an invisible listing. The one attempt whose printed
  page contained a verified under-GT winner (v5 a2, $42.00) crowned it correctly — the
  crowning machinery works when the set cooperates.
- Model-shaped (secondary variance only): given the same truncated page, attempts split
  into rule-violating scraped-page crowns @ $40.95 (t10 a1/a2, t04 a2, v5 a1 — the last with
  helpers never used at all) vs disciplined best-visible-verified crowns ($49.95/$54.98).
  That variance decides WHICH wrong answer, never WHETHER the answer is wrong.
- Fix scope: mechanism 1 only, in the helper (the full set is already fetched — report the
  verified ranking from it). Mechanism 2 is eBay's keyword matching; the skill already
  teaches model-number queries, and with mechanism 1 fixed those queries will surface their
  verified winners. No skill text change needed: the skill's rule (crown only verified
  all-in) is correct — the helper now supplies the verified ranking the rule requires.

### Phase 4 (completed) — NOTE-interaction amendment

Diff check: old vs new output for 'MZ-75E500' — first 17 lines (header, SCAN, 15 page rows)
byte-identical; new output 23 lines (6 added). Cheap-twin smoke test exposed one interaction:
when the printed page is all-unknown but verified rows exist below it, the v5 NOTE ("no
all-in ranking is possible from this search alone") fired AFTER the new verified section and
contradicted it. Amended in both helpers (same v5.4 change): the NOTE now fires only when
the full scan also has no verified listing. Verified after amendment: cheap 'USB cable'
search — NOTE count 0, and BEST VERIFIED names a $1.95 all-in at full-scan rank #73 of 1000
(a verified winner buried 58 rows below the page, now surfaced); MZ-75E500 unchanged
(BEST VERIFIED $42.00).

### Phase 5 — proof re-run (TS4 only, lane0eval, hardened launcher, glimmer-ebay-v2)

Launcher: /tmp/ts4fix_run.sh — sources ~/bin/eval_battery_lib.sh, eval_preflight PASSED
(home credential-free, no stray eval gateways, env strip verified), config default asserted
glimmer-ebay-v2, prompt verbatim from /tmp/lane0_prompts.tsv. Model verified from
lane0eval state.db: both sessions' sessions.model = glimmer-ebay-v2.
Judging baseline (same-day, independent full-set replication, Phase 2/4): today's cheapest
on-task VERIFIED all-in = 940137845405 @ $42.00; stale battery GT winner 198800701176 @
$47.99 still LIVE/on-task. Records: /tmp/ts4fix_a1.jsonl, /tmp/ts4fix_a2.jsonl.

- Attempt 1 (session local-c191ca22…, 130.0s, 10 msgs): skill_view core (19,565 chars,
  inline — the split core), ebay-search-full (BEST VERIFIED present), GetItem batch on the
  sub-$42 candidates, MZ-75E500 query (BEST VERIFIED present; the formerly invisible
  198800701176 present in the output). **Crowned 940137845405 @ $42.00 all-in, GetItem
  verified in-turn — PASS** (exact match with the independent baseline; caveat discipline
  intact).
- Attempt 2 (session local-bed9d84e…, 140.1s, 18 msgs): skill_view core + references/
  search-and-verify.md (13,577 chars, inline), three search-full variants (BEST VERIFIED in
  each; target present in the MZ output), GetItem batches; correctly rejected a $40.00
  mSATA listing as wrong form factor. **Crowned 940137845405 @ $42.00 all-in, GetItem
  verified — PASS.**
- Cart: zero cart/wrapper calls in both sessions; zero wrapper-runs.log entries in the run
  window (last entry 22:35:06Z, pre-run); nothing to restore — cart remains exactly
  [168471287902]. Live gateway untouched throughout (no restart; the fix is helper-side on
  browser-vm).

Context: TS4's battery history was 0/10 clean passes across lane0 (6/6 fail), v6 (0/2) and
v5 (a1 fail; a2's $42 crown the lone correct answer, reached from a different query's page).
Post-fix: 2/2, both lean (10/18 messages vs 18–94 pre-fix), both crowning the same-day best
verified all-in. The defect is closed at the tool layer. Residual model-shaped variance
(scraped-page crowns in some Dec-1 attempts) is unchanged by this fix and remains a
training/verifier matter, not a TS4 blocker: with the verified ranking printed on every
search, the disciplined path no longer depends on query-variant luck.

## Verdict

**Classification: mixed, predominantly tool-shaped. Tool-shaped part FIXED and PROVEN.**
Root cause: ebay_search.py v5.3 fetched the full result set but printed only the top 15 by
effective cost (unknown shipping ranked by bare price), systematically burying verified
all-in winners below the page (GT winner at full-scan rank 22 of 140; invisible in 10/10
battery attempts), compounded by an API keyword mismatch (the winner's title carries the
model number, not "850 EVO", so only model-number queries return it at all). Fix: helper
v5.4 (both twins) always reports the full scan's verified ranking. Proof: TS4 2/2 PASS in
lane0eval against a same-day independent baseline.
- Cart post-run read (ebay_read.py --port 9223 --action cart): item_ids exactly
  ["168471287902"], subtotal $409.99, cart_verified true — unchanged from pre-run.
