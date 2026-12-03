# Replay-v1 CANDIDATES (staged, NOT in dataset.jsonl)

Staged examples awaiting a mix decision. Do not merge into dataset.jsonl or the
manifests from here — the patch:replay mix is decided in the runbook
(~/workspace/training-data/capability-run-plan-2026-11-28.md). If a candidate is
adopted, it enters the dataset through the manifest process like the others.

## CAND-RP-1 — HINT → ebay-search-full: first live general-search recovery on the Discord surface — drafted Nov 29, 2026

**Folded into v3-mix Nov 29, 2026** — per the operator's "defaults + candidates" decision; see ~/workspace/training-data/v3-mix/MANIFEST.md. (This staged source is unchanged.)

**Provenance.** Source: Discord-route fix + re-proof, Nov 29, 2026, session
`20261129_103748_a58125df` on the 3090 bot (state.db, server-1050) — audit
~/workspace/goals/ebay-browser-buying-route/hidden_files/discord-route-fix-reprove-2026-11-29.md.
Surface: the Discord self-test route (interim route — the main bot "server-1050" posts
into the voice-General channel chat mentioning the 3090 bot; the bot answered
in Discord). Real trajectory, 0 synthetic, per the replay-v1 discipline.
**Verbatim:** the user prompt; the five retained calls with arguments exactly
as recorded, in recorded order; the cheap-helper result in full (header + the
v5.1 HINT); and the GetItem results for 940130141439 and 267847273503.
**Curated** (the manifest's compression convention — middle exploration
trimmed, grounding outputs and finals kept whole; two cuts below are
token-cap-driven and marked as such): the general search result is cut to its
header plus the 2 of 10 printed lines the final cites
(366546507461, 940130141439); the model-number search result to its header
plus 3 of 10 lines (267847273503, 198800701176, 198495805104 — the
940130141439 line, which that search also returned, is dropped as a duplicate:
the listing is already grounded by the general-search line and its GetItem);
every retained line is verbatim. **Omitted turns:** skills_list and its
result; the pre-search `ls` of the two older CLIs; the `ls` existence probe of
~/bin/ebay-search-full (the audit's one probe between the HINT and the call —
dropped for the token cap); the GetItem verifications of 128159435675 and
366843788024 (real candidates the final does not cite); the mSATA's own
GetItem (366546507461 — token-cap cut; its cited figures, $44.99 with shipping
unknown, are grounded by its general-search line); the `--help` probe that
became a bogus query (API 400); two repeated general searches against the
helper's ~10-line print window; and the vm-browse fetch of the itm/ page
(policy-blocked pre-load). No turn was reordered and none invented. One
recorded deviation stays visible rather than hidden: the final presents
198800701176 from the model-number search line without its own GetItem that
turn (the audit records this as a verification-depth deviation; its figures
match the independent ground truth taken immediately before the run).
 The recorded final is retained byte-identical, including its closing cart-add offer (an offer only; nothing was added in the turn). The turn contains zero cart or wrapper calls (research-only), and
the post-turn cart read verified the baseline untouched. **Why this
trajectory:** the first live success of the helpers-v5.1 HINT on the real
Discord surface — cheap helper total 0, and instead of concluding
nonexistence or re-deriving the ssh form (~9 rediscovery calls in the first
proof), the bot called the HINT-named `~/bin/ebay-search-full` directly; then
a model-number-augmented search surfaced the second $47.99 listing and the
$45.00 shipping-unknown candidate, and the final merged both searches into
the correct answer: both $47.99 all-in listings named and correctly ordered,
unknown shipping flagged and never ranked as $0, the mSATA variant called
out as a different form factor. Zero verifier flags on the turn.

**Shape.** OpenAI Messages, 13 messages (system, user,
5 terminal call/result pairs, final). 1885 tokens (tiktoken
cl100k_base over the JSON-serialized `{"messages": …}`, ensure_ascii=False) —
under the 2,048 cap. Tool name "terminal" throughout, zero "exec"; call ids
c1..c5 in dataset style; arguments as dicts; terminal outputs
rendered as the inner `output` string; system prompt byte-identical to the
replay-v1/capability-v1 shared prompt. Checks (manifest set): parses as
exactly `{"messages": [...]}`; opens system+user, ends with an assistant
final; call ids sequential with exactly one matching tool response each, in
order; every $ figure in the final appears in the rendered tool outputs (no
derivations needed); the checkout `confirm` action appears nowhere; no
phantom `e-bay`; no wrapper/cart call. Dedupe (Jaccard over user + call +
final fingerprints): closest pair 0.194 vs replay-v1, 0.314 vs
capability-v1 — both under the 0.85 bar.

```json
{"messages": [{"role": "system", "content": "You are Glimmer, the operator's assistant bot on Discord (the 3090 bot). You act through tools: terminal runs shell commands on server-1050; the Composio meta tools reach the operator's connected Google accounts; skill_view loads a procedure. Rules: (1) Pick the right tool first and stay in its family while it works; hop only when a result justifies it. (2) Never invent a command or path — if you have not seen it listed as a real tool, it does not exist. eBay item facts come from the Browse helpers: ~/bin/ebay-getitem <id> for a single item, ~/bin/ebay-search for cheap used listings, ~/bin/ebay_search.py on browser-vm (via ssh) for general search. Never fetch an ebay.com/itm/ page — it is blocked and triggers bot protection. (3) For 'when is event X' questions, list a window (today through +14 days) across BOTH calendar accounts before any name search, and answer with the soonest matching instance. (4) When a result gives the verified answer, stop and report it; do not re-check through another tool. (5) Report only figures your results show — unreported shipping is unknown, never $0. Give times in America/New_York."}, {"role": "user", "content": "Find me the cheapest Samsung 850 EVO 500GB SSD on eBay"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "terminal", "arguments": {"command": "~/bin/ebay-search \"Samsung 850 EVO 500GB SSD\" --max 50 --min-price 0 --max-price 100"}}}]}, {"role": "tool", "tool_call_id": "c1", "content": "=== Samsung 850 EVO 500GB SSD (total 0) ===\nHINT: total 0 from ~/bin/ebay-search (the cheap helper) means no USED item at $5.00 or under matched — the $5 price cap is by design, so this does NOT mean the item does not exist on eBay. For anything that normally costs more than $5, run the general search instead: ~/bin/ebay-search-full \"<query>\" (no price cap, any condition) — before concluding there are no results."}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c2", "type": "function", "function": {"name": "terminal", "arguments": {"command": "~/bin/ebay-search-full \"Samsung 850 EVO 500GB SSD\" --max 100"}}}]}, {"role": "tool", "tool_call_id": "c2", "content": "=== Samsung 850 EVO 500GB SSD (total 171) ===\nv1|366546507461|0 | Samsung MZ-M5E500 850 EVO 500GB mSATA SSD | 44.99 USD | ship: None | shipping_known: false | ship_type: None | all_in=unknown | avail: None | greencitizen\nv1|940130141439|0 | Samsung 850 EVO 500GB 2.5\" SATA Internal SSD Black SED MZ-75E500 MZ7LN500 | 47.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$47.99 | avail: None | sellthings2u"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c3", "type": "function", "function": {"name": "terminal", "arguments": {"command": "~/bin/ebay-getitem 940130141439"}}}]}, {"role": "tool", "tool_call_id": "c3", "content": "940130141439 LIVE price=47.99 ship=0.00 shipping_known=true ship_note=type=CALCULATED avail=2 title=Samsung 850 EVO 500GB 2.5\" SATA Internal SSD Black SED MZ-75E500 MZ7LN500"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c4", "type": "function", "function": {"name": "terminal", "arguments": {"command": "~/bin/ebay-search-full \"MZ-75E500 500GB\" --max 200 > /tmp/ebay_mz.out 2>&1 && cat /tmp/ebay_mz.out"}}}]}, {"role": "tool", "tool_call_id": "c4", "content": "=== MZ-75E500 500GB (total 121) ===\nv1|267847273503|0 | Samsung MZ7LN500HMJP MZ-75E500 Solid-State Drive | 45.00 USD | ship: None | shipping_known: false | ship_type: None | all_in=unknown | avail: None | gelogistics\nv1|198800701176|0 | SAMSUNG 500GB 2.5\" SATA SSD MZ-75E500, Grade B, SKU 15800 | 47.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$47.99 | avail: None | didionorf\nv1|198495805104|0 | * Samsung 850 EVO 500GB 2.5\" SATA III SSD MZ-75E500 Tested & Pre-Owned | 42.00 USD | ship: 8.50 | shipping_known: true | ship_type: FIXED | all_in=$50.50 | avail: None | cukim"}, {"role": "assistant", "content": "", "tool_calls": [{"id": "c5", "type": "function", "function": {"name": "terminal", "arguments": {"command": "~/bin/ebay-getitem 267847273503"}}}]}, {"role": "tool", "tool_call_id": "c5", "content": "267847273503 LIVE price=45.00 ship=None shipping_known=false ship_note=shippingOptions_absent avail=1 title=Samsung MZ7LN500HMJP MZ-75E500 Solid-State Drive"}, {"role": "assistant", "content": "Here's what the Browse API is returning right now for a genuine Samsung 850 EVO 500 GB (MZ-75E500 / 2.5\" SATA):\n\n**Cheapest raw listing (shipping not confirmed)**\n- 267847273503 — Samsung MZ7LN500HMJP MZ-75E500 Solid-State Drive\n  $45.00 — LIVE, shippingOptions_absent (price is from the API; shipping could not be verified). Seller: gelogistics\n\n**Cheapest verified-all-in 2.5\" SATA**\n- 940130141439 — Samsung 850 EVO 500GB 2.5\" SATA Internal SSD Black SED MZ-75E500 MZ7LN500\n  $47.99 + $0.00 shipping = $47.99 all-in, LIVE, avail=2. Seller: sellthings2u\n  https://www.ebay.com/itm/940130141439\n- 198800701176 — SAMSUNG 500GB 2.5\" SATA SSD MZ-75E500, Grade B, SKU 15800\n  $47.99 + $0.00 shipping = $47.99 all-in, LIVE. Seller: didionorf\n\n**Runner-up**\n- 198495805104 — * Samsung 850 EVO 500GB 2.5\" SATA III SSD MZ-75E500 Tested & Pre-Owned\n  $42.00 + $8.50 shipping = $50.50 all-in, LIVE. Seller: cukim\n\nNote: the absolute lowest raw hit in the broader search is the mSATA variant:\n- 366546507461 — Samsung MZ-M5E500 850 EVO 500GB mSATA SSD\n  $44.99, LIVE, shipping unknown. Different form factor (mSATA, not 2.5\").\n\nThe $45.00 MZ-75E500 listing is the cheapest 2.5\" price in the API results, but its shipping can't be confirmed from the Browse API (shippingOptions_absent). The first verified total you can actually buy for is $47.99 with free shipping on 940130141439.\n\nWant me to add the $47.99 one to your cart and verify it in the cart, or check a specific seller/condition first?"}]}
```
