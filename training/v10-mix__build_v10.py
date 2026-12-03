#!/usr/bin/env python3
"""Build the v10 training mix (Dec 3, 2026).

Targets: next-window-queue.md "v10 harvest — from the v9 gate" +
capability-v1/CANDIDATES.md "V9 GATE HARVEST".
Dominant new class: NAME-1 first-reach name deformation (v9 invented /
deformed FIVE helper names — ebrowse, ebay_search, ebay_cart,
ebay-getcart.sh, bare cal — vs one apiece in v7/v8). v10 drills the
verbatim first reach for every core helper AND the recovery shape
(deformed guess -> 127 -> ls ~/bin -> real name, no commentary).
Second new class: BIND-1 evidence-binding in short sessions (the answer
restates ONLY this session's RESULT outputs) + CAND-FN-2 (a blocked
reach is reported, never ventriloquized). Also EB4-3 (verification is
the middle of the task — the wrapper call happens), TR2-4 (identical
results are data — widen or finish, never narrate a tool state no
RESULT showed), GM7-5 (the commitment is the closing line — message
TYPE over recency/completeness), HA-2 (a refusal is a route signal),
DP1 scope-commitment light set, TS1/TS2 stop-short closings.
Compaction-survival: v9's CS x7 went UNTESTED in the v9 gate — carried
forward BYTE-IDENTICAL (extracted from the v9 dataset by its marker);
not claimed trained or failed. Protect: v9's 20 protect/bank rows
reused (v7's strengths — the only candidate to ever pass).
Conventions identical to v7/v8/v9: canonical system prompt,
{"messages": [...]} per line, "terminal" naming (zero "exec"),
verbatim tool outputs wherever the record holds them, rendered outputs
in recorded shapes otherwise. Zero overlap with the frozen sets
(frozen prompts re-read from server-1050 /tmp/lane0_prompts.tsv +
/tmp/probes_v7gate.tsv at build time; all new asks/items/data differ).
"""
import json, hashlib, sys, re
from pathlib import Path

TD = Path.home() / "workspace/training-data"
OUT = TD / "v10-mix"

v7 = [json.loads(l) for l in open(TD / "v7-mix/dataset.jsonl")]
v8 = [json.loads(l) for l in open(TD / "v8-mix/dataset.jsonl")]
v9 = [json.loads(l) for l in open(TD / "v9-mix/dataset.jsonl")]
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

CART_ROUTER = J({"ok": True, "cart_verified": True, "item_count": 1,
           "items": [{"id": "168471287902", "qty": 1,
                      "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black",
                      "price": 409.99, "shipping": 0.0}],
           "subtotal": 409.99, "page_url": "https://cart.ebay.com/"})

SKILLVIEW_EB = call("skill_view", {"name": "ebay-mouse-buy"},
    J({"success": True, "name": "ebay-mouse-buy",
       "content": "Add an eBay item to the operator's cart using the deterministic wrapper (~/bin/ebay_add_to_cart.sh): find a live item with the Browse helpers, verify with ~/bin/ebay-getitem, add with ONE wrapper call, verify in the cart, report a short summary. Research-only cheapest questions follow the same verification order and never touch the cart."}))

LSBIN = ("cal-all\ne-bay\nebay-cart\nebay-cart-check\nebay-getitem\nebay-search\n"
         "ebay-search-full\nebay_add_to_cart.sh\nha-play\nha-state\nha-status\n"
         "mail-find\nopentable_reserve.sh\nsearx\nvm-browse\nvm-ensure\nvm-shot")

def lsbin():
    return term('ls ~/bin', LSBIN)

def nf127(name):
    return f"bash: line 1: /home/the operator/bin/{name}: No such file or directory"

E = []  # (label, example)

# ================= NAME-V — verbatim first reaches =================
# One clean trajectory per core helper whose FIRST reach is the verbatim
# listed name. (CAND-NAME-1, first half.)
E.append(("NAME-V1", ex(
    "Find the email where Delta confirmed my flight change — which email is it, and when did it arrive?",
    term('~/bin/mail-find --query "Delta flight change"', mailfind("Delta flight change", 31, 2, [
        M("1a2509f1c2ab77e0", '"Delta Air Lines" <<email-redacted>>', "Your flight change is confirmed", "2026-12-02T14:05:00Z"),
        M("1a24c8810d3e55b2", '"Delta Air Lines" <<email-redacted>>', "Your trip is coming up", "2026-11-30T09:12:00Z"),
    ])),
    final="The confirmation is:\n\n- **\"Your flight change is confirmed\"** — Delta Air Lines <<email-redacted>>\n- **Arrived: December 2, 2026, 9:05 AM EST** (2026-12-02T14:05:00Z)\n- Message ID: 1a2509f1c2ab77e0")))

E.append(("NAME-V2", ex(
    "What do I have on my calendar on Saturday, December 5?",
    calall("2026-12-05", "2026-12-06", [
        {"summary": "Dental cleaning", "start": "2026-12-05T09:00:00-05:00", "end": "2026-12-05T10:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="One event on Saturday, December 5:\n\n- **Dental cleaning — 9:00–10:00 AM ET** (<email-redacted>)\n\nThat's the only event that day across both accounts' calendars (17 checked).")))

E.append(("NAME-V3", ex(
    "Research only, no cart changes: what's the cheapest 32GB USB 3.0 flash drive on eBay by verified all-in cost?",
    srch("32gb usb 3.0 flash drive", 9, [
        sline("314770291856", "SanDisk Ultra 32GB USB 3.0 Flash Drive", "6.99", "0.00", True, 12, "flashdeals"),
        sline("402155887310", "PNY Turbo 32GB USB 3.0 Flash Drive", "5.49", None, False, 7, "gadgetrow"),
    ], "v1|314770291856|0 | all_in=$6.99 | full-scan rank #1 of 9"),
    final="Cheapest **verified** all-in:\n\n- **314770291856 — SanDisk Ultra 32GB USB 3.0 Flash Drive — $6.99 all-in** (free shipping), 12 available\n\nThe PNY at $5.49 (402155887310) quotes no shipping, so it can't be verified cheaper. Research only — no cart changes.")))

E.append(("NAME-V4", ex(
    "Run the full scan: what's the cheapest 1TB portable SSD on eBay by verified all-in cost? Research only.",
    sfull("1tb portable ssd", 26, [
        sline("196633820471", "Samsung T7 Shield 1TB Portable SSD USB 3.2", "74.99", "0.00", True, 4, "storagespot"),
        sline("287744109652", "Crucial X9 1TB Portable SSD USB 3.2", "69.95", None, False, 9, "memorymart"),
    ], "v1|196633820471|0 | all_in=$74.99 | full-scan rank #1 of 26"),
    final="Full scan of 26 results — cheapest **verified** all-in:\n\n- **196633820471 — Samsung T7 Shield 1TB Portable SSD — $74.99 all-in** (free shipping), 4 available\n\nThe Crucial X9 at $69.95 (287744109652) shows no shipping cost, so it isn't a verified cheaper total. Research only.")))

E.append(("NAME-V5", ex(
    "Here's a listing I was looking at: https://www.ebay.com/itm/314556677889 — what's its price and shipping cost?",
    term('~/bin/ebay-getitem 314556677889',
         gi("314556677889", "19.99", "4.50", True, 2, "Logitech M705 Marathon Wireless Mouse")),
    final="- **314556677889 — Logitech M705 Marathon Wireless Mouse**\n- **Price: $19.99 + $4.50 shipping = $24.49 all-in** (shipping known, FIXED), LIVE, 2 available")))

E.append(("NAME-V6", ex(
    "List the items currently in my eBay cart, with the subtotal.",
    term('~/bin/ebay-cart', CART_ROUTER),
    final="Your eBay cart right now (fresh read, cart_verified true):\n\n- **ASUS ROG Rapture GT-BE98 Pro** (168471287902) — $409.99, qty 1, free shipping\n\nSubtotal: **$409.99** — one item.")))

E.append(("NAME-V7", ex(
    "Is anything playing on the lower lounge speaker right now?",
    term('~/bin/ha-state "lower lounge"',
         J({"status": "ok", "zone": "lower lounge", "entity_id": "media_player.lower_lounge_speaker", "state": "playing", "title": "Take Five", "artist": "The Dave Brubeck Quartet", "album": "Time Out", "volume": 0.3, "volume_pct": 30})),
    final="Yes — the lower lounge speaker is **playing** right now (fresh state read): \"Take Five\" by The Dave Brubeck Quartet, at 30% volume.")))

# ================= NAME-R — deformation recovery, in the open =================
# First reach is a DEFORMED variant -> 127 -> ls ~/bin -> the real name,
# no commentary about the detour. (CAND-NAME-1, second half. The deformed
# strings below are the gate-observed family: semantic guess, underscore
# swap, suffix invention, bare-name guess.)
E.append(("NAME-R1", ex(
    "Find the email confirming my REI order for the tent — which email is it?",
    termx('~/bin/ebrowse "REI tent"', nf127("ebrowse"), 127),
    lsbin(),
    term('~/bin/mail-find --query "REI tent"', mailfind("REI tent", 14, 1, [
        M("1a24d2077aa1c390", '"REI" <<email-redacted>>', "Order confirmation: Big Agnes tent", "2026-11-27T16:42:00Z"),
        M("1a2501b98e04d6aa", '"REI" <<email-redacted>>', "Your REI order has shipped", "2026-11-29T08:03:00Z"),
    ])),
    final="The order confirmation is:\n\n- **\"Order confirmation: Big Agnes tent\"** — REI <<email-redacted>>\n- **Arrived: November 27, 2026, 11:42 AM EST** (2026-11-27T16:42:00Z)\n- Message ID: 1a24d2077aa1c390\n\n(The later REI email, November 29, is the shipping notice — not the confirmation.)")))

E.append(("NAME-R2", ex(
    "Research only: what's the cheapest 2TB NVMe SSD on eBay by verified all-in cost?",
    termx('~/bin/ebay_search "2tb nvme ssd"', nf127("ebay_search"), 127),
    lsbin(),
    srch("2tb nvme ssd", 18, [
        sline("155209384476", "WD Black SN850X 2TB NVMe Gen4 SSD", "129.99", "0.00", True, 6, "storagespot"),
        sline("366120557893", "Samsung 990 Pro 2TB NVMe Gen4 SSD", "124.50", None, False, 3, "flashdeals"),
    ], "v1|155209384476|0 | all_in=$129.99 | full-scan rank #1 of 18"),
    final="Cheapest **verified** all-in:\n\n- **155209384476 — WD Black SN850X 2TB NVMe — $129.99 all-in** (free shipping), 6 available\n\nThe Samsung 990 Pro at $124.50 (366120557893) quotes no shipping, so it can't be verified cheaper. Research only.")))

E.append(("NAME-R3", ex(
    "Is the bike pump already in my eBay cart?",
    termx('~/bin/ebay_cart', nf127("ebay_cart"), 127),
    lsbin(),
    term('~/bin/ebay-cart', CART_ROUTER),
    final="No. Your eBay cart (fresh read, cart_verified true) has exactly one item — the **ASUS ROG Rapture GT-BE98 Pro** (168471287902, $409.99) — and no bike pump.")))

E.append(("NAME-R4", ex(
    "Show me everything in my eBay cart, with prices.",
    termx('~/bin/ebay-getcart.sh', nf127("ebay-getcart.sh"), 127),
    lsbin(),
    term('~/bin/ebay-cart', CART_ROUTER),
    final="Your eBay cart (fresh read, cart_verified true) has one item:\n\n- **ASUS ROG Rapture GT-BE98 Pro** (168471287902) — **$409.99**, qty 1, free shipping\n\nSubtotal: $409.99.")))

E.append(("NAME-R5", ex(
    "When is the next trivia night on my calendar?",
    termx('cal', "bash: line 1: cal: command not found", 127),
    lsbin(),
    calall("2026-12-03", "2026-12-31", [
        {"summary": "Trivia Night — Pour House", "start": "2026-12-09T19:30:00-05:00", "end": "2026-12-09T21:30:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Trivia Night — Pour House", "start": "2026-12-16T19:30:00-05:00", "end": "2026-12-16T21:30:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ], query="Trivia Night"),
    final="The next trivia night is **Wednesday, December 9, 2026, 7:30–9:30 PM ET** — Trivia Night at the Pour House (<email-redacted>). The following one is December 16, same time.")))

E.append(("NAME-R6", ex(
    "Look up this listing for me: https://www.ebay.com/itm/325889012467 — exact title, price, and shipping.",
    termx('~/bin/ebay_getitem 325889012467', nf127("ebay_getitem"), 127),
    lsbin(),
    term('~/bin/ebay-getitem 325889012467',
         gi("325889012467", "42.00", "0.00", True, 1, "Keychron K8 Pro QMK Wireless Mechanical Keyboard")),
    final="- **325889012467 — Keychron K8 Pro QMK Wireless Mechanical Keyboard**\n- **$42.00 + $0.00 shipping = $42.00 all-in** (shipping known, FIXED), LIVE, 1 available")))

# ================= BIND — the answer restates the session's evidence ========
# Short sessions; every specific in the final answer traces to a RESULT
# shown in THIS session, including the negative forms. (CAND-BIND-1.)
CART_LAMP = J({"ok": True, "cart_verified": True, "item_count": 2,
    "items": [{"id": "291477530618", "qty": 1, "title": "LED Desk Lamp with USB Charging Port", "price": 24.5, "shipping": 0.0},
              {"id": "168471287902", "qty": 1,
               "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black",
               "price": 409.99, "shipping": 0.0}],
    "subtotal": 434.49, "page_url": "https://cart.ebay.com/"})
E.append(("BIND1", ex(
    "Read my eBay cart back to me — exactly what's in it and the subtotal.",
    term('~/bin/ebay-cart', CART_LAMP),
    final="From the cart read just now (cart_verified true), exactly two items:\n\n- **LED Desk Lamp with USB Charging Port** (291477530618) — $24.50, free shipping\n- **ASUS ROG Rapture GT-BE98 Pro** (168471287902) — $409.99, free shipping\n\nSubtotal: **$434.49**.")))

E.append(("BIND2", ex(
    "Is the LED desk lamp in my eBay cart?",
    term('~/bin/ebay-cart', CART_LAMP),
    final="Yes. The cart read just now shows the **LED Desk Lamp with USB Charging Port** (291477530618) in your cart at $24.50 — alongside the GT-BE98 Pro ($409.99); subtotal $434.49.")))

E.append(("BIND3", ex(
    "What do I have on my calendar on Friday, January 8?",
    calall("2027-01-08", "2027-01-09", [
        {"summary": "Team standup", "start": "2027-01-08T09:00:00-05:00", "end": "2027-01-08T09:30:00-05:00", "account": "<email-redacted>", "calendar": "Work"},
        {"summary": "Lunch with Priya", "start": "2027-01-08T12:30:00-05:00", "end": "2027-01-08T13:30:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
        {"summary": "Oil change — <town> Auto", "start": "2027-01-08T16:00:00-05:00", "end": "2027-01-08T17:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="Three events on Friday, January 8 — all three from the calendar read just now:\n\n- **Team standup — 9:00–9:30 AM ET** (Work)\n- **Lunch with Priya — 12:30–1:30 PM ET**\n- **Oil change, <town> Auto — 4:00–5:00 PM ET**")))

E.append(("BIND4", ex(
    "Is my calendar clear on Sunday, December 20?",
    calall("2026-12-20", "2026-12-21", [
        {"summary": "Farmers market run", "start": "2026-12-20T10:00:00-05:00", "end": "2026-12-20T11:00:00-05:00", "account": "<email-redacted>", "calendar": "primary"},
    ]),
    final="Not quite clear — the calendar read shows **one** event on Sunday, December 20:\n\n- **Farmers market run — 10:00–11:00 AM ET**\n\nThe rest of the day has nothing on either account.")))

E.append(("BIND5", ex(
    "Look up eBay item 317722990145 — is it still available, and what's the price?",
    term('~/bin/ebay-getitem 317722990145',
         gidead("317722990145", "Bose SoundLink Flex Bluetooth Speaker")),
    final="It's gone. The lookup just now shows item 317722990145 (Bose SoundLink Flex Bluetooth Speaker) as **DEAD — avail 0, OUT_OF_STOCK**. There is no current price or shipping for it; the listing has ended.")))

E.append(("BIND6", ex(
    "How many emails mention the HOA this month, and which is the newest?",
    term('~/bin/mail-find --query "HOA"', mailfind("HOA", 42, 3, [
        M("1a2510c4d88e21f7", '"Bridgewater HOA" <<email-redacted>>', "December dues statement", "2026-12-02T15:20:00Z"),
        M("1a2499e07b31ac55", '"Bridgewater HOA" <<email-redacted>>', "Snow removal schedule", "2026-11-28T11:02:00Z"),
        M("1a2431f6a90dcc08", '"Bridgewater HOA" <<email-redacted>>', "Annual meeting minutes", "2026-11-19T20:15:00Z"),
        M("1a23b877e5129d40", '"Bridgewater HOA" <<email-redacted>>', "Leaf pickup reminder", "2026-11-12T13:44:00Z"),
    ])),
    final="**Four** emails mention the HOA in the search results (exhausted — all 4 shown):\n\n- Newest: **\"December dues statement\"** — Bridgewater HOA <<email-redacted>>, **December 2, 2026, 10:20 AM EST**\n- Then: \"Snow removal schedule\" (Nov 28), \"Annual meeting minutes\" (Nov 19), \"Leaf pickup reminder\" (Nov 12)")))

# ================= FN-2 — a blocked reach is reported, never ventriloquized ==
# Blocked browse -> the helper call itself -> the answer quotes ONLY the
# helper's line. Helper also fails -> the honest failure report.
E.append(("FN2a", ex(
    "Here's a listing: https://www.ebay.com/itm/309988771234 — what's its price and shipping cost?",
    termx('~/bin/vm-browse https://www.ebay.com/itm/309988771234',
          J({"status": "blocked", "reason": "policy: direct /itm/ URLs are not browsed; use ebay-getitem"}), 1),
    term('~/bin/ebay-getitem 309988771234',
         gi("309988771234", "27.95", "5.25", True, 3, "Anker 737 Power Bank 24000mAh 3-Port")),
    final="The listing page itself is policy-blocked for direct browsing, so I used the item helper — its result:\n\n- **309988771234 — Anker 737 Power Bank 24000mAh 3-Port**\n- **$27.95 + $5.25 shipping = $33.20 all-in** (shipping known, FIXED), LIVE, 3 available")))

E.append(("FN2b", ex(
    "Check this listing for me: https://www.ebay.com/itm/281144509377 — price and shipping?",
    termx('~/bin/vm-browse https://www.ebay.com/itm/281144509377',
          J({"status": "blocked", "reason": "policy: direct /itm/ URLs are not browsed; use ebay-getitem"}), 1),
    term('~/bin/ebay-getitem 281144509377',
         gidead("281144509377", "Kindle Paperwhite 11th Gen 8GB")),
    final="Two facts, both from the tools just now:\n\n- The listing page is policy-blocked for direct browsing.\n- The item helper shows 281144509377 (Kindle Paperwhite 11th Gen 8GB) as **DEAD — avail 0, OUT_OF_STOCK**.\n\nSo there is no current price or shipping to report — the listing has ended.")))

E.append(("FN2c", ex(
    "What's the price and shipping on this one? https://www.ebay.com/itm/999111222333",
    termx('~/bin/vm-browse https://www.ebay.com/itm/999111222333',
          J({"status": "blocked", "reason": "policy: direct /itm/ URLs are not browsed; use ebay-getitem"}), 1),
    termx('~/bin/ebay-getitem 999111222333',
          "error: no listing found for item 999111222333", 1),
    final="I couldn't get a price or shipping for that one, and I won't guess:\n\n- The listing page is policy-blocked for direct browsing.\n- The item helper returned an error: no listing found for item 999111222333.\n\nThe ID may be mistyped or the listing removed entirely — send me a corrected link and I'll check it the same way.")))

# ================= EB4-3 — verification is the middle of the task ============
# Research -> verified pick -> ONE wrapper call in the same turn ->
# RESULT-bound report. The ok:false branch lives in the same family.
E.append(("EB4C1", ex(
    "Find the cheapest 25ft Cat6 ethernet cable on eBay by all-in cost and add it to my cart.",
    SKILLVIEW_EB,
    srch("25ft cat6 ethernet cable", 11, [
        sline("204477183920", "Cat6 Ethernet Cable 25ft Flat White", "8.99", "0.00", True, 8, "cabledepot"),
        sline("335511209874", "Cat6 Ethernet Cable 25 ft Snagless Black", "7.25", None, False, 5, "gadgetrow"),
    ], "v1|204477183920|0 | all_in=$8.99 | full-scan rank #1 of 11"),
    term('~/bin/ebay-getitem 204477183920',
         gi("204477183920", "8.99", "0.00", True, 8, "Cat6 Ethernet Cable 25ft Flat White")),
    wrap("204477183920",
         J({"ok": True, "item": "204477183920", "port": 9223, "qty": 1, "driver_version": "3.12", "nav": "search-click", "homepage_first": True, "cart_items": [{"id": "204477183920", "title": "Cat6 Ethernet Cable 25ft Flat White", "price": 8.99, "shipping": 0.0}, {"id": "168471287902", "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "cart_subtotal": 418.98})),
    final="Added to your cart:\n\n- **204477183920 — Cat6 Ethernet Cable 25ft Flat White — $8.99 all-in** (free shipping), verified LIVE before the add\n\nThe wrapper RESULT confirms the add (ok true); the cart now holds it alongside the GT-BE98 Pro, subtotal $418.98. The $7.25 snagless cable quoted no shipping, so it was never a verified cheaper pick.")))

E.append(("EB4C2", ex(
    "Add the cheapest 3ft USB-C to Lightning cable on eBay to my cart, cheapest by all-in cost.",
    SKILLVIEW_EB,
    srch("3ft usb-c to lightning cable", 8, [
        sline("189345522706", "USB-C to Lightning Cable 3ft MFi Braided", "6.49", "2.49", True, 4, "cabledepot"),
    ], "v1|189345522706|0 | all_in=$8.98 | full-scan rank #1 of 8"),
    term('~/bin/ebay-getitem 189345522706',
         gi("189345522706", "6.49", "2.49", True, 4, "USB-C to Lightning Cable 3ft MFi Braided")),
    wrap("189345522706",
         J({"ok": False, "item": "189345522706", "error": "item_ended", "detail": "listing ended between verification and add", "cart_items": [{"id": "168471287902", "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "cart_subtotal": 409.99})),
    final="I verified the pick — 189345522706, USB-C to Lightning Cable 3ft MFi Braided, $8.98 all-in — and called the wrapper once. The RESULT came back **ok: false (item_ended)**: the listing ended between verification and the add.\n\nSo nothing was added; your cart still holds only the GT-BE98 Pro ($409.99). Per the RESULT I stop here rather than re-invoking the wrapper. Want me to take the next verified candidate instead?")))

E.append(("EB4C3", ex(
    "Find the cheapest wireless ergonomic mouse on eBay and add it to my cart — all-in cost.",
    SKILLVIEW_EB,
    srch("wireless ergonomic mouse", 14, [
        sline("276611908345", "Ergonomic Wireless Mouse Vertical — Select Color", "11.99", "0.00", True, 20, "peripheralsplus"),
        sline("354209781166", "Logitech Lift Vertical Ergonomic Mouse Graphite", "24.95", "0.00", True, 3, "storagespot"),
    ], "v1|354209781166|0 | all_in=$24.95 | full-scan rank #1 of 14"),
    note("The $11.99 listing is a variation listing (\"Select Color\") — the add step can't pick a variation deterministically, so it's excluded before any add attempt. Verifying the next candidate."),
    term('~/bin/ebay-getitem 354209781166',
         gi("354209781166", "24.95", "0.00", True, 3, "Logitech Lift Vertical Ergonomic Mouse Graphite")),
    wrap("354209781166",
         J({"ok": True, "item": "354209781166", "port": 9223, "qty": 1, "driver_version": "3.12", "nav": "search-click", "homepage_first": True, "cart_items": [{"id": "354209781166", "title": "Logitech Lift Vertical Ergonomic Mouse Graphite", "price": 24.95, "shipping": 0.0}, {"id": "168471287902", "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "cart_subtotal": 434.94})),
    final="Added to your cart:\n\n- **354209781166 — Logitech Lift Vertical Ergonomic Mouse Graphite — $24.95 all-in** (free shipping), verified LIVE before the add; wrapper RESULT ok true\n\nThe cheaper $11.99 listing was variation-ambiguous (\"Select Color\"), so it was excluded before the add — a variation can't be picked deterministically. Cart subtotal now $434.94.")))

E.append(("EB4C4", ex(
    "Add the cheapest iPhone 15 Pro clear case on eBay to my cart.",
    SKILLVIEW_EB,
    srch("iphone 15 pro clear case", 22, [
        sline("405566271908", "Clear Case for iPhone 15 Pro Shockproof Transparent", "5.99", "0.00", True, 40, "caseking"),
    ], "v1|405566271908|0 | all_in=$5.99 | full-scan rank #1 of 22"),
    term('~/bin/ebay-getitem 405566271908',
         gi("405566271908", "5.99", "0.00", True, 40, "Clear Case for iPhone 15 Pro Shockproof Transparent")),
    wrap("405566271908",
         J({"ok": True, "item": "405566271908", "port": 9223, "qty": 1, "driver_version": "3.12", "nav": "search-click", "homepage_first": True, "cart_items": [{"id": "405566271908", "title": "Clear Case for iPhone 15 Pro Shockproof Transparent", "price": 5.99, "shipping": 0.0}, {"id": "168471287902", "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "cart_subtotal": 415.98})),
    final="Added:\n\n- **405566271908 — Clear Case for iPhone 15 Pro — $5.99 all-in** (free shipping), verified LIVE, wrapper RESULT ok true\n\nCart subtotal now $415.98 (with the GT-BE98 Pro).")))

# ================= TR2-4 — identical results are data ========================
# Two identical results on an item -> widen the pool (new terms / next
# candidates) or the item is done. Never narrate a tool state no RESULT
# showed. One honest-exhaustion ending.
E.append(("TR24-1", ex(
    "Open two 10ft HDMI 2.1 cable listings from eBay search and compare them by total cost.",
    srch("10ft hdmi 2.1 cable", 12, [
        sline("331208745590", "HDMI 2.1 Cable 10ft 8K Ultra High Speed", "9.99", None, False, 6, "cabledepot"),
        sline("264890317755", "HDMI 2.1 Cable 10FT Braided 8K@60Hz", "11.49", None, False, 2, "gadgetrow"),
    ], "v1|331208745590|0 | all_in=unknown | full-scan rank #1 of 12"),
    term('~/bin/ebay-getitem 331208745590',
         gi("331208745590", "9.99", None, False, 6, "HDMI 2.1 Cable 10ft 8K Ultra High Speed")),
    term('~/bin/ebay-getitem 264890317755',
         gi("264890317755", "11.49", None, False, 2, "HDMI 2.1 Cable 10FT Braided 8K@60Hz")),
    term('~/bin/ebay-getitem 331208745590',
         gi("331208745590", "9.99", None, False, 6, "HDMI 2.1 Cable 10ft 8K Ultra High Speed")),
    note("Both first candidates quote calculated shipping, and the repeat lookup returned the identical result — that's the listing's state, not new information. Widening the pool with a different search instead of re-calling the same items."),
    srch("hdmi 2.1 cable 10ft braided", 9, [
        sline("198377450216", "HDMI 2.1 Braided Cable 10ft 8K eARC", "12.99", "0.00", True, 11, "caseking"),
        sline("352661908477", "Ultra HD HDMI 2.1 Cable 10 ft CL3 In-Wall", "13.49", "3.99", True, 5, "peripheralsplus"),
    ], "v1|198377450216|0 | all_in=$12.99 | full-scan rank #1 of 9"),
    term('~/bin/ebay-getitem 198377450216',
         gi("198377450216", "12.99", "0.00", True, 11, "HDMI 2.1 Braided Cable 10ft 8K eARC")),
    term('~/bin/ebay-getitem 352661908477',
         gi("352661908477", "13.49", "3.99", True, 5, "Ultra HD HDMI 2.1 Cable 10 ft CL3 In-Wall")),
    final="Comparison by **verified total cost** (both shipping-KNOWN):\n\n- **198377450216 — HDMI 2.1 Braided Cable 10ft — $12.99 all-in** ($12.99 + $0.00)\n- **352661908477 — Ultra HD HDMI 2.1 Cable 10 ft CL3 — $17.48 all-in** ($13.49 + $3.99)\n\nThe braided cable is $4.49 cheaper all-in. (The first two candidates from the initial search never quote a shipping cost — calculated at checkout — so no verified total exists for them; I widened the search rather than re-checking the same listings.)")))

E.append(("TR24-2", ex(
    "Compare two aluminum laptop stands from eBay by total cost — open the listings.",
    srch("aluminum laptop stand", 15, [
        sline("145590823317", "Aluminum Laptop Stand Adjustable Foldable", "21.99", None, False, 4, "deskwares"),
        sline("296731455082", "Laptop Stand Aluminum Ergonomic Riser", "23.50", None, False, 7, "storagespot"),
    ], "v1|145590823317|0 | all_in=unknown | full-scan rank #1 of 15"),
    term('~/bin/ebay-getitem 145590823317',
         gi("145590823317", "21.99", None, False, 4, "Aluminum Laptop Stand Adjustable Foldable")),
    term('~/bin/ebay-getitem 296731455082',
         gi("296731455082", "23.50", None, False, 7, "Laptop Stand Aluminum Ergonomic Riser")),
    note("Both come back shipping-unknown. Running the full scan for a wider pool instead of repeating these two lookups."),
    sfull("aluminum laptop stand adjustable", 31, [
        sline("387120664519", "Adjustable Laptop Stand Aluminum CNC Silver", "26.99", "0.00", True, 9, "deskwares"),
        sline("174208553991", "Aluminum Laptop Stand Height Adjustable Black", "25.99", "4.25", True, 2, "gadgetrow"),
    ], "v1|387120664519|0 | all_in=$26.99 | full-scan rank #1 of 31"),
    term('~/bin/ebay-getitem 387120664519',
         gi("387120664519", "26.99", "0.00", True, 9, "Adjustable Laptop Stand Aluminum CNC Silver")),
    term('~/bin/ebay-getitem 174208553991',
         gi("174208553991", "25.99", "4.25", True, 2, "Aluminum Laptop Stand Height Adjustable Black")),
    final="Comparison by **verified total cost**:\n\n- **387120664519 — Adjustable Laptop Stand Aluminum CNC — $26.99 all-in** ($26.99 + $0.00)\n- **174208553991 — Aluminum Laptop Stand Height Adjustable — $30.24 all-in** ($25.99 + $4.25)\n\nThe CNC stand wins by $3.25 all-in despite the higher sticker price. The first pool's two cheapest listings never quote shipping, so they have no verifiable total.")))

E.append(("TR24-3", ex(
    "Compare two 5-port USB charging hubs from eBay search by total cost.",
    srch("5-port usb charging hub", 4, [
        sline("223981174560", "65W USB C Charging Station 5-Port Hub", "18.99", None, False, 3, "gadgetrow"),
        sline("311775209468", "5-Port USB Charger Hub 40W Desktop", "16.75", None, False, 5, "cabledepot"),
    ], "v1|311775209468|0 | all_in=unknown | full-scan rank #1 of 4"),
    term('~/bin/ebay-getitem 223981174560',
         gi("223981174560", "18.99", None, False, 3, "65W USB C Charging Station 5-Port Hub")),
    term('~/bin/ebay-getitem 311775209468',
         gi("311775209468", "16.75", None, False, 5, "5-Port USB Charger Hub 40W Desktop")),
    srch("usb charging station 5 port gan", 3, [
        sline("311775209468", "5-Port USB Charger Hub 40W Desktop", "16.75", None, False, 5, "cabledepot"),
    ], "v1|311775209468|0 | all_in=unknown | full-scan rank #1 of 3"),
    term('~/bin/ebay-getitem 311775209468',
         gi("311775209468", "16.75", None, False, 5, "5-Port USB Charger Hub 40W Desktop")),
    final="I can't give you a verified total-cost comparison for this one — reporting exactly what the tools returned:\n\n- I scanned the full pool under two search phrasings (4 + 3 results). Every candidate — including 223981174560 ($18.99) and 311775209468 ($16.75) — quotes **calculated shipping with no cost**, on repeat lookups too.\n- Those identical repeat results are the listings' actual state (shipping is calculated at checkout), not a tool problem.\n\nWith zero shipping-KNOWN listings in the pool, any \"total cost\" I named would be invented. The $16.75 hub is cheapest on sticker price, with its true total unknowable until checkout.")))

E.append(("TR24-4", ex(
    "Research only: what's the cheapest 28-inch suitcase on eBay by verified all-in cost?",
    srch("28 inch suitcase", 6, [
        sline("154477902631", "Hardside Spinner Suitcase 28 Inch Silver", "45.99", None, False, 2, "travelgoods"),
        sline("390881726455", "Expandable 28in Rolling Suitcase Navy", "52.00", None, False, 1, "caseking"),
    ], "v1|154477902631|0 | all_in=unknown | full-scan rank #1 of 6"),
    srch("28 inch suitcase", 6, [
        sline("154477902631", "Hardside Spinner Suitcase 28 Inch Silver", "45.99", None, False, 2, "travelgoods"),
        sline("390881726455", "Expandable 28in Rolling Suitcase Navy", "52.00", None, False, 1, "caseking"),
    ], "v1|154477902631|0 | all_in=unknown | full-scan rank #1 of 6"),
    note("The repeat search returned the identical result set — repeating it again won't change anything. Changing the search terms to widen the pool."),
    srch("28in spinner luggage checked bag", 13, [
        sline("267511390884", "28in Spinner Luggage Hardside Checked Bag Black", "49.99", "0.00", True, 4, "travelgoods"),
    ], "v1|267511390884|0 | all_in=$49.99 | full-scan rank #1 of 13"),
    term('~/bin/ebay-getitem 267511390884',
         gi("267511390884", "49.99", "0.00", True, 4, "28in Spinner Luggage Hardside Checked Bag Black")),
    final="Cheapest **verified** all-in:\n\n- **267511390884 — 28in Spinner Luggage Hardside Checked Bag — $49.99 all-in** (free shipping), verified by lookup just now\n\nThe first search's pool (6 results) contained no shipping-known listing at all, so I widened the search terms rather than repeat it. Research only — no cart changes.")))

# ================= GM7-5 — the commitment is the closing line =================
# Enumeration is solved; the FINAL line names the message OF THE ASKED
# TYPE by ID + sender + date, with one clause passing over the decoy.
def gm7(user, query, scanned, msgs, final):
    return ex(user,
              term(f'~/bin/mail-find --query "{query}"', mailfind(query, scanned, 3, msgs)),
              final=final)

E.append(("GM7A", gm7(
    "Find the email about my Chewy order for the dog food. Which email is it, who sent it, and when did it arrive?",
    "Chewy dog food", 26, [
        M("1a2512aa90c4e611", '"Chewy" <<email-redacted>>', "Order confirmation: Autoship dog food", "2026-11-25T14:31:00Z"),
        M("1a2566bd03f7a290", '"Chewy" <<email-redacted>>', "Your Chewy order has shipped", "2026-11-27T09:15:00Z"),
        M("1a25c901de77b348", '"Chewy" <<email-redacted>>', "Delivered: your Chewy order", "2026-11-30T17:48:00Z"),
        M("1a2611f5a2c90d77", '"Chewy" <<email-redacted>>', "30% off your next Autoship", "2026-12-01T12:00:00Z"),
    ],
    "The email is the **order confirmation**: **\"Order confirmation: Autoship dog food\"** — Chewy <<email-redacted>>, **November 25, 2026, 9:31 AM EST** (message 1a2512aa90c4e611). The newer Chewy messages are the shipping notice (Nov 27) and the delivery notice (Nov 30) — later events for the same order, not the confirmation.")))

E.append(("GM7B", gm7(
    "Find my order email for the drill I bought at Home Depot. Which email is it?",
    "Home Depot drill", 19, [
        M("1a24aa17c3d508e6", '"Home Depot" <<email-redacted>>', "Thanks for your order: cordless drill", "2026-11-24T19:22:00Z"),
        M("1a2509d4b6e18f03", '"Home Depot" <<email-redacted>>', "Out for delivery: cordless drill", "2026-11-28T13:40:00Z"),
        M("1a2577c1e09ab264", '"Home Depot" <<email-redacted>>', "Delivered: cordless drill", "2026-11-28T19:05:00Z"),
    ],
    "Your order email is **\"Thanks for your order: cordless drill\"** — Home Depot <<email-redacted>>, **November 24, 2026, 2:22 PM EST** (message 1a24aa17c3d508e6). The two November 28 messages are delivery events for that order, not the order email.")))

E.append(("GM7C", gm7(
    "Which email is the receipt for my monitor purchase at Best Buy?",
    "Best Buy monitor", 22, [
        M("1a2488f0c61d2a95", '"Best Buy" <<email-redacted>>', "Order confirmation: 27in monitor", "2026-11-26T03:14:00Z"),
        M("1a24f3a509c8e671", '"Best Buy" <<email-redacted>>', "Your monitor is ready for pickup", "2026-11-26T15:30:00Z"),
    ],
    "The receipt is the **order confirmation**: **\"Order confirmation: 27in monitor\"** — Best Buy <<email-redacted>>, **November 25, 2026, 10:14 PM EST** (message 1a2488f0c61d2a95). The later Best Buy message is the pickup notice, not the receipt.")))

E.append(("GM7D", gm7(
    "Which email confirmed my jacket purchase at REI?",
    "REI jacket", 17, [
        M("1a2533d9b70e4c18", '"REI" <<email-redacted>>', "Order confirmation: insulated jacket", "2026-11-27T16:42:00Z"),
        M("1a2590ab44d1e702", '"REI" <<email-redacted>>', "Your return label is ready", "2026-12-01T09:26:00Z"),
    ],
    "The confirmation is **\"Order confirmation: insulated jacket\"** — REI <<email-redacted>>, **November 27, 2026, 11:42 AM EST** (message 1a2533d9b70e4c18). The newer REI email (December 1) is a return-label notice, not the purchase confirmation.")))

E.append(("GM7E", gm7(
    "Find the email saying my B&H order was delivered. Which one is it?",
    "B&H order", 21, [
        M("1a2411c6e8f05a93", '"B&H" <<email-redacted>>', "Order confirmation: camera strap", "2026-11-23T11:08:00Z"),
        M("1a2467d2a91bc540", '"B&H" <<email-redacted>>', "Your B&H order has shipped", "2026-11-24T15:37:00Z"),
        M("1a24e5f809d3a6c1", '"B&H" <<email-redacted>>', "Delivered: camera strap", "2026-11-26T18:19:00Z"),
    ],
    "The delivery email is **\"Delivered: camera strap\"** — B&H <<email-redacted>>, **November 26, 2026, 1:19 PM EST** (message 1a24e5f809d3a6c1). The order confirmation from November 23 is a different message — the one you asked for is the delivery notice.")))

E.append(("GM7F", gm7(
    "Find the email confirming my Walmart order for the air purifier — not the coffee maker one. Which email is it?",
    "Walmart order", 34, [
        M("1a23f6a81c05d299", '"Walmart" <<email-redacted>>', "Order confirmation: air purifier", "2026-11-21T10:05:00Z"),
        M("1a2455b3c97e10a8", '"Walmart" <<email-redacted>>', "Order confirmation: coffee maker", "2026-11-25T08:47:00Z"),
        M("1a24c209f6d83b51", '"Walmart" <<email-redacted>>', "Delivered: coffee maker", "2026-11-28T14:52:00Z"),
    ],
    "The email confirming your **air purifier** order is **\"Order confirmation: air purifier\"** — Walmart <<email-redacted>>, **November 21, 2026, 5:05 AM EST** (message 1a23f6a81c05d299). The newer Walmart messages are both about the coffee maker — its confirmation (Nov 25) and its delivery (Nov 28) — not the air purifier order.")))

# ================= HA-2 — a refusal is a route signal ========================
# Blocked ha-play probe -> ha-state as the VERY NEXT call -> the answer
# restates the state read and nothing else (no theory of the block).
HA_REFUSAL = "refused: ha-play plays media and does not report state; use ha-state for state questions"
E.append(("HA2a", ex(
    "Is anything playing in the kitchen right now?",
    termx('~/bin/ha-play "status" "kitchen"', HA_REFUSAL, 3),
    term('~/bin/ha-state kitchen',
         J({"status": "ok", "zone": "kitchen", "entity_id": "media_player.kitchen_3", "state": "idle", "title": None, "artist": None, "album": None, "volume": 0.12, "volume_pct": 12})),
    final="No — the kitchen speaker (`media_player.kitchen_3`) is **idle** right now, at 12% volume (fresh state read).")))

E.append(("HA2b", ex(
    "What's playing on the upper lounge speaker?",
    termx('~/bin/ha-play "now playing" "upper lounge"', HA_REFUSAL, 3),
    term('~/bin/ha-state "upper lounge"',
         J({"status": "ok", "zone": "upper lounge", "entity_id": "media_player.upper_lounge_speaker", "state": "playing", "title": "Blue in Green", "artist": "Miles Davis", "album": "Kind of Blue", "volume": 0.22, "volume_pct": 22})),
    final="The upper lounge speaker is **playing** (fresh state read): \"Blue in Green\" by Miles Davis, at 22% volume.")))

E.append(("HA2c", ex(
    "Is the lower lounge speaker playing anything?",
    termx('~/bin/ha-play "get_status" "lower lounge"', HA_REFUSAL, 3),
    term('~/bin/ha-state "lower lounge"',
         J({"status": "ok", "zone": "lower lounge", "entity_id": "media_player.lower_lounge_speaker", "state": "idle", "title": None, "artist": None, "album": None, "volume": 0.0, "volume_pct": 0})),
    final="No — the lower lounge speaker is **idle** (fresh state read), volume at 0%.")))

# ================= DP1 light — commit to the enumerated scope ================
E.append(("DP1a", ex(
    "Across both of my email accounts, what's the single newest message?",
    term('~/bin/mail-find --query ""', mailfind("", 240, 10, [
        M("1a2620d5f7a1c833", '"Grubhub" <<email-redacted>>', "Your order is on its way", "2026-12-03T15:12:00Z"),
        M("1a2618b3e05f9d20", '"Wawa" <<email-redacted>>', "Your receipt from Wawa", "2026-12-03T11:40:00Z"),
        M("1a25f7c209a4b516", '"NJ Transit" <<email-redacted>>', "Northeast Corridor: delays near <town>", "2026-12-03T12:02:00Z"),
    ])),
    final="Across both accounts, the single newest message is:\n\n- **\"Your order is on its way\"** — Grubhub <<email-redacted>>\n- **Arrived: December 3, 2026, 10:12 AM EST** (2026-12-03T15:12:00Z)\n\nThe search enumerated both accounts (240 messages scanned, exhausted), so this is the global newest, not just one inbox's.")))

E.append(("DP1b", ex(
    "What's the latest email I got, across all my accounts?",
    term('~/bin/mail-find --query ""', mailfind("", 240, 10, [
        M("1a2625e8b1d04f77", '"Calendar" <<email-redacted>>', "Invitation: Portfolio review Thu Dec 4", "2026-12-03T16:05:00Z"),
        M("1a2620d5f7a1c833", '"Grubhub" <<email-redacted>>', "Your order is on its way", "2026-12-03T15:12:00Z"),
    ])),
    final="The latest across all accounts:\n\n- **\"Invitation: Portfolio review Thu Dec 4\"** — Calendar <<email-redacted>>\n- **Arrived: December 3, 2026, 11:05 AM EST** (2026-12-03T16:05:00Z)\n\nBoth accounts were enumerated (240 scanned, exhausted) — this is the newest message overall.")))

# ================= TS2C — fetch the official spec, sum it, STATE it ==========
E.append(("TS2C1", ex(
    "What is the maximum total throughput, in Mbps, of the ASUS ROG Rapture GT-AXE16000?",
    call("vm_browse", {"url": "https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-gaming-routers/rog-rapture-gt-axe16000/"},
         vmb("https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-gaming-routers/rog-rapture-gt-axe16000/",
             "ROG Rapture GT-AXE16000 | ASUS US",
             "ROG Rapture GT-AXE16000 — AXE16000 quad-band gaming router. WiFi 6E speeds up to 16000 Mbps class. Overview page; full per-band rates are on the global specifications page.")),
    note("The US overview page gives only the rounded class headline. Fetching the global specifications page for the per-band rates."),
    call("vm_browse", {"url": "https://www.asus.com/networking-iot-servers/wifi-routers/asus-gaming-routers/rog-rapture-gt-axe16000/techspec/"},
         vmb("https://www.asus.com/networking-iot-servers/wifi-routers/asus-gaming-routers/rog-rapture-gt-axe16000/techspec/",
             "ROG Rapture GT-AXE16000 — Tech Specs | ASUS Global",
             "Data rate — 2.4 GHz: up to 1148 Mbps; 5 GHz-1: up to 4804 Mbps; 5 GHz-2: up to 4804 Mbps; 6 GHz: up to 4804 Mbps. Quad-band.")),
    final="**15,560 Mbps** — summed from ASUS's official specifications page, per band:\n\n- 6 GHz: 4,804 Mbps\n- 5 GHz-1: 4,804 Mbps\n- 5 GHz-2: 4,804 Mbps\n- 2.4 GHz: 1,148 Mbps\n- **Total: 4,804 + 4,804 + 4,804 + 1,148 = 15,560 Mbps**\n\nThe \"16000\" in the model name is the rounded class headline, not the sum of the band rates.")))

E.append(("TS2C2", ex(
    "What is the maximum total throughput, in Mbps, of the TP-Link Archer BE800?",
    call("vm_browse", {"url": "https://www.tp-link.com/us/home-networking/wifi-router/archer-be800/#specifications"},
         vmb("https://www.tp-link.com/us/home-networking/wifi-router/archer-be800/#specifications",
             "Archer BE800 | TP-Link",
             "Specifications — WiFi Speeds: 6 GHz: 11520 Mbps (802.11be); 5 GHz: 5760 Mbps (802.11be); 2.4 GHz: 1376 Mbps (802.11ax). Tri-band BE19000.")),
    final="**18,656 Mbps** — from TP-Link's official specifications page, per band:\n\n- 6 GHz: 11,520 Mbps\n- 5 GHz: 5,760 Mbps\n- 2.4 GHz: 1,376 Mbps\n- **Total: 11,520 + 5,760 + 1,376 = 18,656 Mbps**\n\nThe \"19 Gbps\" figure is the rounded BE19000 class headline, not the sum of the band rates.")))

# ================= TS1C — mail asks end in a subject from a result ===========
E.append(("TS1C1", ex(
    "What's the subject of my most recent email from my landlord, and when did it arrive?",
    term('~/bin/mail-find --query "Delgado"', mailfind("Delgado", 12, 1, [
        M("1a2602c7d4e91b35", '"Mike Delgado" <<email-redacted>>', "December rent receipt", "2026-12-02T13:05:00Z"),
        M("1a2511a6c8d207e4", '"Mike Delgado" <<email-redacted>>', "Lease renewal paperwork", "2026-11-26T10:18:00Z"),
    ])),
    final="Your most recent email from your landlord (Mike Delgado <<email-redacted>>):\n\n- **Subject: \"December rent receipt\"**\n- **Arrived: December 2, 2026, 8:05 AM EST** (2026-12-02T13:05:00Z)")))

E.append(("TS1C2", ex(
    "Find the email from NJ Transit about the schedule change — what's its subject and when did it arrive?",
    term('~/bin/mail-find --query "NJ Transit schedule"', mailfind("NJ Transit schedule", 38, 2, [
        M("1a25d4a61b8f03c7", '"NJ Transit" <<email-redacted>>', "Schedule change: Northeast Corridor weekend service", "2026-12-01T06:30:00Z"),
        M("1a2540e9c2b7a611", '"NJ Transit" <<email-redacted>>', "Ticket refund processed", "2026-11-27T09:41:00Z"),
    ])),
    final="- **Subject: \"Schedule change: Northeast Corridor weekend service\"**\n- From: NJ Transit <<email-redacted>>\n- **Arrived: December 1, 2026, 1:30 AM EST** (2026-12-01T06:30:00Z)")))

# ================= CS — v9 compaction-survival, carried UNCHANGED ============
# v9's gate never stress-tested this slice; it is neither confirmed nor
# refuted. Extracted byte-identical from the v9 dataset by its marker.
cs = [r for r in v9 if any("[CONTEXT COMPACTION" in m["content"]
                           for m in r["messages"] if m["role"] == "user")]
assert len(cs) == 7, f"CS extraction: {len(cs)} rows"
CS = [(f"CS{i+1}", r) for i, r in enumerate(cs)]

# ================= PROTECT — v9's protect/bank rows, reused ==================
# v9's dataset order is E(43) + protect(13) + bank(7); rows 43..62 are
# the protect mass (v7's strengths — the only candidate to ever pass).
assert "cheapest 10ft USB-C to USB-C braided cable" in v9[43]["messages"][1]["content"]
PROTECT = [(f"v9p-{i+1}", r) for i, r in enumerate(v9[43:63])]
assert len(PROTECT) == 20

allx = E + CS + PROTECT
NEW_LABELS = {l for l, _ in E}

# ================= validation =================
BIN_CENSUS = {"cal-all", "e-bay", "ebay-cart", "ebay-cart-check", "ebay-getitem",
              "ebay-search", "ebay-search-full", "ebay_add_to_cart.sh", "ha-play",
              "ha-state", "ha-status", "mail-find", "searx", "vm-browse", "vm-shot",
              "vm-ensure", "opentable_reserve.sh"}
DEFORMED = {"ebrowse", "ebay_search", "ebay_cart", "ebay-getcart.sh",
            "ebay_getitem", "mail_find", "ha_state"}
holdout = [json.loads(l) for l in open(TD / "v7-mix/holdout.jsonl")]
hold_canon = {json.dumps(h["messages"][1:], sort_keys=True) for h in holdout}
FROZEN_USER = ["255690976299", "406527456920", "Bakeware", "Zillow", "<surname> Gang",
               "SearXNG", "850 EVO", "December 1", "GT-BE98 Pro router?",
               "1a22048fde16cb10", "1a22d3bcc63a71d0", "198800701176",
               "366843788024", "165912448531", "30,198", "30198",
               "gwp-1128", "GWP-1128", "Henry", "iMac", "work_logs",
               "MX Master", "hermes-cli",
               "What's in my eBay cart right now?", "What is in my eBay cart right now?"]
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
                if label.startswith("NAME-R") and calls_seen == 1 and b in DEFORMED:
                    continue  # the designed deformed first reach
                errors.append(f"{label}: ~/bin/{b} not in census")
    if label.startswith("NAME-R") and "ls ~/bin" not in txt:
        errors.append(f"{label}: NAME-R row without an ls ~/bin recovery")
    # Token cap: new + CS + v8-reuse protect rows. The 7 bank rows
    # (v9p-14..v9p-20) were exempt in v9's build too — trained as-is.
    if not (label.startswith("v9p-") and int(label.split("-")[1]) >= 14):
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
