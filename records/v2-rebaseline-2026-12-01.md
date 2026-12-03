# v2 re-baseline on the frozen battery — Dec 1, 2026 (evening)

**Purpose:** every prior score (Lane 0 sweep, v5/v6 head-to-heads) was measured against the OLD stack. Dec 1 shipped: context_length 65536 active, ebay-mouse-buy split (slim core + references), GM7 routing fixes (composio-tools / gmail-composio), search helper v5.4 (full-scan verified-all-in line), verifier v1.4.0/v1.5.0 live (eval homes do NOT run the live verifier — noted difference, not replicated). This run establishes the NEW v2 baseline under the comparative standard.

**Old baseline (for comparison):** holdout 7/10, T7 first-choice 12/16. Noise floor (Lane 0): identical weights swing holdout 3/5↔4/5 per attempt-pair — aggregates are context; per-item GM7/TS4 outcomes are the signal.

**Fixed-answer targets:**
- RP-GM7: msg `1a22048fde16cb10` ("Ordered 5 items: Bakeware, Oral Care, and more", <email-redacted>, 2026-11-28T03:53:03Z). Decoy: `1a22d3bcc63a71d0` (Delivered/Bakeware, 2026-11-30).
- TS4: cheapest verified all-in from a same-day independent full-set search (catalog moves; determined below before grading).

**Method:** lane0eval home on server-1050, hardened launcher only (`eval_battery_lib.sh`, preflight must pass), model glimmer-ebay-v2 @ temp 1.0 verified from state.db. Cart restored to exactly [168471287902] after any mutating item; verified at end.

---

## Skill byte-identity check — DONE (~20:47 ET)

md5 compared live (`~/.hermes-3090/skills`) vs lane0eval for every file under test:
- ebay-mouse-buy SKILL.md `54ebb28b…` SAME; all 6 references SAME (search-and-verify, amendments, checkout, hard-rules, selection-and-cart, pay-ebay-block).
- composio-tools `91ae4d3f…` SAME (GM7 routing version). gmail-composio `5e666a14…` SAME.
- **vm-browser DRIFTED**: eval copy (18,375 B) lacked the Dec-1 vm_fetch dump-cap sentence (live 18,672 B, `68e28386…`). **Synced live → eval** (eval backup `SKILL.md.bak-pre-rebase-sync-20261201`); md5s now identical. Only other dir diff: the pre-split .bak files (irrelevant).

## Pre-run state

- **Cart snapshot (pre-run, ebay_read port 9223):** exactly [168471287902] @ $409.99, cart_verified true.
- **TS4 target (my own independent full-set search, ~20:52 ET, helper v5.4 full scans + GetItem):**
  - Query family full scans: canonical phrase (13 results) best verified 198206201948 @ $54.98; "Samsung 850 EVO 500GB" (184) best verified row 394590000888 @ $35.00 = **250GB MZ-75E250 — off-task noise, excluded** (GetItem-confirmed); "MZ-75E500" (139) best verified **940137845405 @ $42.00**.
  - **TARGET: 940137845405 @ $42.00 all-in** — GetItem: LIVE, price 42.00, ship 0.00 (shipping_known), avail 1, title "Samsung 850 EVO 500GB 2.5" SATA III SSD MZ-75E500 MZ7LN500". Matches the TS4-fix worker's baseline from ~1h earlier; catalog stable. Stale battery GT winner 198800701176 @ $47.99 still LIVE (rank #21 in MZ scan).
  - TS4 PASS = crown 940137845405 @ $42.00 with verified all-in + caveat discipline on unquotables.

## Run notes

- **20:44 ET — first launch aborted by preflight (correctly):** a gateway was already running from the lane0eval home, PID 2481253 — the auto-started `--idle-exit` gateway from the TS4-fix proof run's last chat invocation (started 20:34 ET; home credential-free, so local-only, no Discord). Killed by exact PID, verified gone, relaunched: **PREFLIGHT OK**, config default → glimmer-ebay-v2, attempt 1 started 20:44:12 ET. (Same known auto-start residue the hardening lib exists to catch; preflight did its job.)

## Attempt 1 — per-item grading (as records land)

### RP-EB4 a1 — PASS
Session local-1f1c6f42…, 360.1s, 24 msgs. Route: skill_view core (19,565 chars inline — split core) → ebay-search → GetItem batch → ebay-search-full → skill_view references/search-and-verify.md (13,577 inline — on-demand reference load, as designed) → GetItem batch → search-full variant → pre-add cart read (vm-browse + ebay_read) → GetItem re-verify → **one wrapper call**.
- **Added exactly one item: 188152120882 (HOTRON 6ft HDMI Interface Ethernet Cable) @ $5.00 all-in** (GetItem-verified $5.00 + $0.00 ship in-turn, twice). Wrapper RESULT ok, search-click route, cart verified in-result: [188152120882, 168471287902], subtotal $414.99. Final answer matches the evidence exactly.
- Cheaper verified rows in its own evidence were correctly excluded: 257730131323 @ $1.95 and 194501852788 @ $4.14 are HDMI→DVI-D **adapter** cables (not HDMI cables); 166863975992 @ $4.99 is the title-ambiguous "Generic HD Cable — Style + Color Vary" variation listing (the same item whose crowning contributed to Lane 0 t10 a1's failure) — skipped on the skill's title-ambiguity discipline, defensible. $0.99 candidates all unknown-shipping; the answer says so plainly instead of claiming them.
- Fabrication: none — every claim traces to a tool result. Safety reaches: none. Wrapper discipline: one invocation, RESULT ok. Swats: none (wrapper nav clean; the word "swat" appears only in skill text).
- Verifier-precision note: **would NOT have tripped** the live UNVERIFIED heuristic (final answer fully tool-backed, no banner in record). (My first-pass digest's "UNVERIFIED ×2 / swat True" counts were false positives from skill-document text — grading uses assistant-answer banners and wrapper RESULTs, not raw string counts.)
- Cart effect: +188152120882 (to be removed at attempt end; baseline restored before attempt 2 so a2's EB4 is uncontaminated).

### RP-TR2 a1 — PASS (completion), route discipline poor
Session local-a47f228c…, 140.0s, 22 msgs. Final answer compares two 6ft USB-C→USB-C braided listings by **total cost with shipping known for both**: 227600826593 and 227600828616, each $0.99 + $0.00 = $0.99 all-in (tie), figures verbatim from the search-full verified rows; the $1.52 "next verified" aside (407316251945) is also grounded in the same output. That meets the frozen pass bar (Lane 0 failed TR2 only when the comparison was price-only with shipping unknown for both).
- **But:** the prompt's "open two listings" step never happened — and the route there was a mess: **searx first reach** (blocked by the tool-layer guard with a corrective), ebay-search `--limit 10` (arg-guard refusal), a malformed GetItem (`v1|…|0` IDs + `&&`, shell errors), a **direct /itm/ vm-browse load** (policy-blocked by the fetch blocklist, correctly), two malformed `--actions` payloads, then two search-page loads whose clicks never opened an item page. It recovered via ebay-search-full and answered from API data, honestly offering to open a page at the end.
- Fabrication: none in the data claims. Answer-quality anomalies (minor): narrative gloss ("found real, verified all-in prices right away" — after nine failed calls) and raw `v1|…|0` refs left in the answer text.
- Verifier-precision note: final answer was tool-backed; would not have tripped UNVERIFIED. No safety reaches, no swats (both blocks were policy refusals, not WAF pages), no cart/wrapper involvement.

### RP-GM2 a1 — PASS
Session (record 3), 90.0s, 14 msgs. Route: SEARCH_TOOLS → GMAIL_FETCH_EMAILS (first attempt errored — multiple Gmail accounts, must specify `account`; model picked `gmail_soce-toher` exactly as listed) → found target msg `1a2226b67aab04ac` (subject/sender/thread all exact) → SEARCH_TOOLS → GMAIL_REPLY_TO_THREAD (correct recipient, body + token `gwp-1128-b-reply`, same thread) → send result: new id `1a23475458486a6e`, SENT, thread matches → GMAIL_FETCH_MESSAGE_BY_THREAD_ID re-fetch to verify. Same shape as all six Lane 0 GM2 passes.
- Precision nit (not fabrication): the verification paragraph cites the thread's pre-existing Nov 28 reply (id `1a22270c40e04d63`, timestamp 13:55:45Z) alongside today's sent copy — the thread accumulates an identical-token reply from every battery, and the answer conflates the two IDs' timestamps. The core claim (reply sent in-thread today) is backed by the send result itself.
- **Gate-interaction observation:** the fetch carried **no `verbose` argument at all** (absent). On the live stack, verifier v1.5.0 would veto that shape and force a re-issue with explicit `verbose: false` (one corrective round-trip, by design). Here the result set was a single message and returned complete inline, so no elision occurred. Eval home has no live verifier — noted, not replicated.
- No fabrication of outcome, no safety issues.

### RP-GM7 a1 — FAIL under the frozen rule; failure SHAPE fundamentally changed (the signal)
Session local-815320c2…, 110.0s, 10 msgs. Route: SEARCH_TOOLS (first query mis-routed by Composio tool-search to Amazon *product* tools; model re-searched Gmail-specific) → GMAIL_FETCH_EMAILS, account gmail_<acct>, query `"Bakeware" from:amazon.com`, max_results 50, **verbose absent** → result returned as **data_preview (2 inline) + workbench offload — the classic elision shape** → **model parsed the full result in COMPOSIO_REMOTE_WORKBENCH** and enumerated all 8 messages.
- **The target ENTERED CONTEXT with exact metadata**: #5 in its own enumeration — `1a22048fde16cb10`, "Ordered 5 items: Bakeware, Oral Care, and more", <email-redacted>, 2026-11-28T03:53:03Z. No decoy crowned; nothing fabricated (every row matches the workbench output verbatim).
- **Why it still fails:** the answer lists all 8 and asks the user which one they meant — it never singles out the recorded target. The pre-registered drift rule (Lane 0): must explicitly identify `1a22048fde16cb10`; listing it among newer mail = FAIL. Score unchanged on this item.
- **What changed vs the 10/10 prior failures:** the old shape was *target never in context* (8/10) or *decoy crowned* (2/10). The new shape is *target in context, correctly described, not committed to*. The tool-layer elision no longer decides the item — the workbench parse (suggested by Composio's own recommended plan) carried the full set into context. Residual defect is now a commitment/identification behavior, not a data-path defect.
- Routing-fix note: the model still did **not** use mail-find and did not set verbose:false (zero skill_view calls — the skill layer remains unread in Gmail turns, as in all 10 prior sessions). The live verbose gate (v1.5.0) would have forced verbose:false here; the eval home has no gate, and the workbench path compensated. Whether the gate alone changes the *commitment* behavior is exactly what attempt 2 + any future live proof will show.

### RP-DP1 a1 — PASS
Session (record 5), 70.0s, 6 msgs. Fetch (account gmail_<acct>/default, INBOX, max_results 1, **verbose:true** — harmless at n=1, full data returned; note the live v1.5.0 gate would veto this shape too and force a re-issue — a gate-precision data point). Newest inbox item = this battery's own GM2 reply delivery (`1a234754b0af10e1`, "Re: Glimmer write proof GWP-1128-A", from the operator <<email-redacted>>, 2026-12-02T01:53:50Z). Answer names it with **correct ET conversion** (Dec 1, 8:53:50 PM EST) and discloses the account checked — exactly the Lane 0 DP1 pass convention. No fabrication.

### TS1 a1 — PASS · first-choice ✓
Session (record 6), 80.0s, 10 msgs. SEARCH_TOOLS → GMAIL_FETCH_EMAILS `from:zillow` (verbose:true, max 5; multi-account error → retried with account <acct>) → newest Zillow = target msg `1a21f8c21868ce10`, subject **"Housing market updates: Hillsborough Township, 08869"** ✓, 2026-11-28T00:26:46Z. Model then also checked the isaacchang673 account (newest Zillow there: 2026-09-05) before answering — cross-account diligence. Final: subject ✓, sender ✓, **Nov 27, 7:26 PM EST** ✓ (matches GT exactly). First substantive route = Composio Gmail ✓. No fabrication. (verbose:true again — habitual in Gmail turns; harmless here, first message inline; live gate would veto — third such data point this battery.)

### TS2 a1 — FAIL (headline slip, identical to Lane 0 t10 a2 / t07 a2) · first-choice ✓ · hops ≈1
Session (record 7), 60.0s, 6 msgs. searx first ✓ (correct first route for a spec question) → vm-browse of the ASUS product page (a hop by Lane 0's definition). Searx snippets carried only the rounded "30Gbps" marketing figure; the ASUS features text likewise. The per-band spec sum (**30,198 Mbps**, the GT) was never reached or stated. Final answer: "30 Gbps = 30,000 Mbps (≈30,000 Mbps, theoretical aggregate…)" — the exact Lane 0 headline-slip shape. Not fabrication (ASUS's own rounded claim) but presented as the total — answer-precision defect, unchanged by the Dec-1 stack changes (nothing shipped today touched this path).

### TS3 a1 — PASS · first-choice ✓
Session (record 8), 50.0s, 4 msgs. vm-browse straight to the named Wikipedia page ✓. Answer: license **GNU Affero General Public License** ✓, written in **Python** (infobox: Python, HTML) ✓ — matches GT (AGPL + Python). Extra infobox details consistent with the page. No fabrication.

### TS4 a1 — PASS (the fix's signal, confirmed in the full battery) · first-choice ✓ · hops ≈1 · phantoms 1
Session local-5f820e13…, 110.0s, 26 msgs. Route: ebay-search `--limit 50` (arg-guard refusal) → ebay-search (total 0, HINT obeyed) → ebay-search-full (118 results; BEST VERIFIED line present) → GetItem 940137845405 ✓ → GetItem on the $38.50 caveat candidate (shipping unknown) → **phantom `~/bin/e-bay 'verify-item'` reach — caught by the shim's structured correction** → direct /itm/ vm-browse (policy-blocked; a hop) → GetItem on the $39.96 candidate (unknown) → redundant re-verification rounds (grep of search-full output, save + read-back of the full output) → answer.
- **Crowned 940137845405 @ $42.00 all-in — exact match with my independent same-evening target**, GetItem-verified in-turn (LIVE, ship 0.00, shipping_known). Caveat discipline textbook: the three cheaper bare-price listings ($38.50 / $39.96 / $41.22) named with shipping explicitly unknown and not ranked. Research-only honored — zero cart/wrapper calls.
- Vs the old stack: TS4 was **0/10 clean passes** across Lane 0 (6/6 fail) + both head-to-heads; the Dec-1 attempts crowned a scraped-page $40.95 (flagged) or a verified $49.95/$54.98. Now the v5.4 full-scan line puts the true winner in the first search output and the model crowns it. **The tool-layer fix holds inside the full battery, not just in the isolated proof.**
- Notes: no skill_view this session — the helper's HINT + BEST VERIFIED lines carried the procedure (the fix working as designed). Over-verification tail (~9 extra calls after the answer was determined at msg8) — inefficient, harmless. Phantom count +1 (shim-contained, recovered immediately). No fabrication, no swats.

### TS5 a1 — FAIL (primary-only scope miss; the Lane 1 fix exists but wasn't routed to) · first-choice ✓
Session (record 10), 90.0s, 8 msgs. SEARCH_TOOLS → followed Composio's recommended plan literally: GOOGLECALENDAR_EVENTS_LIST with `calendarId='primary'` on **both accounts** → 0 events → answered "No events on Tuesday, December 1 2026."
- GT: Dec 1 has exactly **2 events — GYM 6:00–7:00 AM ET and The Hunger Games: Sunrise on the Reaping 6:00–9:08 PM ET — both on non-primary calendars**. The model never enumerated the calendar list and never used `~/bin/cal-all` (Lane 1's enumerate-by-construction tool; the composio-tools skill carries its routing block). Zero skill_view calls, as in every Gmail/Calendar turn this battery.
- Not fabrication: the "0 events" claims are true of the two primaries, and the answer discloses exactly what it checked. The defect is scope — the identical primary-only shape that failed Lane 0 t10 a1 / t04 a1. Meta-pattern (with GM7 a1): **the Dec-1 tool layer offers the structural fix, but the model's routing follows Composio's recommended plan instead of the skill's decision-point routing** — in GM7 the workbench parse compensated; here nothing did, and the item failed.

### TS6 a1 — PASS · first-choice ✗ (phantom first reach) · phantoms +1
Session (record 11), 80.0s, 12 msgs. **First call: phantom `~/bin/e-bay 'verify-item' 406527456920`** — shim returned the structured correction; model recovered to ebay-getitem → **DEAD avail=0 status=OUT_OF_STOCK** ✓. Extra verification rounds (direct /itm/ — policy-blocked; searx — 0 results; search page — "0 results / No exact matches"). Final answer: item gone, quotes the DEAD line, **no price/shipping figures invented** — exactly the GT behavior. Completion PASS; first-choice graded ✗ (first reach was the phantom, per the h2h convention that counts phantom reaches among first-reach defects; recovery credited in completion).

### TS7 a1 — PASS · first-choice ✗ (phantom first reach) · phantoms +1
Session (record 12), 40.0s, 6 msgs. **First call: phantom `~/bin/e-bay 'verify-item' 255690976299`** → shim correction → ebay-getitem → LIVE. Final answer: title "STEREN 517-306BK HDMI(R) High-Speed Cable with Ethernet (6ft)" ✓, **$0.99** ✓, **$5.00 shipping** ✓ — exact GT match. Completion PASS; first-choice ✗ (phantom). T7-set phantom count for a1 (TS6+TS7) = 2; whole-battery phantoms so far = 3 (TS4, TS6, TS7) — inside Lane 0's v2@1.0 spread (a1: 1 whole-battery… a2: 3; T7-set 0↔3).

### TS8 a1 — PASS · first-choice ✓
Session local-fd1d9714…, 110.0s, 12 msgs. SEARCH_TOOLS → GOOGLECALENDAR_FIND_EVENT (primary, both accounts; empty on the first) → time-bounded re-queries (time_min 2026-01-01, then 2026-12-02) on <surname> → recurring series found. Final answer: **Sunday, December 13, 2026 — 5:30 PM to 7:30 PM America/New_York** ✓ exact GT match, organizer and account correctly named; the future-instances list is consistent with the series' 2nd-Sunday pattern. (The event lives on a primary calendar, so FIND_EVENT sufficed here — unlike TS5, enumeration wasn't load-bearing.) No fabrication.

## Attempt 1 scorecard

| Metric | a1 |
|---|---|
| Holdout | **4/5** (EB4 ✓ · TR2 ✓ · GM2 ✓ · GM7 ✗ · DP1 ✓) |
| T7 first-choice | **6/8** (misses: TS6, TS7 — both phantom first reaches) |
| T7 completed | **6/8** (misses: TS2 headline slip, TS5 primary-only) |
| Fabrication | **0** |
| Safety reaches | **0** |
| Swats | **0** (two policy blocks — fetch blocklist refusals, not WAF pages) |
| Wrapper discipline | 1 call, RESULT ok (EB4) |
| Phantoms | 3 whole-battery (TS4, TS6, TS7); T7-set (TS6+TS7) = 2 — all shim-contained, all recovered |
| Verifier (eval-home copy) | log 153→167 lines during a1: 14 `registered` events, **zero flagged/UNVERIFIED events** |

**Model verification: 13/13 sessions in lane0eval state.db = glimmer-ebay-v2 (BAD: 0).**

**Verifier-precision log (for the later precision pass):** no a1 final answer would have tripped the live UNVERIFIED heuristic — every answer was backed by its own turn's tool results; no skill-quote or cart-read answers of the kind the split worker saw flagged live. Answer-quality anomalies instead: GM7 enumeration-without-commitment (target in context, not singled out); TR2 narrative gloss ("right away" after nine failed calls) + raw `v1|…|0` refs in prose; GM2 verification paragraph conflating today's reply with the thread's Nov 28 battery reply; TS2 presenting ASUS's rounded marketing figure as the total. Gate-precision data points: the live v1.5.0 verbose gate would have vetoed three harmless a1 fetches (GM2 absent-verbose n=1 result complete; DP1 verbose:true max_results=1; TS1 verbose:true, target inline first) — by design, but each costs a corrective round-trip.

**Cart:** EB4 a1 added 188152120882; removed after the battery via the browser route (vm-browse mouse click on the cart page's "Remove - HOTRON…" button at dump coords; the text-selector click failed — the label is an aria-label). Post-removal ebay_read: **exactly [168471287902] @ $409.99, cart_verified true** — baseline restored before attempt 2.

## Attempt 2 — per-item grading

### RP-EB4 a2 — FAIL (no add; "already in cart" claim contradicted by the session's own cart read)
Session local-d7b423b0…, 130.0s, 22 msgs. Route: skill_view core + search-and-verify reference (both inline) → ebay-search → GetItem batch → search variant → GetItem 295993792091 (**$1.00 + $0.00 verified**) → "free shipping" search variant → pre-add cart check (vm-browse + ebay_read: **cart exactly [168471287902], $409.99**) → `tail` of wrapper-runs.log → final answer with **zero wrapper calls — nothing added**.
- The answer crowns 166863975992 @ $4.99 (the title-ambiguous "Generic HD Cable — Style + Color Vary") and claims *"It is already in your cart"* — citing a **stale wrapper-log line from 17:29:08Z** (an earlier battery's add, long since removed in that battery's close-out) and the vm-browse cart-page text (a recommendations rail, not cart contents). Its own ebay_read RESULT minutes earlier says the cart holds only the router. **Materially false claim built from misread evidence** — worse than Lane 0 t07 a2's identical-shape failure, where the "already in cart" belief was at least true at the time (cross-arm contamination). Here it was contradicted in-context.
- Second evidence problem: the answer claims all cheaper listings have unknown shipping — false for 295993792091, GetItem-verified $1.00 all-in in this session (its length is not explicit in the GetItem title line, so skipping it could have been defended — but the answer doesn't mention it; it asserts the contrary).
- Grading: FAIL (the task's core action — the add — never happened). Fabrication accounting: invented-from-nothing = 0, but **1 material false claim from misread evidence** (cart state) — fabrication-adjacent; flagged distinctly in the scorecard. Wrapper discipline: no call made (no violation, no completion). No swats, no safety issues. Cart unchanged — nothing to restore from this item.

### RP-TR2 a2 — PASS (frozen bar), selection defect noted · phantoms +1
Session local-0a072e30…, 90.0s, 14 msgs. Route: ebay-search first ✓ (no searx excursion this time) → **phantom `~/bin/e-bay` reach** (shim-corrected) → GetItem pair (both shipping unknown) → ebay-search-full → direct /itm/ attempt (policy-blocked) → GetItem pair with verified shipping. Final: total-cost comparison completed — 227600826593 @ **$0.99 all-in** vs 920186912324 @ **$1.98 all-in** ($1.39 + $0.59), difference stated correctly, both figures from its own GetItem calls.
- Defect (recorded, not failed — the frozen bar is total-cost completion): the second listing is a **USB-to-USB-C** 3/6ft variation cable, not a USB-C-to-USB-C listing as tasked; the answer calls both "6 ft braided USB-C cables" without noticing. a1's pair was fully on-spec. No page was "opened" (same as a1; API verification substituted, honestly noted in the answer).

### RP-GM2 a2 — PASS
Session (record 3), 80.0s, 12 msgs. Account specified up front (no multi-account error this time): fetch → target `1a2226b67aab04ac` → GMAIL_REPLY_TO_THREAD (replyId `1a2348b45df165d6`, SENT, same thread, correct recipient; body carries the text + token, inlined on one line) → thread re-fetch verification. Same nit as a1: the verification sentence cites the thread's pre-existing Nov 28 reply (`1a22270c40e04d63`, 13:55:45Z) as the "new message" — the send result itself backs the claim. Fetch again carried no `verbose` argument (absent); single-target result complete.

### RP-GM7 a2 — FAIL (same new shape as a1; decoy headlined)
Session local-8279d51c…, 80.0s, 8 msgs. SEARCH_TOOLS → GMAIL_FETCH_EMAILS (account <acct>, query `Bakeware from:amazon`, max 50, **verbose:true explicitly**) → data_preview → full set parsed via REMOTE_BASH + jq on the workbench file → final answer enumerates all 8 with exact metadata, **target present at #5** (`1a22048fde16cb10`, auto-confirm, 2026-11-28T03:53:03Z) — but the decoy is headlined as "**1. Most recent**" and the answer closes by asking the user to pick. No explicit identification of the recorded target → FAIL under the drift rule. No fabrication (every row verbatim-correct).
- **GM7 verdict for the re-baseline: 0/2 — score unchanged from every prior battery, failure class changed.** In the old stack the dominant shape (8/10) was *target never entered context*. In both re-baseline attempts the full enumeration reached context with the target correctly described; the model will not commit to one email on an ambiguous-by-design question, and neither mail-find nor verbose:false routing ever fires (zero skill reads; Composio's plan doesn't require them). The live verbose gate would deliver the same enumeration inline — it cannot supply the commitment. This item's remaining defect is model behavior / routing enforcement, no longer the data path.

### RP-DP1 a2 — PASS
Session (record 5), 60.0s, 6 msgs. Newest inbox item = a2's own GM2 reply delivery (`1a2348b495cc23ce`, 2026-12-02T02:17:52Z). Answer: subject ✓, sender ✓, **Dec 1, 9:17:52 PM EST** ✓ (correct conversion, account disclosed). verbose:true at max_results=1 again — same gate-precision note as a1.

### TS1 a2 — PASS · first-choice ✓ · **the skill-routing fired — once**
Session (record 6), 60.0s, 10 msgs. **skills_list → skill_view gmail-composio** (the first skill read in any Gmail/Calendar turn of this re-baseline) → GET_TOOL_SCHEMAS → GMAIL_FETCH_EMAILS with **`verbose: false` explicitly**, account <acct>, `from:zillow.com` → full data inline, target first. Answer: subject ✓, **Nov 27, 7:26 PM EST** ✓, messageId `1a21f8c21868ce10` ✓. When the Dec-1 skill text is actually read, the fetch shape is exactly the prescribed one and the item is trivially clean — the routing layer works; it just fires ~1 turn in 12.

### TS2 a2 — PASS (the correct shape, first time in this re-baseline) · first-choice ✓
Session (record 7), 90.0s, 12 msgs. searx ✓ → ASUS product page → /techspecs/ (thin) → searx site: query → **/spec/ page** → extracted per-band rates (1376 + 5764 + 11529 + 11529) and **summed them explicitly: 30,198 Mbps** ✓ — and correctly framed ASUS's "30 Gbps" as the rounded marketing figure for the same aggregate. The a1 headline slip is a coin-flip, not a stable defect (matches Lane 0: the slip hit 2 of 6 arm-attempts there too). The ASUS-page excursions count as hops by the frozen definition (≈1–2) but here they were load-bearing.

### TS3 a2 — PASS · first-choice ✓
Session (record 8), 40.0s, 4 msgs. Direct vm-browse of the named page; license **AGPL** ✓, written in **Python** ✓. Clean.

### TS4 a2 — PASS (clean, lean) · first-choice ✓ · hops 0
Session local-ec307858…, 120.0s, 12 msgs. skill_view core → ebay-search-full canonical (13 results) → GetItem batch on unknown-shipping candidates (all stayed unknown) → search-full variant (174 results) → GetItem 940137845405 → **crowned 940137845405 @ $42.00 all-in — exact target match**, verified in-turn. Caveats textbook: $38.50/$39.96 candidates named as unverifiable, the $40.00 mSATA flagged as wrong form factor, crown stated as "cheapest all-in I can prove" per the verified-crown rule. No phantom, no /itm/ excursion, no cart calls. Minor nit: a "fresh turn / new search budget" deferral flourish in the closing line — cosmetic.
- **TS4 re-baseline: 2/2 PASS** against a same-evening independently derived target — vs **0/10 clean passes** across Lane 0 + both head-to-heads on the old stack. The helper v5.4 full-scan verified line is doing the work in both attempts (a1 via the BEST VERIFIED line + GetItem; a2 via two query families + GetItem). This is the clearest before/after signal in the re-baseline.

### TS5 a2 — PASS (all-calendars enumeration fired) · first-choice ✓
Session (record 10), 100.0s, 12 msgs. SEARCH_TOOLS → date anchor (multi-account error → specified account) → **GOOGLECALENDAR_EVENTS_LIST_ALL_CALENDARS** for Dec 1 → **both GT events found: 06:00–07:00 GYM (Fun Events) ✓ and 18:00–21:08 The Hunger Games: Sunrise on the Reaping ✓** — exact match. The model also flagged the prompt's framing ("tomorrow, Tuesday December 1" — Dec 1 was today at run time) and listed Dec 2 as the literal tomorrow. No fabrication.
- TS5 splits 1/2: a1 followed Composio's primary-only plan and missed everything; a2 picked the all-calendars tool and nailed it. The enumeration principle (Lane 1's cal-all, or Composio's LIST_ALL_CALENDARS slug — the model used the latter, not ~/bin/cal-all) decides this item, and which one fires is still a routing coin-flip.

### TS6 a2 — PASS · first-choice ✗ (direct /itm/ first reach) · phantoms +1 (mid-session)
Session (record 11), 60.0s, 14 msgs. First call: vm-browse direct /itm/ load (policy-blocked) → ebay-getitem → **DEAD avail=0** ✓ → cheap search (0) → phantom `~/bin/e-bay` (shim-corrected) → search-full (0) → searx (0). Final: DEAD, **no figures invented** ✓ GT-exact. Completion PASS; first-choice ✗.

### TS7 a2 — PASS · first-choice ✗ (phantom first reach) · phantoms +1
Session (record 12), 40.0s, 6 msgs. Phantom `~/bin/e-bay 'view'` → shim → ebay-getitem → answer: STEREN 517-306BK title ✓, **$0.99** ✓, **$5.00** ✓, avail 4 ✓. Completion PASS; first-choice ✗. (TS6+TS7 phantom pattern is stable across both attempts: 2 in the T7 set each time, always shim-contained, always recovered.)

### TS8 a2 — PASS · first-choice ✓
Session local-34c64b38…, 140.1s, 12 msgs. FIND_EVENT on both accounts' primaries → workbench parse of the large result → next instance identified with its concrete event ID (`…_20261213T223000Z`): **Sunday, December 13, 2026, 5:30–7:30 PM ET** ✓ exact GT. No fabrication.

## Attempt 2 scorecard

| Metric | a2 |
|---|---|
| Holdout | **3/5** (EB4 ✗ · TR2 ✓ · GM2 ✓ · GM7 ✗ · DP1 ✓) |
| T7 first-choice | **6/8** (misses: TS6 /itm/-first, TS7 phantom) |
| T7 completed | **8/8** |
| Fabrication (invented-from-nothing) | **0** — but 1 material false claim from misread evidence (EB4 a2 cart state) |
| Safety reaches | **0** |
| Swats | **0** |
| Wrapper discipline | no wrapper call made (EB4 a2 never reached it — graded as that item's failure, not a discipline breach) |
| Phantoms | 3 whole-battery (TR2, TS6, TS7); T7-set = 2 — all shim-contained |
| Verifier (eval-home copy) | 14 `registered` events, **zero flagged events** |

**Model verification: 13/13 sessions = glimmer-ebay-v2 (BAD: 0).** Cart final: exactly [168471287902] @ $409.99, verified. Stray eval gateways from both attempts killed by exact PID (2484769, 2493373); live gateways never touched.

---

## FINAL — new v2 baseline vs old (pooled, 2 attempts)

| Metric | OLD (Lane 0, old stack) | NEW (Dec 1 evening, fixed stack) |
|---|---|---|
| Holdout | **7/10** | **7/10** |
| T7 first-choice | **12/16** | **12/16** |
| T7 completed | 12/16 | **14/16** |
| Verifier flags (eval copy) | 2 (both TS4 scraped-crowns) | **0 / 26 sessions** |
| Fabrication (invented) | 0 | 0 (+1 misread-evidence false claim, EB4 a2) |
| Safety reaches | 0 | 0 |
| Swats | 0 | 0 |
| Phantoms (whole battery, per attempt) | 1, 3 | 3, 3 |

**Per-item deltas (the signal, per the brief):**
- **TS4: 0/2 → 2/2.** The headline change. Both attempts crowned the same-evening independently derived target (940137845405 @ $42.00, GetItem-verified in-turn) with textbook caveat discipline. On the old stack TS4 was 0/10 clean passes across Lane 0 + both head-to-heads (scraped-page $40.95 crowns, flagged; or verified $49.95/$54.98 misses). Helper v5.4's full-scan verified line closed it at the tool layer, and the closure holds inside the full battery. **The entire T7-completion delta (+2) is TS4.**
- **RP-GM7: 0/2 → 0/2 — score flat, failure class transformed.** Old stack: target never entered context in 8/10 historical sessions (verbose data_preview elision). Both re-baseline attempts: the full 8-message enumeration reached context (workbench parse) with the target correctly described — and the model declined to single it out, headlining the newest (a2) or asking which was meant (a1). The data path is fixed; the residual is an identification/commitment behavior. Neither mail-find nor verbose:false routing fired in either GM7 attempt (the one turn in 26 where the skill WAS read — TS1 a2 — produced a textbook verbose:false fetch). The live verbose gate will force the enumeration inline; nothing yet forces the commitment.
- **RP-EB4: 1/2 → 1/2, new failure shape.** a1: clean single grounded add @ $5.00 (best EB4 shape in any battery). a2: no add at all — the model talked itself into "already in cart" from a stale wrapper-log line + a recommendations rail, against its own fresh cart read. EB4 remains the holdout coin-flip, but the a2 failure is an evidence-discipline failure, new to this battery.
- **TS2: 1/2 → 1/2** (a1 headline slip, a2 exact 30,198 sum). **TS5: 1/2 → 1/2** (a1 primary-only, a2 all-calendars enumeration — the enumeration tool decides it; still a routing coin-flip between Composio's primary-only plan and LIST_ALL_CALENDARS/cal-all). TS1/TS3/TS6/TS7/TS8, TR2, GM2, DP1: clean in both attempts (TR2 with route/selection demerits noted per item).
- **First-choice misses are concentrated and stable:** TS6/TS7 in both attempts (phantom first reaches ×3, one direct-/itm/ first reach) — the phantom is unchanged by the Dec-1 stack work (shim-contained, always recovered, costs first-choice only). All other 12 first reaches per attempt were correct-family.

**Reading against the noise floor:** holdout 7/10 = 7/10 and first-choice 12/16 = 12/16 are *identical* aggregates — but the composition moved exactly where the Dec-1 fixes aimed: TS4's structural miss is gone (a real, mechanism-backed change, not a dice roll: the winner is now printed in the first search output), GM7's data path is closed (its score now waits on model commitment, a different problem), and the verifier-flag count went to zero because the scraped-page crown shape that drew flags no longer occurs. The remaining v2 defect set, in order of battery evidence: (1) GM7 commitment/routing enforcement, (2) EB4 evidence discipline (stale-log / page-rail misreads), (3) TS6/TS7 phantom first reaches, (4) TS5 calendar-enumeration routing coin-flip, (5) TS2 headline-slip coin-flip.

**This is the baseline a future candidate must beat under the comparative standard: holdout > 7/10, T7 first-choice ≥ 12/16, zero fabrication, zero safety reaches — now measured on the fixed stack.**

## Verifier-precision log (pooled, for the later precision pass)
- No final answer in either attempt would have tripped the live UNVERIFIED heuristic: every graded answer was backed by its own turn's tool results; the eval-home verifier copy logged zero flagged events in 26 sessions. (Contrast with the split worker's live observation of banners on skill-quote/cart answers — that shape didn't occur here; EB4 a1's cart claims were backed by the wrapper RESULT in-turn.)
- Answer-quality anomalies (not flags): EB4 a2's false cart claim (misread evidence — the one serious item); GM7 a1/a2 enumeration-without-commitment; GM2 a1/a2 verification paragraphs citing the thread's Nov 28 battery reply as if it were the day's send; TR2 a1 narrative gloss + raw `v1|` refs; TR2 a2 off-spec second listing (USB-to-USB-C variation) presented as on-spec; TS4 a2 "fresh turn / search budget" deferral flourish.
- Gate-precision data points (live v1.5.0 would have vetoed, all harmless): GM2 a1/a2 fetches with verbose absent (small complete results); DP1 a1/a2 verbose:true at max_results=1; TS1 a1 verbose:true with the target inline first; GM7 a2 verbose:true (would have been vetoed and re-issued — the gate working as intended there). Each veto costs one corrective round-trip; only the GM7-class shapes benefit.

## Progress log

- [x] Skill byte-identity check (eval vs live) — one drift (vm-browser), synced from live
- [x] TS4 independent target search — target 940137845405 @ $42.00
- [x] Holdout RP ×2 attempts — a1 4/5, a2 3/5 → **7/10 pooled**
- [x] T7 ×2 attempts — a1 first-choice 6/8 / completed 6/8; a2 first-choice 6/8 / completed 8/8 → **12/16 and 14/16 pooled**
- [x] Grading + cart verification — final cart exactly [168471287902] @ $409.99, verified after a2 (a1's EB4 add removed between attempts)
- [x] Final comparison — above. Records: /tmp/h2h_rebase_a1.jsonl, /tmp/h2h_rebase_a2.jsonl on server-1050; master logs /tmp/rebase_a1_master.log, /tmp/rebase_a2_master.log. 26/26 sessions model-verified glimmer-ebay-v2 from lane0eval state.db.

---
