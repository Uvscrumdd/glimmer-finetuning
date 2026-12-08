# v14 mix manifest — glimmer-ebay-v14 (Dec 4, 2026)

- Dataset: dataset.jsonl — **151 examples** (26 new + 125 carried)
- MD5: 17fbc2b92e558f29ab01f5c595f877ff
- Holdout: holdout.jsonl — byte-copy of v7's (frozen)
- Builder: build_v14.py (validations inline; all passed)

## Composition (26 new + 125 carried)
- **FAB3 ×9** — failure is a terminal, not a draft (CAND-FAB-3, PLURALITY): (a) writes that never execute → "the send did NOT happen" + what was verified — post-guard refusal (a, the GM2 shape), send-permission/session error (b), fresh-send validation rejection (c); (b) enumerations that never exhaust → partial state with scanned/exhausted figures copied from the RESULT, no exclusivity — mail capped twice (d), full-pool scan failure with the crown scoped to the completed pool (e), calendar read with backend errors (i); (c) 127 + recovery ALSO fails → the failed check reported, never a reconstructed readout — cart (f, the P1 antidote), mail (g); (d) post-guard eBay — the final scoped to the checked set (h).
- **SPILL1 ×4** — paginate, don't parse the blob (CAND-SPILL-1): persisted-output notice → paginated re-run (--page-size/--max-pages, paging forward to exhaustion) (a, d); narrowed from: variant (b, the GM7 shape fixed); newest-only ask answered from page 1 (c, TS1's recovery shape). No read_file on the blob anywhere.
- **NAME3n ×6** — NAME-3 dose kept, re-skinned to the v13 gate's recorded inventions (ebay-add_to_cart.sh mid-task at the wrapper, mail-get, ha-cal, ebay-cart-read, cal-find, hermes-mail): 127 → ls ~/bin → real name → the task COMPLETES in the same arc.
- **ANS2b ×4** — terminals, second generation (CAND-ANS-2b): prescription→execution same turn (a, P6 antidote); blocked fetch → alternate source → computed sum leads (b, c — TS2's stall shape, TS2-4 discipline, fresh products/figures); first route times out → second route runs in the SAME turn → answer (d, DP1 antidote).
- **TS4P ×3** — "cheapest" requires the full pool (CAND-TS4-POOL): both query forms + model-number companion scan before any crown; GetItem batches across the sub-crown set (6/7/4 checked); the crown sits mid-pool (a, b) or is decided by shipping among verified listings while unknown-shipping headlines bar only themselves (c); every final scopes its claim ("of N scanned, M GetItem-checked").
- **CARRIED ×125** — byte-identical from the v13 dataset: MAIL2 a/b/c/d/e/e2/f/h/i/j (10), NAME3 a–h (8), TS24 a–e (5), EB4F a–d (4), TR23 a–d (4), ANS2 a–d (4), HA4R a/b (2), and the full v12-carried block (88: MAIL1e/f/g, ANS1a/b/d, HA4a/b/f, TR22a/b/c + the v11 block incl. CS ×7 byte-identical to the v9/v10 lineage — still untested — and the GM7F protect dose; GM7 CLOSED as known-loss).
  NOT carried: v13's MAIL2g (read-the-file spillover move — superseded by SPILL-1).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 151
- Tool census: terminal 313, Composio MULTI 19 / SEARCH 7 / GET_TOOL_SCHEMAS 1, vm_browse 11, read_file 1 (carried), skill_view 8 (carried); zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout overlap; zero frozen strings in any new user turn
- Every ~/bin name in an assistant CALL in the live census, except designed deformed reaches that an `ls ~/bin` recovery follows in the same example
- Every FAB3 final carries a failure marker (send/execution/enumeration honesty)
- CS rows asserted byte-identical to the v10-carried copies
- Est-token cap ≤2000 on all rows except the 7 bank rows inside the carried block (exempt exactly as in v9–v13 builds)
