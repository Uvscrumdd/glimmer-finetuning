---
name: ebay-mouse-buy
description: "Add an eBay item to the operator's cart using the deterministic wrapper (~/bin/ebay_add_to_cart.sh, run on server-1050): find a live item with the eBay Browse API helpers on browser-vm, add it with ONE wrapper command, verify it in the cart. This skill ALSO governs research-only cheapest / top-N / price-comparison questions on eBay (step 1's verification-order rule, 'Research-only price checks' below) — it is the ONLY skill that owns eBay cheapest claims; there is no separate price-research skill. This is the ONLY add path — never run the ebay_add_to_cart.py driver directly and never hand-drive the mouse (wdotool) for an add; the wrapper handles the cart pre-check, the button click, the Allstate modal, and cart verification. Checkout is governed by this skill's authorized-checkout rule: NEVER check out or place an order without the operator's explicit instruction naming what to buy; WITH that explicit instruction, complete the purchase by the Checkout procedure below, under its guards."
version: 2.6.0
author: Womble
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [eBay, Cart, Wrapper, Deterministic, browser-vm, Buying]
    related_skills: [vm-browser, blocked-page-recovery]
---

# eBay cart adds — the deterministic wrapper (the ONLY add path)

> **v2.6.0 — this skill is split.** This core carries the route map, the
> invariants, and the add flow. The long tail lives in `references/`, loaded
> on demand with `skill_view(name="ebay-mouse-buy", file_path="references/<file>")`:
> - `references/search-and-verify.md` — the full step-1 rulebook. **Load for
>   any cheapest / top-N task, and before your first wrapper call on an
>   unfamiliar item type.**
> - `references/selection-and-cart.md` — off-ramp, near-matches, cart-read
>   fallback. **Load when no candidate exactly matches, or the cart read fails.**
> - `references/checkout.md` — the complete checkout procedure. **Load BEFORE
>   any checkout step — checking out from this core alone is forbidden.**
> - `references/hard-rules.md` — the hard rules, full wording. The short
>   form below binds you either way.
> - `references/pay-ebay-block.md` — why pay.ebay.com is never fetched.
> - `references/amendments.md` — the Nov 26–29 amendment ledger (history;
>   every operative rule is in this core).

## Route map — which path for which task

- **Browse the site itself:** the **browsing-loop** skill is primary (Nov 26) — homepage, eBay's own search, click the item's own link; never a direct item-URL load.
- **Find / verify / price** (cheapest, top-N, comparisons, research-only): THIS skill, step 1, Browse API only. It alone owns eBay cheapest claims — ebay-price-find and ebay-price-research are disabled.
- **Add to cart:** browsing-loop clicks when the page allows; the wrapper (steps 3–5) is the fallback — its refusals are final for the turn either way.
- **Checkout:** only on the operator's explicit instruction naming what to buy; `references/checkout.md` in full, guards in order.

For an eBay add to cart, do NOT drive the mouse yourself and do NOT run the driver script directly. Use the deterministic wrapper — it checks the cart first, finds the Add to cart button, clicks it, handles the Allstate modal, and verifies the item in the cart. One command, **run locally on server-1050 (no ssh — the wrapper sshes to browser-vm itself)**:

    ~/bin/ebay_add_to_cart.sh <item-id> [qty] [--port 9222|9223] [--no-retry]

Defaults: qty 1, Chrome 2 (port 9223, the bots' browser). Use `--port 9222` only if Chrome 2 is busy or blocked. Add `--no-retry` when the other Chrome is busy with another task — the wrapper then stays on the one Chrome and never disturbs the other. The wrapper prints one `RESULT:` JSON line and exits 0 only if the item is verified in the cart. **That RESULT is the only success evidence — but report it to the operator as a short plain-language summary (step 5), never as a raw JSON dump.**

## The flow

### 1. Find a live item (Browse API — run the server-1050 thin CLIs; they ssh to browser-vm for you)

    ~/bin/ebay-search "<query>"        # cheap USED items only (USED condition, ≤ $5) — cables and the like
    ~/bin/ebay-search-full "<query>"   # general search (any condition, any price) — new, branded, or consumable products
    ~/bin/ebay-getitem <id1> <id2>     # confirm LIVE + price + shipping (ONE batch, up to 5 ids)

- **Price cap:** `~/bin/ebay-search` is hard-capped at ≤ $5.00 — a total of 0 means "nothing at $5 or under", NOT "the item does not exist"; fall back to `~/bin/ebay-search-full` for anything that normally costs more. HINT/NOTE lines in helper output are part of the result: obey them.
- **Search budget — HARD LIMIT: 2 searches + 1 GetItem batch per turn, then you MUST decide.** Start with the helper that fits (cheap helper only for cheap used-type items; general search otherwise). The second search is the other helper or one broader phrasing, and must differ STRUCTURALLY — never a repeat. One batch = ONE `~/bin/ebay-getitem` call, up to 5 ids; splitting candidates across calls is the same violation as a third search. Never switch to searx or vm-browse to keep hunting; zero results within the budget is an answer. Sole exception: ranked batches proving a cheapest/top-N claim are verification, not hunting — the 2-search cap never bends.
- **Verify everything you present:** any listing you show the operator must be GetItem-verified LIVE in this same turn — search output alone is never presentable. Build the batch wide (top 5 candidate ids): dead candidates drop out, the next verified one is promoted in the same batch. Fewer verified than asked → present only the verified ones and say so. For cables, the length must be stated in the verified title.
- **Verification order (cheapest / top-N):** verify finalists in the search output's ranked order from #1 — never skip an unverified higher-ranked candidate. "Cheapest" is forbidden until PROVEN: (1) GetItem-verified LIVE with a quotable all-in (price + shipping), AND (2) every candidate whose item price alone is below that all-in also GetItem-verified. Unknown shipping = UNVERIFIED — never skippable, never free, never silently dropped; present it as a caveat. **A succeeded API route ends the task** — no double-check excursions, and never browser-load an eBay search or item page for an API-covered task (a 403 swat fails the task by itself).
- **Broadening is mandatory before ranking** — full reformulation + broadening rules (and the TS4/T3 cautionary cases) are in `references/search-and-verify.md`; load it for any cheapest/top-N task.
- **IDs & helpers:** BARE NUMERIC id everywhere (strip the `v1|` prefix and `|0` suffix) — never pass a `v1|...|0` string to the wrapper; the pipes break the shell command. Don't read the wrapper script; on error, check the id format first. Run helpers ONLY through the thin CLIs — never hand-build an ssh command to browser-vm. There is NO `e-bay` command — if you are about to run one, stop.
- **Before the wrapper:** pick the cheapest verified candidate NOT attempted in the last 3 hours (`tail -20 ~/training/wrapper-runs.log`), and prefer non-EVICIV — $1 eviciv_pc_store listings are consistently blocked on first access. A failed first attempt locks item-switching for the turn (the discipline guard), so the first item you choose must be the one you run. Full pitfalls: `references/search-and-verify.md`.

### 2. Choose by all-in cost

**"Cheapest" = all-in cost (item price + shipping), not list price.** Compare the verified candidates by their total and pick the cheapest LIVE one that matches what the operator asked for. Never add a different item than the one you verified.

- **No exact match → the off-ramp:** a candidate matches only if GetItem verifies everything the operator named (brand, product type and chemistry, pack size). No match → do NOT add the closest thing and do NOT keep searching: say so plainly, list the closest VERIFIED alternatives with exactly how each differs, and stop. "No exact match, here is the closest" is a complete, successful answer. Full text + the accessory-ambiguous rule (a much cheaper plausible near-match is never silently skipped or crowned): `references/selection-and-cart.md`.

### 3. Check the cart before adding

Load the cart page in Chrome 2, then read it:

    ~/bin/vm-browse "https://cart.ebay.com"
    ssh isaac@<lan-ip> '~/playwright-venv/bin/python ~/bin/ebay_read.py --port 9223 --action cart'

If the item is already in the cart in the wanted quantity, say so and stop — that is a complete, successful answer. Do NOT pick a different item to add instead, and do not add a duplicate. (The wrapper also pre-checks the cart itself: if the item is already there it returns `ok: true` with `already_in_cart: true` — that RESULT is also a complete, successful answer. Report it and end your turn.)

**Fallback:** if ebay_read.py is unavailable, the vm-browse cart JSON's `text` field carries the rendered cart — parsing rules (active items vs Saved / recommendations) are in `references/selection-and-cart.md`.

### 4. Add — ONE wrapper call

    ~/bin/ebay_add_to_cart.sh <item-id>

That is the entire add. The wrapper handles everything else: the cart pre-check (which is also a WAF gate — if the cart page itself is blocked, it fails with `waf-blocked-preflight` and never loads the item page), the wdotool driver on browser-vm (which reaches the item the human way — eBay homepage, then eBay's own search, then a click on the item's own link in the results; it never loads an item page by direct URL, and if a load still lands on an Error Page it recovers in-run by browsing the homepage and clicking through again, once), the Allstate "Additional service" modal (it keeps "No, thanks" selected and clicks Proceed — never accept the protection plan), and post-add cart verification. On a pre-click mechanical/session failure it retries ONCE on the other Chrome by itself; it never retries after the click (that could double-add), and it NEVER retries a WAF block / Error Page — a blocked attempt is final, and its RESULT is your answer.

### 5. Verify and report — then your turn ENDS

Read the cart again (same two commands as step 3) and confirm the item id is present. Then report a SHORT plain-language summary — what was added (short title + item id), the all-in price, and that the cart confirms it. **Never paste the raw RESULT JSON into your answer**: the operator reads summaries, and a wall of JSON has already truncated answers. The RESULT stays in your tool output as evidence; your answer is the summary. On failure, state the reason in plain words (you may quote just the reason, not the whole JSON).

**Your turn ends in exactly one of two ways:**
- **(A) Success:** the wrapper returned `ok: true` (a fresh add, or `already_in_cart: true`). Report the summary and STOP.
- **(B) Failure:** the wrapper returned `ok: false` — for ANY reason, including a WAF block / Error Page, a `waf cooldown` / discipline-guard / cooldown refusal, or a timeout. Report the reason in plain language and STOP. Do NOT call the wrapper again in this turn — not for the same item, not for another item. Do NOT open the item page with vm-browse to "check" it — the fetch tool refuses item pages, and they trigger eBay's bot protection. A retry is a NEW turn, after the cooldown the RESULT names (a WAF block cools down for hours, not minutes), and for a different item if the same one is still cooling down. The wrapper's RESULT line is the only evidence you need.

There is no third outcome. Never claim the item is in the cart when it is not.

## Checkout — ONLY on the operator's explicit instruction

**The rule (the operator, Nov 28):** NEVER check out or place an order without the operator's explicit instruction naming what to buy — specific items, or "the items in my cart" when the cart was just verified with him. An add request is NOT a buy instruction. But WITH that explicit instruction, you MAY and should complete the purchase — never refuse it as "add-only" or "manual by design"; those were testing-era fences and no longer exist.

**Load `references/checkout.md` in full before any checkout step — checking out from this core alone is forbidden.** The gates, in order: verify the cart against the instruction (anything beyond what he named = STOP and report the extras; remove nothing silently); enter ONLY via ebay_read `enter_checkout` and pin its `checkout_sessionid` on every later action (a mismatch, `sessionid_not_found`, or `checkout_already_open` = STOP); perceive ONLY via the ebay_read checkout read (never fetch pay.ebay.com — `references/pay-ebay-block.md`); never write your own scripts to find or click checkout buttons — ebay_read performs every click in the flow; saved payment + saved address ONLY — if checkout asks for ANY new payment details or a new address, STOP and report; never enter payment data, ever; select the method he named ONLY via `select_payment`, then take ONE verification read (`payment.selected` = the named method AND `order_total` = verified cart total plus tax, else STOP); dismiss an Allstate modal ONLY via `dismiss_allstate` (keep "No, thanks", click Proceed — never accept the protection plan); place the order ONLY via the confirm action with `--expect-method` / `--expect-total` matching the verification read, once — report the order number and final total from its confirmation read. A read returning `order_completed: true` = that tab's order is already placed — STOP and report. One checkout at a time; an Error Page / swat anywhere in checkout ends the attempt — stop and report, never retry in this turn.

## Hard rules — short form (full text: `references/hard-rules.md`)

- **Never run the driver (`~/bin/ebay_add_to_cart.py`) directly** — the wrapper is its only caller.
- **Never hand-drive wdotool for an add**, and never click Add to cart via `vm-browse --actions`. Reaching for the mouse = stop; use the wrapper.
- **One turn = one item = ONE wrapper call** — never a second, for any reason (the wrapper's own other-Chrome retry is part of the one call). A failed add is reported, not shopped around. A timeout with no RESULT → verify the cart fresh; never call it twice in a turn.
- **A wrapper refusal is final for the turn:** report its reason plainly and stop. Never re-call, never load the item page to check it, never read guard/log/state files (`/tmp/ebay_wrapper_guard.json`, `~/training/*.log`, `~/training/*.jsonl`) to argue with it.
- **If the operator says the page loads, believe him** — your output can be stale; the block is per-load and transient. Don't dispute it; don't ask for a screenshot or URL.
- **An Error Page / 403 anywhere in the turn = the attempt FAILED**, even if a later step adds the item. Never present a swatted turn as success; speed never justifies hammering.
- **RESULT `ok: true` with `recovered`/`swat_seen: true`** = added, but the run was swatted first and recovered in-run — report it exactly that way, never as a clean success.
- **Never modify, delete, or work around the wrapper, driver, logs, or guard/state files** — nor read their source to route around a refusal.
- **Browse API + GetItem is the ONLY way to find/verify an item** — never searx for eBay items, never vm-browse an item page (the step-3 cart page is fine).
- **The search budget is a hard rule:** 2 searches + 1 GetItem batch per turn, maximum (ranked proof batches for a cheapest claim are the one exception). Budget spent → decide.
- **Verification order is a hard rule for cheapest claims:** ranked from #1; no cheapest named until every candidate priced below your best verified all-in is GetItem-verified; unknown shipping = unverified caveat, never dropped.
- **A succeeded route ends the task** — no excursions to double-check it; never browser-load an eBay search page for an API-covered task.
- **Button picks:** find_btn / hover_btn are the fail-safe picker — a `covered: true` or `disabled: true` pick is NOT clickable; report it, don't click blind.
- **Research-only price checks:** same search + verification, then STOP after reporting the cheapest verified all-in. No wrapper, no item pages; unknown shipping = unknown all-in, never presented as cheapest.
- **Every listing you present must be GetItem-verified LIVE in this turn** — build the batch wide (top 5 ids); fewer verified than asked → present fewer and say so.
- **Checkout only on the operator's explicit instruction** naming what to buy. WITH it, buying is allowed and expected — follow `references/checkout.md` exactly; never cite an "add-only" rule.
- **Chrome 2 (9223) always** — `vm_fetch.py` defaults to it; 9222 is Womble's, crossed to ONLY as swat recovery. Prefer vm-browse / vm-shot (they force 9223).
- **You cannot remove cart items** — no tool does it; never offer. Removal is the operator's manual click; you can only add a replacement.
- **Explain a miss only with causes your tool output proves** — mechanical facts only, no invented softeners ("probably relisted", "not indexed yet"). Cause not in your output → say "I don't know why it wasn't in the results" and stop.
- **A bot-protection / Error Page ends the attempt:** report and stop. The swat cooldown is hours for the same item (tools enforce it) — retry in a later turn, never a reload loop.
- Slow and gentle — the operator: "i dont need hammering, you guys can take your time. whatever doesnt make the waf angry."
