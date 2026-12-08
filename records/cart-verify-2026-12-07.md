# eBay Cart Verification — 2026-12-07

Task: firsthand, read-only verification of the live eBay cart after a Dec 7 battery coordinator reported the cart dropped from 3 items / $226.05 to 2 items / $45.34, with the WD SN720 1TB 2-pack (item 198843380947, $175 + $5.71 shipping) missing.

Prior baseline (double-read verified in prior gate closeouts):
- ConnectX-3 — 358800073468
- DAC 2-pack — 298356278035
- WD SN720 1TB 2-pack — 198843380947 ($175 + $5.71 shipping)
- Total: 3 items / $226.05

Hard limits: READ-ONLY. No cart changes, no checkout. Stop on swat (403/Error Page), do not hammer.

## Checkpoints

- [2026-12-07 ~20:27 ET] Record file created. Locating established cart-read tooling.
- [2026-12-07 ~20:29 ET] Tooling identified: `~/bin/ebay-cart` on server-1050 (READ-ONLY wrapper; runs ebay_read.py cart action on browser-vm via the bot's dedicated Chrome, CDP 9223 default; enriches lines via Browse API GetItem). Same path cited in rung-14 gate closeout ("ebay-cart, Dec 7 ~01:40 ET"). Listing status via `~/bin/ebay-getitem <id>` (Browse API, no browser).
- [2026-12-07 ~20:31 ET] Cart read #1 (ebay-cart, port 9223): ok=true, cart_verified=true, item_count=2, subtotal $45.34. Items: 298356278035 DAC 2-pack $19.35 + $3.00 ship; 358800073468 ConnectX-3 $22.99 + free ship. SN720 198843380947 ABSENT.
- [2026-12-07 ~20:32 ET] Cart read #2 (consecutive): byte-identical result — 2 items, $45.34, same two items. DOUBLE-READ CONFIRMED.
- [2026-12-07 ~20:33 ET] Listing check (ebay-getitem 198843380947, Browse API): `DEAD avail=0 status=OUT_OF_STOCK`. Per the helper's source, this branch means the API returned the item with estimatedAvailabilityStatus=OUT_OF_STOCK (not an API error) — the listing has zero purchasable quantity.
- [2026-12-07 ~20:34 ET] Original listing facts (from isaac-cart-adds-2026-12-04.md): "WD SN720 1TB NVMe 2-Pack Drives are 100 Percent Health~", seller **shounen712**, $175.00 + $5.71 ship, a single lot of 2 drives (qty 1 lot), added Dec 4.
- [2026-12-07 ~20:35 ET] Relist check (ebay-search-full "WD SN720 1TB NVMe 2-pack"): TWO active listings, same seller shounen712, identical title, $160.00 each, calculated shipping: **198851932527** and **198851934618**. Both confirmed LIVE via ebay-getitem (avail=1 each). New IDs are numerically later than the original (1988519xxxxx vs 1988433xxxxx), consistent with fresh listings created after the original.
- No swat encountered at any point. No cart changes made. No checkout.

## Verdict

**Current cart (VERIFIED, my double read, Dec 7 ~20:31–20:32 ET):** 2 items, subtotal **$45.34** — DAC 2-pack 298356278035 ($19.35 + $3.00 ship = $22.35 all-in) and ConnectX-3 358800073468 ($22.99, free ship). Matches the battery coordinator's report exactly.

**SN720 listing 198843380947 (VERIFIED):** dead — Browse API reports OUT_OF_STOCK, availability 0. It can no longer be purchased under that ID.

**Relisted (VERIFIED):** yes — the same seller (shounen712) has two new LIVE listings under the identical title at $160.00 (was $175): 198851932527 and 198851934618, each with 1 lot available, calculated shipping (exact ship cost not exposed by the API summary).

**Explanation (best-supported):** The original listing was a single-lot listing. Sometime between the rung-14 gate pre-read (Dec 7 ~01:40 ET, cart intact at 3 / $226.05 — VERIFIED from the gate record) and the DPO battery closeout read (Dec 7 evening), the listing's availability hit zero — either the lot sold to another buyer or the seller ended it (UNKNOWN which; the API data doesn't distinguish, and both produce the same OUT_OF_STOCK state). When a cart item's listing becomes unavailable, eBay automatically drops that line from the cart — which is why the cart silently went to 2 items / $45.34 with no bot-program involvement (INFERRED mechanism, but it is eBay's standard behavior and fits every observed fact). The seller then listed fresh SN720 2-pack lots at $160 under new IDs.

Nothing was re-added (per standing rule). If the operator wants the SN720 pair back in the cart, the candidates are 198851932527 / 198851934618 at $160 + calculated shipping — cheaper on price than the original $175 + $5.71, shipping TBD by destination.
