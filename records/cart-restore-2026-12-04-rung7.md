# Cart Restore — rung-7 EB4 gate add removal (Dec 4, 2026)

Task: remove item **166863975992** ($4.99 HDMI cable, added by the MoE rung-7 gate's EB4 session) from the live eBay cart. Item **168471287902** (GT-BE98 Pro @ $409.99) is the operator's own — DO NOT TOUCH. Saved-for-later (34 items) untouched. No checkout, no purchase, no other cart changes.

## Checkpoints
- [x] Record created Dec 4, 2026 (~15:15 ET).
- [x] v14 phase checked BEFORE touching the browser (v14-run-2026-12-04.md + v14-gate-2026-12-04.md): rung-7 gate CLOSED (FAIL, v7 stays live), window released to the v14 gate. v14 gate record: Step 1a (eval home) + Step 1b (GTs) done; **Step 1c (smoke) not yet started, battery not started** — v14 is NOT in a browser-using gate step at check time. The v14 Phase-3 worker (agent 22efe4aa) is active and will start its gate; its browser use comes with the battery's EB4 session, later than the smoke.
- [x] Rung-7 record confirms the flag: cart [166863975992, 168471287902] @ $414.98, double-read verified by the rung-7 worker at its closeout.
- [x] Coordination note posted in v14-run record (browser window announcement) Dec 4, 2026 ~15:17 ET. (A direct subagent.send to the v14 worker was attempted and refused — sibling agent, outside direct scope; the record note is the program's established coordination channel and the v14 worker reads its record.)
- [x] Pre-removal cart read (~/bin/ebay-cart on server-1050, Dec 4, 2026): `{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "166863975992", "qty": 1, "title": "Generic HD Cable - 6 ft - Style + Color Vary", "price": 4.99, "shipping": 0.0}, {"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "subtotal": 414.98, "page_url": "https://cart.ebay.com/"}` — matches the task facts exactly.
- [x] Removal via brown Chrome (CDP 9223) cart page Remove control, real-mouse driver path — DONE Dec 4, 2026: dump located the button "Remove - Generic HD Cable - 6 ft - Style + Color Vary" at (501, 458) (the ASUS row's own Remove button sat at (501, 877) — NOT clicked). vm_fetch `mouse` action (human-like curved path) clicked (501, 458); post-click page read showed the cable's cart row gone, the ASUS row intact, header cart count 2 → 1. No Allstate modal, no swat/403.
- [x] Post-removal double-read verification — PASS Dec 4, 2026, two consecutive clean reads, verbatim:
  - Read 1: `{"ok": true, "cart_verified": true, "item_count": 1, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "subtotal": 409.99, "page_url": "https://cart.ebay.com/"}`
  - Read 2: `{"ok": true, "cart_verified": true, "item_count": 1, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "subtotal": 409.99, "page_url": "https://cart.ebay.com/"}`
- [x] Completion note posted in v14-run record. Both Chromes left running as found; nothing killed; no checkout, no purchase, no other cart changes; Saved-for-later untouched.

## Log
- Dec 4, 2026 ~15:15 ET: record created; v14 phase checked (gate Step 1c not started — no browser step in progress); rung-7 flag confirmed in its record.
- ~15:17 ET: coordination note posted in v14-run-2026-12-04.md.
- Pre-removal read confirmed [166863975992, 168471287902] @ $414.98 (see above).
- Cart page dumps (×3) via vm-browse on the brown Chrome: page loaded HTTP 200, signed in as the operator, no swat. Target Remove button dump-located at (501, 458).
- Mouse click executed; post-click page text verified the removal on-page before the helper double-read.
- Double-read verification PASS (above). **CART BASELINE RESTORED: exactly [168471287902] @ $409.99.**
