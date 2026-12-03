# Replay companion set v1 — 3090 bot (glimmer-ebay-v2 lineage)

Built 2026-11-28 as the replay companion to `~/workspace/training-data/capability-v1/`
(whose manifest states the 14-example patch set is "meant to mix with a broader replay
set at training time"). Sources are the bot's **successful recorded work**: proven
state.db sessions on server-1050 (read-only) and the phase23 browsing trajectories. GPU-free
data prep only: no training run, no server-3090 contact, live bot untouched.

**File:** `dataset.jsonl` — 25 examples, OpenAI Messages format, one JSON object per
line, exactly `{"messages": [...]}`. Line N below = example order in the file. The shared
system prompt is byte-identical to capability-v1's.

## Per-area counts

| Area | Count | Examples |
|---|---|---|
| eBay purchase / checkout / cart (bot sessions) | 5 | RP-EB1…RP-EB5 |
| eBay browsing loop (converted trajectories) | 6 | RP-TR1…RP-TR6 |
| Gmail write (send / reply / forward / draft / label+archive) | 5 | RP-GM1…RP-GM5 |
| Gmail read + query (count / sender+keyword / synthesis / newest / sender-latest) | 5 | RP-GM6, RP-GM7, RP-GM8, RP-DP1, RP-TS1 |
| Calendar listing | 1 | RP-TS5 |
| Given-page fetch + answer | 1 | RP-TS3 |
| Music — ha-play, allowed zone | 1 | RP-MU1 |
| Home Assistant query | 1 | RP-HA1 |
| **Total** | **25** | 11 real · 7 real curated · 6 converted trajectories · 1 curated (real call+output) · **0 synthetic** |

No coverage cell was empty: the music and Home Assistant cells, the two most likely to
need synthesis, both had real records (a clean lower-lounge ha-play success, and a real
HA states read), so no synthetic examples were required.

## Examples

| Line | ID | Kind | Source | Tokens |
|---|---|---|---|---|
| 1 | RP-EB1 | real, curated compression | jets-purchase-attempt8-2026-11-28; Discord session `20261128_140127_1252dd2d` — the full guarded purchase (order <order-id>) | 2042 |
| 2 | RP-EB2 | real | orientation-fix-2026-11-28; session `20261128_143228_65bc7cf4` — skill-first, 4 calls, checkout-to-review, stop-before-confirm | 1643 |
| 3 | RP-EB3 | real, curated compression | discord-webhook-test-route-2026-11-28; session `20261128_111022_7ebea9a1` turn 1 — cart read, ground-truth verified | 1847 |
| 4 | RP-EB4 | real, curated excerpt | T5 gauntlet pass 1 (Nov 27); session `local-e3af9604` — cheapest 6ft HDMI by all-in, STEREN 255690976299, $5.99 | 1583 |
| 5 | RP-EB5 | real, curated excerpt | T5 gauntlet pass 2 (Nov 27); session `local-a13ffc77` — cheapest 6ft USB-C, 157423373110, $0.99 | 1854 |
| 6 | RP-TR1 | converted trajectory | phase23 `s1_evo` steps 2–5 — search → click → read; all-in $50.84 from price + shipping | 1074 |
| 7 | RP-TR2 | converted trajectory | phase23 `s2_compare` steps 2–9 — two listings compared by all-in cost | 1902 |
| 8 | RP-TR3 | converted trajectory | phase23 `s4_seller` steps 2, 6–9 — item read + seller's other items | 1348 |
| 9 | RP-TR4 | converted trajectory | phase23 `s5_cart` step 2 — cart read, 5 items, $98.97 | 874 |
| 10 | RP-TR5 | converted trajectory | phase23 `s6_detail` steps 2, 6–10 — deep item read + scrolls | 1348 |
| 11 | RP-TR6 | converted trajectory | phase23 `s7_category` steps 2–4 — homepage → Electronics → Computers/Tablets & Networking | 959 |
| 12 | RP-GM1 | real | gmail-mastery-2026-11-28 P1; session `local-2b1b9a99` — send + self-verify | 1764 |
| 13 | RP-GM2 | real | gmail-mastery P2; session `local-d85cad2b` — reply in thread, threading verified | 1986 |
| 14 | RP-GM3 | real | gmail-mastery P3; session `local-4103abeb` — forward + verify in recipient inbox | 1794 |
| 15 | RP-GM4 | real | gmail-mastery P4; session `local-ec523e5d` — draft + verify (draft left in Drafts, per the delete boundary) | 1511 |
| 16 | RP-GM5 | real, curated compression | gmail-mastery P5 apply; session `local-4ca12bcb` — create label, batch-modify (label + archive), verify | 1919 |
| 17 | RP-GM6 | real, curated compression | gmail-mastery R1; session `local-3b024638` — date-range query, count 7, exact GT | 1959 |
| 18 | RP-GM7 | real | gmail-mastery R2; session `local-07ede49a` — sender + keyword, exact message identified | 1725 |
| 19 | RP-GM8 | real, curated compression | gmail-mastery R3; session `local-42ad2cd6` — search-then-read synthesis (order status: shipped, $2.12) | 1429 |
| 20 | RP-DP1 | real | discord-webhook-test-route-2026-11-28; session `20261128_111022_7ebea9a1` turn 2 — newest email, UTC→ET conversion | 974 |
| 21 | RP-TS1 | real | tool-selection-regression-2026-11-28 TS1; session `local-df5d572e` — newest Zillow email, 00:26:46Z → 7:26 pm ET | 1474 |
| 22 | RP-TS3 | real | tool-selection-regression-2026-11-28 TS3; session `local-681e147a` — given page fetched once, answered from it | 1045 |
| 23 | RP-TS5 | real | tool-selection-regression-2026-11-28 TS5; session `local-ed6acc09` — calendar listing | 1989 |
| 24 | RP-MU1 | real | recorded session `local-120f54cc` — "Play some jazz on the lower lounge speakers at volume 10" → one ha-play call, ok | 528 |
| 25 | RP-HA1 | curated (real call + output) | recorded session `local-f79d354` — HA states read of media_player.garage_speaker_2 | 836 |

What the set anchors (the behaviors a patch-only fine-tune would put at risk):

- **The full purchase chain** (RP-EB1): plain short request → skill first → cart verify →
  checkout entry → read → select_payment → verification read → gated confirm → order
  number reported. Plus its stop-before-confirm sibling (RP-EB2) on the same stack.
- **Search/add discipline** (RP-EB4/EB5, RP-TR1/TR2): cheapest judged by all-in cost,
  Browse-helper search + batch verification before one wrapper call, cart-verified adds.
- **The browsing loop itself** (RP-TR1…TR6): homepage → eBay's own search box →
  click-through → read/compare/scroll/category — never a direct item-URL load.
- **Gmail fluency** (RP-GM1…GM8, RP-DP1, RP-TS1): SEARCH_TOOLS → MULTI_EXECUTE with the
  right slug the first time, write ops self-verified, query construction (inclusive date
  windows, sender+keyword), search-then-read synthesis, UTC→ET conversion.
- **Home surface** (RP-MU1, RP-HA1): ha-play in an allowed zone only; HA state read via
  the API with the token referenced, never printed.

## Format rules applied (identical to capability-v1)

- Tool name **`terminal`** for every shell call; zero `"exec"` tool names. Composio tool
  names preserved exactly as recorded (`COMPOSIO_SEARCH_TOOLS`, `COMPOSIO_MULTI_EXECUTE_TOOL`,
  and `COMPOSIO_REMOTE_WORKBENCH`, which the Gmail query sessions use). `skill_view`
  appears where the record has it (it is the first call in RP-EB2/EB4/EB5).
- Assistant call turns: `"content": ""`, tool-call ids `c1…cN`, arguments as dicts.
  One shared system prompt, byte-identical to capability-v1's.
- Every example is a complete trajectory ending in a grounded final: every $ figure in
  every final appears in that example's rendered tool outputs, or is a sum/difference of
  two that do (4 derivations, listed under Checks).
- Rendering trims (uniform, disclosed): terminal outputs rendered as the inner `output`
  string; Composio outputs as the parsed result JSON with the harness wrapper dropped,
  schema/connection/structure blocks removed, message objects reduced to their core
  fields (id, subject, sender, timestamp, labelIds, text excerpt), and a `data` payload
  dropped where its own `data_preview` is retained; SEARCH_TOOLS results excerpted to
  use_case + primary slugs (as in v1); `skill_view` outputs reduced to name +
  description; ebay_read checkout RESULTs reduced to the decision fields (items,
  shipping, tax, total, selected payment, ship-to); wrapper RESULTs reduced to the
  decision fields with the cart list cut to the added item. All retained text is
  verbatim from the records.
- Curated compressions (middle exploration trimmed; grounding outputs and finals never
  trimmed): **RP-EB1** — the ~4 min of cart-page entry fumbling between find_checkout
  and the successful entry click is omitted (kept: skill_view, cart, entry click,
  checkout read, select_payment, verification read, confirm, final; the post-success
  fetch attempt is also omitted). **RP-EB3** — of a 16-call pre-orientation-fix turn,
  only the successful vm-browse cart fetch is kept. **RP-EB4/RP-EB5** — the search
  ladder is excerpted to the cheap search, one candidate batch, the winner's batch
  verification, and the wrapper call. **RP-GM5** — the workbench parse step is omitted
  (the verify fetch retained grounds the final). **RP-GM6** — the first list pass and
  the workbench parse are omitted; the retained details pass returns every figure the
  final cites. **RP-GM8** — the first SEARCH_TOOLS step, the hydrate step, and two of
  three workbench decode iterations are omitted; the retained workbench call's
  `code_to_execute` argument is excerpted to its first 220 chars (the only
  call-argument excerpt in the set). **Trajectories** — `connect` steps omitted;
  TR1's second-candidate hunt (item link not found) omitted; TR3/TR5's degraded-submit
  episodes omitted per the phase23 README (an environment-recovery event, not a
  browsing primitive).
- Trajectory conversion rendering: each recorded action becomes one `vm-browse`
  terminal call in the browsing-loop skill's real syntax (fill `#gh-ac` — the search
  input id used by the production driver — click `text=Search`, click the item's own
  link, `text=` category clicks, eval scrolls); observations render as compact
  page-state summaries whose values are verbatim record fields (URLs shortened to
  path + `_nkw`); finals are composed from the recorded outcome records.

## Token counting

Method: tiktoken `cl100k_base` over the JSON-serialized `{"messages": …}` line
(serialized with `ensure_ascii=False`, matching capability-v1's file). **All 25 examples
measure ≤ 2,048** (max 2,042 = RP-EB1; mean 1,517; per-example counts in the table).

## Format checks run (all passed, 30/30)

- JSONL parses line-by-line; every line is exactly `{"messages": [...]}`; every example
  opens system+user (system byte-identical to v1's) and ends with an assistant final.
- Tool-call ids `c1…cN` sequential; every call has exactly one matching tool response,
  in order; arguments are dicts; call turns carry `content: ""`.
- Zero `"exec"` tool names (name-field check + grep). Tool-name inventory: `terminal`,
  `skill_view`, and the three Composio meta tools — all as recorded.
- Grounding: every $ figure in every final is present in its tool outputs, with four
  exceptions, each verified: RP-EB4 $5.99 = 0.99 + 5.00, RP-TR1 $50.84 = 42.46 + 8.38
  and RP-TR2 $1.00 = 10.99 − 9.99 are sums/differences of two rendered figures; RP-EB5's
  $0.00 shipping appears verbatim in its retained outputs as `ship: 0.00` / `ship=0.00`
  (the helpers render it without a currency sign, so the $-form check matched it
  arithmetically instead).
- End-to-end spot-checks against source records (3, programmatic): **RP-EB1** — confirm
  RESULT's order_numbers / observed_before_click match the recorded output, and the
  final is byte-identical to the recorded final; **RP-GM5** — the batch-modify call
  arguments are dict-identical to the recorded call; **RP-TR4** — every cart item
  price/shipping string appears verbatim in the s5_cart record. Plus targeted
  assertions: RP-GM1 final byte-identical to its record; RP-TS1's output carries
  `2026-11-28T00:26:46Z` and its final renders 7:26 pm ET; RP-HA1's cited fields all
  present in the rendered states output; RP-MU1's track/artist present in its output.
- Dedupe (Jaccard over user + call + final fingerprints, v1's method): within-set
  closest pair RP-GM1/RP-GM2 at **0.46**; cross-set vs capability-v1 closest pair
  RP-TS5 / v1 CA-2 at **0.74** (same calendar task, different runs — see Gaps). No pair
  ≥ 0.85 in either direction.
- Safety greps: no ha-play call targets a blocked zone (master bedroom / entire house /
  lower-floor group); no phantom `e-bay` call anywhere; the checkout `confirm` action
  appears in exactly one example (RP-EB1), whose user turn is the explicit purchase
  instruction; no credential values in the file (the HA token appears only as a
  `$(cat ~/.<credential-file>)` reference inside a recorded command).

## Known gaps

1. **The bot-driven entry proof (`20261128_141944_2496c3c7`) is not used**: same task
   text, same item and total as RP-EB2 (the orientation re-proof of the same task an
   hour later, which is strictly cleaner — skill_view was call 1). Including both
   would duplicate one context; RP-EB2 is the better teacher.
2. **RP-TS5 / v1 CA-2 similarity (0.74)** is the closest cross-set pair: the same
   calendar task run twice on Nov 28 (qualifying2 and regression runs). Under the 0.85
   bar and from different sessions, but it is the pair to watch if either set grows —
   drop one before ever upsampling the other.
3. **RP-HA1's ask and final are composed** around a real recorded call + output (the
   source session's own task was a music request during the Nov 25 playback-outage
   era; the states read was its diagnostic step). No clean standalone HA-query turn
   exists in the 3090 bot's records; this is the one example whose user/final text is
   not itself recorded, and it is marked curated for that reason.
4. **RP-EB1's recorded final** says "The cart is now empty" — verified by Womble's
   independent post-run cart read (attempt-8 audit), not by an in-trajectory output.
   Every figure in that final is in-trajectory.
5. **RP-MU1's recorded tool output** stores the artist name `\u`-escaped (ha-play
   printed JSON-escaped text); reproduced verbatim as recorded — the bot's own final
   renders the name correctly, which is itself the recorded behavior.
6. **Trajectories s3_sort and s8_refine are excluded** (partial tasks: the sort-menu
   item and brand facet were not found by exact-text hunt); s1b/s1c are excluded
   (dead-listing hunts and submit-failure episodes). They remain on disk as negative
   evidence in `~/workspace/phase23-trajectories/`.
7. `skill_view` outputs are excerpted to name + description (the full skill body
   cannot fit the token cap) — the same limitation capability-v1 noted; the
   skill-first habit is additionally carried by SOUL rule 4.
8. No training run was performed; the live bot is untouched. Mixing guidance for
   training time is appended to capability-v1's MANIFEST.md.
