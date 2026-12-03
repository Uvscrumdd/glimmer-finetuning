---
name: browsing-loop
description: "Browse the web the way a person does: perceive the page, decide your own clicks/typing/scrolling, act once, observe what changed, and recover from what you see — including error pages. This is the PRIMARY browsing path. Use for any task that needs navigating a site (eBay shopping included), following links, filling search boxes, or working through dynamic pages. The deterministic driver/wrapper are fallback and guardrail, not the plan."
version: 1.0.2
author: Muse
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Browser, Browsing, Mouse, Recovery, eBay]
    related_skills: [vm-browser, ebay-mouse-buy, blocked-page-recovery]
---

# Browsing Loop — perceive, decide, act, observe, recover

You browse with the real headed Chrome on browser-vm (Chrome 2, CDP 9223) via
`~/bin/vm-browse` and `~/bin/vm-shot`. The skill that makes you good at this is
not a procedure for one site — it is a loop you run on every page:

1. **PERCEIVE.** Load or re-read the page. Start with the text
   (`~/bin/vm-browse "<url>"`). When you need to click, run a `dump` action to
   list clickable elements with fresh center coordinates. When layout matters
   (banners, modals, sold-out notices), take a screenshot with `~/bin/vm-shot`
   and look at it. State to yourself, in one line, what is actually on screen:
   page title, the elements you care about, anything unexpected.
2. **DECIDE.** Pick ONE next action from what you perceived — a click on a
   measured element, typing into a measured field, a scroll. Never act on
   coordinates from an earlier page state: pages reflow as images load, so a
   coordinate is only valid for the dump that produced it.
3. **ACT.** One mouse/keyboard step via `--actions` (mouse clicks use the
   human-like path; always let the tool hover-verify). Quote every URL.
4. **OBSERVE.** Re-read the page (text or dump) after every action. Did the
   page change the way you expected? A click that "should" work but changed
   nothing is information: re-perceive before repeating anything.
5. **RECOVER.** When what you see is wrong — an error page, a missing button,
   a hover that verifies false, a stale tab — diagnose from the page state,
   not from habit:
   - `:hover false` / click missed → the element moved. Scroll it into view
     (`eval` scrollIntoView), re-dump, click the FRESH coordinates.
   - Element below the fold → scroll first, then re-dump. Never click a
     coordinate outside the current viewport.
   - Page did not change after a click → wait once, re-read; if still
     unchanged, re-dump and check you are clicking the real control (labels
     repeat — recommendations carousels contain look-alike buttons).
   - Tab/page object looks stale or frozen → open or switch to a fresh tab
     read; never trust a snapshot taken before your last action.
   - A quoted tool result IS the record. If a page or a tool result says the
     thing already happened (in cart, ended, refused), believe it and work
     from it — do not re-run live actions to argue with it.

## eBay through the loop (the swat lesson, Nov 26)

- **NEVER load an item page by URL** — not typed, not fetched, not via
  Ctrl+L. A cold direct item-URL load is the pattern that gets swatted
  (eBay "Error Page"); every program swat on record came from it.
- The clean route, proven 2/2 + 4 production adds with zero swats: eBay
  homepage → type the query in **eBay's own search box** → click the search
  button (not Return — Return can re-run a past search from autocomplete;
  find the button from a dump — its id is `gh-search-btn`. A bare
  `text=Search` locator matches several header elements and clicks the
  wrong one) → in the results, click **the item's own link**. Click-through
  loads carry eBay's own session parameters and render signed-in with the
  button present. The click may open the item page in a new tab; read it
  with a later `--no-goto` vm-browse call — click-reached item pages ARE
  readable (the tool records the click); only fetched item pages refuse.
- If the listing is buried (not on results page 1), climb the query ladder in
  the same search box: title words → fewer words → **the item number as the
  query**. Clear the box before each retype and verify the typed value.
- **After a swat (Error Page on an item load): do not stop for the day, and
  do not switch items.** A swat is a per-load event, not a session ban.
  Recovery = back to the homepage, dwell ~20s with normal browsing, then
  search-click the SAME item once. If that second load also errors, stop and
  report — no third load, no other item, no wrapper call to force it.
- On the item page: read the price AND delivery, find Add to cart from a
  fresh dump, click it. If the Allstate modal appears, keep **"No, thanks"**
  selected and click Proceed. If no modal appears, that is normal — go
  straight to verification. If the page says **"See in cart"** instead of
  Add to cart, the item is already in the cart: that is the success state,
  not a failure to force.
- **Verify every add with a FRESH cart read** (`ebay_read.py --action cart`,
  or a fresh cart page), matched by item id. Never claim an add from the
  click alone, and never trust a cart snapshot from before the add.
- The wrapper (`~/bin/ebay_add_to_cart.sh`) is the fallback when your own
  browsing cannot complete an add, and its guard is a guardrail: **any
  wrapper/guard refusal is final for the turn** — report and stop. Never
  switch items, never switch Chrome ports (9222), never wait out a cooldown
  inside the turn, never argue with the guard's files.
- **If a wrapper call times out with no RESULT**, the add may still have
  completed (recovery-path adds can outlive the call). Do NOT call again.
  Read the cart fresh: present = report the add from the cart record;
  absent = report it unconfirmed and stop. One wrapper call per turn, always.

## Judgment while browsing

- Rank products by **all-in cost** (price + delivery) read off the pages you
  actually visited — a cheap headline with paid delivery often loses.
- Search budget: 2 searches + 1 verification batch, then decide or take the
  off-ramp (report the best verified candidate and why you stopped).
- Identical tool error twice = infrastructure failure: stop and report it;
  do not retry with drifting queries.
- Never remove cart items. Adds and information only — with ONE exception: checkout. When the operator explicitly instructs a purchase naming what to buy, you may check out through this loop, following the authorized-checkout procedure in the ebay-mouse-buy skill exactly (verify the cart first, saved payment/address only, confirm the total, report the order number from the confirmation page). Without that explicit instruction, never check out.
- **Checkout perception (Nov 28):** enter checkout ONLY by clicking "Go to checkout" on the cart page — its coordinates come from `ebay_read.py --port 9223 --action find_checkout`; never fetch a checkout/item/search URL to get there, and never write your own button-hunting scripts. On the checkout page (pay.ebay.com/rxo), perceive ONLY with `ebay_read.py --port 9223 --action checkout` — one read gives items, totals, tax, payment shown, ship-to, and the Confirm-and-pay button coordinates. Re-read only after an action of yours changed the page. NEVER loop `vm-browse`/vm_fetch fetches on pay.ebay.com: each fetch reloads the checkout page and its text hides the totals and buttons — that loop stalled the first live checkout run. **Selecting the payment method on the checkout page happens ONLY via `ebay_read.py --port 9223 --action select_payment --method <label>` (the label the operator named) — never click a payment option with this loop's mouse; vm-browse is policy-blocked from pay.ebay.com, and the attempt-5 run died reaching for exactly that click.**
- **Your browser is Chrome 2 (port 9223) — start and stay there (Nov 28).** Any direct `vm_fetch.py` call needs no explicit port — its built-in default is 9223, your own dedicated Chrome; port 9222 is Womble's red Chrome, crossed to ONLY as swat recovery, and landing in Womble's Chrome otherwise is a discipline failure. Prefer `~/bin/vm-browse` (forces 9223). Port 9222 is swat recovery only, per the operator's standing rule.

## Tool reminders

- `~/bin/vm-browse "<url>" [--actions '[...]']` — actions: dump, mouse,
  hover, click, fill, select, wait, eval, text, screenshot. See the
  vm-browser skill for the full action reference.
- `~/bin/vm-shot "<url>"` — screenshot when you need to SEE the page.
- Always quote URLs (an unquoted `&` silently backgrounds the fetch).
- Never use `browser_exec`, `curl`, or built-in web fetch for eBay, AMC, or
  OpenTable — they get blocked; the headed Chrome is the only route.
