# ebay-mouse-buy — choosing between candidates & the cart-read fallback

Reference for the `ebay-mouse-buy` skill. Load when no verified candidate exactly matches what the operator asked for, when a much cheaper near-match is accessory-ambiguous, or when ebay_read.py is unavailable for the step-3 cart read.


**"Cheapest" = all-in cost (item price + shipping), not list price.** Compare the verified candidates by their total and pick the cheapest LIVE one that matches what the operator asked for. Never add a different item than the one you verified.

**No-exact-match off-ramp.** A candidate matches only if GetItem verifies everything the operator named — brand, product type and chemistry (a charger, a NiMH pack, or a different battery size is NOT a match for "rechargeable lithium AA"), and pack size. If none of your verified candidates matches, do NOT add the closest thing and do NOT keep searching: (1) say plainly there is no exact match for what was asked; (2) list the closest VERIFIED alternatives from your GetItem batch — title, all-in price, and exactly how each differs (e.g. "8-pack instead of 4-pack", "different brand"); (3) stop there — the operator picks, or not. "No exact match, here is the closest" is a complete, successful answer; silently substituting a near-miss, or searching on until the turn dies, is a failure.

**Accessory-ambiguous near-matches — never silently skip a much cheaper one.** Titles are terse: "Charger Box" or "charging case" may or may not be the charger the operator asked for, and GetItem titles can be truncated. If a candidate matches on brand, chemistry, and pack size, is at least $5 or 10% cheaper all-in than your pick, and the ONLY doubt is an accessory word like that, it is a live candidate, not a discard: if its wording plausibly includes the accessory ("+Charger Box", "with charging case"), treat it as a match and compare it on price like any other candidate; if it is genuinely undecidable, add your unambiguous pick only if it is within that $5 / 10% band — otherwise present BOTH in your answer (titles + all-in prices + the ambiguity) and let the operator decide. Never call your pick "the cheapest" while a cheaper plausible candidate exists undisclosed.

## Cart-read fallback (step 3)

**Fallback when ebay_read.py is unavailable:** `~/bin/vm-browse https://cart.ebay.com` returns JSON with a `text` field containing the rendered page text. Parse it with `jq -r .text /tmp/ebay_cart.json` and inspect the first "Buy it now" blocks before "These are for you". Items listed under "Buy it now" / "Remove" are active cart items; items under "Add to cart" are recommendations / Saved for later. The vm-browse cart page is allowed — it is not an item page, and it does not trigger bot protection.
