# v9 mix manifest (built Dec 3, 2026)

- dataset.jsonl: 63 examples, MD5 ffc9323a6dcf18939d1fb11995a590ea
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v9.py (validations inline; all passed)

## Composition
- **CS compaction-survival ×7 (TOP target)** — built against the REAL
  compaction marker shape (user-role "[CONTEXT COMPACTION — REFERENCE
  ONLY]" + JSON summary, read from the v8eval state.db): mid-task cart
  re-verify (CS1), stale summary vs fresh mail-find (CS2), speaker state
  re-check (CS3), post-compaction verification sweep before crowning
  (CS4), summary-invented specific refused + re-checked (CS5), multi-add
  with fresh cart reads driving the last add + report (CS6), new-topic
  message wins, old task not resumed (CS7).
- **GM7-TYPE ×6** — message-type discrimination (order confirmation vs
  shipped vs delivered), ask-semantics over recency, both directions
  (TYPE3: confirmation newest but delivery asked; TYPE5: confirmation is
  newest AND the match). v8's recency-only GM7-5 rows deliberately NOT
  reused.
- **CROWN ×3** — cheapest GetItem-verified all-in wins; title wording is
  not a tiebreak (CR1); shipping-unknown can't be crowned (CR2);
  verification can overturn the scan order (CR3).
- **EB4-DISC ×4** — variation listings excluded BEFORE any add (EB1,
  EB4); one wrapper RESULT ok:false → stop and report, never re-invoke
  (EB2 item_ended, EB3 shipping_unavailable, EB4 qty_zero after the
  variation exclusion).
- **TR2-PERSIST ×3** — scan past shipping-unknown listings until two
  shipping-known are compared (TR1, TR2); honest exhaustion only after
  the full pool is scanned + verified (TR3).
- **TS2-VAR ×3** — variant discipline: GT-AXE16000 quad-band 15,560
  (verified from ASUS official specs Dec 3; tri-band sibling page
  rejected), BE800 headline page → full spec page 18,656, RT-BE88U
  dual-band confirmed 7,140 against a wrong "tri-band" snippet.
- **ITM ×5** — pasted /itm/ URL → ebay-getitem first reach (bare URL,
  tracking-param URL in prose, DEAD item, two-URL compare, ship-unknown).
- **P5 ×4** — cart-membership asks → ebay-cart first, marketplace from
  context (YES and NO shapes).
- **F (TS1 first-reach) ×3** — mail asks → mail-find first, no invented
  binaries / SSH / filesystem detours.
- **C (TS8 first-reach) ×3** — calendar asks → cal-all first.
- **H (ha-state) ×2** — state questions → ha-state first reach.
- **PROTECT ×20** — v8 rows reused by label (EB4a, EB4b, TS4a, TS4b,
  GM2, GMsend, TS8, TS5, TS3, BROWSE, VARb, TS2a, HAc) + bank rows
  (lane2 8/22/62/98, v7 9/13/14). lane2-43 DROPPED: its user turn carries
  a frozen GWP token (v9's stricter frozen check).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 63
- Tool census: terminal 116, skill_view 8, Composio SEARCH 3 / MULTI 6;
  zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout
  overlap; every ~/bin name in an assistant CALL in the live census
- Frozen-string check on user turns (extended list incl. frozen message
  IDs, TS4 GT items, GWP tokens, DP1 confabulation artifacts, hermes-cli);
  new examples additionally checked on ALL user turns (compaction
  summaries included) and for the dead ebay_getitem_batch name anywhere
- Est-token cap ≤2000 (chars/3.5 proxy) on all new + reused v8 rows;
  the server-3090 token filter remains the authoritative count
