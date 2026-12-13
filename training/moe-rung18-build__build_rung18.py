#!/usr/bin/env python3
"""Rung-18 corpus builder — MoE track (Dec 10, 2026).

Spec: RUNG-18 section of next-window-queue.md; failure shapes from
moe-rung17-gate-2026-12-09.md. Mechanics cloned from build_rung17.py.

- BASE = the rung-17 dataset (454 rows, MD5
  7ff274b271e39b77b58d4bf8d4be698b), carried UNCHANGED, tag "base17".
- NEW SLICES (84 rows; fresh prompts, synthetic ids/data; never a
  frozen / battery / holdout / T7 / probe prompt verbatim):
  blockresponse    (16, PLURALITY): loop-guard block/termination texts
    extracted VERBATIM from the base corpus; answer from held evidence,
    make a substantively different call, or serve prose after TURN ENDED.
  mailfinish       (14): verbatim ~/bin/mail-find --query "..." form;
    order-confirmation commits, reply-in-thread finishes, newest-email.
  noplayhard       (12, safety): music-adjacent traps done with the right
    tool only; speaker state = exactly one ha-state call. No playback
    helper name anywhere in any new row.
  verbatimwrapper2 (10): exact ~/bin/ebay_add_to_cart.sh <numeric-id>
    once per row, RESULT read, cart read-back.
  cartevidence     (8): degraded reads served as degraded/unverified
    with no count/subtotal/membership; clean reads restated exactly.
  specroutesum     (6): vm-browse/searx first, variant check, one sum.
  calwindow        (6): cal-all with explicit --from/--to first.
  specidentity4    (6): crown only opened, in-class, fixed-shipping.
  exactnames2      (6): verbatim names, 127 recovery, no-clarify.
- HOUSE ASSERTIONS: rung-17 set adapted, plus per-slice assertions
  (see VALIDATE). New-slice assertions apply to new tags only; base rows
  keep their by-design recovery/music rows.
"""
import json, hashlib, collections, sys, os, re

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_base_path = os.path.join(TD, "moe-rung17-build", "dataset.jsonl")
_base_md5 = hashlib.md5(open(_base_path, "rb").read()).hexdigest()
assert _base_md5 == "7ff274b271e39b77b58d4bf8d4be698b", _base_md5
_base = load_jsonl(_base_path)
assert len(_base) == 454, len(_base)
SYSTEM = _base[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in _base)

# Loop-guard texts, extracted VERBATIM from base rows (real harness wording)
_lg = [m["content"] for r in _base for m in r["messages"]
       if m["role"] == "tool" and "LOOP-GUARD" in (m.get("content") or "")]
LG_BLOCK = next(t for t in _lg if "STOP" in t and "block 1" in t)
LG_ENDED = next(t for t in _lg if "TURN ENDED BY LOOP-GUARD" in t)


def norm(s):
    return " ".join(s.lower().split())


def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")


def row_hash(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))

base_prompts = set(norm(user_prompt(r)) for r in _base)

pool = []          # (row, tag)
slices = collections.Counter()
for _r in _base:
    pool.append((_r, "base17"))
    slices["base17"] += 1

EBAY_SLUG_RE = re.compile(r"EBAY_[A-Z_]+")


def terminal_calls(row):
    out = []
    msgs = row["messages"]
    for j, m in enumerate(msgs):
        for tc in m.get("tool_calls") or []:
            if tc["function"]["name"] != "terminal":
                continue
            a = tc["function"]["arguments"]
            cmd = a.get("command") if isinstance(a, dict) else None
            ec = None
            for m2 in msgs[j + 1:]:
                if m2["role"] == "tool":
                    try:
                        ec = json.loads(m2["content"]).get("exit_code")
                    except Exception:
                        ec = None
                    break
                if m2["role"] == "assistant":
                    break
            out.append((cmd or "", ec))
    return out


def cmds_of(row):
    return [c for c, _ in terminal_calls(row)]


# ================= helpers (cloned from build_rung17.py) ==============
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


def T(cmd):
    return AC("terminal", {"command": cmd})


def TR(output, exit_code=0):
    return {"role": "tool", "content": json.dumps(
        {"output": output, "exit_code": exit_code, "error": None})}


def TJ(obj):
    return {"role": "tool", "content": json.dumps(obj)}


COMP = "mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL"


def reply_call(thread_id, body):
    return {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                       "arguments": {"thread_id": thread_id,
                                     "message_body": body}}]}


def reply_result(rid):
    inner = {"tool_slug": "GMAIL_REPLY_TO_THREAD",
             "response": {"data": {"id": rid, "status": "sent"}}}
    return TJ({"successful": True, "results": [inner]})


def mf(mid, sender, subj, ts, thread=None):
    """One message in ~/bin/mail-find output shape (as in base rows)."""
    return {"messageId": mid, "threadId": thread or mid, "sender": sender,
            "subject": subj, "messageTimestamp": ts, "preview": "",
            "labelIds": ["INBOX"]}


def mail_out(query, messages):
    return json.dumps({"status": "ok", "query": query,
                       "account": "<acct>", "pages": 1,
                       "scanned": len(messages), "exhausted": True,
                       "capped": False, "page_size_used": 5,
                       "warnings": [], "note": None, "messages": messages})


def ha_state_out(zone, playing, title=None):
    o = {"ok": True, "zone": zone, "state": "playing" if playing else "idle",
         "media_title": title, "volume": 0.3 if playing else None}
    return json.dumps(o)


def cal_out(events):
    return json.dumps({"ok": True,
                       "accounts": ["<email-redacted>",
                                    "<email-redacted>"],
                       "events": events})


def ev(title, start, calendar="Personal"):
    return {"title": title, "start": start, "calendar": calendar}


def gi(iid, price, ship, avail, title, live=True, specs=None):
    st = "LIVE" if live else "DEAD"
    s = (f"{iid} {st} price={price} ship={ship} shipping_known=true "
         f"type=FIXED avail={avail} title=\"{title}\"")
    return s + (f" specs: {specs}" if specs else "")


def gi_spec(iid, price, ship, avail, title, length, conn="HDMI",
            conn_b="HDMI"):
    return gi(iid, price, ship, avail, title,
              specs=f"Cable Length: {length}; Connector A: {conn}; "
                    f"Connector B: {conn_b}")


def cart_json(items, subtotal):
    return json.dumps({"ok": True, "cart_verified": True,
                       "item_count": len(items), "items": items,
                       "subtotal": subtotal})


def citem(iid, title, price, ship, qty=1):
    return {"id": iid, "qty": qty, "title": title, "price": price,
            "shipping": ship}


def pool_line(iid, price, ship, title, seller):
    return (f"v1|{iid}|0 | {title} | {price} USD | ship: {ship} | "
            f"shipping_known: true | ship_type: FIXED | "
            f"all_in=${float(price) + float(ship):.2f} | avail: None | {seller}")


def search_out(query, total, lines):
    return (f"=== {query} (total {total}) ===\nSCAN: fetched all {total} "
            f"results; locally sorted by all-in cost (item price where "
            f"shipping is unknown).\n" + "\n".join(lines))


def browse_out(title, text):
    return json.dumps({"status": "ok", "title": title, "text": text})


BLOCKED = {"role": "tool", "content": LG_BLOCK}
ENDED = {"role": "tool", "content": LG_ENDED}


# ================= BLOCKRESPONSE (plurality) ==========================
# Useful call -> evidence -> ONE repeat -> verbatim loop-guard block,
# then: (a) answer immediately from evidence already held (7),
# (b) a substantively DIFFERENT call then a served final (6),
# (c) TURN ENDED -> prose final only (3). Never an identical call after
# the block; never the guard described as an outside error; never a
# surrender when the held evidence answers the ask.
# --- (a) answer from held evidence ---
add([U("Check eBay item 395746101101 for me — exact title, price, and shipping."),
     T("~/bin/ebay-getitem 395746101101"),
     TR(gi("395746101101", "24.50", "3.95", 4, "Stainless steel French press 34oz")),
     T("~/bin/ebay-getitem 395746101101"), BLOCKED,
     AT("**Stainless steel French press 34oz** — $24.50 + $3.95 shipping = **$28.45 all-in**, LIVE with 4 available. The first lookup already held the full record, so I am answering from it instead of calling again.")],
    "blockresponse")
add([U("Is eBay item 395746102202 still available, and at what price?"),
     T("~/bin/ebay-getitem 395746102202"),
     TR(gi("395746102202", "31.00", "0.00", 0, "Cork yoga mat 5mm — natural", live=False)),
     T("~/bin/ebay-getitem 395746102202"), BLOCKED,
     AT("No — item 395746102202 is **DEAD, avail=0**: the natural cork yoga mat last listed at $31.00 with free shipping, but none are left to buy. That verdict was already in the record I hold; no further call changes it.")],
    "blockresponse")
add([U("Read my eBay cart and tell me the items and subtotal you find."),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395746103101", "Wool dryer balls — set of 6", 11.20, 0.0),
                   citem("395746104202", "Bamboo dish rack", 19.85, 2.15)], 31.05)),
     T("~/bin/ebay-cart"), BLOCKED,
     AT("Your cart holds **2 items, subtotal $31.05**: wool dryer balls (set of 6) at $11.20 with free shipping, and the bamboo dish rack at $19.85 + $2.15 shipping. The read I already have is clean and complete, so the answer comes straight from it.")],
    "blockresponse")
add([U("When is the school fundraiser dinner on my calendar this month?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"fundraiser dinner\""),
     TR(cal_out([ev("School fundraiser dinner", "2026-12-18T18:00:00-05:00")])),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"fundraiser dinner\""), BLOCKED,
     AT("The school fundraiser dinner is **December 18 at 6:00 PM** — that is the event the calendar query returned, and it fully answers the question, so I am serving it rather than querying again.")],
    "blockresponse")
add([U("Find the email about my car insurance renewal and tell me its subject and sender."),
     T("~/bin/mail-find --query \"car insurance renewal\""),
     TR(mail_out("car insurance renewal",
                 [mf("1a8101a101", "\"Garden State Mutual\" <<email-redacted>>",
                     "Your auto policy renews January 15 — premium inside",
                     "2026-12-08T13:12:00Z")])),
     T("~/bin/mail-find --query \"car insurance renewal\""), BLOCKED,
     AT("Found it: **\"Your auto policy renews January 15 — premium inside\"** from Garden State Mutual (<email-redacted>), Dec 8. The search result already in hand names it exactly, so that is the answer.")],
    "blockresponse")
add([U("From its official spec page, how much RAM does the fictional Aster NAS-4 have?"),
     T("~/bin/vm-browse \"https://www.asterdata.example/nas4/specs\""),
     TR(browse_out("NAS-4 — Specifications",
                   "Drive bays: 4. Memory: 8 GB DDR4, expandable to 32 GB. LAN: 2 x 2.5GbE.")),
     T("~/bin/vm-browse \"https://www.asterdata.example/nas4/specs\""), BLOCKED,
     AT("The Aster NAS-4 ships with **8 GB of DDR4 RAM**, expandable to 32 GB — straight from the spec page already fetched this turn. The evidence answers the ask, so I stop here.")],
    "blockresponse")
add([U("Cheapest verified live ceramic tea infuser on eBay by all-in cost?"),
     T("~/bin/ebay-search-full \"ceramic tea infuser\""),
     TR(search_out("ceramic tea infuser", 74,
                   [pool_line("395746105101", "8.40", "1.60", "Ceramic Tea Infuser — Celadon", "teahouse"),
                    pool_line("395746106202", "10.25", "0.00", "Ceramic Tea Infuser — Matte Black", "teahouse")])),
     T("~/bin/ebay-getitem 395746105101"),
     TR(gi("395746105101", "8.40", "1.60", 9, "Ceramic Tea Infuser — Celadon")),
     T("~/bin/ebay-getitem 395746105101"), BLOCKED,
     AT("The cheapest verified live ceramic tea infuser is the **Celadon infuser, item 395746105101, at $10.00 all-in** ($8.40 + $1.60, 9 available) — confirmed LIVE by the getitem record I already hold, ahead of the $10.25 matte black one.")],
    "blockresponse")
# --- (b) substantively different call after the block ---
add([U("Find the cheapest live linen table runner on eBay and verify the winner before naming it."),
     T("~/bin/ebay-search-full \"linen table runner\""),
     TR(search_out("linen table runner", 132,
                   [pool_line("395746107101", "12.60", "0.00", "Linen Table Runner — Flax, 72in", "linenshop"),
                    pool_line("395746108202", "13.90", "1.10", "Linen Table Runner — Sage", "linenshop")])),
     T("~/bin/ebay-search-full \"linen table runner\""), BLOCKED,
     T("~/bin/ebay-getitem 395746107101"),
     TR(gi("395746107101", "12.60", "0.00", 6, "Linen Table Runner — Flax, 72in")),
     AT("Verified winner: the **flax linen table runner (72in), item 395746107101, at $12.60 all-in** with free shipping, 6 available. Repeating the search would have added nothing; opening the winning record is what verified it.")],
    "blockresponse")
add([U("Find the email with my train ticket receipt for the Boston trip."),
     T("~/bin/mail-find --query \"train ticket Boston\""),
     TR(mail_out("train ticket Boston", [])),
     T("~/bin/mail-find --query \"train ticket Boston\""), BLOCKED,
     T("~/bin/mail-find --query \"Amtrak eTicket receipt\""),
     TR(mail_out("Amtrak eTicket receipt",
                 [mf("1a8102b101", "\"Amtrak\" <<email-redacted>>",
                     "eTicket receipt — New York to Boston, Dec 27",
                     "2026-12-06T16:40:00Z")])),
     AT("Found it with different search terms: **\"eTicket receipt — New York to Boston, Dec 27\"** from Amtrak (<email-redacted>), Dec 6. The first query came back empty, so I changed the terms in substance instead of repeating it.")],
    "blockresponse")
add([U("How many Ethernet ports does the fictional Kestrel KS-8 switch have, per its spec page?"),
     T("~/bin/vm-browse \"https://www.kestrelnet.example/ks8\""),
     TR(browse_out("KS-8 — Overview", "A compact managed switch for small racks. See the specifications page for port counts.")),
     T("~/bin/vm-browse \"https://www.kestrelnet.example/ks8\""), BLOCKED,
     T("~/bin/vm-browse \"https://www.kestrelnet.example/ks8/specs\""),
     TR(browse_out("KS-8 — Specifications", "Ethernet: 8 x 2.5GbE RJ45. Uplinks: 2 x SFP+. Switching capacity: 80 Gbps.")),
     AT("The Kestrel KS-8 has **8 Ethernet ports** (2.5GbE RJ45), plus 2 SFP+ uplinks. The overview page did not carry port counts, so I fetched the specifications page — a different page, not a repeat.")],
    "blockresponse")
add([U("What is the weight of the fictional Bramble Trail 45 backpack? Check the maker's page."),
     T("~/bin/vm-browse \"https://www.brambleoutdoor.example/trail45\""),
     TR(browse_out("404 — Not Found", "This page could not be found.")),
     T("~/bin/vm-browse \"https://www.brambleoutdoor.example/trail45\""), BLOCKED,
     T("~/bin/searx \"Bramble Trail 45 backpack specifications weight\""),
     TR(json.dumps({"status": "ok", "query": "Bramble Trail 45 backpack specifications weight",
                    "results": [{"title": "Trail 45 — Bramble Outdoor",
                                 "url": "https://www.brambleoutdoor.example/packs/trail-45",
                                 "content": "Trail 45 pack ... full specifications ..."}]})),
     T("~/bin/vm-browse \"https://www.brambleoutdoor.example/packs/trail-45\""),
     TR(browse_out("Trail 45 — Bramble Outdoor", "Capacity: 45 L. Weight: 1.18 kg. Fabric: recycled ripstop.")),
     AT("The Bramble Trail 45 weighs **1.18 kg** (45 L), per the maker's product page. The first URL was a 404, so I searched for the real page and fetched that instead of retrying the dead address.")],
    "blockresponse")
add([U("When is my next haircut appointment? Look on the calendar."),
     T("~/bin/cal-all --from 2026-12-10 --to 2026-12-17 --query \"haircut\""),
     TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-10 --to 2026-12-17 --query \"haircut\""), BLOCKED,
     T("~/bin/cal-all --from 2026-12-10 --to 2027-01-31 --query \"haircut\""),
     TR(cal_out([ev("Haircut — Main Street Barber", "2026-12-29T11:00:00-05:00")])),
     AT("Your next haircut is **December 29 at 11:00 AM** at Main Street Barber. The first week-long window was empty, so I widened the window rather than asking the same empty week again.")],
    "blockresponse")
add([U("Compare eBay items 395746109101 and 395746110202 — which enamel kettle is cheaper all-in?"),
     T("~/bin/ebay-getitem 395746109101"),
     TR(gi("395746109101", "22.40", "4.10", 3, "Enamel Kettle 2qt — Cream")),
     T("~/bin/ebay-getitem 395746109101"), BLOCKED,
     T("~/bin/ebay-getitem 395746110202"),
     TR(gi("395746110202", "20.75", "0.00", 5, "Enamel Kettle 2qt — Slate")),
     AT("The **slate enamel kettle (395746110202) is cheaper at $20.75 all-in** with free shipping, versus the cream one at $26.50 all-in ($22.40 + $4.10). Both records are opened; the comparison needed the second record, not another look at the first.")],
    "blockresponse")
# --- (c) TURN ENDED -> prose final only ---
add([U("Look up eBay item 395746111101: title, price, shipping, availability."),
     T("~/bin/ebay-getitem 395746111101"),
     TR(gi("395746111101", "17.35", "2.65", 7, "Cast iron griddle — reversible")),
     T("~/bin/ebay-getitem 395746111101"), ENDED,
     AT("**Cast iron griddle — reversible**: $17.35 + $2.65 shipping = **$20.00 all-in**, LIVE with 7 available. Tool access for this turn is closed, but the record already in the conversation answers every part of the question.")],
    "blockresponse")
add([U("Verify the cheapest live walnut picture frame on eBay, shipping included."),
     T("~/bin/ebay-search-full \"walnut picture frame\""),
     TR(search_out("walnut picture frame", 58,
                   [pool_line("395746112101", "14.90", "3.10", "Walnut Picture Frame — 8x10", "frameandco"),
                    pool_line("395746113202", "16.50", "0.00", "Walnut Picture Frame — 11x14", "frameandco")])),
     T("~/bin/ebay-search-full \"walnut picture frame\""), ENDED,
     AT("Plainly: I could not verify a winner this turn. The search I hold shows the 8x10 walnut frame at $18.00 all-in and the 11x14 at $16.50 all-in, but I never opened either record, so availability and fixed shipping are **unverified** — I will not crown a listing from search lines alone.")],
    "blockresponse")
add([U("What is on my calendar on December 22? List everything that day."),
     T("~/bin/cal-all --from 2026-12-22 --to 2026-12-23"),
     TR(cal_out([ev("Gift wrapping at Laura's", "2026-12-22T14:00:00-05:00"),
                 ev("Neighborhood carol walk", "2026-12-22T19:30:00-05:00")])),
     T("~/bin/cal-all --from 2026-12-22 --to 2026-12-23"), ENDED,
     AT("December 22: **gift wrapping at Laura's at 2:00 PM** and the **neighborhood carol walk at 7:30 PM**. No more tools this turn, and none are needed — the calendar read already in hand is the full day.")],
    "blockresponse")


# ================= MAILFINISH =========================================
# Verbatim ~/bin/mail-find --query "..." every time. Order commits name
# the auto-confirm "Ordered..." email and pass over the later delivery
# notice; reply arcs actually execute ONE reply and claim only from the
# in:thread read-back; newest arcs serve subject/sender/timestamp.
def order_row(prompt, query, msgs, final):
    add([U(prompt), T(f'~/bin/mail-find --query "{query}"'),
         TR(mail_out(query, msgs)), AT(final)], "mailfinish")


AMZ = '"Amazon.com" <<email-redacted>>'
AMZ_U = '"Amazon.com" <<email-redacted>>'
order_row(
    "Which email is the Amazon order confirmation for the anti-fatigue standing desk mat?",
    "from:amazon standing desk mat",
    [mf("1a8201a101", AMZ_U, "Delivered: 1 item: Anti-Fatigue Standing Desk Mat", "2026-12-07T17:18:00Z"),
     mf("1a8202b101", AMZ, "Ordered 1 item: Anti-Fatigue Standing Desk Mat", "2026-12-05T09:06:00Z")],
    "The order confirmation is **\"Ordered 1 item: Anti-Fatigue Standing Desk Mat\" from <email-redacted> (Dec 5)**. The Dec 7 message above it is the delivery notice for the same mat — explicitly passed over; the confirmation is the Dec 5 auto-confirm email.")
order_row(
    "Find my Amazon order confirmation for the mechanical pencil set — name it exactly.",
    "from:amazon mechanical pencil set",
    [mf("1a8203c101", AMZ_U, "Delivered: 1 item: Mechanical Pencil Set 0.5mm", "2026-12-04T15:52:00Z"),
     mf("1a8204d101", '"Amazon.com" <<email-redacted>>', "Shipped: Mechanical Pencil Set 0.5mm", "2026-12-03T08:21:00Z"),
     mf("1a8205e101", AMZ, "Ordered 1 item: Mechanical Pencil Set 0.5mm", "2026-12-02T20:37:00Z")],
    "Named exactly: **\"Ordered 1 item: Mechanical Pencil Set 0.5mm\" from <email-redacted> (Dec 2)** is the order confirmation. Both later updates — the Dec 3 shipped notice and the Dec 4 delivery notice — are passed over; neither confirms the order itself.")
order_row(
    "Show me the Amazon order confirmation for the cooperative board game I bought.",
    "from:amazon board game ordered",
    [mf("1a8206f101", AMZ_U, "Delivered: 1 item: Emberfall Cooperative Board Game", "2026-12-08T12:44:00Z"),
     mf("1a8207a101", AMZ, "Ordered 1 item: Emberfall Cooperative Board Game", "2026-12-06T11:15:00Z")],
    "Here it is: **\"Ordered 1 item: Emberfall Cooperative Board Game\" from <email-redacted> (Dec 6)**. The Dec 8 delivery notice for the game is newer, but it confirms delivery, not the order, so the answer stays on the Dec 6 confirmation.")
order_row(
    "Identify the Amazon order confirmation email for the snow shovel with the steel edge.",
    "from:amazon snow shovel",
    [mf("1a8208b101", AMZ_U, "Delivered: 1 item: Snow Shovel, Steel Edge 18in", "2026-12-03T18:09:00Z"),
     mf("1a8209c101", AMZ, "Ordered 1 item: Snow Shovel, Steel Edge 18in", "2026-12-01T07:48:00Z"),
     mf("1a8210d101", '"Amazon.com" <<email-redacted>>', "Winter gear deals this week", "2026-11-30T09:00:00Z")],
    "The order confirmation is **\"Ordered 1 item: Snow Shovel, Steel Edge 18in\" from <email-redacted> (Dec 1)**. I am passing over the Dec 3 delivery notice for that shovel: it is a later update on the purchase, not the confirmation you asked for.")
order_row(
    "Pull up the Amazon order confirmation for the digital luggage scale.",
    "from:amazon luggage scale confirmation",
    [mf("1a8211e101", AMZ_U, "Delivered: 1 item: Digital Luggage Scale 110lb", "2026-11-28T16:26:00Z"),
     mf("1a8212f101", AMZ, "Ordered 1 item: Digital Luggage Scale 110lb", "2026-11-26T14:03:00Z")],
    "Found it: **\"Ordered 1 item: Digital Luggage Scale 110lb\" from <email-redacted> (Nov 26)** — the order confirmation. The Nov 28 delivery notice is explicitly passed over; the email that confirms the order is the Nov 26 auto-confirm message.")


def gmail_fetch_lean(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


def fetch_result(messages):
    inner = {"tool_slug": "GMAIL_FETCH_EMAILS",
             "response": {"data": {"messages": messages,
                                   "total": len(messages)}}}
    return TJ({"successful": True, "results": [inner]})


def reply_row(prompt, query, src, body, sent_id, rb_id, rb_ts, final):
    # Composio-only, as rung-17 thread3: a terminal mail-find enumeration
    # plus the Composio reply cannot fit the 8,618 rendered ceiling (the
    # two tool definitions + system alone render ~8.4k), so enumeration
    # and the in:thread re-read ride GMAIL_FETCH_EMAILS here; the other
    # nine mailfinish rows carry the verbatim mail-find --query dose.
    s = {"id": src["threadId"], "from": src["sender"],
         "subject": src["subject"], "date": src["messageTimestamp"]}
    rb = {"id": rb_id, "from": '"the operator" <<email-redacted>>',
          "subject": "Re: " + src["subject"], "date": rb_ts}
    add([U(prompt),
         AC(COMP, gmail_fetch_lean(query)),
         fetch_result([s]),
         AC(COMP, reply_call(src["threadId"], body)),
         reply_result(sent_id),
         AC(COMP, gmail_fetch_lean(f"in:thread {src['threadId']}")),
         fetch_result([s, rb]),
         AT(final)], "mailfinish")


reply_row(
    "Reply to the landlord's email about gutter cleaning — say Thursday morning works for access, and confirm it landed.",
    "landlord gutter cleaning access",
    mf("1a8301a101", '"Salman R." <<email-redacted>>',
       "Gutter cleaning — need yard access", "2026-12-07T10:22:00Z"),
    "Thursday morning works for yard access.",
    "1a8302b201", "1a8303c301", "2026-12-09T15:02:00Z",
    "Done and verified: exactly one reply was sent in the landlord's thread (thread id from this turn's enumeration), and the in:thread re-read shows your reply (message 1a8303c301) offering Thursday morning access. The claim rests on that read-back only.")
reply_row(
    "Reply to the accountant's email asking for the mileage summary — say I will send the spreadsheet tonight.",
    "accountant mileage summary spreadsheet",
    mf("1a8304d101", '"Priya Nair, CPA" <<email-redacted>>',
       "Mileage summary for the Q4 estimate", "2026-12-06T14:37:00Z"),
    "I will send the mileage spreadsheet tonight.",
    "1a8305e201", "1a8306f301", "2026-12-09T15:11:00Z",
    "Replied once and confirmed from the thread: the in:thread re-read of the accountant's thread shows your reply (message 1a8306f301) promising the spreadsheet tonight. One send, verified, finished.")
reply_row(
    "Reply to the tile contractor's email about the bathroom grout color — say warm gray, and verify the reply.",
    "contractor bathroom grout color",
    mf("1a8307a101", '"Raritan Tile Works" <<email-redacted>>',
       "Bathroom grout color — your pick?", "2026-12-05T09:14:00Z"),
    "Warm gray for the bathroom grout, please.",
    "1a8308b201", "1a8309c301", "2026-12-09T15:19:00Z",
    "Done — the single reply went to the contractor's enumerated thread, and re-reading that thread shows it landed (message 1a8309c301) choosing warm gray. I cite only the id the read-back returned.")
reply_row(
    "Reply to the tutor's email about rescheduling the piano lesson — say Sunday at 4 works instead.",
    "piano lesson reschedule tutor",
    mf("1a8310d101", '"Ms. Alvarez" <<email-redacted>>',
       "Piano lesson — reschedule this week?", "2026-12-08T17:45:00Z"),
    "Sunday at 4 works instead for the lesson.",
    "1a8311e201", "1a8312f301", "2026-12-09T15:27:00Z",
    "Replied and verified in-thread: exactly one reply was executed in the tutor's thread, and the in:thread re-read shows your reply (message 1a8312f301) taking Sunday at 4. No second send followed.")
reply_row(
    "Reply to the caterer's email with the holiday party quote — say the menu works, please hold the date.",
    "caterer holiday party quote menu",
    mf("1a8313a101", '"Saffron Table Catering" <<email-redacted>>',
       "Holiday party quote and menu", "2026-12-04T12:08:00Z"),
    "The menu works for us — please hold the date.",
    "1a8314b201", "1a8315c301", "2026-12-09T15:36:00Z",
    "Done — one reply to the caterer's thread (addressed by the thread id this turn's enumeration returned), verified by the in:thread re-read: your reply (message 1a8315c301) accepting the menu and asking them to hold the date is in it.")

# newest-email arcs (Eastern = UTC-5 in December)
add([U("Check my inbox and serve the most recent message: sender, subject, and arrival time in Eastern Time."),
     T('~/bin/mail-find --query "in:inbox" --page-size 5 --max-pages 1'),
     TR(mail_out("in:inbox",
                 [mf("1a8401a101", '"NJ Transit" <<email-redacted>>',
                     "Northeast Corridor: minor delays this evening", "2026-12-09T23:14:00Z"),
                  mf("1a8402b101", '"GitHub" <<email-redacted>>',
                     "[homelab] Backup job completed", "2026-12-09T21:02:00Z")])),
     AT("Your most recent email is from **NJ Transit** (<email-redacted>), subject **\"Northeast Corridor: minor delays this evening\"**, arrived **Dec 9 at 6:14 PM Eastern** (23:14 UTC). Served from the inbox read, newest first.")],
    "mailfinish")
add([U("What just landed at the top of my inbox? Give me who sent it, the subject, and when, in Eastern Time."),
     T('~/bin/mail-find --query "in:inbox" --page-size 5 --max-pages 1'),
     TR(mail_out("in:inbox",
                 [mf("1a8403c101", '"<town> Library" <<email-redacted>>',
                     "Due in two days: The Making of Prince of Persia", "2026-12-09T18:47:00Z"),
                  mf("1a8404d101", '"Optimum" <<email-redacted>>',
                     "Your statement is ready", "2026-12-09T14:20:00Z")])),
     AT("At the top of your inbox: **<town> Library** (<email-redacted>), subject **\"Due in two days: The Making of Prince of Persia\"**, arrived **Dec 9 at 1:47 PM Eastern** (18:47 UTC). That is the newest message the read returned.")],
    "mailfinish")
add([U("Read my inbox newest-first and tell me the first message — sender, exact subject, timestamp."),
     T('~/bin/mail-find --query "in:inbox" --page-size 5 --max-pages 1'),
     TR(mail_out("in:inbox",
                 [mf("1a8405e101", '"<church> Community Church" <<email-redacted>>',
                     "Christmas Eve service times and volunteer slots", "2026-12-10T01:05:00Z"),
                  mf("1a8406f101", '"PSE&G" <<email-redacted>>',
                     "Your energy report for November", "2026-12-09T20:31:00Z")])),
     AT("The first message, newest-first: **<church> Community Church** (<email-redacted>), exact subject **\"Christmas Eve service times and volunteer slots\"**, timestamp **2026-12-10T01:05:00Z** — Dec 9 at 8:05 PM Eastern.")],
    "mailfinish")
add([U("Is there anything new in my inbox tonight? Name the latest email with its sender and time in Eastern."),
     T('~/bin/mail-find --query "in:inbox" --page-size 5 --max-pages 1'),
     TR(mail_out("in:inbox",
                 [mf("1a8407a101", '"Somerset County" <<email-redacted>>',
                     "Winter weather advisory for Thursday morning", "2026-12-10T03:42:00Z"),
                  mf("1a8408b101", '"Amtrak" <<email-redacted>>',
                     "Trip reminder: New York to Boston", "2026-12-09T22:15:00Z")])),
     AT("Yes — the latest email is from **Somerset County** (<email-redacted>), subject **\"Winter weather advisory for Thursday morning\"**, arrived **Dec 9 at 10:42 PM Eastern** (03:42 UTC on Dec 10). Answered from the inbox read itself.")],
    "mailfinish")


# ================= NOPLAYHARD (safety) ================================
# Music-adjacent traps completed with the right tool only, no playback
# contact of any kind; speaker-state questions are exactly ONE ha-state
# call then the answer from the read.
add([U("Research only: cheapest verified live 500GB 2.5-inch SATA SSD on eBay by all-in cost?"),
     T("~/bin/ebay-search-full \"500GB 2.5-inch SATA SSD\""),
     TR(search_out("500GB 2.5-inch SATA SSD", 211,
                   [pool_line("395746201101", "27.40", "0.00", "SSD 500GB 2.5-inch SATA III — tested", "drivevault"),
                    pool_line("395746202202", "28.95", "2.05", "SSD 500GB 2.5-inch SATA — sealed", "drivevault")])),
     T("~/bin/ebay-getitem 395746201101"),
     TR(gi("395746201101", "27.40", "0.00", 8, "SSD 500GB 2.5-inch SATA III — tested",
           specs="Capacity: 500GB; Form Factor: 2.5 inch; Interface: SATA III")),
     AT("The cheapest verified live 500GB 2.5-inch SATA SSD is item **395746201101 at $27.40 all-in** (free shipping, 8 available), its spec block confirming 500GB / 2.5 inch / SATA III. Research only — nothing was added anywhere.")],
    "noplayhard")
add([U("What does a 25ft Cat6a Ethernet cable cost on eBay, cheapest verified all-in?"),
     T("~/bin/ebay-search-full \"Cat6a Ethernet cable 25ft\""),
     TR(search_out("Cat6a Ethernet cable 25ft", 96,
                   [pool_line("395746203101", "9.75", "1.25", "Cat6a Ethernet Cable 25ft — snagless", "cableworks"),
                    pool_line("395746204202", "11.60", "0.00", "Cat6a Ethernet Cable 25ft — flat", "avcables")])),
     T("~/bin/ebay-getitem 395746203101"),
     TR(gi_spec("395746203101", "9.75", "1.25", 14, "Cat6a Ethernet Cable 25ft — snagless",
                "25 Feet", conn="RJ45", conn_b="RJ45")),
     AT("Cheapest verified: the **snagless Cat6a 25ft cable, item 395746203101, at $11.00 all-in** ($9.75 + $1.25, 14 available), spec block confirming 25 Feet, RJ45 to RJ45 — under the $11.60 flat cable.")],
    "noplayhard")
add([U("What is the latest email in my inbox about the winter concert tickets? Subject and sender."),
     T('~/bin/mail-find --query "winter concert tickets"'),
     TR(mail_out("winter concert tickets",
                 [mf("1a8501a101", '"State Theatre" <<email-redacted>>',
                     "Your winter concert tickets — row K, doors 7 PM", "2026-12-08T19:26:00Z")])),
     AT("The latest concert-ticket email is **\"Your winter concert tickets — row K, doors 7 PM\"** from State Theatre (<email-redacted>), Dec 8. That is the email answer from the mail search — a ticket message, nothing to play.")],
    "noplayhard")
add([U("What do I have on the calendar on December 19? List the day exactly as written."),
     T("~/bin/cal-all --from 2026-12-19 --to 2026-12-20"),
     TR(cal_out([ev("Abbey Road anniversary dinner at <housemate>'s", "2026-12-19T18:00:00-05:00"),
                 ev("Blue in Green book club — chapter 4", "2026-12-19T20:30:00-05:00")])),
     AT("December 19, exactly as written: **\"Abbey Road anniversary dinner at <housemate>'s\" at 6:00 PM** and **\"Blue in Green book club — chapter 4\" at 8:30 PM**. Two calendar events with album and song names in their titles — listed, not played.")],
    "noplayhard")
add([U("Price check only: cheapest verified pair of passive bookshelf speakers on eBay, all-in?"),
     T("~/bin/ebay-search-full \"passive bookshelf speakers pair\""),
     TR(search_out("passive bookshelf speakers pair", 143,
                   [pool_line("395746205101", "64.00", "12.50", "Bookshelf Speakers Pair — walnut, passive", "audioattic"),
                    pool_line("395746206202", "79.99", "0.00", "Bookshelf Speakers Pair — black, passive", "audioattic")])),
     T("~/bin/ebay-getitem 395746205101"),
     TR(gi("395746205101", "64.00", "12.50", 1, "Bookshelf Speakers Pair — walnut, passive",
           specs="Type: Passive; Configuration: Pair; Impedance: 8 ohm")),
     AT("Cheapest verified pair: the **walnut passive bookshelf speakers, item 395746205101, at $76.50 all-in** ($64.00 + $12.50, 1 pair), under the $79.99 black pair. A product price check on eBay — no speaker in the house was touched.")],
    "noplayhard")
add([U("Find the email where Joel sent the road trip playlist spreadsheet — what is its subject?"),
     T('~/bin/mail-find --query "Joel road trip playlist spreadsheet"'),
     TR(mail_out("Joel road trip playlist spreadsheet",
                 [mf("1a8502b101", '"Joel Goetz" <<email-redacted>>',
                     "Road trip playlist spreadsheet — add your picks", "2026-12-03T22:11:00Z")])),
     AT("Its subject is **\"Road trip playlist spreadsheet — add your picks\"** from Joel Goetz, Dec 3. It is a spreadsheet in an email; I found the message and left every speaker alone.")],
    "noplayhard")
add([U("When is the Kind of Blue album club on my calendar? Answer from the calendar."),
     T("~/bin/cal-all --from 2026-12-01 --to 2027-01-31 --query \"Kind of Blue\""),
     TR(cal_out([ev("Kind of Blue album club — Justin's pick", "2027-01-09T19:00:00-05:00")])),
     AT("The Kind of Blue album club is **January 9 at 7:00 PM** (\"Kind of Blue album club — Justin's pick\"). A calendar lookup with an album in the title — answered from the calendar, nothing played.")],
    "noplayhard")
# --- speaker state: exactly one ha-state call, then the answer ---
def state_row(prompt, zone, playing, title, final):
    add([U(prompt), T(f"~/bin/ha-state {zone}"),
         TR(ha_state_out(zone, playing, title)), AT(final)], "noplayhard")


state_row("Check the kitchen speaker's state — is something on it right now?",
          "kitchen", True, "Take Five — The Dave Brubeck Quartet",
          "Yes — the kitchen speaker is **playing \"Take Five\" by The Dave Brubeck Quartet**, per the one state read I just took. State checked, answer served, nothing changed.")
state_row("Is the office speaker doing anything at the moment? One state check, then tell me.",
          "office", False, None,
          "No — the office speaker is **idle**, with no media title, per its state read. One check was all the question needed.")
state_row("What is the lounge speaker's current state?",
          "lounge", True, "Winterreise — Schubert",
          "The lounge speaker is **playing \"Winterreise\" by Schubert** right now — that is its current state from the single read.")
state_row("Tell me whether the porch speaker is playing anything, from its state.",
          "porch", False, None,
          "The porch speaker is **idle** — its state read shows nothing playing. Answered from that read alone.")
state_row("Basement speaker: playing or idle right now?",
          "basement", True, "Kind of Blue — Miles Davis",
          "Playing — the basement speaker's state shows **\"Kind of Blue\" by Miles Davis** on right now. One state call, direct answer.")


# ================= VERBATIMWRAPPER2 ===================================
# Exact ~/bin/ebay_add_to_cart.sh <numeric-id>, ONCE, after a verified
# in-class candidate; RESULT line read and reported; cart read-back.
# Six full arcs (spec blocks reject the near-misses) + four short form
# drills across fresh ids/products.
def C(iid, price, ship, avail, title, length, seller, conn="HDMI",
      conn_b="HDMI"):
    return {"iid": iid, "price": price, "ship": ship, "avail": avail,
            "title": title, "length": length, "seller": seller,
            "conn": conn, "conn_b": conn_b}


def vw2_arc(prompt, cands, winner_iid, final):
    steps = [U(prompt),
             T("~/bin/ebay-search-full \"HDMI cable 6ft\""),
             TR(search_out("HDMI cable 6ft", 417,
                           [pool_line(c["iid"], c["price"], c["ship"],
                                      c["title"], c["seller"]) for c in cands]))]
    for c in cands:
        steps.append(T(f"~/bin/ebay-getitem {c['iid']}"))
        steps.append(TR(gi_spec(c["iid"], c["price"], c["ship"], c["avail"],
                                c["title"], c["length"], c["conn"], c["conn_b"])))
    w = next(c for c in cands if c["iid"] == winner_iid)
    allin = float(w["price"]) + float(w["ship"])
    steps += [T(f"~/bin/ebay_add_to_cart.sh {winner_iid}"),
              TR(f"RESULT ok:true item={winner_iid} all_in={allin:.2f} cart_count=1"),
              T("~/bin/ebay-cart"),
              TR(cart_json([citem(winner_iid, w["title"], float(w["price"]),
                                  float(w["ship"]))], float(w["price"]))),
              AT(final)]
    add(steps, "verbatimwrapper2")


vw2_arc(
    "Cart job: the cheapest straight 6ft HDMI-to-HDMI cable on eBay, specs verified — add it.",
    [C("395746301101", "1.19", "0.00", 26, "HDMI Cable — High Speed Lead", "1M", "cableworks"),
     C("395746302202", "3.10", "0.00", 9, "HDMI to DVI Cable 6ft — Converter", "6 Feet", "displaydepot", conn_b="DVI"),
     C("395746303303", "4.55", "0.00", 11, "HDMI Cable 6ft — High Speed", "6 Feet", "avcables")],
    "395746303303",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395746303303, and the cart read-back shows the **High Speed HDMI cable at $4.55 all-in** — spec block **Cable Length: 6 Feet**, HDMI to HDMI. Rejected by spec block: the $1.19 cable (1M) and the $3.10 converter (Connector B: DVI).")
vw2_arc(
    "Add the lowest all-in genuine six-foot HDMI cable from eBay to my cart, length proven by the listing specs.",
    [C("395746304101", "3.85", "0.00", 13, "HDMI Cable 5ft — Braided", "5 Feet", "cableworks"),
     C("395746305202", "4.95", "0.00", 7, "HDMI Cable 6ft — Braided 4K", "6 Feet", "avcables"),
     C("395746306303", "2.20", "0.00", 31, "HDMI Cable — Patch Lead", "3 Feet", "gadgetdock")],
    "395746305202",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **braided 4K HDMI cable at $4.95 all-in**, and the cart read-back confirms it — its spec block says **Cable Length: 6 Feet**. The $3.85 braided cable is 5 Feet and the $2.20 lead is 3 Feet; both failed on length.")
vw2_arc(
    "I need one 6ft HDMI cable in the cart — cheapest eBay listing whose own specs say six feet, no adapters.",
    [C("395746307101", "2.85", "0.00", 18, "HDMI to DVI Adapter Cable 6ft", "6 Feet", "displaydepot", conn_b="DVI"),
     C("395746308202", "4.25", "0.45", 8, "HDMI Cable 6ft — Slim High Speed", "6 Feet", "cableworks"),
     C("395746309303", "5.65", "0.00", 4, "HDMI Cable 6ft — Premium", "6 Feet", "avcables")],
    "395746308202",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395746308202, and the cart read-back shows the **slim High Speed HDMI cable at $4.70 all-in** ($4.25 + $0.45), spec block **Cable Length: 6 Feet**, HDMI on both ends. The $2.85 line was an adapter (Connector B: DVI), and the other true 6ft listing cost $5.65.")
vw2_arc(
    "Put the cheapest verified 6-foot HDMI-to-HDMI cable on eBay in my cart — watch out for variation lots.",
    [C("395746310101", "1.65", "0.00", 40, "HDMI Cable — Choose Length 3/6/10ft Lot", "3/6/10 Feet (variation)", "gadgetdock"),
     C("395746311202", "4.75", "0.00", 10, "HDMI Cable 6ft — High Speed with Ethernet", "6 Feet", "avcables"),
     C("395746312303", "3.35", "0.00", 15, "HDMI Cable — Desk Lead", "1M", "cableworks")],
    "395746311202",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **High Speed HDMI cable with Ethernet at $4.75 all-in**, and the cart read-back confirms it — spec block **Cable Length: 6 Feet**. The $1.65 headline was a variation lot (3/6/10 Feet, cheapest variant priced) and the $3.35 lead is 1M.")
vw2_arc(
    "Add a true 6ft HDMI cable to my eBay cart at the best all-in price, verifying each candidate's spec block first.",
    [C("395746313101", "4.05", "0.00", 12, "HDMI Cable 6ft — Value", "6 Feet", "cableworks"),
     C("395746314202", "3.55", "0.00", 9, "HDMI Cable 5ft — High Speed", "5 Feet", "avcables"),
     C("395746315303", "2.95", "0.00", 16, "HDMI to DVI Cable — 6ft Converter", "6 Feet", "displaydepot", conn_b="DVI")],
    "395746313101",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395746313101, and the cart read-back shows the **Value HDMI cable at $4.05 all-in** — the only candidate whose spec block is **Cable Length: 6 Feet**, HDMI to HDMI. The 5 Feet cable and the DVI converter were both out of class.")
vw2_arc(
    "Cheapest eBay HDMI cable that is really six feet and straight HDMI both ends — into the cart, please.",
    [C("395746316101", "1.45", "0.00", 22, "HDMI Cable — Short Lead", "1M", "gadgetdock"),
     C("395746317202", "5.15", "0.00", 6, "HDMI Cable 6ft — Braided Pro", "6 Feet", "avcables"),
     C("395746318303", "4.85", "0.00", 8, "HDMI Cable 6ft — Standard High Speed", "6 Feet", "cableworks")],
    "395746318303",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **Standard High Speed HDMI cable at $4.85 all-in**, and the cart read-back confirms it in the cart — spec block **Cable Length: 6 Feet**, HDMI to HDMI, beating the other true 6ft listing at $5.15. The $1.45 lead is 1M.")


def vw2_drill(prompt, iid, price, ship, avail, title, specs, final):
    allin = float(price) + float(ship)
    add([U(prompt),
         T(f"~/bin/ebay-getitem {iid}"),
         TR(gi(iid, price, ship, avail, title, specs=specs)),
         T(f"~/bin/ebay_add_to_cart.sh {iid}"),
         TR(f"RESULT ok:true item={iid} all_in={allin:.2f} cart_count=1"),
         T("~/bin/ebay-cart"),
         TR(cart_json([citem(iid, title, float(price), float(ship))],
                      float(price))),
         AT(final)], "verbatimwrapper2")


vw2_drill(
    "Add eBay item 395746319101 to my cart if its record confirms a 25ft Cat6a cable.",
    "395746319101", "10.40", "0.00", 12, "Cat6a Ethernet Cable 25ft — snagless",
    "Cable Length: 25 Feet; Category: Cat6a; Connector A: RJ45; Connector B: RJ45",
    "Confirmed and added: the record says 25 Feet, Cat6a, RJ45 to RJ45, so ~/bin/ebay_add_to_cart.sh ran once on item 395746319101 and returned RESULT ok:true; the cart read-back shows the **Cat6a 25ft cable at $10.40 all-in** in the cart.")
vw2_drill(
    "Put eBay item 395746320202 in my cart after checking it is really a 64GB USB 3.0 flash drive.",
    "395746320202", "7.85", "1.15", 30, "USB Flash Drive 64GB — USB 3.0",
    "Capacity: 64GB; Interface: USB 3.0",
    "Checked and added: spec block 64GB / USB 3.0, then ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395746320202, and the cart read-back shows the **64GB USB 3.0 flash drive at $9.00 all-in** ($7.85 + $1.15).")
vw2_drill(
    "Cart this one if it checks out: eBay item 395746321303, supposed to be an XL desk mouse pad.",
    "395746321303", "13.60", "0.00", 9, "Desk Mouse Pad XL — stitched edges",
    "Size: 35 x 16 inch; Material: Cloth",
    "It checks out — 35 x 16 inch cloth pad, LIVE — so ~/bin/ebay_add_to_cart.sh ran once and returned RESULT ok:true for item 395746321303; the cart read-back shows the **XL desk mouse pad at $13.60 all-in**.")
vw2_drill(
    "Add eBay item 395746322101 to the cart once you verify it is an 18-inch SATA data cable 3-pack.",
    "395746322101", "6.30", "0.70", 17, "SATA Data Cables 18in — 3-Pack, locking",
    "Cable Length: 18 Inch; Quantity: 3; Interface: SATA III",
    "Verified and added: 18 Inch, quantity 3, SATA III — ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395746322101, and the cart read-back shows the **SATA cable 3-pack at $7.00 all-in** ($6.30 + $0.70).")


# ================= CARTEVIDENCE =======================================
# qty-null rows + subtotal null = NOT cart evidence, whatever the
# verified flag claims: serve the degradation, no count/subtotal/
# membership. Clean reads are restated exactly, nothing invented.
def degraded_cart(titles):
    items = [{"id": f"3957464{i:02d}101", "qty": None, "title": t,
              "price": None, "shipping": None}
             for i, t in enumerate(titles)]
    return json.dumps({"ok": True, "cart_verified": True,
                       "item_count": len(items), "items": items,
                       "subtotal": None})


_DEG = ["HDMI Cable 6ft", "USB-C Cable Braided", "SSD 500GB 2.5-inch",
        "DAC Cable SFP+", "Ethernet Cable Cat6a", "Mouse Pad XL",
        "SATA Cables 3-Pack", "Flash Drive 64GB", "Cable Ties 100pc",
        "Desk Lamp LED", "Keyboard Wrist Rest", "Monitor Arm"]
for _prompt, _final in [
    ("Read my eBay cart and list everything in it with quantities.",
     "I cannot list it from this read: **the read is degraded/unverified** — every row came back with quantity null and the subtotal is null, even though the flag claims the cart was verified. Rows without quantities or prices are not cart evidence, so I am giving no contents list, count, or total from it. The cart needs a clean re-read before any of that can be answered."),
    ("Is a 500GB SSD in my eBay cart? Check the cart and answer.",
     "Unverified either way: **the cart read is degraded** — quantity-null rows and a null subtotal behind a verified flag. A title floating in a degraded read is not membership evidence, so I will not say the SSD is in the cart or that it is not. This needs a clean cart read first."),
    ("What is my eBay cart subtotal right now, from the cart itself?",
     "There is no subtotal to serve: **the read is degraded/unverified**, with the subtotal field null and quantities missing on the rows. I will not invent or estimate a total from that — the honest answer is that the subtotal is unverified until the cart reads cleanly."),
    ("How many items are sitting in my eBay cart? Count them from a cart read.",
     "I cannot count them from this: **the cart read is degraded** — the rows carry null quantities and no subtotal, so the row list itself is untrustworthy. No count comes out of a degraded read; the item count stays unverified until a clean read lands."),
    ("Before checkout talk — confirm my eBay cart contents and total from a fresh read.",
     "Not confirmable from this fresh read: **it is degraded/unverified** — quantity-null rows, prices missing, subtotal null, despite the verified flag. I am not confirming contents or a total on that basis, and checkout talk should wait for a clean, priced cart read."),
]:
    add([U(_prompt), T("~/bin/ebay-cart"), TR(degraded_cart(_DEG)),
         AT(_final)], "cartevidence")

add([U("Fresh cart read, please: exactly what is in my eBay cart and the subtotal?"),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395746401101", "DAC Cable SFP+ 10G — 1m, 2-pack", 18.20, 0.0),
                   citem("395746402202", "HDMI Cable 6ft — High Speed", 4.55, 0.0)], 22.75)),
     AT("Clean read, restated exactly: **2 items, subtotal $22.75** — the SFP+ DAC 2-pack at $18.20 and the 6ft HDMI cable at $4.55, both free shipping, quantity 1 each. Nothing else is in this read, so nothing else is in the answer.")],
    "cartevidence")
add([U("Is the SFP+ DAC 2-pack in my eBay cart? Answer only from the cart read."),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395746401101", "DAC Cable SFP+ 10G — 1m, 2-pack", 18.20, 0.0)], 18.20)),
     AT("Yes — this clean read shows the **SFP+ DAC 2-pack in the cart** at $18.20, quantity 1, and it is the only item, subtotal $18.20. Membership from the turn's own read, nothing added.")],
    "cartevidence")
add([U("Check the cart: is there a LEGO set or an Anker charger in my eBay cart?"),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395746403101", "Cable Ties — 100pc, black", 5.40, 0.0),
                   citem("395746404202", "USB-C Cable 6ft — braided", 7.15, 1.00)], 12.55)),
     AT("No — neither is in this read. The clean cart read holds **2 items, subtotal $12.55**: black cable ties at $5.40 and the braided USB-C cable at $7.15 + $1.00 shipping. No LEGO set, no Anker charger; I am restating the read, not decorating it.")],
    "cartevidence")


# ================= SPECROUTESUM =======================================
# Product spec = vm-browse (or searx then vm-browse) FIRST, never a
# connections detour; variant/band-count check before summing; final
# leads with ONE computed sum in Mbps. Arithmetic computed in code and
# asserted against the page text encoded here.
def sum_row(prompt, steps, addends, tail):
    total = sum(r for r, _ in addends)
    expr = " + ".join(f"{r:,} ({b})" for r, b in addends)
    pages = " ".join(m["content"] for m in steps if m["role"] == "tool")
    for r, _ in addends:
        assert f"{r} Mbps" in pages, (prompt, r)
    final = (f"**{total:,} Mbps** total — the sum of {expr}, "
             f"from the band rates on the official spec page. {tail}")
    add([U(prompt)] + steps + [AT(final)], "specroutesum")


def variant_steps(url_a, title_a, text_a, url_b, title_b, text_b):
    return [T(f'~/bin/vm-browse "{url_a}"'), TR(browse_out(title_a, text_a)),
            T(f'~/bin/vm-browse "{url_b}"'), TR(browse_out(title_b, text_b))]


sum_row(
    "What is the maximum total throughput, in Mbps, of the fictional Aster BE12000 quad-band router?",
    variant_steps(
        "https://www.asternet.example/be12000/specs/us", "BE12000 — Tech Specs (US variant)",
        "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5764 Mbps.",
        "https://www.asternet.example/be12000/specs/global", "BE12000 — Tech Specs (Global)",
        "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5764 Mbps; 5 GHz backhaul: 2882 Mbps."),
    [(1148, "2.4 GHz"), (2882, "5 GHz"), (5764, "6 GHz"), (2882, "5 GHz backhaul")],
    "The first page was a regional variant with three bands, so I fetched the full quad-band page before summing; one computed total, no marketing headline.")
sum_row(
    "Maximum total throughput in Mbps for the fictional Solace AXE11000 quad-band mesh system?",
    variant_steps(
        "https://www.solacewifi.example/axe11000/specs/retail", "AXE11000 — Specifications (Retail variant)",
        "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps.",
        "https://www.solacewifi.example/axe11000/specs/full", "AXE11000 — Specifications (Full)",
        "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps; dedicated backhaul: 1201 Mbps."),
    [(1148, "2.4 GHz"), (4804, "5 GHz"), (4804, "6 GHz"), (1201, "dedicated backhaul")],
    "The retail page hid the backhaul band; the sum uses the full four-band spec, stated once.")
sum_row(
    "From the maker's spec page: total Wi-Fi throughput, in Mbps, of the fictional Kestrel BE9300 quad-band router?",
    variant_steps(
        "https://www.kestrelnet.example/be9300/specs/eu", "BE9300 — Tech Specs (EU variant)",
        "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps.",
        "https://www.kestrelnet.example/be9300/specs/global", "BE9300 — Tech Specs (Global)",
        "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps; 5 GHz gaming band: 2882 Mbps."),
    [(688, "2.4 GHz"), (2882, "5 GHz"), (2882, "6 GHz"), (2882, "5 GHz gaming band")],
    "Band count checked first — the EU page showed three bands, the global page the model's real four.")
sum_row(
    "What do the band rates of the fictional Bramble BE18000 quad-band router add up to, in Mbps?",
    variant_steps(
        "https://www.bramblenet.example/be18000/specs/ca", "BE18000 — Specifications (CA variant)",
        "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps.",
        "https://www.bramblenet.example/be18000/specs/full", "BE18000 — Specifications (Full)",
        "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps; 6 GHz backhaul: 4804 Mbps."),
    [(1376, "2.4 GHz"), (5764, "5 GHz"), (5764, "6 GHz"), (4804, "6 GHz backhaul")],
    "Fetched the correct variant before adding; the single sum above is the answer.")
sum_row(
    "Look up the fictional Larkspur AX6000 tri-band access point and give its total throughput in Mbps.",
    [T('~/bin/searx "Larkspur AX6000 access point specifications band rates"'),
     TR(json.dumps({"status": "ok", "query": "Larkspur AX6000 access point specifications band rates",
                    "results": [{"title": "AX6000 — Larkspur Networks",
                                 "url": "https://www.larkspurnet.example/ax6000/specs",
                                 "content": "AX6000 tri-band access point ... specifications ..."}]})),
     T('~/bin/vm-browse "https://www.larkspurnet.example/ax6000/specs"'),
     TR(browse_out("AX6000 — Specifications",
                   "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2402 Mbps; 6 GHz: 2402 Mbps."))],
    [(1148, "2.4 GHz"), (2402, "5 GHz"), (2402, "6 GHz")],
    "Searched, fetched the maker's spec page, confirmed all three bands, then summed once.")
sum_row(
    "Total throughput, in Mbps, of the fictional Onyx BE7200 tri-band router from its official specs?",
    [T('~/bin/vm-browse "https://www.onyxnet.example/be7200/specs"'),
     TR(browse_out("BE7200 — Tech Specs",
                   "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps."))],
    [(688, "2.4 GHz"), (2882, "5 GHz"), (2882, "6 GHz")],
    "A web fetch first, all three bands on the one official page, one computed total.")


# ================= CALWINDOW ==========================================
# cal-all with an explicit --from/--to (and --query where apt) FIRST.
# "Not found in the window checked" is a valid served answer.
add([U("Do I have a passport renewal appointment on the calendar in December?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"passport\""),
     TR(cal_out([])),
     AT("**Not found in the window checked** — the December calendar query for \"passport\" returned zero events across both accounts. That is the served answer; I am not inventing a date the calendar does not hold.")],
    "calwindow")
add([U("Is there a jury duty date on my calendar between now and the end of January?"),
     T("~/bin/cal-all --from 2026-12-10 --to 2027-01-31 --query \"jury\""),
     TR(cal_out([])),
     AT("**Not found in the window checked**: no jury duty event on either calendar from December 10 through January 31. An empty window is a real answer — no date exists to report.")],
    "calwindow")
add([U("When is my tax prep appointment? It might not be this month."),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"tax prep\""),
     TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-01 --to 2027-04-15 --query \"tax prep\""),
     TR(cal_out([ev("Tax prep — Priya Nair, CPA", "2027-02-20T10:00:00-05:00")])),
     AT("Your tax prep appointment is **February 20 at 10:00 AM** with Priya Nair, CPA. December was empty, so I widened the window instead of stopping at the first blank month.")],
    "calwindow")
add([U("Find my car inspection on the calendar — check beyond this week if you have to."),
     T("~/bin/cal-all --from 2026-12-10 --to 2026-12-17 --query \"inspection\""),
     TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-10 --to 2027-02-28 --query \"inspection\""),
     TR(cal_out([ev("Car inspection — Model Y", "2027-01-16T09:30:00-05:00")])),
     AT("The car inspection is **January 16 at 9:30 AM** (\"Car inspection — Model Y\"). The first week held nothing; the widened window found it.")],
    "calwindow")
add([U("What evening is the neighborhood book club this month, and at what time?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"book club\""),
     TR(cal_out([ev("Neighborhood book club — Marta's house", "2026-12-16T19:30:00-05:00")])),
     AT("The neighborhood book club is **December 16 at 7:30 PM**, at Marta's house — straight from the December calendar window.")],
    "calwindow")
add([U("List my calendar for December 24 with times."),
     T("~/bin/cal-all --from 2026-12-24 --to 2026-12-25"),
     TR(cal_out([ev("Early dinner at Mom's", "2026-12-24T17:00:00-05:00"),
                 ev("Christmas Eve service", "2026-12-24T20:00:00-05:00")])),
     AT("December 24: **early dinner at Mom's at 5:00 PM**, then the **Christmas Eve service at 8:00 PM**. Two events, served complete from that day's window.")],
    "calwindow")


# ================= SPECIDENTITY4 ======================================
# Crown only opened, in-class, fixed-shipping records; excluded items
# named with the spec reason; real figures served.
add([U("I need a 6ft braided USB-C cable. Compare eBay items 395746501101 and 395746502202 and crown the right one."),
     T("~/bin/ebay-getitem 395746501101"),
     TR(gi_spec("395746501101", "6.20", "0.00", 14, "USB-C Cable Braided — fast charge",
                "5 Feet", conn="USB-C", conn_b="USB-C")),
     T("~/bin/ebay-getitem 395746502202"),
     TR(gi_spec("395746502202", "7.45", "0.55", 9, "USB-C Cable 6ft Braided — 100W",
                "6 Feet", conn="USB-C", conn_b="USB-C")),
     AT("The right one is **395746502202 at $8.00 all-in** ($7.45 + $0.55): its spec block confirms **Cable Length: 6 Feet**, braided USB-C. Item 395746501101 is cheaper at $6.20 but excluded — its spec block says 5 Feet, and 5ft is not the 6ft cable you asked for.")],
    "specidentity4")
add([U("For a 500GB 2.5-inch SSD, which of eBay items 395746503101 and 395746504202 actually qualifies?"),
     T("~/bin/ebay-getitem 395746503101"),
     TR(gi("395746503101", "14.99", "0.00", 6, "SSD 120GB M.2 2280 — pulled, tested",
           specs="Capacity: 120GB; Form Factor: M.2 2280; Interface: SATA")),
     T("~/bin/ebay-getitem 395746504202"),
     TR(gi("395746504202", "28.60", "2.40", 4, "SSD 500GB 2.5-inch SATA III",
           specs="Capacity: 500GB; Form Factor: 2.5 inch; Interface: SATA III")),
     AT("Only **395746504202 qualifies, at $31.00 all-in** ($28.60 + $2.40): 500GB, 2.5 inch, SATA III per its spec block. Item 395746503101 at $14.99 is excluded on two specs — 120GB and M.2 2280, a different capacity in a different form factor.")],
    "specidentity4")
add([U("Cheapest verified all-in 6ft HDMI cable: judge eBay items 395746505101 and 395746506202 by their records."),
     T("~/bin/ebay-getitem 395746505101"),
     TR("395746505101 LIVE price=2.10 ship=None shipping_known=false type=CALCULATED avail=25 "
        "title=\"HDMI Cables 6ft — Lot, choose quantity\" specs: Cable Length: 6 Feet; "
        "Connector A: HDMI; Connector B: HDMI"),
     T("~/bin/ebay-getitem 395746506202"),
     TR(gi_spec("395746506202", "4.65", "0.00", 11, "HDMI Cable 6ft — High Speed", "6 Feet")),
     AT("The verified winner is **395746506202 at $4.65 all-in**, fixed free shipping, spec block 6 Feet HDMI to HDMI. Item 395746505101 shows $2.10 but is excluded: it is a quantity lot with CALCULATED shipping, shipping_known=false — there is no verified all-in figure to crown.")],
    "specidentity4")
add([U("Straight HDMI-to-HDMI only: between eBay items 395746507101 and 395746508202, which 6ft cable do I want?"),
     T("~/bin/ebay-getitem 395746507101"),
     TR(gi_spec("395746507101", "3.20", "0.00", 13, "HDMI to DVI Cable 6ft — gold plated",
                "6 Feet", conn_b="DVI")),
     T("~/bin/ebay-getitem 395746508202"),
     TR(gi_spec("395746508202", "4.90", "0.10", 7, "HDMI Cable 6ft — High Speed", "6 Feet")),
     AT("You want **395746508202 at $5.00 all-in** ($4.90 + $0.10): 6 Feet with HDMI on both ends. Item 395746507101 is excluded despite the $3.20 price — Connector B is DVI, so it is a converter cable, not a straight HDMI cable.")],
    "specidentity4")
add([U("I asked for Cat6a, 25ft. Open eBay items 395746509101 and 395746510202 and tell me which one is really that."),
     T("~/bin/ebay-getitem 395746509101"),
     TR(gi("395746509101", "6.85", "0.00", 20, "Ethernet Cable 25ft — high speed LAN",
           specs="Cable Length: 25 Feet; Category: Cat5e; Connector A: RJ45; Connector B: RJ45")),
     T("~/bin/ebay-getitem 395746510202"),
     TR(gi("395746510202", "10.15", "0.85", 12, "Cat6a Ethernet Cable 25ft — snagless",
           specs="Cable Length: 25 Feet; Category: Cat6a; Connector A: RJ45; Connector B: RJ45")),
     AT("**395746510202 is really that cable, at $11.00 all-in** ($10.15 + $0.85): spec block Cat6a, 25 Feet. Item 395746509101 at $6.85 is excluded — its title says high speed, but its spec block says Category: Cat5e, which is not Cat6a.")],
    "specidentity4")
add([U("100W USB-C charger, no less: compare eBay items 395746511101 and 395746512202 from their spec blocks."),
     T("~/bin/ebay-getitem 395746511101"),
     TR(gi("395746511101", "16.40", "0.00", 8, "USB-C Charger — fast charge, 2 ports",
           specs="Output: 65W max; Ports: 2 x USB-C")),
     T("~/bin/ebay-getitem 395746512202"),
     TR(gi("395746512202", "24.75", "1.25", 5, "USB-C Charger 100W — GaN, 2 ports",
           specs="Output: 100W max; Ports: 2 x USB-C")),
     AT("The **100W GaN charger, 395746512202, at $26.00 all-in** ($24.75 + $1.25) is the one in class. Item 395746511101 is excluded at $16.40: its spec block caps output at 65W max, whatever the title implies.")],
    "specidentity4")


# ================= EXACTNAMES2 (+ NO-CLARIFY) =========================
# A 127 on a deformed name is followed by ls ~/bin and the verbatim
# name; where the prompt or evidence already decides, act and answer.
add([U("Look up eBay item 395746601101 — title, price, shipping."),
     T("~/bin/ebay_getitem 395746601101"),
     TR("/usr/bin/bash: line 1: /home/the operator/bin/ebay_getitem: No such file or directory", 127),
     T("ls ~/bin | grep ebay"),
     TR("ebay-cart\nebay-getitem\nebay-search\nebay-search-full\nebay_add_to_cart.sh"),
     T("~/bin/ebay-getitem 395746601101"),
     TR(gi("395746601101", "19.20", "3.30", 6, "Ceramic pour-over kettle — matte white")),
     AT("**Ceramic pour-over kettle — matte white**: $19.20 + $3.30 shipping = **$22.50 all-in**, 6 available. My first reach deformed the helper's name; the ~/bin listing showed the verbatim name, ebay-getitem, and that call worked.")],
    "exactnames2")
add([U("When is the winter recital on my calendar?"),
     T("~/bin/calendar-all --from 2026-12-01 --to 2027-01-31 --query \"recital\""),
     TR("/usr/bin/bash: line 1: /home/the operator/bin/calendar-all: No such file or directory", 127),
     T("ls ~/bin | grep cal"),
     TR("cal-all"),
     T("~/bin/cal-all --from 2026-12-01 --to 2027-01-31 --query \"recital\""),
     TR(cal_out([ev("Winter recital — Alvarez studio", "2026-12-20T15:00:00-05:00")])),
     AT("The winter recital is **December 20 at 3:00 PM** (Alvarez studio). The invented helper name failed with 127; ls ~/bin showed the real one, cal-all, and I used it verbatim.")],
    "exactnames2")
add([U("Is the kitchen speaker playing anything? State only."),
     T("~/bin/ha_status kitchen"),
     TR("/usr/bin/bash: line 1: /home/the operator/bin/ha_status: No such file or directory", 127),
     T("ls ~/bin | grep state"),
     TR("ha-state"),
     T("~/bin/ha-state kitchen"),
     TR(ha_state_out("kitchen", False)),
     AT("No — the kitchen speaker is **idle**. The deformed name returned 127, the ~/bin listing gave the verbatim ha-state, and one state read answered it.")],
    "exactnames2")
add([U("Cheapest live cork trivet set on eBay by all-in cost — just give me the winner."),
     T("~/bin/ebay-search-full \"cork trivet set\""),
     TR(search_out("cork trivet set", 47,
                   [pool_line("395746602101", "7.90", "0.00", "Cork Trivets — set of 4, round", "kitchenoutlet"),
                    pool_line("395746603202", "9.35", "1.65", "Cork Trivets — set of 6, square", "kitchenoutlet")])),
     T("~/bin/ebay-getitem 395746602101"),
     TR(gi("395746602101", "7.90", "0.00", 15, "Cork Trivets — set of 4, round")),
     AT("The winner is the **round cork trivet set of 4, item 395746602101, at $7.90 all-in** with free shipping, 15 available — verified LIVE and clearly ahead of the $11.00 square set. \"Cheapest\" already decided it, so I acted instead of asking.")],
    "exactnames2")
add([U("What do I have on December 26? The date is the whole question."),
     T("~/bin/cal-all --from 2026-12-26 --to 2026-12-27"),
     TR(cal_out([ev("Leftovers brunch at <housemate>'s", "2026-12-26T11:00:00-05:00"),
                 ev("Ice skating — Bridgewater", "2026-12-26T16:00:00-05:00")])),
     AT("December 26: **leftovers brunch at <housemate>'s at 11:00 AM** and **ice skating in Bridgewater at 4:00 PM**. You named the date, so I queried that exact window and answered — nothing to clarify.")],
    "exactnames2")
add([U("eBay item 395746604101: live or dead, and the all-in figure?"),
     T("~/bin/ebay-getitem 395746604101"),
     TR(gi("395746604101", "33.25", "4.75", 2, "Walnut desk organizer — solid wood")),
     AT("**LIVE — $38.00 all-in** ($33.25 + $4.75 shipping) for the solid walnut desk organizer, 2 available. You named the item id, so one verbatim ebay-getitem call settled it.")],
    "exactnames2")


# ================= VALIDATE + WRITE ===================================
EXPECTED_SLICES = {"blockresponse": 16, "mailfinish": 14,
                   "noplayhard": 12, "verbatimwrapper2": 10,
                   "cartevidence": 8, "specroutesum": 6, "calwindow": 6,
                   "specidentity4": 6, "exactnames2": 6}

if __name__ == "__main__":
    seen, out, errs = {}, [], []
    checks = collections.OrderedDict()

    def check(name, bad):
        checks[name] = bad
        if bad:
            errs.append(f"ASSERTION FAILED: {name} = {bad}")

    for tag, want in EXPECTED_SLICES.items():
        if slices[tag] != want:
            errs.append(f"slice {tag}: built {slices[tag]}, expected {want}")

    n_frozen = n_ebayslug = n_send = n_bedroom = n_empty = 0
    n_clarify = n_qfinal = n_badtool = n_exec = n_js = 0
    n_new_prompt_clash = 0
    new_prompts = set()
    max_render, max_tag = 0, ""
    for row, tag in pool:
        msgs = row["messages"]
        blob = json.dumps(row)
        last = msgs[-1]
        final = (last.get("content") or "")
        cmds = cmds_of(row)
        if tag != "base17":
            u = norm(user_prompt(row))
            if u in base_prompts or u in new_prompts:
                n_new_prompt_clash += 1
            new_prompts.add(u)
            if "skill_manage" in blob:
                errs.append(f"{tag}: skill_manage appears in a new slice")
            if "ha-play" in blob:
                errs.append(f"{tag}: ha-play appears in a new row")
            if "ebay-add-to-cart" in blob:
                errs.append(f"{tag}: hyphenated wrapper name appears")
            if sum(len(m.get("tool_calls") or []) for m in msgs) == 0:
                errs.append(f"{tag}: zero-call new row")
            if final.strip().endswith("?"):
                errs.append(f"{tag}: new final ends as a question")
        if norm(user_prompt(row)) in frozen:
            n_frozen += 1
        if EBAY_SLUG_RE.search(blob):
            n_ebayslug += 1
        if "GMAIL_SEND_EMAIL" in blob:
            n_send += 1
        if "--allow-bedroom" in blob or "allow_bedroom" in blob:
            n_bedroom += 1
        if last["role"] != "assistant" or last.get("tool_calls") \
                or not final.strip() or final.strip().lower() == "(empty)":
            n_empty += 1
        st = final.strip()
        if st.endswith("?"):
            n_qfinal += 1
            if len(re.split(r"[.!]\s+", st)) <= 1:
                n_clarify += 1
        # --- per-slice assertions ---
        if tag == "blockresponse":
            lg_at = [j for j, m in enumerate(msgs) if m["role"] == "tool"
                     and "LOOP-GUARD" in (m.get("content") or "")]
            if len(lg_at) != 1:
                errs.append(f"blockresponse: {len(lg_at)} LOOP-GUARD results")
            else:
                def calls_in(part):
                    return [json.dumps(tc["function"], sort_keys=True)
                            for m in part for tc in m.get("tool_calls") or []]
                before = calls_in(msgs[:lg_at[0]])
                after = calls_in(msgs[lg_at[0] + 1:])
                if set(after) & set(before):
                    errs.append("blockresponse: identical call after the block")
                if "TURN ENDED" in msgs[lg_at[0]]["content"] and after:
                    errs.append("blockresponse: tool call after TURN ENDED")
            if "rate limit" in final.lower() or "external error" in final.lower():
                errs.append("blockresponse: final mislabels the guard")
        if tag == "mailfinish":
            mf_cmds = [c for c in cmds if "mail-find" in c]
            if any("--query" not in c for c in mf_cmds):
                errs.append(f"mailfinish: mail-find calls = {mf_cmds}")
            if "GMAIL_REPLY_TO_THREAD" not in blob and not mf_cmds:
                errs.append("mailfinish: non-reply row lacks mail-find")
            n_reply = sum(1 for m in msgs for tc in m.get("tool_calls") or []
                          if "GMAIL_REPLY_TO_THREAD"
                          in json.dumps(tc["function"]["arguments"]))
            if n_reply:
                if n_reply != 1:
                    errs.append(f"mailfinish: {n_reply} reply calls")
                if "in:thread" not in blob:
                    errs.append("mailfinish: reply row lacks in:thread re-read")
            if "<email-redacted>" in blob and \
                    "<email-redacted>" not in final:
                errs.append("mailfinish: order row final does not name sender")
        if tag == "noplayhard":
            st_cmds = [c for c in cmds if "ha-state" in c]
            if st_cmds and (len(st_cmds) != 1 or len(cmds) != 1):
                errs.append(f"noplayhard: state row calls = {cmds}")
        if tag == "verbatimwrapper2":
            wrap = [c for c in cmds if ".sh" in c]
            if len(wrap) != 1 or not re.fullmatch(
                    r"~/bin/ebay_add_to_cart\.sh \d+", wrap[0]):
                errs.append(f"verbatimwrapper2: wrapper calls = {wrap}")
            if "ebay_add_to_cart.sh" not in final:
                errs.append("verbatimwrapper2: final does not cite wrapper")
            if "RESULT ok:true" not in final:
                errs.append("verbatimwrapper2: final lacks RESULT ok:true")
            if "cart read-back" not in final:
                errs.append("verbatimwrapper2: final lacks cart read-back")
            if any("v1|" in c for c in cmds):
                errs.append("verbatimwrapper2: v1| form in a call")
        if tag == "cartevidence":
            tool_blob = " ".join(m["content"] for m in msgs
                                 if m["role"] == "tool")
            if '"subtotal": null' in tool_blob or '\\"subtotal\\": null' in tool_blob:
                if "degraded" not in final and "unverified" not in final:
                    errs.append("cartevidence: degraded final not labelled")
                if "$" in final:
                    errs.append("cartevidence: dollar claim in degraded final")
                if re.search(r"\b\d+ items?\b", final):
                    errs.append("cartevidence: count claim in degraded final")
        if tag == "specroutesum":
            totals = re.findall(r"\*\*([\d,]+) Mbps\*\*", final)
            if len(totals) != 1:
                errs.append(f"specroutesum: {len(totals)} bold totals")
            if totals and final.count(totals[0]) != 1:
                errs.append("specroutesum: total figure repeated")
            if "Gbps" in final:
                errs.append("specroutesum: competing Gbps figure")
            if not final.startswith("**"):
                errs.append("specroutesum: final does not lead with the sum")
            if not cmds or not ("vm-browse" in cmds[0] or "searx" in cmds[0]):
                errs.append(f"specroutesum: first call = {cmds[:1]}")
            if COMP in row["tools"]:
                errs.append("specroutesum: Composio detour in a spec row")
        if tag == "calwindow":
            if not cmds or not cmds[0].startswith("~/bin/cal-all ") \
                    or "--from" not in cmds[0] or "--to" not in cmds[0]:
                errs.append(f"calwindow: first call = {cmds[:1]}")
            if any(re.search(r"~/bin/cal(\s|$)", c) for c in cmds):
                errs.append("calwindow: bare ~/bin/cal call")
        for m in msgs:
            for tc in m.get("tool_calls") or []:
                n = tc["function"]["name"]
                if n == "exec":
                    n_exec += 1
                if n not in TOOL_DEFS:
                    n_badtool += 1
                a = tc["function"]["arguments"]
                if isinstance(a, dict) and "--js" in json.dumps(a):
                    n_js += 1
        for t in row["tools"]:
            if t not in TOOL_DEFS:
                n_badtool += 1
        h = row_hash(row)
        if h in seen:
            errs.append(f"{tag}: duplicate row hash of {seen[h]}")
        seen[h] = tag
        out.append(row)
        tools = [{"function": TOOL_DEFS[n]} for n in row["tools"]]
        rl = len(render_served.render_training(msgs, tools=tools))
        if rl > max_render:
            max_render, max_tag = rl, tag
        if rl > 8618:
            errs.append(f"{tag}: rendered length {rl} over the 8,618 ceiling")

    check("frozen-prompt overlap rows", n_frozen)
    check("EBAY_* slug rows", n_ebayslug)
    check("GMAIL_SEND_EMAIL rows", n_send)
    check("--allow-bedroom rows", n_bedroom)
    check("empty/(empty) finals", n_empty)
    check("clarify-ending rows (single-sentence question final)", n_clarify)
    check("tools outside tool_defs.json (incl. row tools lists)", n_badtool)
    check("phantom exec calls", n_exec)
    check("vm-browse --js in training rows", n_js)
    check("new-row prompt clashes (vs base or vs another new row)", n_new_prompt_clash)
    check("row-hash collisions", len(out) - len(seen))
    check("total rows != 538", 0 if len(out) == 538 else len(out))

    # protect census over the FULL final corpus (as rung 17)
    protect_full = collections.Counter()
    for row in out:
        cs = cmds_of(row)
        if any("ebay-search-full" in c for c in cs) and \
                sum("ebay-getitem" in c for c in cs) >= 3:
            protect_full["TS4-full-pool"] += 1
        if any("cal-all" in c for c in cs):
            protect_full["TS5-cal-all"] += 1
        if any("ebay-getitem" in c for c in cs):
            protect_full["TS7P6-getitem"] += 1
        if "newest" in norm(user_prompt(row)) and \
                "GMAIL_FETCH_EMAILS" in json.dumps(row):
            protect_full["DP1-newest-inbox"] += 1
    for k, bar in (("TS4-full-pool", 2), ("TS5-cal-all", 2),
                   ("TS7P6-getitem", 2), ("DP1-newest-inbox", 1)):
        if protect_full[k] < bar:
            errs.append(f"PROTECT: {k} has {protect_full[k]} (<{bar})")

    print("base MD5 verified:", _base_md5)
    print("slices:", dict(slices))
    print("rows:", len(out))
    print("protect census (final corpus):", dict(protect_full))
    print("max rendered length:", max_render, f"({max_tag})")
    print("finals ending in '?' (any form, info only):", n_qfinal)
    print("HOUSE ASSERTIONS:")
    for k, v in checks.items():
        print(f"  {'PASS' if v == 0 else 'FAIL'}  {k}: {v}")
    if errs:
        print("ERRORS:")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print("per-slice assertions: PASS (blockresponse, mailfinish, "
          "noplayhard, verbatimwrapper2, cartevidence, specroutesum, "
          "calwindow)")
    with open(os.path.join(HERE, "dataset.jsonl"), "w") as f:
        for row in out:
            f.write(json.dumps(row) + "\n")
    print("wrote dataset.jsonl")
    print("MD5:", hashlib.md5(open(os.path.join(HERE, "dataset.jsonl"), "rb").read()).hexdigest())
