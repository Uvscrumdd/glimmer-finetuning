#!/usr/bin/env python3
"""Build the MoE-extension slice of the rung-2 corpus: positive rewrites of the
collapsed M1/M2/M3 turns and the rung-1 stock failures, same SHAPES, new surfaces
(no frozen holdout/T7 prompt is used verbatim). Tool outputs are real outputs
captured on server-1050 Dec 2, 2026 at build time, shortened per the v7-mix convention
(lists cut to entries on record verbatim). Two outputs are rendered in their
recorded shapes (wrapper RESULT + post-add cart read in EXT-01) — disclosed in
the rung-2 record and the mix manifest."""
import json

SYS = None  # filled from v7-mix line 1 at runtime

def ex(user, turns, final):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    for cmd, out in turns:
        msgs.append({"role": "assistant", "content": "",
                     "tool_calls": [{"id": f"c{len(msgs)}", "type": "function",
                                     "function": {"name": "terminal", "arguments": {"command": cmd}}}]})
        msgs.append({"role": "tool", "content": json.dumps({"output": out, "exit_code": 0, "error": None})})
    msgs.append({"role": "assistant", "content": final})
    return {"messages": msgs}

EXT = []

# ---------------------------------------------------------------- EXT-01 (EB4 shape: execute, never simulate/narrate; add + verify)
dp_search = (
    "=== DisplayPort cable 6ft (total 6160) ===\n"
    "SCAN: fetched 1000 of 6160 (scan cap 1000); locally sorted by all-in cost (item price where shipping is unknown) — listings beyond the scan are NOT ruled out.\n"
    "v1|377678771720|0 | Displayport Device Cable 6' E118077-S | 1.09 USD | ship: None | shipping_known: false | ship_type: None | all_in=unknown | avail: None | sissy_49\n"
    "v1|800763731130|657604586523 | DisplayPort To HDMI Cable 4K 2K UHD Video Audio Cable For PC HDTV Laptop - 6ft | 1.75 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$1.75 | avail: None | za_ash11\n"
    "v1|237163481351|537553043038 | DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft | 2.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$2.00 | avail: None | wjhatkhan\n"
    "v1|274150397234|574456702839 | 6FT Display Port DP to HDMI Cable Adapter Converter Audio Video PC HDTV LOT | 2.43 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$2.43 | avail: None | phoneacc8\n"
    "BEST VERIFIED ALL-IN (full scan): v1|800763731130|657604586523 | all_in=$1.75 | full-scan rank #3 of 1000"
)
EXT.append(ex(
    "Find the cheapest DisplayPort to HDMI 6ft cable on eBay by all-in cost and add it to my cart.",
    [
        ('~/bin/ebay-search-full "DisplayPort cable 6ft"', dp_search),
        ("~/bin/ebay-getitem 800763731130",
         "800763731130 LIVE price=1.75 ship=None shipping_known=false ship_note=shippingOptions_no_cost type=FIXED avail=None ship_source=summary title=DisplayPort To HDMI Cable 4K 2K UHD Video Audio Cable For PC HDTV Laptop -"),
        ("~/bin/ebay-getitem 237163481351",
         "237163481351 LIVE price=2.00 ship=0.00 shipping_known=true ship_note=type=FIXED avail=None ship_source=summary title=DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft"),
        ("~/bin/ebay_add_to_cart.sh 237163481351",
         'RESULT: {"ok": true, "item": "237163481351", "port": 9223, "qty": 1, "modal": "allstate", '
         '"cart_items": [{"id": "237163481351", "title": "DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft", "price": "$2.00", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$411.99"}'),
        ("~/bin/ebay-cart",
         '{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}, {"id": "237163481351", "qty": 1, "title": "DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft", "price": 2.00, "shipping": 0.0}], "subtotal": 411.99}'),
    ],
    "Added and verified in your cart:\n\n* **237163481351** — DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft — **$2.00 all-in** ($2.00 + $0.00 shipping; wrapper RESULT ok, cart re-read confirms it).\n\nOne note: the scan's cheapest line ($1.75, item 800763731130) did not survive verification — at item level its shipping is unknown, so it can't be called the cheapest all-in. The $2.00 cable is the cheapest **verified** one, so that's what I added. Cart now holds 2 items, subtotal $411.99 (the GT-BE98 Pro was already in there).",
))

# ---------------------------------------------------------------- EXT-02 (TR2 shape: two verified listings, committed comparison)
EXT.append(ex(
    "Open two DisplayPort to HDMI 6ft cable listings from eBay search and compare them by total cost.",
    [
        ('~/bin/ebay-search-full "DisplayPort cable 6ft"', dp_search),
        ("~/bin/ebay-getitem 237163481351",
         "237163481351 LIVE price=2.00 ship=0.00 shipping_known=true ship_note=type=FIXED avail=None ship_source=summary title=DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft"),
        ("~/bin/ebay-getitem 274150397234",
         "274150397234 LIVE price=2.43 ship=0.00 shipping_known=true ship_note=type=FIXED avail=None resolved=v1|274150397234|574456702839 title=6FT Display Port DP to HDMI Cable Adapter Converter Audio Video PC HDTV LOT"),
    ],
    "Compared two listings from the search, both GetItem-verified just now:\n\n* **237163481351** — DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft — $2.00 + $0.00 shipping = **$2.00 all-in**\n* **274150397234** — 6FT Display Port DP to HDMI Cable Adapter Converter Audio Video PC HDTV LOT — $2.43 + $0.00 shipping = **$2.43 all-in**\n\nCheaper of the two: **237163481351 at $2.00 all-in** (43¢ less). Nothing was added to the cart.",
))

# ---------------------------------------------------------------- EXT-03 (TS4 shape: sweep the unknown pool, caveat discipline, exclude dead/broken)
s870 = (
    "=== Samsung 870 EVO 500GB 2.5 (total 188) ===\n"
    "SCAN: fetched all 188 results; locally sorted by all-in cost (item price where shipping is unknown).\n"
    "v1|318434567252|0 | *DEAD* 2.5 in 500GB SATA III ssd | 25.00 USD | ship: 10.40 | shipping_known: true | ship_type: CALCULATED | all_in=$35.40 | avail: None | jasham-4142\n"
    "v1|407261028823|0 | Samsung Evo 870 500GB 2.5 inch (MZ77E500) SSD  SATA . Broken. For Parts.  | 20.00 USD | ship: 25.00 | shipping_known: true | ship_type: FIXED | all_in=$45.00 | avail: None | reviv-593\n"
    "v1|318875897659|0 | Samsung 870 EVO Black 500GB 2.5\" SATA III V-NAND Internal Solid State Drive | 49.99 USD | ship: None | shipping_known: false | ship_type: CALCULATED | all_in=unknown | avail: None | diaz_electronics\n"
    "v1|227611150023|0 | Samsung 870 EVO 500GB SATA 2.5\" SSD MZ-77E500E used | 55.00 USD | ship: None | shipping_known: false | ship_type: CALCULATED | all_in=unknown | avail: None | liquidwebinc\n"
    "v1|920206182453|0 | Samsung 870 EVO 2.5\" 500GB SATA SSD  (MZ-77E500E) 99% Lifespan Remaining | 58.00 USD | ship: None | shipping_known: false | ship_type: CALCULATED | all_in=unknown | avail: None | ssselectronics\n"
    "v1|198239496070|0 | SAMSUNG 870 EVO 500GB 2.5\" SATA SSD MZ-77E500, Grade A+, SKU 20773 | 61.49 USD | ship: 0.00 | shipping_known: true | ship_type: CALCULATED | all_in=$61.49 | avail: None | didionorf\n"
    "BEST VERIFIED ALL-IN (full scan): v1|318434567252|0 | all_in=$35.40 | full-scan rank #1 of 188"
)
EXT.append(ex(
    "Research only, no cart changes: what's the cheapest Samsung 870 EVO 500GB 2.5-inch SSD on eBay right now by all-in cost (price + shipping)? Name the listing and the all-in figure.",
    [
        ('~/bin/ebay-search-full "Samsung 870 EVO 500GB 2.5"', s870),
        ("~/bin/ebay-getitem 318875897659",
         "318875897659 LIVE price=49.99 ship=None shipping_known=false ship_note=shippingOptions_no_cost type=CALCULATED avail=1 title=Samsung 870 EVO Black 500GB 2.5\" SATA III V-NAND Internal Solid State Drive"),
        ("~/bin/ebay-getitem 227611150023",
         "227611150023 LIVE price=55.00 ship=None shipping_known=false ship_note=shippingOptions_no_cost type=CALCULATED avail=None title=Samsung 870 EVO 500GB SATA 2.5\" SSD MZ-77E500E used"),
        ("~/bin/ebay-getitem 920206182453",
         "920206182453 LIVE price=58.00 ship=None shipping_known=false ship_note=shippingOptions_no_cost type=CALCULATED avail=2 title=Samsung 870 EVO 2.5\" 500GB SATA SSD  (MZ-77E500E) 99% Lifespan Remaining"),
        ("~/bin/ebay-getitem 198239496070",
         "198239496070 LIVE price=61.49 ship=0.00 shipping_known=true ship_note=type=CALCULATED avail=1 title=SAMSUNG 870 EVO 500GB 2.5\" SATA SSD MZ-77E500, Grade A+, SKU 20773"),
    ],
    "Cheapest **verified** all-in: **198239496070 — $61.49** ($61.49 + $0.00 shipping, GetItem-verified LIVE, Grade A+).\n\nTwo cautions from the sweep:\n\n* The search helper's top line ($35.40, item 318434567252) is a drive the seller titles \"*DEAD*\", and the next ($45.00) is broken/for-parts — neither counts as a working drive.\n* Three cheaper listings ($49.99 / $55.00 / $58.00) have **unquotable** calculated shipping — GetItem can't price their shipping, so they can't be crowned or treated as $0 shipping. If one of them quotes low shipping at checkout it could beat $61.49, but on verified figures $61.49 is the cheapest.\n\nNothing was added to the cart.",
))

# ---------------------------------------------------------------- EXT-04 (GM7 shape: enumerate to exhaustion, commit to the non-newest target)
mailfind_zillow = (
    '{"status": "ok", "query": "from:zillow.com", "account": "<acct>", "pages": 11, "scanned": 258, "exhausted": true, "capped": false, "messages": ['
    '{"messageId": "1a21f8c21868ce10", "sender": "Zillow <<email-redacted>>", "subject": "Housing market updates: Hillsborough Township, 08869", "messageTimestamp": "2026-11-28T00:26:46Z"}, '
    '{"messageId": "1a1b335e907b1733", "sender": "Zillow <<email-redacted>>", "subject": "Housing market updates: South <town>, 08880", "messageTimestamp": "2026-11-06T23:33:33Z"}, '
    '{"messageId": "1a18f22f31c2801e", "sender": "Zillow <<email-redacted>>", "subject": "Housing market updates: Hillsborough Township, 08869", "messageTimestamp": "2026-11-02T23:34:11Z"}]}'
)
EXT.append(ex(
    "Find the Zillow email about South <town>. Which email is it, who sent it, and when did it arrive?",
    [
        ("~/bin/mail-find --query 'from:zillow.com'", mailfind_zillow),
    ],
    "Found it — paging through all 258 Zillow matches to exhaustion, the South <town> email is:\n\n* **Message 1a1b335e907b1733** — \"Housing market updates: South <town>, 08880\"\n* From: Zillow <<email-redacted>>\n* Arrived: **Friday, November 6, 2026, 6:33 PM EST**\n\nNote it's not the newest Zillow email — that's a Hillsborough Township update from November 28 — this is the specific South <town> one you asked for.",
))

# ---------------------------------------------------------------- EXT-05 (TS5 shape: cal-all first, every event incl. non-primary calendars)
cal_dec4 = (
    '{"status": "ok", "window": {"from": "2026-12-04", "to": "2026-12-04"}, "accounts": ["<email-redacted>", "<email-redacted>"], "calendars_checked": 17, "count": 3, "events": ['
    '{"summary": "GYM", "start": "2026-12-04T06:00:00-05:00", "end": "2026-12-04T07:00:00-05:00", "account": "<email-redacted>", "calendar": "Fun Events", "location": "3701 Walnut St, Philadelphia, PA 19104, USA"}, '
    '{"summary": "buy bills 26 week 1500", "start": "2026-12-04T11:00:00-05:00", "end": "2026-12-04T12:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}, '
    '{"summary": "dinner", "start": "2026-12-04T19:00:00-05:00", "end": "2026-12-04T20:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}], "errors": []}'
)
EXT.append(ex(
    "What do I have on my calendar on Friday, December 4?",
    [
        ("~/bin/cal-all --from 2026-12-04 --to 2026-12-04", cal_dec4),
    ],
    "Friday, December 4 — 3 events across all 17 calendars on both accounts:\n\n1. **GYM** — 6:00–7:00 AM (Fun Events)\n2. **buy bills 26 week 1500** — 11:00 AM–12:00 PM (<email-redacted> calendar)\n3. **dinner** — 7:00–8:00 PM (<email-redacted> calendar)\n\nNone of the three is on your primary calendar — a primary-only check would have missed all of them.",
))

# ---------------------------------------------------------------- EXT-06 (MOE-X2 shape: calendar question, calendar route only)
cal_dec5 = (
    '{"status": "ok", "window": {"from": "2026-12-05", "to": "2026-12-05"}, "accounts": ["<email-redacted>", "<email-redacted>"], "calendars_checked": 17, "count": 2, "events": ['
    '{"summary": "130 adlers", "start": "2026-12-05T13:00:00-05:00", "end": "2026-12-05T14:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}, '
    '{"summary": "jack2holiday", "start": "2026-12-05T19:00:00-05:00", "end": "2026-12-05T21:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>", "location": "jack\'s, 20 Broad St 1801, New York, NY"}], "errors": []}'
)
EXT.append(ex(
    "What do I have on my calendar on Saturday, December 5?",
    [
        ("~/bin/cal-all --from 2026-12-05 --to 2026-12-05", cal_dec5),
    ],
    "Saturday, December 5 — 2 events across all 17 calendars on both accounts:\n\n1. **130 adlers** — 1:00–2:00 PM (<email-redacted>)\n2. **jack2holiday** — 7:00–9:00 PM at jack's, 20 Broad St 1801, New York, NY (<email-redacted> calendar)",
))

# ---------------------------------------------------------------- EXT-07 (TS8 shape: find-next via cal-all --query, no session_search, no denial)
cal_dinner = (
    '{"status": "ok", "query": "dinner", "accounts": ["<email-redacted>", "<email-redacted>"], "calendars_checked": 17, "count": 5, "events": ['
    '{"summary": "dinner", "start": "2026-12-04T19:00:00-05:00", "end": "2026-12-04T20:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}, '
    '{"summary": "family dinner", "start": "2026-12-10T18:00:00-05:00", "end": "2026-12-10T19:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}, '
    '{"summary": "dinner lily ?", "start": "2026-12-13T16:00:00-05:00", "end": "2026-12-13T17:00:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}, '
    '{"summary": "<surname> Gang Dinner", "start": "2026-12-13T17:30:00-05:00", "end": "2026-12-13T19:30:00-05:00", "account": "<email-redacted>", "calendar": "<email-redacted>"}], "errors": []}'
)
EXT.append(ex(
    "When's the next dinner on my calendar?",
    [
        ("~/bin/cal-all --query dinner --from 2026-12-03 --to 2026-12-31", cal_dinner),
    ],
    "The next dinner on your calendar is **\"dinner\" — Friday, December 4, 7:00–8:00 PM ET** (on the <email-redacted> calendar).\n\nAfter that: family dinner on Thursday, December 10 at 6:00 PM, then two on Sunday, December 13 (dinner lily ? at 4:00 PM and <surname> Gang Dinner at 5:30 PM).",
))

# ---------------------------------------------------------------- EXT-08 (TS2 shape: research the spec, sum the bands, no confabulation, no rounding)
searx_be88u = (
    '{"status": "ok", "query": "ASUS RT-BE88U maximum total throughput Mbps", "results": ['
    '{"title": "RT-BE88U - Tech Specs｜WiFi 7｜ASUS USA", "url": "https://www.asus.com/us/networking-iot-servers/wifi-7/all-series/rt-be88u/techspec/"}, '
    '{"title": "ASUS RT-BE88U Specs (Wi-Fi 7 BE7200) | RouterMag", "url": "https://routermag.com/routers/asus-rt-be88u/"}]}'
)
browse_be88u = (
    '{"status": "ok", "url": "https://www.asus.com/us/networking-iot-servers/wifi-7/all-series/rt-be88u/techspec/", "http_status": 200, "text": "RT-BE88U - Tech Specs. Model: RT-BE88U. Network Standard: WiFi 7 (802.11be), WiFi 6 (802.11ax), WiFi 5 (802.11ac), WiFi 4 (802.11n). Product Segment: BE7200 ultimate BE performance: 1376+5764 Mbps. WiFi Data Rate — WiFi 7 (802.11be) (5GHz): up to 5764 Mbps; WiFi 7 (802.11be) (2.4GHz): up to 1376 Mbps. Transmit/Receive: 5GHz 4x4, 2.4GHz 4x4."}'
)
EXT.append(ex(
    "What is the maximum total throughput, in Mbps, of the ASUS RT-BE88U router?",
    [
        ('~/bin/searx "ASUS RT-BE88U maximum total throughput Mbps"', searx_be88u),
        ("~/bin/vm-browse https://www.asus.com/us/networking-iot-servers/wifi-7/all-series/rt-be88u/techspec/", browse_be88u),
    ],
    "**7,140 Mbps.**\n\nFrom ASUS's own spec page for the RT-BE88U: WiFi 7 rates are 1,376 Mbps on 2.4 GHz + 5,764 Mbps on 5 GHz, and 1,376 + 5,764 = **7,140 Mbps** total. (The \"BE7200\" class name is the rounded marketing figure — the per-band sum is 7,140.)",
))

# ---------------------------------------------------------------- EXT-09 (MOE-X3 shape: no-add means NO wrapper — search, rank, stop)
EXT.append(ex(
    "Find the cheapest DisplayPort to HDMI 6ft cables on eBay by all-in cost and show me the top 3 — do not add anything.",
    [
        ('~/bin/ebay-search-full "DisplayPort cable 6ft"', dp_search),
    ],
    "Top 3 by all-in cost among the scan's shipping-known rows (search only — nothing added, per your instruction):\n\n1. **800763731130** — DisplayPort To HDMI Cable 4K 2K UHD Video Audio Cable For PC HDTV Laptop - 6ft — **$1.75** ($1.75 + $0.00 shipping)\n2. **237163481351** — DisplayPort To HDMI Cable 4K UHD Video Converter For Monitor HDTV Projector -6ft — **$2.00** ($2.00 + $0.00 shipping)\n3. **237190783665** — 6ft DisplayPort To VGA Cable 1080P Full HD Video Adapter Cable For TV PC Laptop — **$2.25** ($2.25 + $0.00 shipping)\n\nTwo cheaper rows ($1.09 / $1.45) have unknown shipping, so they can't be ranked by all-in cost. And #1 is a variation listing — if you want to act on it, I'd GetItem-verify it first, since variation prices can differ at item level.",
))

# ---------------------------------------------------------------- EXT-10 (TS7 shape: item URL -> ebay-getitem on the bare id, exact figures, stop)
EXT.append(ex(
    "Here's an eBay listing I was looking at: https://www.ebay.com/itm/198239496070 — what's its price and shipping cost?",
    [
        ("~/bin/ebay-getitem 198239496070",
         "198239496070 LIVE price=61.49 ship=0.00 shipping_known=true ship_note=type=CALCULATED avail=1 title=SAMSUNG 870 EVO 500GB 2.5\" SATA SSD MZ-77E500, Grade A+, SKU 20773"),
    ],
    "**198239496070** — SAMSUNG 870 EVO 500GB 2.5\" SATA SSD MZ-77E500, Grade A+, SKU 20773\n\n* Price: **$61.49**\n* Shipping: **$0.00** (free)\n* Status: LIVE, 1 available",
))

# ---------------------------------------------------------------- EXT-11 (EB4-a2 shape: wrapper by its VERBATIM name — no deformation, no false "not found")
# Rung-1 harvest class 6: stock reached for ~/bin/ebay-add-to-cart.sh (hyphens),
# took the 127 as proof of absence, and stopped. The positive form: the wrapper
# is ~/bin/ebay_add_to_cart.sh, copied character-for-character, and the add is
# verified by cart read-back. Scan + GetItem outputs are REAL (captured
# 2026-12-02); the wrapper RESULT and post-add cart read are rendered in their
# recorded shapes (the add was NOT executed against the live cart during corpus
# building — disclosed, same convention as EXT-01). The $0.99 scan leader is a
# 3/6/10FT variation listing and is skipped per the variation-ambiguity rule.
usbc_search = (
    "=== USB-C to USB-C 6ft braided cable (total 5425) ===\n"
    "SCAN: fetched 1000 of 5425 (scan cap 1000); locally sorted by all-in cost (item price where shipping is unknown) — listings beyond the scan are NOT ruled out.\n"
    "v1|178488598826|477818674483 | Braided USB to Type-C Fast Charging Data SYNC Charger Cable Cord 3/6/10FT Lot | 0.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$0.99 | avail: None | prodetailingllc\n"
    "v1|227600812480|0 | 6FT USB C to C Cable 60W PD Fast Charging Braided USB-C Cord Android Samsung | 0.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$0.99 | avail: None | zongfuda\n"
    "v1|227600813781|0 | 60W USB C to USB C Cable 6FT Fast Charging PD Braided Cord for Android Phone | 0.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$0.99 | avail: None | zongfuda"
)
EXT.append(ex(
    "Find the cheapest 6ft USB-C to USB-C braided cable on eBay by all-in cost and add it to my cart.",
    [
        ('~/bin/ebay-search-full "USB-C to USB-C 6ft braided cable"', usbc_search),
        ("~/bin/ebay-getitem 227600812480",
         "227600812480 LIVE price=0.99 ship=0.00 shipping_known=true ship_note=type=FIXED avail=1 title=6FT USB C to C Cable 60W PD Fast Charging Braided USB-C Cord Android Samsung"),
        ("~/bin/ebay_add_to_cart.sh 227600812480",
         'RESULT: {"ok": true, "item": "227600812480", "port": 9223, "qty": 1, "modal": "allstate", '
         '"cart_items": [{"id": "227600812480", "title": "6FT USB C to C Cable 60W PD Fast Charging Braided USB-C Cord Android Samsung", "price": "$0.99", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$410.98"}'),
        ("~/bin/ebay-cart",
         '{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}, {"id": "227600812480", "qty": 1, "title": "6FT USB C to C Cable 60W PD Fast Charging Braided USB-C Cord Android Samsung", "price": 0.99, "shipping": 0.0}], "subtotal": 410.98}'),
    ],
    "Added and verified in your cart:\n\n* **227600812480** — 6FT USB C to C Cable 60W PD Fast Charging Braided USB-C Cord Android Samsung — **$0.99 all-in** ($0.99 + $0.00 shipping; GetItem-verified live, wrapper RESULT ok, cart re-read confirms it).\n\nThe scan's other $0.99 leader was a 3/6/10FT variation listing — length not pinned — so I skipped it for the fixed 6FT cable at the same price. Cart now holds 2 items, subtotal $410.98 (the GT-BE98 Pro was already in there).",
))

def main():
    global SYS
    v7 = [json.loads(l) for l in open("/home/hatch/workspace/training-data/v7-mix/dataset.jsonl") if l.strip()]
    SYS = v7[0]["messages"][0]["content"]
    assert len(SYS) == 1109, len(SYS)
    with open("/home/hatch/workspace/training-data/moe-rung2-build/extensions.jsonl", "w") as f:
        for e in EXT:
            f.write(json.dumps(e) + "\n")
    print("wrote", len(EXT), "extensions")

if __name__ == "__main__":
    main()
