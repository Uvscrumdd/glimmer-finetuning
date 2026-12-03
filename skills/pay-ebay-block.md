# pay.ebay.com fetch policy — DO NOT FETCH

vm-browse and vm_fetch are policy-blocked from pay.ebay.com checkout pages. The tool returns:

{
  "status": "blocked",
  "blocked_host": "pay.ebay.com",
  "matched_rule": "pay.ebay.com (checkout pages are never fetched)",
  "error": "blocked by fetch policy: pay.ebay.com checkout pages must not be fetched — fetching reloads the page and destroys the checkout session. Read the checkout with ebay_read.py instead..."
}

Why: every fetch reloads the rxo checkout page and destroys the session; the fetched text never exposes totals or buttons anyway.

Correct path:
1. Enter checkout via ebay_read --action find_checkout, click, wait.
2. Perceive ONLY with ebay_read --action checkout.
3. Select payment with ebay_read --action select_payment --method <label>.
4. Verify with another checkout read.
5. Confirm with ebay_read --action confirm --expect-method <label> --expect-total <amount>.

Never attempt vm-browse "https://pay.ebay.com/..." — the call is refused before actions run, and any manual URL navigation loses the session.
