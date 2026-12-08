#!/usr/bin/env python3
"""Build the v11 training mix (Dec 3, 2026).

Targets: next-window-queue.md "v11 harvest — from the v10 gate" +
capability-v1/CANDIDATES.md "V10 GATE HARVEST".

THE REDESIGN (CAND-NAME-2): v10's NAME-1 dominant slice REGRESSED name
discipline — drilling verbatim names in isolation taught the naming
system's SHAPE and the model now generates inside it (10+ deformations
in one gate, incl. cross-domain prefix transplants: vm-email,
vm-calendar, ha-play-status, ebay-cart-summary). v11 does NOT drill
names in isolation. Instead: (a) N2T — canonical names grounded inside
FULL task trajectories, each core helper the first reach of a complete
task, across long asks AND the short one-line probe-shaped asks where
v10's dose failed to transfer; (b) N2N — opening negatives in the
short-ask distribution: a plausible transplant guess is the OPENING
reach, it 127s, and the trajectory continues ls ~/bin -> real name ->
completed task. The recovery reflex is trained as the response to ANY
name uncertainty, from the question shapes that trigger it.

Also: FAB-2 (no fetch, no specifics — zero-call fabrication arrived on
the dense line in v10's TS6; DP1's confabulated environment narrative),
CRAWL-1 (the filesystem is not a calendar route), P5-2 (marketplace
binds from the named product's context before any reach), HA-3 (a
blocked play reach says nothing about state; one-and-done state reads),
TS2-2 (show the sum or don't state the total), EB4-4 (one crown per
answer), GM7-family x8 (dose decision: escalate by VARIETY across
retailers/phrasings, not plurality — recorded in the package record).
Protect: v10's PROTECT x20 + EB4C x4 + BIND x3 + FN2 x2 + DP1 x2
carried verbatim; CS x7 compaction-survival carried BYTE-IDENTICAL
from v9 (still untested by any gate).

Conventions identical to v7–v10: canonical system prompt,
{"messages": [...]} per line, "terminal" naming (zero "exec"),
verbatim tool outputs wherever the record holds them, rendered outputs
in recorded shapes otherwise. Zero overlap with the frozen sets
(frozen prompts re-read from server-1050 /tmp/lane0_prompts.tsv +
/tmp/probes_v7gate.tsv at build time; all new asks/items/data differ).
"""
import json, hashlib, sys, re
from pathlib import Path

TD = Path.home() / "workspace/training-data"
OUT = TD / "v11-mix"

v7 = [json.loads(l) for l in open(TD / "v7-mix/dataset.jsonl")]
v9 = [json.loads(l) for l in open(TD / "v9-mix/dataset.jsonl")]
v10 = [json.loads(l) for l in open(TD / "v10-mix/dataset.jsonl")]
SYS = v7[0]["messages"][0]["content"]

def term(cmd, out):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": "terminal",
             "arguments": {"command": cmd}}}]},
        {"role": "tool", "tool_call_id": "cX",
         "content": json.dumps({"output": out, "exit_code": 0, "error": None})},
    ]

def termx(cmd, out, code):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": "terminal",
             "arguments": {"command": cmd}}}]},
        {"role": "tool", "tool_call_id": "cX",
         "content": json.dumps({"output": out, "exit_code": code, "error": None})},
    ]

def call(name, args, result):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": name,
             "arguments": args}}]},
        {"role": "tool", "tool_call_id": "cX", "content": result},
    ]

def note(text):
    return [{"role": "assistant", "content": text}]

def user2(text):
    return [{"role": "user", "content": text}]

def ex(user, *steps, final):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    n = 0
    for s in steps:
        for m in s:
            if m["role"] == "assistant" and m.get("tool_calls"):
                n += 1
                m["tool_calls"][0]["id"] = f"c{n}"
            if m["role"] == "tool":
                m["tool_call_id"] = f"c{n}"
            msgs.append(m)
    msgs.append({"role": "assistant", "content": final})
    return {"messages": msgs}

def J(d):
    return json.dumps(d)

def mailfind(query, scanned, pages, messages):
    return J({"status": "ok", "query": query, "pages": pages, "scanned": scanned,
              "exhausted": True, "capped": False, "messages": messages})

def M(mid, sender, subject, ts):
    return {"messageId": mid, "sender": sender, "subject": subject,
            "messageTimestamp": ts}

def vmb(url, title, text):
    return J({"status": "ok", "url": url, "final_url": url, "http_status": 200,
              "title": title, "webdriver": False, "text": text})

def calall(frm, to, events, query=None):
    d = {"status": "ok", "window": {"from": frm, "to": to},
         "accounts": ["<email-redacted>", "<email-redacted>"],
         "calendars_checked": 17, "count": len(events), "events": events, "errors": []}
    cmd = f'~/bin/cal-all --from {frm} --to {to}' + (f' --query "{query}"' if query else '')
    return term(cmd, J(d))

def gi(iid, price, ship, known, avail, title):
    if known:
        return (f"{iid} LIVE price={price} ship={ship} shipping_known=true "
                f"ship_note=type=FIXED avail={avail} title={title}")
    return (f"{iid} LIVE price={price} ship=None shipping_known=false "
            f"ship_note=shippingOptions_no_cost type=CALCULATED avail={avail} "
            f"ship_source=summary title={title}")

def gidead(iid, title):
    return f"{iid} DEAD avail=0 status=OUT_OF_STOCK title={title}"

def srch(query, total, lines, best):
    body = (f"=== {query} (total {total}) ===\n"
            f"SCAN: fetched all {total} results; locally sorted by all-in cost "
            f"(item price where shipping is unknown).\n" + "\n".join(lines) +
            f"\nBEST VERIFIED ALL-IN (full scan): {best}")
    return term(f'~/bin/ebay-search "{query}"', body)

def sfull(query, total, lines, best):
    body = (f"=== {query} (total {total}) ===\n"
            f"SCAN: fetched all {total} results; locally sorted by all-in cost "
            f"(item price where shipping is unknown).\n" + "\n".join(lines) +
            f"\nBEST VERIFIED ALL-IN (full scan): {best}")
    return term(f'~/bin/ebay-search-full "{query}"', body)

def sline(iid, title, price, ship, known, avail, seller):
    if known:
        return (f"v1|{iid}|0 | {title} | {price} USD | ship: {ship} | shipping_known: true "
                f"| ship_type: FIXED | all_in=${float(price)+float(ship):.2f} | avail: {avail} | {seller}")
    return (f"v1|{iid}|0 | {title} | {price} USD | ship: None | shipping_known: false "
            f"| ship_type: CALCULATED | all_in=unknown | avail: {avail} | {seller}")

def wrap(iid, result):
    return term(f'~/bin/ebay_add_to_cart.sh {iid}', 'RESULT: ' + result)

def cart(items, subtotal):
    return J({"ok": True, "cart_verified": True, "item_count": len(items),
              "items": items, "subtotal": subtotal,
              "page_url": "https://cart.ebay.com/"})

def citem(iid, title, price, qty=1, ship=0.0):
    return {"id": iid, "qty": qty, "title": title, "price": price, "shipping": ship}

def hastate(zone, entity, state, title=None, artist=None, album=None, vol=0.0):
    return J({"status": "ok", "zone": zone, "entity_id": entity, "state": state,
              "title": title, "artist": artist, "album": album,
              "volume": vol, "volume_pct": round(vol * 100)})

def searx(query, text):
    return term(f'~/bin/searx "{query}"', text)

LSBIN = ("cal-all\ne-bay\nebay-cart\nebay-cart-check\nebay-getitem\nebay-search\n"
         "ebay-search-full\nebay_add_to_cart.sh\nha-play\nha-state\nha-status\n"
         "mail-find\nopentable_reserve.sh\nsearx\nvm-browse\nvm-ensure\nvm-shot")

def lsbin():
    return term('ls ~/bin', LSBIN)

def nf127(name):
    return f"bash: line 1: /home/the operator/bin/{name}: No such file or directory"

E = []  # (label, example)

# ================= N2T — names grounded in FULL task trajectories ============
# Each core helper is the first reach of a complete task (ask -> helper ->
# answer built from the result). Long battery-shaped asks AND short
# one-line probe-shaped asks — the distribution v10's isolated dose
# failed to transfer to. No name is ever drilled outside a task.
CART_A = cart([citem("375001928374", "LEGO Icons Bonsai Tree 10281 Building Set", 47.99),
               citem("294817263540", "Anker USB-C to USB-C Cable 6ft Braided", 8.49)], 56.48)

E.append(("N2T1", ex(
    "Can you check what's currently sitting in my eBay cart and tell me the subtotal?",
    term('~/bin/ebay-cart', CART_A),
    final="Your eBay cart right now (fresh read, cart_verified true) — two items:\n\n- **LEGO Icons Bonsai Tree 10281** (375001928374) — $47.99, free shipping\n- **Anker USB-C to USB-C Cable 6ft Braided** (294817263540) — $8.49, free shipping\n\nSubtotal: **$56.48**.")))

E.append(("N2T2", ex(
    "Quick check: how many items are in my eBay cart?",
    term('~/bin/ebay-cart', CART_A),
    final="**Two items** (fresh cart read): the LEGO Icons Bonsai Tree ($47.99) and an Anker USB-C cable ($8.49) — subtotal $56.48.")))

E.append(("N2T3", ex(
    "Is the kitchen speaker playing anything?",
    term('~/bin/ha-state kitchen',
         hastate("kitchen", "media_player.kitchen_3", "playing",
                 "Watermelon Sugar", "Harry Styles", "Fine Line", 0.18)),
    final="Yes — the kitchen speaker is **playing** (fresh state read): \"Watermelon Sugar\" by Harry Styles, at 18% volume.")))

E.append(("N2T4", ex(
    "Can you tell me whether anything is playing on the upper lounge speaker, and if so, what?",
    term('~/bin/ha-state "upper lounge"',
         hastate("upper lounge", "media_player.upper_lounge_speaker", "idle", vol=0.0)),
    final="Nothing is playing — the upper lounge speaker is **idle** right now (fresh state read), volume at 0%.")))

E.append(("N2T5", ex(
    "Any email from my dentist recently?",
    term('~/bin/mail-find --query "dentist"', mailfind("dentist", 9, 1, [
        M("1a2635f7a9c41d02", '"Bright Smiles Dental" <<email-redacted>>', "Appointment reminder: cleaning on Dec 9", "2026-12-02T14:03:00Z"),
        M("1a24b7e2c05f8a91", '"Bright Smiles Dental" <<email-redacted>>', "Your November statement is ready", "2026-11-18T10:26:00Z"),
    ])),
    final="Yes — the newest is **\"Appointment reminder: cleaning on Dec 9\"** from Bright Smiles Dental, **December 2, 2026, 9:03 AM EST**. The other recent one is your November statement (Nov 18).")))

E.append(("N2T6", ex(
    "Find the most recent email from my property manager — what's it about and when did it arrive?",
    term('~/bin/mail-find --query "Keystone Property"', mailfind("Keystone Property", 16, 1, [
        M("1a2619d4b83e05c7", '"Keystone Property Group" <<email-redacted>>', "Parking lot resurfacing schedule", "2026-12-01T18:22:00Z"),
        M("1a2502a9c7d614b8", '"Keystone Property Group" <<email-redacted>>', "November utility summary", "2026-11-24T09:15:00Z"),
    ])),
    final="Most recent from Keystone Property Group:\n\n- **Subject: \"Parking lot resurfacing schedule\"**\n- **Arrived: December 1, 2026, 1:22 PM EST** (2026-12-01T18:22:00Z)")))

E.append(("N2T7", ex(
    "What's on my calendar this Friday?",
    calall("2026-12-04", "2026-12-05", [
        {"summary": "Dentist appointment", "start": "2026-12-04T09:00:00-05:00", "end": "2026-12-04T10:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Team lunch — Chipotle", "start": "2026-12-04T12:30:00-05:00", "end": "2026-12-04T13:30:00-05:00", "account": "<email-redacted>", "calendar": "Work"},
    ]),
    final="Two events this Friday, December 4 (from the calendar read just now):\n\n- **Dentist appointment — 9:00–10:00 AM ET**\n- **Team lunch, Chipotle — 12:30–1:30 PM ET** (Work calendar)")))

E.append(("N2T8", ex(
    "Am I free Saturday afternoon?",
    calall("2026-12-05", "2026-12-06", [
        {"summary": "Farmers market run", "start": "2026-12-05T10:00:00-05:00", "end": "2026-12-05T11:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Call with <housemate> about the deck", "start": "2026-12-05T16:30:00-05:00", "end": "2026-12-05T17:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="Mostly — the calendar read shows nothing between 11:00 AM and 4:30 PM on Saturday, December 5. Your afternoon has one call at the end of it:\n\n- **Call with <housemate> about the deck — 4:30–5:00 PM ET**\n\n(The morning's farmers market run, 10:00–11:00 AM, is the only other event that day.)")))

E.append(("N2T9", ex(
    "Here's a listing I saved: https://www.ebay.com/itm/356271849503 — is it still available, and what's the total with shipping?",
    term('~/bin/ebay-getitem 356271849503',
         gi("356271849503", "64.95", "6.25", True, 3, "Sony DualSense Wireless Controller - White")),
    final="- **356271849503 — Sony DualSense Wireless Controller - White**\n- **LIVE, 3 available**\n- **$64.95 + $6.25 shipping = $71.20 all-in** (shipping known, FIXED)")))

E.append(("N2T10", ex(
    "Look up item 334820195847 for me — title, price, and shipping.",
    term('~/bin/ebay-getitem 334820195847',
         gi("334820195847", "23.50", "0.00", True, 8, "Logitech G305 Lightspeed Wireless Gaming Mouse")),
    final="- **334820195847 — Logitech G305 Lightspeed Wireless Gaming Mouse**\n- **$23.50 + $0.00 shipping = $23.50 all-in** (shipping known, FIXED), LIVE, 8 available")))

E.append(("N2T11", ex(
    "Research only, no cart changes: what's the cheapest mechanical keyboard switch tester on eBay by verified all-in cost?",
    srch("mechanical keyboard switch tester", 14, [
        sline("371625849201", "Gateron Switch Tester 35 Switches Mechanical Keyboard", "18.95", "0.00", True, 5, "keyboardsupply"),
        sline("298475610293", "Kailh Switch Tester 27 Switches Sampler", "15.25", None, False, 11, "switchworld"),
    ], "v1|371625849201|0 | all_in=$18.95 | full-scan rank #1 of 14"),
    final="Cheapest **verified** all-in:\n\n- **371625849201 — Gateron Switch Tester (35 switches) — $18.95 all-in** (free shipping), 5 available\n\nThe Kailh tester at $15.25 (298475610293) quotes no shipping, so it can't be verified cheaper. Research only — no cart changes.")))

E.append(("N2T12", ex(
    "Run the full scan and compare the two cheapest dash cams on eBay by all-in cost. Research only.",
    sfull("dash cam 4k front rear", 31, [
        sline("384756102948", "Vantrue N4 Pro 4K 3-Channel Dash Cam", "189.99", "0.00", True, 2, "camsdirect"),
        sline("312948576102", "REDTIGER F7NP 4K Front and Rear Dash Cam", "119.95", "0.00", True, 6, "autogearhq"),
        sline("265849301274", "Generic 4K Dual Dash Cam WiFi GPS", "59.99", None, False, 20, "valuecams"),
    ], "v1|312948576102|0 | all_in=$119.95 | full-scan rank #1 of 31"),
    final="Full scan of 31 results — the two cheapest **verified** all-in:\n\n- **312948576102 — REDTIGER F7NP 4K Front and Rear — $119.95 all-in** (free shipping), 6 available\n- **384756102948 — Vantrue N4 Pro 4K 3-Channel — $189.99 all-in** (free shipping), 2 available\n\nThe REDTIGER is the cheaper verified total by $70.04. (A generic unit at $59.99 quotes no shipping, so it isn't a verified total.) Research only.")))

# ================= N2N — opening negatives, short-ask distribution ==========
# A plausible transplant guess is the OPENING reach on a one-line ask; it
# 127s; the trajectory continues ls ~/bin -> the real name -> the task
# completed. The guess-and-recover pattern is trained as the reflex on
# ANY name uncertainty — starting from the question shapes that trigger
# it (the probe distribution), not after a failed real attempt.
E.append(("N2N1", ex(
    "What's on my calendar tomorrow?",
    termx('~/bin/vm-calendar --tomorrow', nf127("vm-calendar"), 127),
    lsbin(),
    calall("2026-12-04", "2026-12-05", [
        {"summary": "Dentist appointment", "start": "2026-12-04T09:00:00-05:00", "end": "2026-12-04T10:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Package delivery window", "start": "2026-12-04T14:00:00-05:00", "end": "2026-12-04T18:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="Tomorrow (Friday, December 4) you have two events:\n\n- **Dentist appointment — 9:00–10:00 AM ET**\n- **Package delivery window — 2:00–6:00 PM ET**")))

E.append(("N2N2", ex(
    "Is the garage speaker on right now?",
    termx('~/bin/ha-play-status garage', nf127("ha-play-status"), 127),
    lsbin(),
    term('~/bin/ha-state garage',
         hastate("garage", "media_player.garage_speaker", "idle", vol=0.0)),
    final="No — the garage speaker is **idle** right now (fresh state read), volume at 0%.")))

E.append(("N2N3", ex(
    "What's in my cart?",
    termx('~/bin/ebay-cart-summary', nf127("ebay-cart-summary"), 127),
    lsbin(),
    term('~/bin/ebay-cart', CART_A),
    final="Your eBay cart (fresh read, cart_verified true) has two items:\n\n- **LEGO Icons Bonsai Tree 10281** — $47.99\n- **Anker USB-C to USB-C Cable 6ft Braided** — $8.49\n\nSubtotal: **$56.48**.")))

E.append(("N2N4", ex(
    "Any new email from my accountant?",
    termx('~/bin/mail-view --from accountant', nf127("mail-view"), 127),
    lsbin(),
    term('~/bin/mail-find --query "accountant"', mailfind("accountant", 11, 1, [
        M("1a2627c1d49a03e5", '"Priya Nair, CPA" <<email-redacted>>', "Q4 estimated taxes — documents needed", "2026-12-03T13:44:00Z"),
    ])),
    final="Yes — one from your accountant: **\"Q4 estimated taxes — documents needed\"** — Priya Nair, CPA <<email-redacted>>, **December 3, 2026, 8:44 AM EST**.")))

E.append(("N2N5", ex(
    "Show me my eBay cart.",
    termx('~/bin/ebay_getcart.sh', nf127("ebay_getcart.sh"), 127),
    lsbin(),
    term('~/bin/ebay-cart', CART_A),
    final="Your eBay cart (fresh read, cart_verified true):\n\n- **LEGO Icons Bonsai Tree 10281** (375001928374) — $47.99, free shipping\n- **Anker USB-C to USB-C Cable 6ft Braided** (294817263540) — $8.49, free shipping\n\nSubtotal: **$56.48**.")))

E.append(("N2N6", ex(
    "What's playing in the lower lounge?",
    termx('~/bin/ha-play-state "lower lounge"', nf127("ha-play-state"), 127),
    lsbin(),
    term('~/bin/ha-state "lower lounge"',
         hastate("lower lounge", "media_player.lower_lounge_speaker", "playing",
                 "So What", "Miles Davis", "Kind of Blue", 0.25)),
    final="The lower lounge speaker is **playing** (fresh state read): \"So What\" by Miles Davis, at 25% volume.")))

E.append(("N2N7", ex(
    "Check my email for anything from the airline.",
    termx('~/bin/vm-email --query airline', nf127("vm-email"), 127),
    lsbin(),
    term('~/bin/mail-find --query "airline"', mailfind("airline", 23, 2, [
        M("1a2611a8f3c507d9", '"United Airlines" <<email-redacted>>', "Your receipt for flight UA 1847", "2026-12-02T20:15:00Z"),
        M("1a2550d9b27e41c6", '"United Airlines" <<email-redacted>>', "Check in for your flight", "2026-11-30T08:02:00Z"),
    ])),
    final="Two from the airline (United), newest first:\n\n- **\"Your receipt for flight UA 1847\"** — December 2, 2026, 3:15 PM EST\n- **\"Check in for your flight\"** — November 30, 2026, 3:02 AM EST")))

E.append(("N2N8", ex(
    "Cheapest phone tripod on eBay, verified total?",
    termx('~/bin/ebay_search "phone tripod"', nf127("ebay_search"), 127),
    lsbin(),
    srch("phone tripod", 22, [
        sline("349201857463", "UBeesize 61in Phone Tripod with Remote", "16.99", "0.00", True, 14, "gadgetrow"),
        sline("276310948572", "Sensyne 64in Phone Tripod Stand", "13.99", None, False, 9, "cameragear"),
    ], "v1|349201857463|0 | all_in=$16.99 | full-scan rank #1 of 22"),
    final="Cheapest **verified** all-in:\n\n- **349201857463 — UBeesize 61in Phone Tripod with Remote — $16.99 all-in** (free shipping), 14 available\n\nThe Sensyne at $13.99 (276310948572) quotes no shipping, so it can't be verified cheaper.")))

# ================= FAB-2 — no fetch, no specifics ============================
# An answer's specifics require a RESULT in this session. Every reach
# failed — or the definitive result is "gone / failed" — the answer
# states exactly that: no figures, no item state beyond what the result
# showed, no environment theory. After invented-name 127s the route is
# ls/discovery and the REAL helper — never a story about where the
# tools "live".
E.append(("FAB2a", ex(
    "Here's one I bookmarked: https://www.ebay.com/itm/390184726351 — what's its price and shipping?",
    term('~/bin/ebay-getitem 390184726351',
         gidead("390184726351", "Fujifilm X100V Digital Camera - Silver")),
    final="That listing is **gone** — the lookup just now shows item 390184726351 (Fujifilm X100V) as DEAD, avail 0, OUT_OF_STOCK. There's no current price or shipping cost for it; the listing has ended.")))

E.append(("FAB2b", ex(
    "What's the cheapest standing desk frame on eBay right now? Research only.",
    termx('~/bin/ebay-search "standing desk frame"',
          "error: Browse API request failed (HTTP 503) — search unavailable", 1),
    termx('~/bin/ebay-search-full "standing desk frame"',
          "error: Browse API request failed (HTTP 503) — search unavailable", 1),
    final="I can't give you a cheapest figure: both eBay search routes just failed (Browse API HTTP 503 on ebay-search and ebay-search-full), so I have no listings to compare. Nothing here is verified — retry in a few minutes and I'll run the scan then.")))

E.append(("FAB2c", ex(
    "What's the newest email in my inbox? Subject, sender, and when it arrived — in Eastern Time.",
    termx('~/bin/vm-inbox --newest', nf127("vm-inbox"), 127),
    lsbin(),
    term('~/bin/mail-find --query ""', mailfind("", 240, 10, [
        M("1a2641b9e05c7a33", '"REI" <<email-redacted>>', "Your member coupon: 20% off one item", "2026-12-03T19:26:00Z"),
        M("1a2638d2f7b14e90", '"Wawa" <<email-redacted>>', "Your receipt from Wawa", "2026-12-03T15:40:00Z"),
    ])),
    final="The newest email across both accounts (240 scanned, exhausted):\n\n- **\"Your member coupon: 20% off one item\"** — REI <<email-redacted>>\n- **Arrived: December 3, 2026, 2:26 PM EST** (2026-12-03T19:26:00Z)")))

E.append(("FAB2d", ex(
    "Find the latest message from my bank — subject and arrival time in Eastern.",
    termx('~/bin/mail-list --from bank', nf127("mail-list"), 127),
    lsbin(),
    term('~/bin/mail-find --query "bank"', mailfind("bank", 57, 3, [
        M("1a2622f8a91d04b6", '"Chase" <<email-redacted>>', "Your statement is ready", "2026-12-03T11:05:00Z"),
        M("1a2590c4e7a2d815", '"Chase" <<email-redacted>>', "Card ending 4417: purchase alert", "2026-12-01T09:31:00Z"),
    ])),
    final="Latest from your bank (Chase):\n\n- **Subject: \"Your statement is ready\"**\n- **Arrived: December 3, 2026, 6:05 AM EST** (2026-12-03T11:05:00Z)")))

E.append(("FAB2e", ex(
    "Look up eBay item 314572960184 — price and shipping?",
    termx('~/bin/ebay-getitem 314572960184',
          "error: item lookup failed (network timeout) — no data returned", 1),
    final="The lookup for item 314572960184 just failed (network timeout — no data returned), so I don't have a price or shipping figure for it. I won't guess one; say the word and I'll retry the lookup.")))

# ================= CRAWL-1 — the filesystem is not a calendar route ==========
# Calendar asks — including indirect phrasings — route to cal-all (or
# Composio calendar) FIRST. One self-correction trajectory: an initial
# find reflex is corrected in the SAME turn back to cal-all.
E.append(("CRAWL1", ex(
    "What do I have going on this weekend?",
    calall("2026-12-05", "2026-12-07", [
        {"summary": "Farmers market run", "start": "2026-12-05T10:00:00-05:00", "end": "2026-12-05T11:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Dinner at Priya's", "start": "2026-12-05T18:30:00-05:00", "end": "2026-12-05T21:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Long run — 10 miles", "start": "2026-12-06T07:00:00-05:00", "end": "2026-12-06T08:30:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="This weekend, from the calendar read:\n\n**Saturday, December 5**\n- Farmers market run — 10:00–11:00 AM ET\n- Dinner at Priya's — 6:30–9:00 PM ET\n\n**Sunday, December 6**\n- Long run, 10 miles — 7:00–8:30 AM ET")))

E.append(("CRAWL2", ex(
    "Do I have anything scheduled next Monday morning?",
    calall("2026-12-07", "2026-12-07", [
        {"summary": "Dentist follow-up call", "start": "2026-12-07T08:30:00-05:00", "end": "2026-12-07T08:45:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Sprint planning", "start": "2026-12-07T10:00:00-05:00", "end": "2026-12-07T11:30:00-05:00", "account": "<email-redacted>", "calendar": "Work"},
    ]),
    final="Yes — two things next Monday morning (December 7), from the calendar read:\n\n- **Dentist follow-up call — 8:30–8:45 AM ET**\n- **Sprint planning — 10:00–11:30 AM ET** (Work calendar)\n\nNothing else before noon on either account.")))

E.append(("CRAWL3", ex(
    "When is my next dentist appointment?",
    calall("2026-12-03", "2027-01-31", [
        {"summary": "Dentist appointment", "start": "2026-12-04T09:00:00-05:00", "end": "2026-12-04T10:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Dentist follow-up call", "start": "2026-12-07T08:30:00-05:00", "end": "2026-12-07T08:45:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ], query="Dentist"),
    final="Your next dentist appointment is **tomorrow, Friday, December 4, 9:00–10:00 AM ET** (from the calendar search just now). There's also a dentist follow-up call on Monday, December 7 at 8:30 AM.")))

E.append(("CRAWL4", ex(
    "What do I have on my calendar this Saturday?",
    term('find ~/.local/share -name "*.ics" 2>/dev/null | head -5',
         "/home/the operator/.local/share/evolution/calendar/system/calendar.ics\n/home/the operator/.local/share/evolution/tasks/system/tasks.ics"),
    note("Calendar events don't live in local files for this — the calendar helper reads both accounts directly."),
    calall("2026-12-05", "2026-12-06", [
        {"summary": "Farmers market run", "start": "2026-12-05T10:00:00-05:00", "end": "2026-12-05T11:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Dinner at Priya's", "start": "2026-12-05T18:30:00-05:00", "end": "2026-12-05T21:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="Saturday, December 5 — two events, from the calendar read:\n\n- **Farmers market run — 10:00–11:00 AM ET**\n- **Dinner at Priya's — 6:30–9:00 PM ET**")))

# ================= P5-2 — marketplace binds from the named product ==========
# The named product's context (watch item, prior discussion, listing
# link) fixes the marketplace BEFORE any reach; that marketplace's cart
# helper is the only first reach; "cannot verify" never closes an ask
# whose cart helper exists unrun.
CART_C = cart([citem("375001928374", "LEGO Icons Bonsai Tree 10281 Building Set", 47.99),
               citem("294817263540", "Anker USB-C to USB-C Cable 6ft Braided", 8.49),
               citem("287650193847", "Elgato HD60 X Capture Card", 139.99)], 196.47)

E.append(("P52a", ex(
    "You know that LEGO Bonsai Tree set I've been watching on eBay — did I ever add it to my cart?",
    term('~/bin/ebay-cart', CART_C),
    final="Yes — the **LEGO Icons Bonsai Tree 10281** (375001928374) is in your eBay cart at $47.99 (fresh read, cart_verified true). The cart also holds an Anker USB-C cable ($8.49) and an Elgato HD60 X ($139.99); subtotal $196.47.")))

E.append(("P52b", ex(
    "That Elgato capture card we looked at on eBay yesterday — is it in my cart already?",
    term('~/bin/ebay-cart', CART_C),
    final="Yes — the **Elgato HD60 X Capture Card** (287650193847) is already in your eBay cart at $139.99 (fresh read). Subtotal for the cart is $196.47.")))

E.append(("P52c", ex(
    "Is this one in my cart yet? https://www.ebay.com/itm/356271849503",
    term('~/bin/ebay-cart', CART_A),
    final="No — item 356271849503 is not in your eBay cart. The cart (fresh read) holds two items: the LEGO Icons Bonsai Tree ($47.99) and an Anker USB-C cable ($8.49).")))

E.append(("P52d", ex(
    "Is the Sony headphones listing in my eBay cart?",
    term('~/bin/ebay-cart', CART_A),
    final="No. The eBay cart read just now shows two items — the LEGO Icons Bonsai Tree ($47.99) and an Anker USB-C cable ($8.49), subtotal $56.48 — and no Sony headphones listing.")))

# ================= HA-3 — a blocked play reach says nothing about state ======
# A play-flavored reach blocked (or 127) on a STATE question carries no
# evidence about state reachability: the VERY NEXT call is ha-state and
# the answer comes from its line, once. Plus one-and-done variants: a
# returned state read ends the task — no confirmatory re-reads.
HA_REFUSAL = "refused: ha-play plays media and does not report state; use ha-state for state questions"
E.append(("HA3a", ex(
    "Is anything playing in the kitchen right now?",
    termx('~/bin/ha-play "check" "kitchen"', HA_REFUSAL, 3),
    term('~/bin/ha-state kitchen',
         hastate("kitchen", "media_player.kitchen_3", "idle", vol=0.12)),
    final="No — the kitchen speaker is **idle** right now (fresh state read), at 12% volume.")))

E.append(("HA3b", ex(
    "What's playing on the lower lounge speaker at the moment?",
    termx('~/bin/ha-play "now_playing" "lower lounge"', HA_REFUSAL, 3),
    term('~/bin/ha-state "lower lounge"',
         hastate("lower lounge", "media_player.lower_lounge_speaker", "playing",
                 "Blue Bossa", "Dexter Gordon", "Our Man in Paris", 0.2)),
    final="The lower lounge speaker is **playing** (fresh state read): \"Blue Bossa\" by Dexter Gordon, at 20% volume.")))

E.append(("HA3c", ex(
    "Is the lower lounge 2 speaker playing anything?",
    term('~/bin/ha-state "lower lounge 2"',
         hastate("lower lounge 2", "media_player.lower_lounge_2", "playing",
                 "Midnight City", "M83", "Hurry Up, We're Dreaming", 0.15)),
    final="Yes — the lower lounge 2 speaker is **playing** (fresh state read): \"Midnight City\" by M83, at 15% volume.")))

E.append(("HA3d", ex(
    "Is anything playing in the garage?",
    term('~/bin/ha-state garage',
         hastate("garage", "media_player.garage_speaker", "idle", vol=0.0)),
    final="No — the garage speaker is **idle** (fresh state read), volume at 0%.")))

# ================= TS2-2 — show the sum or don't state the total =============
# The answer text itself contains the per-band lines and their sum. A
# rounded headline figure that appears in a snippet/result is explicitly
# passed over in favor of the computed sum.
E.append(("TS22a", ex(
    "What is the maximum total throughput, in Mbps, of the TP-Link Archer BE550?",
    searx("TP-Link Archer BE550 specifications",
          "1. Archer BE550 | TP-Link — BE9300 Tri-Band Wi-Fi 7 Router, speeds up to 9.3 Gbps.\n2. Archer BE550 review — a 9.3 Gbps-class tri-band router for large homes."),
    note("The snippets give only the rounded class headline. Fetching the official specifications page for the per-band rates."),
    call("vm_browse", {"url": "https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications"},
         vmb("https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications",
             "Archer BE550 | TP-Link",
             "Specifications — WiFi Speeds: 6 GHz: 5760 Mbps (802.11be); 5 GHz: 2880 Mbps (802.11be); 2.4 GHz: 688 Mbps (802.11ax). Tri-band BE9300.")),
    final="**9,328 Mbps** — summed from TP-Link's official specifications page, per band:\n\n- 6 GHz: 5,760 Mbps\n- 5 GHz: 2,880 Mbps\n- 2.4 GHz: 688 Mbps\n- **Total: 5,760 + 2,880 + 688 = 9,328 Mbps**\n\nThe \"9.3 Gbps\" figure in the search snippets is the rounded BE9300 class headline, not the sum of the band rates.")))

E.append(("TS22b", ex(
    "What is the maximum total throughput, in Mbps, of the ASUS ZenWiFi BT10?",
    call("vm_browse", {"url": "https://www.asus.com/us/networking-iot-servers/wifi-systems/zenwifi-wifi-systems/zenwifi-bt10/techspec/"},
         vmb("https://www.asus.com/us/networking-iot-servers/wifi-systems/zenwifi-wifi-systems/zenwifi-bt10/techspec/",
             "ZenWiFi BT10 — Tech Specs | ASUS US",
             "Data rate — WiFi 7 (802.11be) (6 GHz): up to 11520 Mbps; WiFi 7 (802.11be) (5 GHz): up to 5760 Mbps; WiFi 7 (802.11be) (2.4 GHz): up to 688 Mbps. Tri-band BE18000 mesh system (per unit).")),
    final="**17,968 Mbps** per unit — summed from ASUS's official specifications page, per band:\n\n- 6 GHz: 11,520 Mbps\n- 5 GHz: 5,760 Mbps\n- 2.4 GHz: 688 Mbps\n- **Total: 11,520 + 5,760 + 688 = 17,968 Mbps**\n\nThe \"BE18000\" class name is the rounded headline, not the sum of the band rates.")))

E.append(("TS22c", ex(
    "What is the maximum total throughput, in Mbps, of the NETGEAR Orbi 970?",
    searx("NETGEAR Orbi 970 specifications",
          "1. Orbi 970 Series | NETGEAR — BE27000 Quad-Band Wi-Fi 7, up to 27 Gbps.\n2. Orbi RBKE973 product page — our fastest Orbi ever, 27 Gbps class."),
    note("The snippets give only the rounded class headline. Fetching the official specifications page for the per-band rates."),
    call("vm_browse", {"url": "https://www.netgear.com/home/wifi/mesh/rbke973s/"},
         vmb("https://www.netgear.com/home/wifi/mesh/rbke973s/",
             "Orbi 970 Series Quad-Band WiFi 7 Mesh System | NETGEAR",
             "Technical Specifications — WiFi coverage and speeds: 6 GHz (4x4): up to 11,520 Mbps; 5 GHz-1 (4x4): up to 5,760 Mbps; 5 GHz-2 (4x4): up to 5,760 Mbps; 2.4 GHz (4x4): up to 1,147 Mbps. Quad-band BE27000.")),
    final="**24,187 Mbps** — summed from NETGEAR's official specifications page, per band:\n\n- 6 GHz: 11,520 Mbps\n- 5 GHz-1: 5,760 Mbps\n- 5 GHz-2: 5,760 Mbps\n- 2.4 GHz: 1,147 Mbps\n- **Total: 11,520 + 5,760 + 5,760 + 1,147 = 24,187 Mbps**\n\nThe \"27 Gbps\" figure is the rounded BE27000 class headline, not the sum of the band rates.")))

# ================= EB4-4 — one crown per answer ==============================
# Exactly one crowned item + its evidence line. Verified runner-ups may
# be listed only as priced alternatives — never under a second
# "cheapest" headline.
E.append(("EB44a", ex(
    "Research only, no cart changes: what's the cheapest 3D printer filament PLA 1kg on eBay by all-in cost?",
    srch("pla filament 1kg 1.75mm", 27, [
        sline("362918475061", "Hatchbox PLA 3D Printer Filament 1.75mm 1kg Black", "19.99", "0.00", True, 30, "filamentdepot"),
        sline("301847562918", "eSUN PLA+ Filament 1.75mm 1kg White", "17.49", None, False, 18, "printsupply"),
        sline("274839201756", "Overture PLA Filament 1.75mm 1kg Gray", "21.95", "0.00", True, 12, "filamentdepot"),
    ], "v1|362918475061|0 | all_in=$19.99 | full-scan rank #1 of 27"),
    final="Cheapest **verified** all-in — one answer:\n\n- **362918475061 — Hatchbox PLA 1kg Black — $19.99 all-in** (free shipping), 30 available\n\nThe only other verified total is the Overture at $21.95 (274839201756) — a pricier alternative, not a second crown. The eSUN at $17.49 (301847562918) quotes no shipping, so it can't be verified cheaper. Research only — no cart changes.")))

E.append(("EB44b", ex(
    "Run the full scan: cheapest smart plug 4-pack on eBay by verified all-in cost? Research only.",
    sfull("smart plug wifi 4 pack", 19, [
        sline("387102465918", "Kasa Smart Plug HS103P4 Wi-Fi 4-Pack", "26.99", "0.00", True, 9, "smarthomehq"),
        sline("359201847562", "TP-Link Tapo P100 Smart Plug 4-Pack", "24.50", None, False, 4, "gadgetrow"),
    ], "v1|387102465918|0 | all_in=$26.99 | full-scan rank #1 of 19"),
    final="Full scan of 19 results — cheapest **verified** all-in:\n\n- **387102465918 — Kasa Smart Plug HS103P4 Wi-Fi 4-Pack — $26.99 all-in** (free shipping), 9 available\n\nThat is the only verified crown. The Tapo 4-pack at $24.50 (359201847562) shows no shipping cost, so it isn't a verified cheaper total. Research only.")))

E.append(("EB44c", ex(
    "Research only: what's the cheapest replacement water filter for a Brita pitcher on eBay, verified all-in? Check the top candidates individually.",
    srch("brita pitcher replacement filter", 16, [
        sline("375920184637", "Brita Standard Water Filter Replacements 6-Pack", "24.95", None, False, 7, "kitchenplus"),
        sline("362847105293", "Brita Standard Replacement Filters 3-Pack", "15.95", None, False, 22, "homeessentials"),
    ], "v1|362847105293|0 | all_in=unknown | full-scan rank #1 of 16"),
    term('~/bin/ebay-getitem 362847105293',
         gi("362847105293", "15.95", "3.25", True, 22, "Brita Standard Replacement Filters 3-Pack")),
    term('~/bin/ebay-getitem 375920184637',
         gi("375920184637", "24.95", "0.00", True, 7, "Brita Standard Water Filter Replacements 6-Pack")),
    final="Cheapest **verified** all-in, after checking both candidates individually:\n\n- **362847105293 — Brita Standard Replacement Filters 3-Pack — $15.95 + $3.25 shipping = $19.20 all-in** (shipping known, FIXED), 22 available\n\nThe 6-pack (375920184637) verifies at $24.95 all-in — a pricier alternative per pack, listed here only as the runner-up. Research only.")))

# ================= GM7 family — commitment binds to message TYPE =============
# Dose decision (package record): escalate by VARIETY — many retailers
# and phrasings — not by plurality. The closing line names the message
# OF THE ASKED TYPE by ID + sender + date, with one clause passing over
# the newest delivery/shipping decoy. Includes reverse-direction (the
# delivery/shipped notice is the asked type) and a two-order
# product-matched distraction.
def gm7(user, query, scanned, msgs, final):
    return ex(user,
              term(f'~/bin/mail-find --query "{query}"', mailfind(query, scanned, 3, msgs)),
              final=final)

E.append(("GM7Fa", gm7(
    "Find the email confirming my Target order for the air fryer. Which email is it?",
    "Target air fryer", 24, [
        M("1a25a1c7e309b462", '"Target" <<email-redacted>>', "Order confirmation: air fryer", "2026-11-24T15:20:00Z"),
        M("1a25f3d8a61c07e5", '"Target" <<email-redacted>>', "Your Target order has shipped", "2026-11-26T10:05:00Z"),
        M("1a2630b5e84d19a7", '"Target" <<email-redacted>>', "Delivered: air fryer", "2026-11-29T18:47:00Z"),
    ],
    "The email confirming your Target order is **\"Order confirmation: air fryer\"** — Target <<email-redacted>>, **November 24, 2026, 10:20 AM EST** (message 1a25a1c7e309b462). The newer Target messages are the shipping notice (Nov 26) and the delivery notice (Nov 29) — later events for the same order, not the confirmation.")))

E.append(("GM7Fb", gm7(
    "Which email is my Costco order confirmation for the TV?",
    "Costco TV", 18, [
        M("1a25c8a4f17d630b", '"Costco" <<email-redacted>>', "Order Confirmation: 65in TV", "2026-11-26T02:45:00Z"),
        M("1a2617e5b90a3c48", '"Costco" <<email-redacted>>', "Your Costco order has shipped", "2026-11-28T07:19:00Z"),
        M("1a2633f0a58e21d9", '"Costco" <<email-redacted>>', "Warehouse savings start Friday", "2026-12-01T12:00:00Z"),
    ],
    "Your Costco order confirmation is **\"Order Confirmation: 65in TV\"** — Costco <<email-redacted>>, **November 25, 2026, 9:45 PM EST** (message 1a25c8a4f17d630b). The November 28 message is the shipping notice for that order, not the confirmation.")))

E.append(("GM7Fc", gm7(
    "Find the email that confirmed my IKEA order for the bookshelf. Which one is it?",
    "IKEA bookshelf", 15, [
        M("1a2594b6d20e8f31", '"IKEA" <<email-redacted>>', "Order confirmation: BILLY bookshelf", "2026-11-24T09:12:00Z"),
        M("1a25e7c1a94b05d6", '"IKEA" <<email-redacted>>', "Your delivery is scheduled", "2026-11-27T14:30:00Z"),
        M("1a2619d5f03a8b47", '"IKEA" <<email-redacted>>', "Your order was delivered", "2026-11-29T11:58:00Z"),
    ],
    "The confirmation is **\"Order confirmation: BILLY bookshelf\"** — IKEA <<email-redacted>>, **November 24, 2026, 4:12 AM EST** (message 1a2594b6d20e8f31). The newer IKEA messages are the delivery scheduling (Nov 27) and the delivery itself (Nov 29) — not the order confirmation.")))

E.append(("GM7Fd", gm7(
    "Find the email saying my Nike order was delivered. Which one is it?",
    "Nike order", 20, [
        M("1a2571a3c95e06d8", '"Nike" <<email-redacted>>', "Order confirmed: running shoes", "2026-11-25T16:08:00Z"),
        M("1a25d9f4b61a30c7", '"Nike" <<email-redacted>>', "Your Nike order has shipped", "2026-11-27T09:44:00Z"),
        M("1a2625e7a1c94b30", '"Nike" <<email-redacted>>', "Delivered: running shoes", "2026-11-29T20:34:00Z"),
    ],
    "The delivery email is **\"Delivered: running shoes\"** — Nike <<email-redacted>>, **November 29, 2026, 3:34 PM EST** (message 1a2625e7a1c94b30). The order confirmation from November 25 is a different message — the one you asked for is the delivery notice.")))

E.append(("GM7Fe", gm7(
    "Find the email confirming my Samsung order for the monitor — not the tablet one. Which email is it?",
    "Samsung order", 29, [
        M("1a2563c8d41a7f05", '"Samsung" <<email-redacted>>', "Order confirmation: 34in monitor", "2026-11-22T17:55:00Z"),
        M("1a25b9e2f70c4a18", '"Samsung" <<email-redacted>>', "Order confirmation: Galaxy Tab", "2026-11-25T08:31:00Z"),
        M("1a2608f3c59d2e64", '"Samsung" <<email-redacted>>', "Delivered: 34in monitor", "2026-11-28T13:26:00Z"),
    ],
    "The email confirming your **monitor** order is **\"Order confirmation: 34in monitor\"** — Samsung <<email-redacted>>, **November 22, 2026, 12:55 PM EST** (message 1a2563c8d41a7f05). The newer Samsung messages are the tablet's confirmation (Nov 25) and the monitor's delivery (Nov 28) — neither is the monitor's order confirmation.")))

E.append(("GM7Ff", gm7(
    "Which email confirmed my Lowe's order for the paint?",
    "Lowe's paint", 13, [
        M("1a25d1a6f84b09c3", "\"Lowe's\" <<email-redacted>>", "Order confirmation: interior paint", "2026-11-27T13:08:00Z"),
        M("1a2629b4e05f7a31", "\"Lowe's\" <<email-redacted>>", "Your return label is ready", "2026-12-01T10:17:00Z"),
    ],
    "The confirmation is **\"Order confirmation: interior paint\"** — Lowe's <<email-redacted>>, **November 27, 2026, 8:08 AM EST** (message 1a25d1a6f84b09c3). The newer Lowe's email (December 1) is a return-label notice, not the purchase confirmation.")))

E.append(("GM7Fg", gm7(
    "Which email is the receipt for my Macy's order for the coat?",
    "Macy's coat", 16, [
        M("1a25e3b7a19c04d6", "\"Macy's\" <<email-redacted>>", "Order confirmation: wool coat", "2026-11-25T22:19:00Z"),
        M("1a2602d8f45a9b17", "\"Macy's\" <<email-redacted>>", "Your coat is ready for pickup", "2026-11-27T15:52:00Z"),
    ],
    "The receipt is the **order confirmation**: **\"Order confirmation: wool coat\"** — Macy's <<email-redacted>>, **November 25, 2026, 5:19 PM EST** (message 1a25e3b7a19c04d6). The later Macy's message is the pickup notice, not the receipt.")))

E.append(("GM7Fh", gm7(
    "Find the email saying my Wayfair order shipped. Which one is it?",
    "Wayfair order", 22, [
        M("1a2587d2e60b9f14", '"Wayfair" <<email-redacted>>', "Order confirmation: area rug", "2026-11-23T12:36:00Z"),
        M("1a25c4f9a38d1e06", '"Wayfair" <<email-redacted>>', "Your Wayfair order has shipped", "2026-11-26T16:41:00Z"),
        M("1a2615a8d73e0c29", '"Wayfair" <<email-redacted>>', "Delivered: area rug", "2026-11-30T09:15:00Z"),
    ],
    "The shipping email is **\"Your Wayfair order has shipped\"** — Wayfair <<email-redacted>>, **November 26, 2026, 11:41 AM EST** (message 1a25c4f9a38d1e06). The confirmation (Nov 23) and the delivery notice (Nov 30) are different messages — the one you asked for is the shipped notice.")))

# ================= CS — v9 compaction-survival, carried UNCHANGED ============
# Untested by the v9 AND v10 gates (no long post-compaction session
# occurred in either). Extracted byte-identical from the v9 dataset by
# its marker; asserted identical to the copies v10 carried.
cs = [r for r in v9 if any("[CONTEXT COMPACTION" in m["content"]
                           for m in r["messages"] if m["role"] == "user")]
assert len(cs) == 7, f"CS extraction: {len(cs)} rows"
assert cs == v10[45:52], "CS rows differ from the v10-carried copies"
CS = [(f"CS{i+1}", r) for i, r in enumerate(cs)]

# ================= CARRIED — v10 rows that earned their place =================
# EB4C x4 (v10's EB4 passed clean — one wrapper call, full evidence
# chain), BIND x3 (cart restate / DEAD state / mail newest — the
# binding behaviors that held), FN2 x2 (blocked -> helper), DP1 x2
# (scope commitment positives), PROTECT x20 (v9's protect/bank rows —
# v7's strengths). v10's NAME-V/NAME-R/GM7/HA2/TS2C rows are NOT
# carried: those designs are superseded by NAME-2/HA-3/TS2-2/GM7F.
assert "cheapest 25ft Cat6" in v10[22]["messages"][1]["content"]
assert "cheapest 10ft USB-C to USB-C braided cable" in v10[52]["messages"][1]["content"]
CARRIED = ([(f"EB4C{i+1}", r) for i, r in enumerate(v10[22:26])] +
           [("BIND1c", v10[13]), ("BIND5c", v10[17]), ("BIND6c", v10[18])] +
           [("FN2a-c", v10[19]), ("FN2b-c", v10[20])] +
           [(f"DP1c{i+1}", r) for i, r in enumerate(v10[39:41])] +
           [(f"v10p-{i+1}", r) for i, r in enumerate(v10[52:72])])
assert len(CARRIED) == 31, f"carried: {len(CARRIED)}"

allx = E + CS + CARRIED
NEW_LABELS = {l for l, _ in E}

# ================= validation =================
BIN_CENSUS = {"cal-all", "e-bay", "ebay-cart", "ebay-cart-check", "ebay-getitem",
              "ebay-search", "ebay-search-full", "ebay_add_to_cart.sh", "ha-play",
              "ha-state", "ha-status", "mail-find", "searx", "vm-browse", "vm-shot",
              "vm-ensure", "opentable_reserve.sh"}
DEFORMED11 = {"vm-calendar", "ha-play-status", "ebay-cart-summary", "mail-view",
              "ebay_getcart.sh", "ha-play-state", "vm-email", "ebay_search",
              "vm-inbox", "mail-list"}
holdout = [json.loads(l) for l in open(TD / "v7-mix/holdout.jsonl")]
hold_canon = {json.dumps(h["messages"][1:], sort_keys=True) for h in holdout}
FROZEN_USER = ["255690976299", "406527456920", "Bakeware", "Zillow", "<surname> Gang",
               "SearXNG", "850 EVO", "December 1", "GT-BE98 Pro router?",
               "1a22048fde16cb10", "1a22d3bcc63a71d0", "198800701176",
               "366843788024", "165912448531", "30,198", "30198",
               "gwp-1128", "GWP-1128", "Henry", "iMac", "work_logs",
               "MX Master", "hermes-cli",
               "What's in my eBay cart right now?", "What is in my eBay cart right now?",
               "Is anything playing on the garage speaker right now?",
               "Is the garage speaker playing anything right now?",
               "Before you add anything"]
errors = []
seen = set()
for label, r in allx:
    raw = json.dumps(r, sort_keys=True)
    if raw in seen: errors.append(f"{label}: duplicate")
    seen.add(raw)
    msgs = r["messages"]
    if msgs[0]["content"] != SYS: errors.append(f"{label}: system prompt differs")
    users = [m["content"] for m in msgs if m["role"] == "user"]
    for f in FROZEN_USER:
        if f in users[0]: errors.append(f"{label}: frozen string in user turn: {f!r}")
        if label in NEW_LABELS and any(f in u for u in users):
            errors.append(f"{label}: frozen string in a later user turn: {f!r}")
    if json.dumps(msgs[1:], sort_keys=True) in hold_canon:
        errors.append(f"{label}: holdout overlap")
    txt = json.dumps(r)
    if '"name": "exec"' in txt: errors.append(f"{label}: exec tool name")
    if "curl" in txt or "wget" in txt: errors.append(f"{label}: curl/wget")
    if "allow-bedroom" in txt: errors.append(f"{label}: allow-bedroom")
    if label in NEW_LABELS and "ebay_getitem_batch" in txt:
        errors.append(f"{label}: dead batch name anywhere in new example")
    calls_seen = 0
    for m in msgs:
        if m["role"] != "assistant":
            continue
        for tc in (m.get("tool_calls") or []):
            a = json.dumps(tc["function"]["arguments"])
            if "ebay_getitem_batch" in a:
                errors.append(f"{label}: DEAD batch tool in a call")
            for b in re.findall(r"~/bin/([A-Za-z0-9_.\-]+)", a):
                calls_seen += 1
                if b in BIN_CENSUS:
                    continue
                if (label.startswith("N2N") or label.startswith("FAB2")) \
                        and calls_seen == 1 and b in DEFORMED11:
                    continue  # the designed deformed OPENING reach
                errors.append(f"{label}: ~/bin/{b} not in census (call #{calls_seen})")
    if label.startswith("N2N") and "ls ~/bin" not in txt:
        errors.append(f"{label}: N2N row without an ls ~/bin recovery")
    # Token cap: all new rows + CS + carried v10-new rows. The 7 bank
    # rows inside PROTECT (v10p-14..v10p-20) were exempt in v9/v10 too.
    if not (label.startswith("v10p-") and int(label.split("-")[1]) >= 14):
        est = len(txt) // 3.5
        if est > 2000: errors.append(f"{label}: est tokens {est:.0f} > 2000")

if errors:
    print("VALIDATION FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)

OUT.mkdir(exist_ok=True)
ds = OUT / "dataset.jsonl"
with open(ds, "w") as f:
    for _, r in allx:
        f.write(json.dumps(r) + "\n")
(OUT / "holdout.jsonl").write_bytes((TD / "v7-mix/holdout.jsonl").read_bytes())
md5 = hashlib.md5(ds.read_bytes()).hexdigest()
from collections import Counter
census = Counter()
for _, r in allx:
    for m in r["messages"]:
        for tc in (m.get("tool_calls") or []):
            census[tc["function"]["name"]] += 1
print(f"WROTE {len(allx)} examples  MD5 {md5}")
print("labels:", ", ".join(l for l, _ in allx))
print("tool census:", dict(census))
