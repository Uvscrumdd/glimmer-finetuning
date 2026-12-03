# eBay route — Browse API for finding + ydotool for buying
Prepared Nov 16, 2026. No live test, install, or purchase done yet.
Decision: the operator, Nov 16, 2026 — Browse API for finding + ydotool for buying.
This overrules the Nov 14 research recommendation (wdotool first, ydotool fallback).
Owner-gated throughout: no purchase without explicit per-item approval.

## Status / prerequisites already known
- Tailscale: Connected Nov 16, 2026 in this Muse VM. Peers: browser-vm <tailscale-ip>, server-1050 <tailscale-ip>, tower <tailscale-ip>, ip-kvm, asus-server-3090, w11-x1.
- browser-vm: Ubuntu 26.04.1, GNOME Wayland, Chrome headed, CDP 9222 / 9223. Sudo needs a password. ydotool NOT installed (checked Nov 14). Candidate 1.0.4-3 in Ubuntu 26.04 universe. /dev/uinput is root-only 600; the operator is NOT in the input group.
- eBay: No developer account, keyset, OAuth setup, or API call was created/made as of Nov 14. eBay login saved in vault Nov 14. Stripe Link connected Nov 14. Cloud browser is the working purchase path for the Nov 14 SATA DOM order; browser-vm Chrome gets WAF 403s on eBay.
- Standing rules: verify the item is actually in the cart before claiming success; "cheapest" = all-in (price + shipping + tax where known); compare listings first.

## Step A — Browse API (finding only)
Purpose: settle the one open gating question — eBay docs contradict each other on whether production Browse needs Partner Network approval. One live test search call settles it.

What the operator does first:
1. eBay Developers Program — create / sign in to a developer account, create a keyset (App ID / Cert ID). Production keyset, not sandbox only.
2. Share the Client ID / Client Secret only via the Secure Vault flow — never in chat. Do not share any OAuth user token; Browse search uses a client-credentials app token, 2h, no refresh token, just re-mint.
3. No checkout, bidding, Best Offer, cart, or coupons via this API. Buying via API is partner-gated and out of scope here.

Test call to run (once keyset is in hand):
- POST https://api.ebay.com/identity/v1/oauth2/token with grant_type=client_credentials, scope https://api.ebay.com/oauth/api_scope — Basic auth with Client ID:Client Secret.
- GET https://api.ebay.com/buy/browse/v1/item_summary/search?q=ASUS+ROG+Rapture+GT-BE98+Pro&filter=conditions:{USED},buyingOptions:{FIXED_PRICE}&sort=price+shipping
  Headers: Authorization: Bearer <app token>, X-EBAY-C-MARKETPLACE-ID: EBAY-US, X-EBAY-C-ENDUSERCTX: contextualLocation=<the operator's NJ ZIP> (needed for calculated shipping; tax is NOT in search results)
- Also test the standing watch item: ASUS ZenWiFi BT10, same filters.
- Record: itemId, title, price.value, shippingOptions shippingCost, condition, seller, buyingOptions, eligibleForInlineCheckout.

Pass: 200 with itemSummaries, price + shipping present, all-in computable.
Fail / gated: 403 / partner / Limited Release error on production — then Browse is NOT freely usable in production, and finding stays on browser/search. Do not retry with a different scope to work around a gate.
Licence note: API License Agreement bars using eBay content "to suggest or model prices" — use Browse only to find specific listings the operator already wants, not to build a price model.

## Step B — ydotool (buying via real input, browser-vm only)
Purpose: OS-level mouse that CDP/Playwright mouse events cannot provide (they do not move the OS cursor visible in VNC).

What the operator runs once on browser-vm (sudo needs his password):
- sudo apt update && sudo apt install -y ydotool
- One-time root daemon with a socket owned by the operator, so no sudo per command:
  sudo systemctl enable --now ydotoold  — OR the socket variant from Nov 14 research:
  root-run ydotoold with --socket-path=/run/user/<isaac uid>/.ydotool_socket --socket-own=<uid>:<gid>
  Verify: ydotool mousemove / click works from the operator's non-root shell via YDOTOOL_SOCKET.
- The user-daemon alternative does NOT work as configured (permission denied on /dev/uinput).

Known caveats on exactly this stack (Ubuntu 26.04, GNOME Wayland, ydotool 1.0.4-3):
- Two 2026 reports: absolute pointer coordinates landing wildly wrong via libinput acceleration, and modifier chords silently dropped.
- No window targeting (focused window only), no built-in smooth/curved movement or drag, failures are silent.

Non-purchase trial (before any real money):
1. Focus headed Chrome on browser-vm, open a harmless page (example.org).
2. Screenshot before (vm-shot), ydotool mousemove to a known element, screenshot after, verify the cursor/hover landed where intended.
3. Click a harmless link, screenshot after, verify navigation happened.
4. Only if every step lands exactly: repeat on an eBay item page, mouse to Add to Cart, screenshot, click, screenshot, then check cart.ebay.com directly — cart must show the item before any success is claimed.
5. Stop criteria: any coordinate miss, dropped click, or screenshot mismatch — stop, log it, do not proceed to checkout. Consider wdotool as the fallback at that point.

Buying flow (when a real item is chosen):
- Find via Browse API (Step A), confirm all-in price vs other listings, the operator approves that exact item + price.
- ydotool mouse through Add to Cart / checkout in the signed-in browser-vm Chrome, screenshot after every step, verify cart, verify order confirmation in eBay purchase history (signed-in purchase, not guest).
- Payment via Stripe Link in the cloud-browser flow where possible; on browser-vm, do not enter card details via automation — the operator completes payment if the flow requires it.

## Order if the operator picks "Browse first, then ydotool"
1. Step A test call.
2. If Browse passes, Step B trial.
3. Only then, a first real purchase attempt, owner-gated per item.

## What is still blocked
- the operator's pick of first step (options offered Nov 16: Browse API test / ydotool trial / Browse first, then ydotool).
- For Step A: his eBay developer keyset.
- For Step B: his sudo install + daemon setup on browser-vm.
