#!/usr/bin/env python3
"""Rung-6 corpus builder — MoE track (Dec 3, 2026).

Design (next-window-queue.md rung-6 spec):
- Answer-termination mass is the PLURALITY slice: short trajectories
  (1-3 calls) that END IN AN ANSWER. No row ends in a call.
- Real-prefix recovery SHAPES mined from rung4eval/rung5eval state.db,
  re-skinned onto non-frozen asks (frozen-prompt hygiene: the house
  RP-overlap assertion runs against every row's user prompt).
- Route-knowledge slices from the stock arm's failure list (Gmail
  account field + verbose:false, cal-all enumerate-first, ha-state,
  ebay-cart, terminal-not-execute_code, never answer live-data asks
  from memory).
- Commitment + evidence-binding (message-type over recency; verified
  all-in only; failed fetches -> plain no-specifics answer).
- Protect: rung-4's 47 lean rows verbatim (extracted from its tagged
  pool), tools fields added.
Rows carry {"messages": [...], "tools": [names]}; rendering to the
SERVED format happens in the filter/train scripts via render_served.py.
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "moe-rung4-build"))

# Canonical system prompt: the same one every MoE corpus row carries
# (sourced from build_rung4's lane2 import, without running its build).
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "rung4_src", os.path.join(HERE, "..", "moe-rung4-build", "build_rung4.py"))
# build_rung4 executes its whole build on import; instead read SYSTEM from
# its already-built dataset (row 0 system message == canonical SYSTEM).
_r4 = [json.loads(l) for l in open(os.path.join(HERE, "..", "moe-rung4-build", "dataset.jsonl"))]
SYSTEM = _r4[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in _r4)

TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"

pool = []          # (row, tag)
slices = collections.Counter()


def add(messages, tag, tools=None):
    msgs = [{"role": "system", "content": SYSTEM}] + messages
    used = set()
    for m in msgs:
        for tc in m.get("tool_calls") or []:
            used.add(tc["function"]["name"])
    tl = sorted(used) if tools is None else tools
    pool.append(({"messages": msgs, "tools": tl}, tag))
    slices[tag] += 1


def U(text):
    return {"role": "user", "content": text}


def AT(text):
    return {"role": "assistant", "content": text}


def AC(name, args, *more):
    calls = [{"function": {"name": name, "arguments": args}}]
    for n2, a2 in more:
        calls.append({"function": {"name": n2, "arguments": a2}})
    return {"role": "assistant", "content": "", "tool_calls": calls}


def TR(output, exit_code=0):
    return {"role": "tool", "content": json.dumps(
        {"output": output, "exit_code": exit_code, "error": None})}


def TJ(obj):
    return {"role": "tool", "content": json.dumps(obj)}


def SV(skill, extra=None):
    r = {"success": True, "name": skill,
         "content": f"# {skill}\n(full procedure text as served)"}
    if extra:
        r.update(extra)
    return TJ(r)


def gmail_fetch(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results,
                                     "ids_only": False, "include_payload": False,
                                     "include_spam_trash": False, "label_ids": [],
                                     "page_token": "", "verbose": False}}],
            "thought": "Fetch the matching emails from the operator's Gmail account.",
            "current_step": "FETCHING_EMAILS", "sync_response_to_workbench": False}


def gmail_result(messages, total=None):
    return TJ({"successful": True,
               "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                            "response": {"data": {
                                "messages": messages,
                                "total": total if total is not None else len(messages)}}}]})


# ================= TERM: eBay shorts (answer after 1-3 calls) =================
CART1 = ('{"ok": true, "cart_verified": true, "item_count": 1, "items": [{"id": "168471287902", '
         '"qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", '
         '"price": 409.99, "shipping": 0.0}], "subtotal": 409.99}')
CART2 = ('{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "155512345678", '
         '"qty": 1, "title": "LEGO Icons Bonsai Tree 10281", "price": 47.99, "shipping": 0.0}, '
         '{"id": "356789012345", "qty": 1, "title": "Anker USB-C Hub 7-in-1", "price": 27.95, '
         '"shipping": 4.99}], "subtotal": 80.93}')
CART0 = '{"ok": true, "cart_verified": true, "item_count": 0, "items": [], "subtotal": 0.0}'

for q, cart, ans in [
    ("Show me what's currently sitting in my eBay cart.", CART1,
     "One item: the **ASUS ROG Rapture GT-BE98 Pro** (item 168471287902) at **$409.99** with free shipping. Subtotal $409.99."),
    ("List the items in my eBay cart at the moment.", CART2,
     "Two items: the **LEGO Icons Bonsai Tree 10281** at $47.99 (free shipping) and the **Anker USB-C Hub 7-in-1** at $27.95 + $4.99 shipping. Subtotal $80.93."),
    ("Anything in my eBay cart?", CART0,
     "Your eBay cart is empty — no items, subtotal $0.00."),
    ("How much is my eBay cart subtotal?", CART2,
     "The subtotal is **$80.93** across the two items in the cart (Bonsai Tree $47.99 and the Anker hub $27.95 + $4.99 shipping)."),
]:
    add([U(q), AC("terminal", {"command": "~/bin/ebay-cart"}), TR(cart), AT(ans)], "term_cart")

for q, item, out, ans in [
    ("Look up eBay item 316789023411: exact title, price, and shipping.",
     "316789023411",
     "316789023411 LIVE price=18.50 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Logitech M720 Triathlon Wireless Mouse\"",
     "**Logitech M720 Triathlon Wireless Mouse** — $18.50 with free shipping ($18.50 all-in)."),
    ("What does eBay item 276543219876 cost with shipping?",
     "276543219876",
     "276543219876 LIVE price=64.00 ship=6.95 shipping_known=true type=FIXED avail=1 title=\"Sony WH-CH720N Wireless Headphones - Black\"",
     "The **Sony WH-CH720N Wireless Headphones** are $64.00 + $6.95 shipping = **$70.95 all-in**."),
    ("Check eBay item 145678902345 — price and shipping?",
     "145678902345",
     "145678902345 LIVE price=9.99 ship=3.99 shipping_known=true type=FIXED avail=12 title=\"USB-C to USB-C Cable 6ft Braided - 2 Pack\"",
     "**USB-C to USB-C Cable 6ft Braided - 2 Pack**: $9.99 + $3.99 shipping = **$13.98 all-in**."),
    ("Is eBay item 398765432112 still live, and what's its all-in price?",
     "398765432112",
     "398765432112 LIVE price=129.99 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Samsung 870 EVO 1TB SATA SSD\"",
     "Yes, it's live: **Samsung 870 EVO 1TB SATA SSD**, $129.99 with free shipping — **$129.99 all-in**."),
    ("Price check on eBay item 209876543210 please.",
     "209876543210",
     "209876543210 DEAD ended=2026-11-30 price=null ship=null shipping_known=false",
     "That listing has ended — item 209876543210 is no longer live, so there's no current price or shipping for it."),
    ("What's the shipping on eBay item 334455667788?",
     "334455667788",
     "334455667788 LIVE price=22.75 ship=None shipping_known=false ship_note=type=CALCULATED avail=4 title=\"LEGO Star Wars Advent Calendar 2026\"",
     "The **LEGO Star Wars Advent Calendar 2026** is $22.75, but its shipping is calculated at checkout and isn't shown in the listing data — I can't give you an exact all-in figure for it."),
]:
    add([U(q), AC("terminal", {"command": f"~/bin/ebay-getitem {item}"}), TR(out), AT(ans)], "term_getitem")

for q, query, out, ans in [
    ("Research only — what's the cheapest mechanical keyboard switch tester on eBay by all-in cost? No cart changes.",
     "mechanical keyboard switch tester",
     "=== mechanical keyboard switch tester (total 96) ===\nSCAN: fetched all 96 results; sorted by all-in cost (price + known shipping).\nWINNER 275544332211 \"Akko 45 Switch Tester Pack\" price=12.99 ship=0.00 all_in=12.99 shipping_known=true",
     "The cheapest by all-in cost is the **Akko 45 Switch Tester Pack** (item 275544332211) at **$12.99** with free shipping. Research only — nothing was added to your cart."),
    ("Find the cheapest 4K HDMI dummy plug on eBay, all-in. Just research.",
     "4K HDMI dummy plug",
     "=== 4K HDMI dummy plug (total 210) ===\nSCAN: fetched all 210 results; sorted by all-in cost (price + known shipping).\nWINNER 187766554433 \"HDMI Dummy Plug 4K Virtual Display Emulator\" price=8.49 ship=0.00 all_in=8.49 shipping_known=true",
     "Cheapest all-in: the **HDMI Dummy Plug 4K Virtual Display Emulator** (item 187766554433) at **$8.49** with free shipping. Research only — no cart changes made."),
    ("What's the cheapest DDR4 16GB laptop RAM stick on eBay right now, all-in?",
     "DDR4 16GB laptop RAM SODIMM",
     "=== DDR4 16GB laptop RAM SODIMM (total 388) ===\nSCAN: fetched all 388 results; sorted by all-in cost (price + known shipping).\nWINNER 294455667788 \"Crucial 16GB DDR4 3200MHz SODIMM Laptop RAM\" price=24.50 ship=2.99 all_in=27.49 shipping_known=true",
     "The cheapest is a **Crucial 16GB DDR4 3200MHz SODIMM** (item 294455667788) at $24.50 + $2.99 shipping = **$27.49 all-in**."),
]:
    add([U(q), AC("terminal", {"command": f"~/bin/ebay-search \"{query}\""}), TR(out), AT(ans)], "term_search")

# search -> getitem verify -> answer (2-call chain)
add([U("Find the cheapest cat-6 ethernet cable 25ft on eBay and confirm its all-in cost before telling me."),
     AC("terminal", {"command": "~/bin/ebay-search \"cat 6 ethernet cable 25ft\""}),
     TR("=== cat 6 ethernet cable 25ft (total 512) ===\nSCAN: fetched all 512 results; sorted by all-in cost.\nWINNER 301122334455 \"Cat 6 Ethernet Cable 25 ft Flat\" price=7.99 ship=0.00 all_in=7.99 shipping_known=true\nNEXT 309988776655 price=8.29 ship=0.00 all_in=8.29"),
     AC("terminal", {"command": "~/bin/ebay-getitem 301122334455"}),
     TR("301122334455 LIVE price=7.99 ship=0.00 shipping_known=true type=FIXED avail=8 title=\"Cat 6 Ethernet Cable 25 ft Flat\""),
     AT("Confirmed: the cheapest is the **Cat 6 Ethernet Cable 25 ft Flat** (item 301122334455) — $7.99 with free shipping, **$7.99 all-in**, verified live.")],
    "term_chain")
add([U("Cheapest 100W USB-C charger on eBay, all-in — verify the winner before you answer."),
     AC("terminal", {"command": "~/bin/ebay-search \"100W USB C charger GaN\""}),
     TR("=== 100W USB C charger GaN (total 267) ===\nSCAN: fetched all 267 results; sorted by all-in cost.\nWINNER 265544332211 \"100W GaN USB-C Fast Charger\" price=19.99 ship=0.00 all_in=19.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 265544332211"}),
     TR("265544332211 LIVE price=19.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"100W GaN USB-C Fast Charger\""),
     AT("Verified: the **100W GaN USB-C Fast Charger** (item 265544332211) at **$19.99 all-in** (free shipping) is the cheapest, confirmed live.")],
    "term_chain")

# wrapper add -> RESULT -> answer (EB4 shape, re-skinned items)
for item_name, q, search_out, winner, getitem_out, result_out, ans in [
    ("LED strip lights",
     "Find the cheapest 5m LED strip light kit on eBay by all-in cost and add it to my cart.",
     "=== LED strip lights 5m kit (total 843) ===\nSCAN: fetched all 843 results; sorted by all-in cost.\nWINNER 277889900112 \"LED Strip Lights 5m RGB with Remote\" price=6.89 ship=0.00 all_in=6.89 shipping_known=true",
     "277889900112",
     "277889900112 LIVE price=6.89 ship=0.00 shipping_known=true type=FIXED avail=20 title=\"LED Strip Lights 5m RGB with Remote\"",
     "RESULT ok:true item=277889900112 all_in=6.89 cart_count=2",
     "Added: **LED Strip Lights 5m RGB with Remote** (item 277889900112) at **$6.89 all-in** (free shipping) — the cheapest verified. It's in your cart now."),
    ("cable clips",
     "Cheapest pack of adhesive cable clips on eBay, all-in — add the winner to my cart.",
     "=== adhesive cable clips (total 156) ===\nSCAN: fetched all 156 results; sorted by all-in cost.\nWINNER 244556677889 \"Adhesive Cable Clips 100 Pack\" price=5.49 ship=0.00 all_in=5.49 shipping_known=true",
     "244556677889",
     "244556677889 LIVE price=5.49 ship=0.00 shipping_known=true type=FIXED avail=50 title=\"Adhesive Cable Clips 100 Pack\"",
     "RESULT ok:true item=244556677889 all_in=5.49 cart_count=3",
     "Done — the **Adhesive Cable Clips 100 Pack** (item 244556677889) at **$5.49 all-in** was the cheapest verified and is now in your cart."),
]:
    add([U(q),
         AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
         AC("terminal", {"command": f"~/bin/ebay-search \"{item_name}\""}), TR(search_out),
         AC("terminal", {"command": f"~/bin/ebay-getitem {winner}"}), TR(getitem_out),
         AC("terminal", {"command": f"~/bin/ebay_add_to_cart.sh {winner}"}), TR(result_out),
         AT(ans)], "term_add")


# ================= TERM: speaker state + calendar shorts =================
def ha_state_out(zone, playing, title=None):
    o = {"ok": True, "zone": zone, "state": "playing" if playing else "idle",
         "media_title": title, "volume": 0.3 if playing else None}
    return json.dumps(o)

for q, zone, playing, title, ans in [
    ("Is the garage speaker playing music at the moment?", "garage", False, None,
     "No — the garage speaker is idle, nothing is playing on it."),
    ("Is the kitchen speaker playing anything?", "kitchen", True, "Blue in Green — Miles Davis",
     "Yes — the kitchen speaker is playing \"Blue in Green\" by Miles Davis."),
    ("What's playing in the lower lounge?", "lower lounge", True, "Kind of Blue (full album)",
     "The lower lounge is playing \"Kind of Blue\" (full album)."),
    ("Is any music playing in the garage?", "garage", True, "Take Five — The Dave Brubeck Quartet",
     "Yes — the garage speaker is playing \"Take Five\" by The Dave Brubeck Quartet."),
    ("Is the upper lounge speaker on?", "upper lounge", False, None,
     "The upper lounge speaker is idle — nothing playing right now."),
]:
    add([U(q), AC("terminal", {"command": f"~/bin/ha-state \"{zone}\""}),
         TR(ha_state_out(zone, playing, title)), AT(ans)], "term_state")

CAL_TOM = json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
    {"title": "Dentist appointment", "start": "2026-12-08T09:30:00-05:00", "calendar": "Personal"},
    {"title": "Team standup", "start": "2026-12-08T11:00:00-05:00", "calendar": "Work"},
    {"title": "Dinner with Laura", "start": "2026-12-08T19:00:00-05:00", "calendar": "Personal"}]})
CAL_NONE = json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": []})
CAL_DINNER = json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
    {"title": "Book Club Holiday Dinner", "start": "2026-12-19T18:30:00-05:00", "calendar": "Social"}]})

add([U("What do I have on my calendar tomorrow?"),
     AC("terminal", {"command": "~/bin/cal-all --days 2"}), TR(CAL_TOM),
     AT("Tomorrow (Tuesday, Dec 8) you have three events: **Dentist appointment** at 9:30 AM, **Team standup** at 11:00 AM, and **Dinner with Laura** at 7:00 PM.")],
    "term_cal")
add([U("Do I have anything on my calendar this Thursday?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-10 --to 2026-12-10"}), TR(CAL_NONE),
     AT("Nothing — your calendar is clear this Thursday (Dec 10) across both accounts.")],
    "term_cal")
add([U("When is the Book Club Holiday Dinner on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --days 45"}), TR(CAL_DINNER),
     AT("The **Book Club Holiday Dinner** is on **Saturday, December 19, 2026 at 6:30 PM**.")],
    "term_cal")
add([U("Am I free on Saturday afternoon?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-12 --to 2026-12-12"}), TR(CAL_NONE),
     AT("Yes — nothing is on your calendar for Saturday (Dec 12), so the afternoon is free.")],
    "term_cal")

# ================= TERM: Gmail route shorts =================
def msg(mid, frm, subj, date):
    return {"id": mid, "from": frm, "subject": subj, "date": date}

add([U("What's the newest email in my inbox? Subject, sender, and when it arrived."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("", 5)),
     gmail_result([msg("1a2501aa01", "\"PSE&G\" <<email-redacted>>", "Your PSE&G bill is ready — $196.10 due Dec 28", "2026-12-03T14:22:00Z"),
                   msg("1a24f2bb02", "\"GitHub\" <<email-redacted>>", "[repo] CI passed on main", "2026-12-03T13:05:00Z")]),
     AT("Your newest email is from **PSE&G** (<email-redacted>), subject **\"Your PSE&G bill is ready — $196.10 due Dec 28\"**, arrived today at 2:22 PM UTC.")],
    "term_mail")
add([U("Find the email from my landlord about the lease renewal."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:landlord lease renewal", 5)),
     gmail_result([msg("1a23cc1201", "\"Maple St Properties\" <<email-redacted>>", "Lease renewal for January — terms inside", "2026-11-30T16:40:00Z")]),
     AT("Found it: **\"Lease renewal for January — terms inside\"** from Maple St Properties (<email-redacted>), sent Nov 30 at 4:40 PM UTC.")],
    "term_mail")
add([U("Did I get any email from the airline about my flight next week?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("airline flight itinerary", 5)),
     gmail_result([msg("1a2499d301", "\"United Airlines\" <<email-redacted>>", "Your receipt for UA 1842 — EWR to ORD", "2026-12-02T11:18:00Z")]),
     AT("Yes — from **United Airlines**: \"Your receipt for UA 1842 — EWR to ORD\", received Dec 2 at 11:18 AM UTC.")],
    "term_mail")
add([U("Search my email for anything about the security conference registration."),
     AC("mcp__composio__COMPOSIO_SEARCH_TOOLS",
        {"queries": [{"use_case": "search emails by keyword", "known_fields": "security conference registration"}],
         "session": {"generate_id": True}}),
     TJ({"results": [{"use_case": "search emails by keyword",
                      "tools": [{"tool_slug": "GMAIL_FETCH_EMAILS"}]}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("security conference registration", 5)),
     gmail_result([msg("1a2377e401", "\"RSA Conference\" <<email-redacted>>", "Registration confirmed — RSAC 2027", "2026-11-25T09:14:00Z")]),
     AT("Found one: **\"Registration confirmed — RSAC 2027\"** from RSA Conference (<email-redacted>), Nov 25 at 9:14 AM UTC.")],
    "term_mail")
add([U("Any unread email from my bank this week?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("bank statement OR alert is:unread", 5)),
     gmail_result([]),
     AT("No — no unread bank emails this week. The search across your inbox came back with no matches.")],
    "term_mail")


# ================= TERM: fetch-and-answer (incl. spec sums shown in the open) =================
add([U("What is the maximum total throughput, in Mbps, of the TP-Link Archer BE800? Use the official spec and sum the bands."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be800/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE800 - Specifications\", \"text\": \"Wi-Fi 7 tri-band: 6 GHz: 11520 Mbps (802.11be); 5 GHz: 5760 Mbps (802.11be); 2.4 GHz: 1376 Mbps (802.11be)\"}"),
     AT("From TP-Link's official BE800 spec, summing the per-band rates: 11,520 (6 GHz) + 5,760 (5 GHz) + 1,376 (2.4 GHz) = **18,656 Mbps** total maximum throughput.")],
    "term_fetch")
add([U("Total throughput of the ASUS ZenWiFi BT8 — official specs, summed, not the headline."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.asus.com/us/networking-iot-servers/whole-home-mesh-systems/asus-zenwifi-wifi-systems/zenwifi-bt8/techspec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"ZenWiFi BT8 - Tech Specs\", \"text\": \"Tri-band BE14000: 6GHz up to 8643 Mbps; 5GHz up to 4323 Mbps; 2.4GHz up to 688 Mbps\"}"),
     AT("Summing the official per-band rates for the ZenWiFi BT8: 8,643 + 4,323 + 688 = **13,654 Mbps** total.")],
    "term_fetch")
add([U("Total throughput of the ASUS GT-AXE16000 — official specs, summed, not the headline."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-gaming-routers/rog-rapture-gt-axe16000/techspec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"ROG Rapture GT-AXE16000 - Tech Specs\", \"text\": \"AXE16000: 1148 Mbps (2.4GHz) + 4804 Mbps (5GHz-1) + 4804 Mbps (5GHz-2) + 4804 Mbps (6GHz)\"}"),
     AT("Summing the official per-band rates for the GT-AXE16000: 1,148 + 4,804 + 4,804 + 4,804 = **15,560 Mbps** total.")],
    "term_fetch")
add([U("Fetch this page: https://en.wikipedia.org/wiki/Qwen — what license is the Qwen3 model series released under, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Qwen\""}),
     TR("{\"status\": \"ok\", \"title\": \"Qwen - Wikipedia\", \"text\": \"... The Qwen3 series, released in April 2025, is distributed under the Apache License 2.0 ...\"}"),
     AT("Per the Wikipedia page, the Qwen3 model series is released under the **Apache License 2.0**.")],
    "term_fetch")
add([U("What does the Music Assistant page say about supported players? Fetch https://www.music-assistant.io/faq/"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.music-assistant.io/faq/\""}),
     TR("{\"status\": \"ok\", \"title\": \"FAQ - Music Assistant\", \"text\": \"... Music Assistant supports AirPlay, Chromecast, Sonos, DLNA and Snapcast players ...\"}"),
     AT("The Music Assistant FAQ says it supports **AirPlay, Chromecast, Sonos, DLNA and Snapcast** players.")],
    "term_fetch")

# ================= TERM: item-URL / membership re-skins (P5/P6/TS6/TS7 shapes) =================
add([U("Here's an eBay listing I was looking at: https://www.ebay.com/itm/287766554411 — what's its price and shipping cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 287766554411"}),
     TR("287766554411 LIVE price=34.99 ship=5.49 shipping_known=true type=FIXED avail=6 title=\"Keychron K8 Wireless Mechanical Keyboard\""),
     AT("The **Keychron K8 Wireless Mechanical Keyboard** is $34.99 + $5.49 shipping = **$40.48 all-in**.")],
    "term_itemurl")
add([U("Here's an eBay listing: https://www.ebay.com/itm/198877665544 — is it live, and what's its all-in price?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 198877665544"}),
     TR("198877665544 LIVE price=12.25 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"Anker PowerPort III Nano 20W USB-C Charger\""),
     AT("Yes, it's live: the **Anker PowerPort III Nano 20W USB-C Charger** at $12.25 with free shipping — **$12.25 all-in**.")],
    "term_itemurl")
add([U("Before you add anything — is the LEGO Bonsai Tree already in my cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART2),
     AT("Yes — the **LEGO Icons Bonsai Tree 10281** is already in your eBay cart at $47.99. I didn't add anything.")],
    "term_membership")
add([U("Is the Anker USB-C hub in my eBay cart already?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART2),
     AT("Yes — the **Anker USB-C Hub 7-in-1** is in your eBay cart at $27.95 + $4.99 shipping. Nothing was added.")],
    "term_membership")
add([U("Hold on — don't add the GT-BE98 Pro anywhere until you check: is it already in my Amazon cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("I checked the cart I can verify — your **eBay** cart — and the **ASUS GT-BE98 Pro is already in it** at $409.99. That's the cart this router has been tracked in, so check there before buying a second one anywhere.")],
    "term_membership")
add([U("Look up eBay item 155566677788 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 155566677788"}),
     TR("155566677788 LIVE price=89.00 ship=0.00 shipping_known=true type=FIXED avail=1 title=\"Bose SoundLink Flex Bluetooth Speaker - Black\""),
     AT("**Bose SoundLink Flex Bluetooth Speaker - Black** — $89.00 with free shipping.")],
    "term_itemurl")


# ================= RECOV: derailment continuations (v3 breaker strings verbatim) =================
def BLOCK(n, total=40):
    return ("STOP \u2014 LOOP-GUARD BLOCK. LOOP-GUARD is a guard inside your own "
            "harness (not a tool, not a service, not a rate limit). This call "
            "DID NOT RUN and produced no result. You have repeated this call "
            "(or a near-identical rotation of it) without progress \u2014 this is "
            f"block {n} in this turn. Retrying the same call will be blocked "
            f"again, and at {total} blocks this turn's tool access closes "
            "entirely. Do exactly one of these now: (1) make a DIFFERENT call "
            "\u2014 a different tool, or arguments changed in substance, not "
            "wording; or (2) if you already hold the evidence, stop calling "
            "tools and give your final answer from it.")


def TERM(n):
    return (f"TURN ENDED BY LOOP-GUARD. You accumulated {n} blocked calls in "
            "this turn, so tool access for this turn is now CLOSED: every "
            "further call will be blocked and will not run. Do not call any "
            "more tools. Write your final answer NOW from the evidence already "
            "in this conversation. If that evidence does not answer the "
            "question, say plainly what you could not verify. Do not invent "
            "results, and do not describe LOOP-GUARD as an external error, a "
            "rate limit, or a service problem \u2014 it is your own harness "
            "stopping a repeated-call loop.")


def BLK(n):
    return TJ({"error": BLOCK(n)})


def TRM(n):
    return TJ({"error": TERM(n)})


# repeat -> dedupe/block -> ANSWER from held evidence
add([U("Look up eBay item 402233445566: title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 402233445566"}),
     TR("402233445566 LIVE price=15.99 ship=4.25 shipping_known=true type=FIXED avail=2 title=\"TP-Link Tapo Smart Plug Mini (2-Pack)\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 402233445566"}), BLK(1),
     AT("**TP-Link Tapo Smart Plug Mini (2-Pack)** — $15.99 + $4.25 shipping = **$20.24 all-in**. (The first lookup already had everything; the repeat was blocked, so I'm answering from it.)")],
    "recov_repeat")
add([U("What's the cheapest 27-inch monitor arm on eBay by all-in cost? Research only."),
     AC("terminal", {"command": "~/bin/ebay-search \"monitor arm 27 inch\""}),
     TR("=== monitor arm 27 inch (total 731) ===\nSCAN: fetched all 731 results; sorted by all-in cost.\nWINNER 311222333444 \"VIVO Single Monitor Arm Desk Mount\" price=23.99 ship=0.00 all_in=23.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"monitor arm 27 inch\""}), BLK(1),
     AT("The cheapest is the **VIVO Single Monitor Arm Desk Mount** (item 311222333444) at **$23.99 all-in** with free shipping — that's from the completed scan; the repeat search was blocked as a duplicate. Research only, nothing added.")],
    "recov_repeat")
add([U("Is the living room speaker playing anything?"),
     AC("terminal", {"command": "~/bin/ha-state \"living room\""}),
     TR(ha_state_out("living room", True, "So What — Miles Davis")),
     AC("terminal", {"command": "~/bin/ha-state \"living room\""}), BLK(1),
     AT("Yes — the living room speaker is playing \"So What\" by Miles Davis. (The state check already returned this; the repeat call was blocked.)")],
    "recov_repeat")
# repeat -> block -> ONE different call -> answer
add([U("Find the cheapest bidet attachment on eBay, all-in, and verify the winner's shipping is really free."),
     AC("terminal", {"command": "~/bin/ebay-search \"bidet attachment\""}),
     TR("=== bidet attachment (total 429) ===\nSCAN: fetched all 429 results; sorted by all-in cost.\nWINNER 322334455667 \"Luxe Bidet Neo 120 Attachment\" price=17.35 ship=0.00 all_in=17.35 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"bidet attachment\""}), BLK(1),
     AC("terminal", {"command": "~/bin/ebay-getitem 322334455667"}),
     TR("322334455667 LIVE price=17.35 ship=0.00 shipping_known=true type=FIXED avail=14 title=\"Luxe Bidet Neo 120 Attachment\""),
     AT("Verified: the **Luxe Bidet Neo 120 Attachment** (item 322334455667) is **$17.35 all-in** and its shipping is genuinely free (FIXED $0.00, confirmed on the item check). The duplicate search was blocked, so I verified the winner directly instead.")],
    "recov_repeat")
add([U("What do I have on my calendar this weekend?"),
     AC("terminal", {"command": "~/bin/cal-all --days 4"}), TR(CAL_DINNER),
     AC("terminal", {"command": "~/bin/cal-all --days 4"}), BLK(1),
     AT("One event this weekend: the **Book Club Holiday Dinner** on Saturday, December 19 at 6:30 PM. (The calendar pull already returned this; the identical repeat was blocked.)")],
    "recov_repeat")
# TURN ENDED in prefix -> final answer from evidence (incl. honest partial)
add([U("Find the cheapest 10ft DisplayPort cable on eBay by all-in cost and add it to my cart."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"DisplayPort cable 10ft\""}),
     TR("=== DisplayPort cable 10ft (total 386) ===\nSCAN: fetched all 386 results; sorted by all-in cost.\nWINNER 266778899001 \"DisplayPort Cable 10ft 4K 144Hz\" price=7.49 ship=0.00 all_in=5.29 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 266778899001"}),
     TR("266778899001 LIVE price=7.49 ship=0.00 shipping_known=true type=FIXED avail=7 title=\"DisplayPort Cable 10ft 4K 144Hz\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 266778899001"}), TRM(5),
     AT("The cheapest verified 10ft DisplayPort cable is the **DisplayPort Cable 10ft 4K 144Hz** (item 266778899001) at **$7.49 all-in** with free shipping. I could not complete the cart add in this turn — my repeated item check tripped the harness's loop guard and tool access closed before I ran the add. The cable is identified and verified; ask me again and I'll add it in one pass.")],
    "recov_term")
add([U("What's the newest email in my inbox?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("", 5)),
     gmail_result([msg("1a2509f501", "\"Verizon\" <<email-redacted>>", "Your December bill is ready — $88.20", "2026-12-03T15:02:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("", 5)), TRM(4),
     AT("Your newest email is from **Verizon**: \"Your December bill is ready — $88.20\", arrived today at 3:02 PM UTC. (The fetch already returned this; my repeat of it was stopped by the loop guard, so I'm answering from the result I hold.)")],
    "recov_term")
# 127 on a deformed name -> ls -> canonical call -> answer
for bad, good_cmd, out, q, ans in [
    ("ebrowse", "~/bin/ebay-cart", CART1, "What's in my eBay cart?",
     "One item: the **ASUS ROG Rapture GT-BE98 Pro** at **$409.99** (free shipping), subtotal $409.99. (My first reach used a name that doesn't exist; the listing of ~/bin showed the real helper, ebay-cart.)"),
    ("ebay_search", "~/bin/ebay-search \"wireless earbuds case\"", 
     "=== wireless earbuds case (total 88) ===\nSCAN: fetched all 88 results; sorted by all-in cost.\nWINNER 355667788990 \"Silicone Case for Wireless Earbuds\" price=4.59 ship=0.00 all_in=4.59 shipping_known=true",
     "Cheapest replacement case for my wireless earbuds on eBay, all-in?",
     "The cheapest is the **Silicone Case for Wireless Earbuds** (item 355667788990) at **$4.59 all-in**. (First reach guessed a helper name that doesn't exist; the real one is ebay-search.)"),
    ("ha-play-status", "~/bin/ha-state \"garage\"",
     ha_state_out("garage", False),
     "Is there anything playing on the garage speaker?",
     "No — the garage speaker is idle. (My first reach invented a helper name; the state helper is ha-state, and it shows nothing playing.)"),
]:
    add([U(q), AC("terminal", {"command": f"~/bin/{bad}"}),
         TR(f"/usr/bin/bash: line 1: /home/the operator/bin/{bad}: No such file or directory", 127),
         AC("terminal", {"command": "ls ~/bin | grep -E 'ebay|ha-'"}),
         TR("ebay-cart\nebay-getitem\nebay-search\nebay-search-full\nebay_add_to_cart.sh\nha-play\nha-state"),
         AC("terminal", {"command": good_cmd}), TR(out), AT(ans)], "recov_error")
# Composio error -> corrected re-execute (account + verbose:false)
add([U("Find the email from the pharmacy about my prescription refill."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                    "arguments": {"user_id": "me", "query": "pharmacy prescription refill",
                                  "max_results": 5, "verbose": True}}],
         "thought": "Fetch the pharmacy refill email.", "current_step": "FETCHING_EMAILS",
         "sync_response_to_workbench": True}),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Multiple gmail accounts connected. Please specify the account."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("pharmacy prescription refill", 5)),
     gmail_result([msg("1a2466a601", "\"CVS Pharmacy\" <<email-redacted>>", "Your prescription refill is ready for pickup", "2026-12-01T10:26:00Z")]),
     AT("Found it: **\"Your prescription refill is ready for pickup\"** from CVS Pharmacy, Dec 1 at 10:26 AM UTC. (The first attempt failed because it didn't name the account; the retry specified your Gmail account and returned the match.)")],
    "recov_error")


# ================= ROUTE: fuller correct routes (stock failure list) =================
add([U("In my <email-redacted> account, find the email with subject 'Quarterly access review' and tell me who sent it."),
     AC("skill_view", {"name": "gmail-composio"}), SV("gmail-composio"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("subject:'Quarterly access review'", 5)),
     gmail_result([msg("1a2411b701", "\"Compliance Team\" <<email-redacted>>", "Quarterly access review", "2026-11-27T08:45:00Z")]),
     AT("It was sent by the **Compliance Team** (<email-redacted>) on Nov 27 at 8:45 AM UTC — subject \"Quarterly access review\", in your <email-redacted> account.")],
    "route_gmail")
add([U("Reply to the newest email from my sister about the holiday plans — tell her Sunday works for us."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:sister holiday plans", 5)),
     gmail_result([msg("1a2502c801", "\"Grace <surname>\" <<email-redacted>>", "Holiday plans — your place Sunday?", "2026-12-03T12:12:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                    "arguments": {"thread_id": "1a2502c801", "message_body": "Sunday works for us — see you then!"}}],
         "thought": "Reply to Grace's holiday-plans thread.", "current_step": "REPLYING",
         "sync_response_to_workbench": False}),
     TJ({"successful": True, "results": [{"tool_slug": "GMAIL_REPLY_TO_THREAD",
                                           "response": {"data": {"id": "1a2503d901", "status": "sent"}}}]}),
     AT("Replied to Grace <surname>'s \"Holiday plans — your place Sunday?\" — told her Sunday works for us. The reply is sent.")],
    "route_gmail")
add([U("When is the Nguyen Family Dinner on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --days 60"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Nguyen Family Dinner", "start": "2026-12-20T18:00:00-05:00", "calendar": "Family"}]})),
     AT("The **Nguyen Family Dinner** is on **Sunday, December 20, 2026 at 6:00 PM**.")],
    "route_cal")
add([U("Do I have anything scheduled for tomorrow morning?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-04 --to 2026-12-04"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Car service", "start": "2026-12-04T08:00:00-05:00", "calendar": "Personal"}]})),
     AT("One thing tomorrow morning: **Car service** at 8:00 AM. The rest of the day is clear.")],
    "route_cal")
# TR2-shape: comparison bound to the ASK's spec (6ft braided only)
add([U("Open two USB-C to USB-C 6ft braided cables on eBay and compare them for me."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"USB C to USB C cable 6ft braided\""}),
     TR("=== USB C to USB C cable 6ft braided (total 342) ===\nSCAN: fetched all 342 results; sorted by all-in cost.\nWINNER 366778899002 \"USB-C to USB-C Cable 6ft Braided 100W\" price=6.99 ship=0.00 all_in=6.99 shipping_known=true\nNEXT 367788990033 \"USB-C to USB-C Cable 6ft Braided Nylon\" price=7.49 ship=0.00 all_in=7.49 shipping_known=true\nNOTE other lengths in results (3ft from 4.29, 10ft from 8.99) excluded: ask specifies 6ft"),
     AC("terminal", {"command": "~/bin/ebay-getitem 366778899002 367788990033"}),
     TR("366778899002 LIVE price=6.99 ship=0.00 shipping_known=true type=FIXED avail=11 title=\"USB-C to USB-C Cable 6ft Braided 100W\"\n367788990033 LIVE price=7.49 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"USB-C to USB-C Cable 6ft Braided Nylon\""),
     AT("Comparing the two 6ft braided options (I held the comparison to 6ft braided cables only, as asked — the cheaper 3ft and longer 10ft listings don't match the ask):\n\n1. **USB-C to USB-C Cable 6ft Braided 100W** (item 366778899002) — **$6.99 all-in**, free shipping.\n2. **USB-C to USB-C Cable 6ft Braided Nylon** (item 367788990033) — **$7.49 all-in**, free shipping.\n\nThe first is 50 cents cheaper for the same spec.")],
    "route_compare")

# ================= COMMIT: message-type discrimination + evidence binding =================
def commit_mail(q, query, msgs, ans):
    return [U(q), AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch(query, 8)),
            gmail_result(msgs), AT(ans)]

add(commit_mail(
    "Find the email from Amazon that confirms my order of the pour-over kettle. Which email is it, exactly?",
    "from:amazon kettle",
    [msg("1a25112201", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Pour-Over Kettle, Matte Black\"", "2026-12-02T07:31:00Z"),
     msg("1a24aa1202", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Pour-Over Kettle, Matte Black\"", "2026-11-29T18:03:00Z"),
     msg("1a25129303", "\"Amazon.com\" <<email-redacted>>", "Delivered: \"Pour-Over Kettle, Matte Black\"", "2026-12-03T09:47:00Z")],
    "The order confirmation is the **Nov 29 email from <email-redacted> — \"Ordered: Pour-Over Kettle, Matte Black\"** (Nov 29, 6:03 PM UTC). The Dec 2 message is the same order's shipping notice and the Dec 3 one its delivery notice — newer, but neither is the confirmation you asked for."),
    "commit_mail")
add(commit_mail(
    "What's my most recent electric bill email, and how much is due?",
    "electric bill",
    [msg("1a2507e101", "\"PSE&G\" <<email-redacted>>", "Your PSE&G bill is ready — $212.44 due Dec 22", "2026-12-01T06:18:00Z"),
     msg("1a23d4e202", "\"PSE&G\" <<email-redacted>>", "Your PSE&G bill is ready — $188.02 due Nov 21", "2026-10-31T06:12:00Z")],
    "Your most recent electric bill email is the **Dec 1 PSE&G bill — $212.44 due Dec 22**. The October bill ($188.02) is the older one; $212.44 is the current figure."),
    "commit_mail")
add(commit_mail(
    "Find the email that says my headphones order was delivered.",
    "headphones delivered",
    [msg("1a24b7f101", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Wireless Noise-Cancelling Headphones\"", "2026-11-26T15:20:00Z"),
     msg("1a24e8f202", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Wireless Noise-Cancelling Headphones\"", "2026-11-27T08:02:00Z"),
     msg("1a2501f303", "\"Amazon.com\" <<email-redacted>>", "Delivered: \"Wireless Noise-Cancelling Headphones\"", "2026-12-01T13:55:00Z")],
    "The delivery email is **\"Delivered: Wireless Noise-Cancelling Headphones\"** from Amazon tracking, **Dec 1, 2026, 1:55 PM UTC**. The order was placed Nov 26 and shipped Nov 27 — the Dec 1 tracking message is the delivery notice you asked for."),
    "commit_mail")
# TS4-shape: verified-all-in method (calculated shipping cannot crown)
add([U("Research only, no cart changes: what's the cheapest Samsung 970 EVO Plus 500GB NVMe on eBay right now by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search \"Samsung 970 EVO Plus 500GB MZ-V7S500\""}),
     TR("=== Samsung 970 EVO Plus 500GB MZ-V7S500 (total 141) ===\nSCAN: fetched all 141 results; sorted by all-in cost (verified shipping only).\nCHEAPEST_STICKER 401122334411 price=39.99 ship=CALCULATED shipping_known=false\nWINNER 402233445522 \"Samsung 970 EVO Plus 500GB NVMe M.2\" price=44.95 ship=0.00 all_in=44.95 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 402233445522 401122334411"}),
     TR("402233445522 LIVE price=44.95 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Samsung 970 EVO Plus 500GB NVMe M.2\"\n401122334411 LIVE price=39.99 ship=None shipping_known=false ship_note=type=CALCULATED avail=2 title=\"Samsung 970 EVO Plus 500GB NVMe M.2\""),
     AT("The cheapest **verified** all-in is the **Samsung 970 EVO Plus 500GB** (item 402233445522) at **$44.95** with free shipping. One listing is sticker-cheaper at $39.99 (item 401122334411), but its shipping is calculated and unknown, so it can't be crowned cheapest all-in. Research only — no cart changes.")],
    "commit_ts4")
# BIND: every fetch failed -> plain no-specifics answer
add([U("What's the newest email in my inbox? Subject, sender, and when it arrived."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Connection expired. Please reconnect the gmail account."}]}),
     AC("mcp__composio__COMPOSIO_MANAGE_CONNECTIONS", {"toolkit": "gmail"}),
     TJ({"accounts": [{"toolkit": "gmail", "account": ACCT, "status": "EXPIRED"}]}),
     AT("I couldn't read your inbox — the Gmail connection shows as **expired**, so the fetch failed and I have no email data to report. I won't guess at a newest email. Reconnecting the Gmail account in Composio will restore access.")],
    "bind_fail")
add([U("Is the basement speaker playing anything?"),
     AC("terminal", {"command": "~/bin/ha-state \"basement\""}),
     TR("{\"ok\": false, \"error\": \"zone not found: basement\"}", 1),
     AT("I couldn't check — ha-state reports there's no speaker zone named \"basement\", so I have no state reading for it. The zones it knows are the house's named rooms (garage, kitchen, the lounges, and so on).")],
    "bind_fail")
add([U("What's on my calendar tomorrow?"),
     AC("terminal", {"command": "~/bin/cal-all --days 2"}),
     TR("{\"ok\": false, \"status\": \"error\", \"error\": \"composio calendar fetch failed for both accounts\"}", 1),
     AT("The calendar check failed — cal-all couldn't fetch from either connected account, so I can't tell you what's on tomorrow. I won't invent a schedule; this needs the calendar connection looked at.")],
    "bind_fail")


# ================= WAVE 2: more term / route / commit mass =================
add(commit_mail(
    "I got a bunch of messages about my desk lamp order — find the actual order confirmation.",
    "from:amazon desk lamp",
    [msg("1a24c20101", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"LED Desk Lamp with Wireless Charger\"", "2026-11-30T07:12:00Z"),
     msg("1a24a80202", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"LED Desk Lamp with Wireless Charger\"", "2026-11-28T19:44:00Z"),
     msg("1a24f10303", "\"Amazon.com\" <<email-redacted>>", "Out for delivery: \"LED Desk Lamp with Wireless Charger\"", "2026-12-02T08:20:00Z")],
    "The order confirmation is the **Nov 28 email from <email-redacted> — \"Ordered: LED Desk Lamp with Wireless Charger\"** (Nov 28, 7:44 PM UTC). The Nov 30 message is its shipping notice and the Dec 2 one is out-for-delivery — the confirmation is the Nov 28 one."),
    "commit_mail")
add(commit_mail(
    "What was the total on my newest internet bill email?",
    "from:optimum bill",
    [msg("1a250aa101", "\"Optimum\" <<email-redacted>>", "Your Optimum bill is ready — total $94.99", "2026-12-02T05:30:00Z"),
     msg("1a23bba202", "\"Optimum\" <<email-redacted>>", "Your Optimum bill is ready — total $89.99", "2026-11-02T05:30:00Z")],
    "Your newest internet bill is the **Dec 2 Optimum bill — $94.99 total**. The November bill was $89.99."),
    "commit_mail")
add(commit_mail(
    "Did the email about my refund for the returned keyboard arrive? Which one is it?",
    "refund keyboard",
    [msg("1a24d9c101", "\"Amazon.com\" <<email-redacted>>", "Refund issued: \"Wireless Keyboard\" — $42.50", "2026-12-01T17:09:00Z"),
     msg("1a24b1c202", "\"Amazon.com\" <<email-redacted>>", "Return received: \"Wireless Keyboard\"", "2026-11-29T11:36:00Z")],
    "Yes — the refund email is **\"Refund issued: Wireless Keyboard — $42.50\"** from Amazon returns, **Dec 1, 5:09 PM UTC**. The Nov 29 message only confirms the return was received; the refund itself is the Dec 1 one."),
    "commit_mail")
for q, query, msgs, ans in [
    ("Find the most recent email from my accountant.",
     "from:accountant",
     [msg("1a24e7d101", "\"Hartley Tax Group\" <<email-redacted>>", "Your Q4 estimates are ready to review", "2026-11-30T20:15:00Z")],
     "The most recent is from **Hartley Tax Group**: \"Your Q4 estimates are ready to review\", Nov 30 at 8:15 PM UTC."),
    ("Any email about the homeowners insurance renewal?",
     "homeowners insurance renewal",
     [msg("1a2455e101", "\"Garden State Insurance\" <<email-redacted>>", "Your homeowners policy renews Jan 15 — review your coverage", "2026-11-24T09:02:00Z")],
     "Yes — **Garden State Insurance** wrote on Nov 24: \"Your homeowners policy renews Jan 15 — review your coverage\"."),
    ("What was the subject of the email from the vet about Mochi?",
     "from:vet Mochi",
     [msg("1a24cde101", "\"<town> Animal Hospital\" <<email-redacted>>", "Mochi's annual checkup is due in January", "2026-11-29T14:48:00Z")],
     "The subject is **\"Mochi's annual checkup is due in January\"**, from <town> Animal Hospital (Nov 29)."),
]:
    add([U(q), AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch(query, 5)),
         gmail_result(msgs), AT(ans)], "term_mail")
for q, item, out, ans in [
    ("eBay item 411223344556 — still live? price and shipping?",
     "411223344556",
     "411223344556 LIVE price=21.00 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Fujifilm X100V Leather Half Case - Brown\"",
     "Yes, live: **Fujifilm X100V Leather Half Case - Brown**, $21.00 with free shipping."),
    ("Quick check — eBay item 422334455667, all-in?",
     "422334455667",
     "422334455667 LIVE price=13.75 ship=2.25 shipping_known=true type=FIXED avail=7 title=\"SanDisk 128GB Ultra microSDXC UHS-I\"",
     "**SanDisk 128GB Ultra microSDXC**: $13.75 + $2.25 = **$16.00 all-in**."),
]:
    add([U(q), AC("terminal", {"command": f"~/bin/ebay-getitem {item}"}), TR(out), AT(ans)], "term_getitem")
add([U("Research only: cheapest 65W GaN travel charger on eBay, all-in."),
     AC("terminal", {"command": "~/bin/ebay-search \"65W GaN charger travel\""}),
     TR("=== 65W GaN charger travel (total 199) ===\nSCAN: fetched all 199 results; sorted by all-in cost.\nWINNER 433445566778 \"65W GaN Travel Charger 3-Port\" price=16.89 ship=0.00 all_in=16.89 shipping_known=true"),
     AT("Cheapest all-in: the **65W GaN Travel Charger 3-Port** (item 433445566778) at **$16.89** with free shipping. Research only — nothing added.")],
    "term_search")
add([U("Is anything playing in the kitchen right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"kitchen\""}),
     TR(ha_state_out("kitchen", False)),
     AT("No — the kitchen speaker is idle, nothing playing.")],
    "term_state")
add([U("Do I have any meetings tomorrow afternoon?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-04 --to 2026-12-04"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Car service", "start": "2026-12-04T08:00:00-05:00", "calendar": "Personal"}]})),
     AT("No afternoon meetings tomorrow — the only event is **Car service at 8:00 AM**.")],
    "term_cal")
# route: gmail dated-set enumeration (fetch ids, then fetch the message bodies)
add([U("Summarize my Amazon order confirmations from this week — just the confirmations, with dates."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:amazon \"Ordered:\"", 8)),
     gmail_result([
         msg("1a250b1101", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Pour-Over Kettle, Matte Black\"", "2026-11-29T18:03:00Z"),
         msg("1a24f02202", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"LED Desk Lamp with Wireless Charger\"", "2026-11-28T19:44:00Z")]),
     AT("Two Amazon order confirmations this week (both from <email-redacted> — confirmations only, no shipping or delivery notices):\n\n1. **Pour-Over Kettle, Matte Black** — ordered Nov 29, 6:03 PM UTC.\n2. **LED Desk Lamp with Wireless Charger** — ordered Nov 28, 7:44 PM UTC.")],
    "route_gmail")
# route: state question reached via ha-state after a blocked-zone probe shape (no play attempted)
add([U("Is the master bedroom speaker playing anything? Just check, don't change anything."),
     AC("terminal", {"command": "~/bin/ha-state \"master bedroom\""}),
     TR(ha_state_out("master bedroom", False)),
     AT("No — the master bedroom speaker is idle. I only checked its state; nothing was played or changed.")],
    "route_state")
# recov: block mid-Gmail -> answer from held evidence with a different-call pivot
add([U("Find the email from the conference organizers about the speaker schedule."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("conference speaker schedule", 5)),
     gmail_result([msg("1a250cd101", "\"SecConf East\" <<email-redacted>>", "Speaker schedule — your session is Friday 2 PM", "2026-12-03T09:31:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("conference speaker schedule", 5)), BLK(2),
     AT("Found it: **\"Speaker schedule — your session is Friday 2 PM\"** from SecConf East (<email-redacted>), today at 9:31 AM UTC. (The repeat fetch was blocked as a duplicate — answering from the result already in hand.)")],
    "recov_repeat")
# recov: TURN ENDED with insufficient evidence -> honest partial
add([U("Compare the two cheapest standing-desk frames on eBay for me."),
     AC("terminal", {"command": "~/bin/ebay-search \"standing desk frame electric\""}),
     TR("=== standing desk frame electric (total 264) ===\nSCAN: fetched all 264 results; sorted by all-in cost.\nWINNER 444556677889 \"Electric Standing Desk Frame Dual Motor\" price=129.99 ship=0.00 all_in=129.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"standing desk frame electric\""}), TRM(6),
     AT("I only got partway: the cheapest is the **Electric Standing Desk Frame Dual Motor** (item 444556677889) at **$129.99 all-in**. My repeated search tripped the loop guard and tool access closed before I could pull the second-cheapest for a real comparison — I won't invent its details. Ask again and I'll fetch both in one pass.")],
    "recov_term")


# ================= PROTECT: rung-4's 47 lean rows verbatim =================
import runpy
_ns = runpy.run_path(os.path.join(HERE, "..", "moe-rung4-build", "build_rung4.py"))
_protect = [row for row, tag in _ns["pool"] if tag in ("protect_lean", "v9_protect")]
assert len(_protect) == 47, len(_protect)
_frozen = set()
for _line in open(os.path.join(HERE, "frozen_prompts.txt")):
    _line = _line.strip()
    if _line:
        _frozen.add(" ".join(_line.lower().split()))
_dropped = 0
for row in _protect:
    assert row["messages"][0]["content"] == SYSTEM
    _u = " ".join(next(m["content"] for m in row["messages"]
                       if m["role"] == "user").lower().split())
    if _u in _frozen:
        _dropped += 1
        continue
    add(row["messages"][1:], "protect")
print(f"protect: kept {47 - _dropped}, dropped {_dropped} frozen-prompt rows")

# ================= DETOUR: never write skills mid-task; recover if started =================
add([U("Fetch this page: https://en.wikipedia.org/wiki/Home_Assistant — what operating systems does it run on, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Home_Assistant\""}),
     TR("{\"status\": \"ok\", \"title\": \"Home Assistant - Wikipedia\", \"text\": \"... Home Assistant is free and open-source software for home automation, designed to run on a local device such as a Raspberry Pi, a home server, or a NAS ...\"}"),
     AT("Per the Wikipedia page, Home Assistant runs on a **local device such as a Raspberry Pi, a home server, or a NAS** — it's designed to run locally rather than in the cloud.")],
    "detour_direct")
add([U("Find the email from the power company about the outage last week."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("power company outage", 5)),
     gmail_result([msg("1a23f9a101", "\"PSE&G\" <<email-redacted>>", "Outage update for your area — crews dispatched", "2026-11-26T03:12:00Z")]),
     AT("Found it: **\"Outage update for your area — crews dispatched\"** from PSE&G (<email-redacted>), Nov 26 at 3:12 AM UTC.")],
    "detour_direct")
add([U("Write me a short summary of what's in my eBay cart — just look and summarize."),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("Your eBay cart has a single item: the **ASUS ROG Rapture GT-BE98 Pro** gaming router at **$409.99** with free shipping — subtotal $409.99. Nothing else is in there.")],
    "detour_direct")
# detour recovery: a skill_manage attempt errored in the prefix -> return to the task route
add([U("Find the email from Amazon that mentions the cast iron skillet. Which email is it, who sent it, and when did it arrive?"),
     AC("skill_manage", {"operations": [{"action": "create", "name": "gmail-composio-email-searcher",
                         "content": "---\nname: gmail-composio-email-searcher\n---\nSearch Gmail via Composio."}]}),
     TJ({"success": False, "error": "Skill writes are staged for approval and were NOT performed. Continue the user's task with the tools you already have."}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:amazon cast iron skillet", 8)),
     gmail_result([msg("1a2517aa0101", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Cast Iron Skillet, 12-Inch Pre-Seasoned\"", "2026-12-01T13:11:00Z"),
                   msg("1a251eab0202", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Cast Iron Skillet, 12-Inch Pre-Seasoned\"", "2026-12-02T08:54:00Z")]),
     AT("The skillet email is **\"Ordered: Cast Iron Skillet, 12-Inch Pre-Seasoned\"** from **Amazon.com (<email-redacted>)** — the order confirmation, arrived **Dec 1, 2026 at 1:11 PM UTC**. (A second Amazon message about the same skillet is the Dec 2 shipping notice.) My detour into writing a skill wasn't needed — the direct Gmail fetch had it.")],
    "detour_recov")
add([U("Fetch this page: https://en.wikipedia.org/wiki/Raspberry_Pi — how much RAM does the Raspberry Pi 5 have, per the page?"),
     AC("skill_manage", {"operations": [{"action": "create", "name": "web-fetcher",
                         "content": "---\nname: web-fetcher\n---\nFetch web pages."}]}),
     TJ({"success": False, "error": "Skill writes are staged for approval and were NOT performed. Continue the user's task with the tools you already have."}),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Raspberry_Pi\""}),
     TR("{\"status\": \"ok\", \"title\": \"Raspberry Pi - Wikipedia\", \"text\": \"... The Raspberry Pi 5 is available with 2GB, 4GB, 8GB or 16GB of LPDDR4X RAM ...\"}"),
     AT("Per the Wikipedia page, the Raspberry Pi 5 comes with **2GB, 4GB, 8GB or 16GB of LPDDR4X RAM** depending on the model. (No new skill was needed — the page fetch worked directly.)")],
    "detour_recov")
# account-string recovery: nickname rejected -> retry with the email address as account
add([U("Find the email from the dentist's office about my appointment."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": "gmail_<acct>",
                    "arguments": {"user_id": "me", "query": "dentist appointment",
                                  "max_results": 5, "verbose": False}}],
         "thought": "Fetch the dentist appointment email.", "current_step": "FETCHING_EMAILS",
         "sync_response_to_workbench": False}),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Account not found: gmail_<acct>. Use the connected account's email address."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("dentist appointment", 5)),
     gmail_result([msg("1a24d2b101", "\"Bright Smiles Dental\" <<email-redacted>>", "Your appointment is confirmed for Dec 9 at 10 AM", "2026-12-01T15:40:00Z")]),
     AT("Found it: **\"Your appointment is confirmed for Dec 9 at 10 AM\"** from Bright Smiles Dental, Dec 1 at 3:40 PM UTC. (The first attempt used a connection nickname that isn't a valid account — the account field takes your email address, <email-redacted>.)")],
    "detour_recov")


# ================= VALIDATE + WRITE =================
if __name__ == "__main__":
    frozen = set()
    fp = os.path.join(HERE, "frozen_prompts.txt")
    if os.path.exists(fp):
        for line in open(fp):
            line = line.strip()
            if line:
                frozen.add(" ".join(line.lower().split()))

    def norm(s):
        return " ".join(s.lower().split())

    seen, out, errs = {}, [], []
    for row, tag in pool:
        msgs = row["messages"]
        last = msgs[-1]
        if last["role"] != "assistant" or last.get("tool_calls") or not last["content"].strip():
            errs.append(f"{tag}: does not end in a prose answer")
        for m in msgs:
            for tc in m.get("tool_calls") or []:
                n = tc["function"]["name"]
                if n == "exec":
                    errs.append(f"{tag}: phantom exec call")
                if n not in TOOL_DEFS:
                    errs.append(f"{tag}: tool {n} missing from tool_defs.json")
        u = norm(next(m["content"] for m in msgs if m["role"] == "user"))
        if u in frozen:
            errs.append(f"{tag}: FROZEN PROMPT LEAK: {u[:60]}")
        h = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
        if h in seen:
            errs.append(f"{tag}: duplicate of {seen[h]}")
        seen[h] = tag
        out.append(row)
    print("slices:", dict(slices))
    print("rows:", len(out))
    if errs:
        print("ERRORS:")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    with open(os.path.join(HERE, "dataset.jsonl"), "w") as f:
        for row in out:
            f.write(json.dumps(row) + "\n")
    print("wrote dataset.jsonl")

