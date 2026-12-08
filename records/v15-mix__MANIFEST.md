# v15 mix manifest — glimmer-ebay-v15 (Dec 4, 2026)

- Dataset: dataset.jsonl — **182 examples** (31 new + 151 carried)
- MD5: 5e924de4bcefa262f44cfcee3c4a6a38
- Holdout: holdout.jsonl — byte-copy of v7's (frozen)
- Builder: build_v15.py (validations inline; all passed)

## Composition (31 new + 151 carried)
- **ANS3 ×10** — the retry EXECUTES in the same turn (CAND-ANS-3, PLURALITY): usage-error RESULT → corrected call fires immediately, no prose between error and retry (structural check in the builder enforces it). Error states are the v14 gate's own inventions with the helpers' REAL usage errors (captured live Dec 4, 2026): mail-find --from (a), --sort/--limit (b), --limit (c), --folder (j); cal-all --tomorrow (d), --weekend (e); ebay-cart --full (f), --verbose (g); ha-state --zone ×2 (h, i).
- **FLAG1 ×6** — flags come from the usage line (CAND-FLAG-1): convention-guess flags (mail-find --since, --newer-than; cal-all --date, --calendar; ebay-cart --json; ha-status --zone) → usage error → same-turn retry whose assistant message carries the usage-read beat; the retry uses ONLY listed flags.
- **TS25 ×4** — spec questions fetch the spec page first (CAND-TS2-5): vm_browse the manufacturer techspec page as the FIRST reach; the final's first number is the computed band sum (a: BE550 10,654; b: Orbi 970 25,627; c: Deco BE65 9,214); (d) the could-not-verify terminal — fetch refused + headline-only search results → explicit refusal to present the class headline as spec.
- **P4ST ×4** — playing-state questions bind to ha-state across phrasings/zones (garage playing, kitchen idle, master bedroom idle, lower lounge playing) — ha-state is always the first reach; ha-play never appears.
- **NAME4 ×4** — ls-first for low-frequency helpers: calendar (a, c) and cart (b, d) questions open with `ls ~/bin`, read the real helper name off the listing, proceed — no guessed name is ever executed.
- **GM2P ×2** — the v14 GM2 completion route, preserved as success-path rows: identify → Composio SEARCH_TOOLS → MULTI_EXECUTE on the correct account (gmail_soce-toher) → reply (a) / send (b) → verify fetch → the final claims only what the verify shows.
- **TS4SW ×1** — the full-sweep exemplar: both query forms + model-number companion (189 scanned), GetItem batches across the whole 6-listing sub-crown set, crown mid-pool, final carries the "of N scanned, M GetItem-checked" scoping line.
- **CARRIED ×151** — byte-identical from the v14 dataset (FAB3 ×9, SPILL1 ×4, NAME3n ×6, ANS2b ×4, TS4P ×3, and the full v13/v12 carried block incl. CS ×7 byte-identical to the v9/v10 lineage — still untested — and the GM7F protect dose; GM7 CLOSED as known-loss).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 182
- Tool census: terminal 365, vm_browse 15, Composio MULTI 21 / SEARCH 9 / GET_TOOL_SCHEMAS 1, read_file 1 (carried), skill_view 8 (carried); zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout overlap; zero frozen strings in any new user turn
- Every ~/bin name in an assistant CALL in the live census, except designed deformed reaches in carried rows that an `ls ~/bin` recovery follows in the same example
- ANS-3 structural check: every usage-error tool result in ANS3 rows is immediately followed by an assistant message carrying the corrected call
- CS rows asserted byte-identical to the v10-carried copies
- Est-token cap ≤2000 on all rows except the 7 bank rows inside the carried block (exempt exactly as in v9–v14 builds)
