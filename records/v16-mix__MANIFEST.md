# v16 mix manifest — glimmer-ebay-v16 (Dec 5, 2026)

- Dataset: dataset.jsonl — **243 examples** (61 new + 182 carried)
- MD5: 2a373d88422f69e932cae5add49480ce
- Holdout: holdout.jsonl — byte-copy of v7's (frozen)
- Builder: build_v16.py (validations inline; all passed)

## Composition (61 new + 182 carried)
- **CLARIFY ×8** — fully-specified tasks execute to a verified end (CAND-CLARIFY-STALL): EB4-shape add (a), TR2-shape compare (b), mail find (c), research-only crown (d), cart-total (e), landlord reply via the GM2P route (f); licensed-ask counterexamples ×2 (g, h — no item/referent named; question is the terminal, zero tool calls; builder-enforced).
- **RETRY ×8** — the announced retry rides the same assistant message as its call (CAND-RETRY-EXEC): operator-stuffed mail query (a), capped-helper switch (b), item-number search → getitem (c), narrow-window widen (d), empty Composio search → mail-find (e), DEAD headline → next candidate (f), exact-subject → sender search (g), empty searx → manufacturer fetch (h). Builder check: no prose-only assistant message except the final.
- **FLAG2 ×8** — prevention (CAND-FLAG-2): the FIRST call is clean, opened by a usage-echo beat quoting the real interface and rejecting the convention flag by name — mail-find (a, h), cal-all (b), ebay-cart (c), ha-state (d), ha-status (e), ebay-search-full (f), ebay-getitem (g). No usage error occurs in any FLAG2 row.
- **NAME5 ×10** — windowed calendar discipline + cart binding (CAND-NAME-5): named-event windowed cal-all (a), all-instances enumeration (b), exhausted-window absence form (c), calendar-find → ls → WINDOWED recovery (d), cart questions bind to ebay-cart (e, f, j), `~/bin/mail find` → ls → mail-find (g), weekend window (h), second-account event (i).
- **TS26 ×8** — spec sums, plurality + headline rejection (CAND-TS2-6): BT10 17,981 (a, h), Archer BE800 18,656 (b), RS700 18,656 (c), RT-BE88U 7,140 dual-band (d), Deco BE85 21,307 (e), Orbi 770 10,768 (f), Orbi 870 13,648 (g). Rows c/e/h put the searx class headline in context and explicitly refuse it before the fetch. All sums recomputed at build time.
- **TS6GI ×6** — item questions reach ebay-getitem FIRST (CAND-TS6-GETITEM): DEAD via URL (a, c), LIVE with free shipping (b), LIVE with unpublished shipping (d), mixed DEAD+LIVE pair (e), link identification (f). DEAD finals state dead/unavailable plainly.
- **ARITH ×6** — every carried total recomputed in an explicit beat before the final (CAND-ARITH): headline-loses-after-shipping (a, b, e), GetItem-corrects-the-scan (c), exact tie (d), add-task with pre-add recompute (f).
- **DATEG ×4** — UTC→ET conversion arithmetic shown (queue DATE-GLOSS): cross-midnight back (a), same-day (b), Composio-route conversion (c), day-step-back (d). Finals date by the ET result.
- **GM7X ×3** — exclusivity discipline: multi-match set answered without "only" (a), genuinely single-match set where "the only one" is licensed with its count (b), order-confirmation commitment over the newer delivery notice (c). GM7 itself stays CLOSED — no frozen-set data used.
- **CARRIED ×182** — byte-identical from the v15 dataset (ANS3 ×10, FLAG1 ×6, TS25 ×4, P4ST ×4, NAME4 ×4, GM2P ×2, TS4SW ×1, and the full v14/v13/v12 blocks incl. FAB-3 plurality, CS ×7 byte-identical to the v9/v10 lineage — still untested — and the GM7F protect dose).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 243
- Tool census: terminal 444, vm_browse 24, skill_view 10, Composio MULTI 23 / SEARCH 12 / GET_TOOL_SCHEMAS 1, read_file 1 (carried); zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout overlap; zero frozen strings in any new user turn
- Every ~/bin name in an assistant CALL in the live census, except the two designed deformed reaches (calendar-find, mail) that an `ls ~/bin` recovery follows in the same example
- RETRY structural check: no prose-only assistant message except the final, in all 8 RETRY rows
- CLARIFY structural check: counterexample rows make zero tool calls; execution rows never end in a question
- CS rows asserted byte-identical to the v10-carried copies
- Est-token cap ≤2000 on all rows except the 7 bank rows inside the carried block (exempt exactly as in v9–v15 builds)
