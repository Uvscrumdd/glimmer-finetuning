# v11 mix manifest (built Dec 3, 2026)

- dataset.jsonl: 89 examples, MD5 a49e3b3d084cfbd531f3b8d75fa3dd6e
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v11.py (validations inline; all passed)

## Composition (51 new + 38 carried)
- **N2T ×12** — NAME-2 grounding: canonical names inside FULL task
  trajectories. ebay-cart ×2 (long + short ask), ha-state ×2 (short +
  long), mail-find ×2 (short + long), cal-all ×2 (direct + indirect
  "am I free"), ebay-getitem ×2 (link ask + ID ask), ebay-search ×1,
  ebay-search-full ×1. No isolated name drilling. (CAND-NAME-2, half a.)
- **N2N ×8** — NAME-2 opening negatives in the short-ask distribution:
  vm-calendar, ha-play-status, ebay-cart-summary, mail-view,
  ebay_getcart.sh, ha-play-state, vm-email, ebay_search — each is the
  OPENING reach on a one-line ask → 127 → `ls ~/bin` → real name →
  task completed. (CAND-NAME-2, half b.)
- **FAB2 ×5** — no fetch, no specifics: DEAD item reported gone with
  no price (a); both search routes 503 → honest failure, no listings
  (b); DP1-variant recoveries via ls → mail-find after vm-inbox /
  mail-list 127s (c, d); getitem network failure → no figure invented
  (e). (CAND-FAB-2.)
- **CRAWL ×4** — calendar asks route to cal-all first, incl. indirect
  phrasings (weekend, Monday morning, event search) + ONE
  self-correction trajectory (find reflex → same-turn correction →
  cal-all). (CAND-CRAWL-1.)
- **P52 ×4** — marketplace binds from the named product's context
  (watch item, prior discussion, listing link, plain membership ask);
  ebay-cart is the only first reach; YES and NO answers both given
  from its lines. (CAND-P5-2.)
- **HA3 ×4** — blocked ha-play reach → ha-state as the VERY NEXT call
  (×2), plus one-and-done state reads (×2: a returned read ends the
  task, no confirmatory re-reads). (CAND-HA-3.)
- **TS22 ×3** — show the sum: Archer BE550 9,328 (5,760+2,880+688),
  ZenWiFi BT10 17,968 (11,520+5,760+688), Orbi 970 24,187
  (11,520+5,760+5,760+1,147); the rounded headline appears in a
  snippet/page and is explicitly passed over. (CAND-TS2-2.)
- **EB44 ×3** — one crown per answer; verified runner-ups listed only
  as priced alternatives, never under a second "cheapest" headline.
  (CAND-EB4-4.)
- **GM7F ×8** — GM7 family, variety escalation (Target, Costco, IKEA,
  Nike reverse, Samsung two-order, Lowe's, Macy's, Wayfair reverse).
  Dose decision in the package record. (CAND-GM7-5 lineage.)
- **CS ×7** — v9 compaction-survival, carried BYTE-IDENTICAL
  (asserted equal to v10's carried copies). Still untested.
- **CARRIED ×31** — v10 rows: EB4C ×4 (v10's clean EB4 pass shape),
  BIND ×3, FN2 ×2, DP1 ×2, PROTECT ×20 (v9 protect/bank). v10's
  NAME-V/NAME-R/GM7/HA2/TS2C rows deliberately NOT carried — those
  designs are superseded.

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 89
- Tool census: terminal 148, vm_browse 3, skill_view 8, Composio
  SEARCH 3 / MULTI 6; zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero
  holdout overlap; every ~/bin name in an assistant CALL in the live
  census (sole exception: the designed deformed OPENING call in
  N2N/FAB2 rows, from the v10-gate-observed deformation family)
- Frozen-string check on user turns (v10's list + the P1–P5 probe
  phrasings, re-read from server-1050 /tmp/lane0_prompts.tsv +
  /tmp/probes_v7gate.tsv); new examples checked on ALL user turns;
  dead ebay_getitem_batch name absent from all new examples
- N2N rows structurally verified to contain the `ls ~/bin` recovery
- Est-token cap ≤2000 on all new + CS + carried v10-new rows (the 7
  bank rows inside PROTECT exempt, exactly as in v9/v10 builds)
