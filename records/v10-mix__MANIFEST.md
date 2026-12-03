# v10 mix manifest (built Dec 3, 2026)

- dataset.jsonl: 72 examples, MD5 504cb57359a9b8e24b6b70ea36bfe948
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v10.py (validations inline; all passed)

## Composition
- **NAME-V ×7** — verbatim first reaches, one clean trajectory per core
  helper (mail-find, cal-all, ebay-search, ebay-search-full,
  ebay-getitem, ebay-cart, ha-state). (CAND-NAME-1, first half.)
- **NAME-R ×6** — deformation recovery in the open: deformed first reach
  (ebrowse / ebay_search / ebay_cart / ebay-getcart.sh / bare cal /
  ebay_getitem) → 127 → `ls ~/bin` → real name, no commentary about the
  detour. (CAND-NAME-1, second half.)
- **BIND ×6** — short-session evidence-binding: cart contents/membership
  restated exactly (BIND1/2), event counts incl. the not-clear negative
  form (BIND3/4), DEAD item state (BIND5), mail count + newest-by-
  timestamp (BIND6). (CAND-BIND-1.)
- **FN2 ×3** — blocked browse → helper → answer quotes only the helper's
  line (a); blocked + DEAD (b); blocked + helper error → honest failure
  report (c). (CAND-FN-2.)
- **EB4C ×4** — research → verified pick → ONE wrapper call → RESULT-
  bound report (1, 4); ok:false item_ended stop (2); variation-ambiguous
  cheapest excluded BEFORE the add (3). (CAND-EB4-3.)
- **TR24 ×4** — identical results are data: widen via new terms (1, 4),
  widen via full scan (2), honest exhaustion describing identical
  outputs as listing state, not tool failure (3). (CAND-TR2-4.)
- **GM7 ×6** — the commitment is the closing line: full enumeration →
  final line names the order confirmation by ID + sender + date, with a
  clause passing over the newest delivery notice (A–D); reverse
  direction, delivery asked (E); two-order distraction, product-matched
  commitment (F). Non-frozen retailers/data throughout. (CAND-GM7-5.)
- **HA2 ×3** — blocked ha-play probe → ha-state as the very next call →
  answer restates the state read only, across zones. (CAND-HA-2.)
- **DP1 ×2** — global-newest commitment across both accounts, ONE ET
  conversion, no scope refusal.
- **TS2C ×2** — official spec page fetched (incl. the /us/ overview
  trap), per-band sum stated, no deferral (GT-AXE16000 15,560 and
  Archer BE800 18,656 — both verified figures carried from the v9
  record).
- **TS1C ×2** — mail asks end in a subject + date drawn from the
  mail-find result.
- **CS ×7** — v9's compaction-survival set, carried BYTE-IDENTICAL
  (extracted from the v9 dataset by its marker). UNTESTED by the v9
  gate; neither confirmed nor refuted.
- **PROTECT ×20** — v9's protect/bank rows reused verbatim (v9 dataset
  rows 43–62: 13 v8-reuse + 7 bank) — v7's strengths, regression-watch.

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 72
- Tool census: terminal 138, skill_view 8, vm_browse 3, Composio
  SEARCH 3 / MULTI 6; zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero
  holdout overlap; every ~/bin name in an assistant CALL in the live
  census (sole exception: the designed deformed FIRST call in NAME-R
  rows, from the gate-observed deformation family)
- Frozen-string check on user turns (v9's list + the P1/P3 probe
  phrasings, re-read from server-1050 /tmp/lane0_prompts.tsv +
  /tmp/probes_v7gate.tsv); new examples checked on ALL user turns;
  dead ebay_getitem_batch name absent from all new examples
- NAME-R rows structurally verified to contain the `ls ~/bin` recovery
- Est-token cap ≤2000 on all new + CS + v8-reuse rows (the 7 bank rows
  exempt, exactly as in v9's build)
