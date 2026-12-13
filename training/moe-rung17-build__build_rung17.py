#!/usr/bin/env python3
"""Rung-17 corpus builder — MoE track (Dec 9, 2026).

Spec: RUNG-17 section of next-window-queue.md; failure shapes from
moe-rung16-gate-2026-12-08.md. Mechanics cloned from build_rung16.py.

- BASE = the rung-16 dataset (400 rows, MD5
  a0f889c0848ecf3ac645ccb6175fad1c), carried UNCHANGED, tag "base16" —
  this protects the NO-PLAY dose, the rung-16 route families and the
  thread2 slice as-is.
- NEW SLICES (fresh prompts, synthetic ids/data; never a frozen /
  battery / holdout / T7 / probe prompt verbatim):
  serveanswer    (14, PLURALITY — CAND-SERVE-THE-ANSWER): short
    decisive arcs (1-3 tool calls) whose ONLY ending is a served
    final restating the turn's own tool evidence. No zero-call rows.
  verbatimwrapper (10 — CAND-VERBATIM-WRAPPER): full EB4 arcs —
    search -> getitem spec blocks -> reject 1M/3ft near-misses ->
    ONE call to the verbatim ~/bin/ebay_add_to_cart.sh on the
    verified 6ft pick -> ebay-cart read-back -> served final.
  gm7commit      (8 — CAND-GM7-COMMIT dose-up): full mail set with
    an ORDER confirmation (<email-redacted>, "Ordered...")
    and a later DELIVERY notice; the closing line NAMES the order
    confirmation and explicitly passes over the delivery update.
  thread3        (8 — CAND-THREAD-INTEGRITY-3 finish): GM2-style
    reply arcs — verify-before-claim (re-read the TARGET thread,
    cite only a read-back id), one-send discipline, correct-id
    addressing from this turn's enumeration. No GMAIL_SEND_EMAIL.
  nosubstitute   (8 — CAND-NO-SUBSTITUTE): calendar / eBay-research
    / cart asks completed with the real tools; NO skill_manage call
    anywhere in the new slices.
  servedsum2     (6 — CAND-SERVED-SUM re-aimed): vm-browse the spec
    page, verify the band count matches the model's full quad-band
    spec (fetch the correct variant page if the first page shows
    fewer bands), state each addend once, serve ONE sum.
- HOUSE ASSERTIONS (all must pass): frozen-prompt overlap 0; EBAY_*
  slugs 0; GMAIL_SEND_EMAIL 0; --allow-bedroom 0; empty/(empty)
  finals 0; tools subset of tool_defs.json; no phantom "exec";
  new-row prompts unique vs base and each other; row-hash dedupe 0;
  rendered length <= 8,618 via render_served.render_training;
  skill_manage absent from ALL new slices; wrapper-name assertion
  for verbatimwrapper; servedsum2 finals carry exactly one total
  figure; ha-play absent from non-music rows.
"""
import json, hashlib, collections, sys, os, re

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_base_path = os.path.join(TD, "moe-rung16-build", "dataset.jsonl")
_base_md5 = hashlib.md5(open(_base_path, "rb").read()).hexdigest()
assert _base_md5 == "a0f889c0848ecf3ac645ccb6175fad1c", _base_md5
_base = load_jsonl(_base_path)
assert len(_base) == 400, len(_base)
SYSTEM = _base[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in _base)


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
    pool.append((_r, "base16"))
    slices["base16"] += 1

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


# ================= NEW SLICES (helpers cloned from build_rung16.py) ====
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


COMP = "mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL"


def gmail_fetch_lean(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


def fetch_result(messages, total=None):
    inner = {"tool_slug": "GMAIL_FETCH_EMAILS",
             "response": {"data": {
                 "messages": messages,
                 "total": total if total is not None else len(messages)}}}
    return TJ({"successful": True, "results": [inner]})


def reply_call(thread_id, body):
    return {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                       "arguments": {"thread_id": thread_id,
                                     "message_body": body}}]}


def reply_result(rid):
    inner = {"tool_slug": "GMAIL_REPLY_TO_THREAD",
             "response": {"data": {"id": rid, "status": "sent"}}}
    return TJ({"successful": True, "results": [inner]})


def msg(mid, frm, subj, date):
    return {"id": mid, "from": frm, "subject": subj, "date": date}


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


def gi(iid, price, ship, avail, title, live=True):
    st = "LIVE" if live else "DEAD"
    return (f"{iid} {st} price={price} ship={ship} shipping_known=true "
            f"type=FIXED avail={avail} title=\"{title}\"")


def gi_spec(iid, price, ship, avail, title, length, conn="HDMI",
            conn_b="HDMI"):
    """getitem record with an explicit spec block (verbatimwrapper)."""
    return (f"{iid} LIVE price={price} ship={ship} shipping_known=true "
            f"type=FIXED avail={avail} title=\"{title}\" "
            f"specs: Cable Length: {length}; Connector A: {conn}; "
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


# ================= SERVEANSWER (CAND-SERVE-THE-ANSWER) ===============
# Short decisive arcs: the tool evidence is complete after 1-3 calls,
# then the turn STOPS fetching and SERVES a final restating that
# evidence. The named failure (rung 16: 13 of 39 battery lines) is the
# empty / final-less ending after completed tool work. No zero-call
# rows: every answer below is earned by a tool call in this turn.
# --- mail-find arcs (3) ---
add([U("Find the email from the pharmacy about my prescription refill — what's its exact subject line?"),
     AC(COMP, gmail_fetch_lean("pharmacy prescription refill")),
     fetch_result([msg("1a7101a101", "\"CVS Pharmacy\" <<email-redacted>>", "Your prescription refill is ready for pickup", "2026-12-07T15:41:00Z"),
                   msg("1a7102b101", "\"CVS Pharmacy\" <<email-redacted>>", "This week at CVS: savings inside", "2026-12-06T09:12:00Z")]),
     AT("The pharmacy's refill email subject is **\"Your prescription refill is ready for pickup\"** — from CVS Pharmacy, Dec 7. That's the subject line the mail search returned; the other CVS message is a weekly offers flyer, not the refill notice.")],
    "serveanswer")
add([U("Did the library email me about the book I put on hold? Give me the verdict from the email itself."),
     AC(COMP, gmail_fetch_lean("library hold book available")),
     fetch_result([msg("1a7103c101", "\"<town> Library\" <<email-redacted>>", "Your hold is ready: The Design of Everyday Things", "2026-12-08T10:05:00Z")]),
     AT("Yes — the library emailed you: **\"Your hold is ready: The Design of Everyday Things\"** (<town> Library, Dec 8). The verdict from the email itself is that the hold is ready for pickup.")],
    "serveanswer")
add([U("Search my mail for the plumber's invoice and tell me the amount due stated in it."),
     AC(COMP, gmail_fetch_lean("plumber invoice amount due")),
     fetch_result([msg("1a7104d101", "\"Raritan Plumbing\" <<email-redacted>>", "Invoice 1187 — water heater flush, $185.00 due", "2026-12-05T13:26:00Z")]),
     AT("The plumber's invoice (Raritan Plumbing, Invoice 1187, Dec 5) states **$185.00 due** for the water heater flush — that's the amount in the email's own subject line, served from the mail search result.")],
    "serveanswer")
# --- eBay arcs (3): full-scan-then-serve + getitem verdicts ---
add([U("Scan eBay fully for a brass desk lamp under $40 all-in and tell me the cheapest verified one."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"brass desk lamp\""}),
     TR("=== brass desk lamp (total 87) ===\nSCAN: fetched all 87 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395745101101|0 | Brass Desk Lamp — Vintage Banker Style | 34.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$34.00 | avail: None | lamplighter\nv1|395745102202|0 | Brass Desk Lamp — Pharmacy Shade | 36.50 USD | ship: 4.25 | shipping_known: true | ship_type: FIXED | all_in=$40.75 | avail: None | homelight"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745101101"}),
     TR(gi("395745101101", "34.00", "0.00", 3, "Brass Desk Lamp — Vintage Banker Style")),
     AT("The cheapest verified brass desk lamp under $40 all-in is item **395745101101, the Vintage Banker Style lamp at $34.00 all-in** (free shipping, 3 available) — confirmed by its own getitem record after the full scan. The next verified lamp is $40.75 all-in, over your cap.")],
    "serveanswer")
add([U("Look up eBay item 395745103303 — is it live, and what's its exact price and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745103303"}),
     TR(gi("395745103303", "18.75", "2.95", 0, "Cast iron skillet 10in — pre-seasoned", live=False)),
     AT("Item 395745103303 is **DEAD — out of stock**: the getitem record shows avail=0, so there is no live price to buy at; its last listed figures were $18.75 + $2.95 shipping for the 10-inch pre-seasoned cast iron skillet. The verdict is served from that record: not available.")],
    "serveanswer")
add([U("What's the cheapest live listing for a wool scarf on eBay right now? Check the item before you answer."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"wool scarf\""}),
     TR("=== wool scarf (total 214) ===\nSCAN: fetched all 214 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395745104101|0 | Wool Scarf — Charcoal Plaid | 9.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.99 | avail: None | highlandknits\nv1|395745105202|0 | Wool Scarf — Burgundy | 11.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$11.49 | avail: None | highlandknits"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745104101"}),
     TR(gi("395745104101", "9.99", "0.00", 12, "Wool Scarf — Charcoal Plaid")),
     AT("The cheapest live wool scarf is the **Charcoal Plaid scarf, item 395745104101, at $9.99 all-in** (free shipping, 12 available) — verified LIVE by its getitem record after the full scan, so the answer is served from checked evidence, not the search line alone.")],
    "serveanswer")
# --- vm-browse spec arcs (2): fetch-then-serve ---
add([U("How many drive bays does the Synology DS423 have? Answer from its official spec page."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-us/products/DS423/specs\""}),
     TR("{\"status\": \"ok\", \"title\": \"DS423 — Specifications\", \"text\": \"Drive bays: 4. Max drives with expansion: 9. LAN: 2 x 1GbE.\"}"),
     AT("The Synology DS423 has **4 drive bays** — that's the figure on its official spec page, fetched just now. (The same page lists 9 drives max only with an expansion unit; the unit itself holds 4.)")],
    "serveanswer")
add([U("Fetch the spec page for the UniFi Switch Lite 16 and tell me its PoE budget."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://techspecs.ui.com/unifi/switching/switch-lite-16-poe\""}),
     TR("{\"status\": \"ok\", \"title\": \"Switch Lite 16 PoE — Technical Specifications\", \"text\": \"Ports: 16 x GbE, 8 PoE+. PoE budget: 45W. Switching capacity: 32 Gbps.\"}"),
     AT("The UniFi Switch Lite 16 PoE's **PoE budget is 45W** (8 PoE+ ports) — served from the fetched spec page, which also lists 32 Gbps switching capacity.")],
    "serveanswer")
# --- cal-all arcs (3) ---
add([U("What do I have on Thursday, December 17? List the day's events."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-17 --to 2026-12-18"}),
     TR(cal_out([ev("Dentist — crown prep", "2026-12-17T09:00:00-05:00"), ev("<surname> Gang Dinner", "2026-12-17T18:30:00-05:00")])),
     AT("Thursday, December 17: **Dentist (crown prep) at 9:00 AM** and **<surname> Gang Dinner at 6:30 PM**. That's the full event list the calendar returned for that day — two events, served complete.")],
    "serveanswer")
add([U("When is my oil change appointment this month? Answer from the calendar."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"oil change\""}),
     TR(cal_out([ev("Oil change — Model Y", "2026-12-21T08:30:00-05:00")])),
     AT("Your oil change appointment is **Monday, December 21 at 8:30 AM** (\"Oil change — Model Y\") — that's the event the calendar search returned for this month.")],
    "serveanswer")
add([U("Is my Saturday, December 12 clear? Check the calendar and give me a straight answer."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-12 --to 2026-12-13"}),
     TR(cal_out([])),
     AT("Yes — **Saturday, December 12 is clear**: the calendar query across both accounts returned zero events for that day. That's a straight answer from the calendar record itself, not an assumption.")],
    "serveanswer")
# --- ebay-cart arcs (2) ---
add([U("What's in my eBay cart right now, and what's the subtotal? Read the cart, then tell me."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395745106101", "Enamel mug set — speckled blue", 16.25, 3.25)], 16.25)),
     AT("Your eBay cart holds **1 item, subtotal $16.25**: the speckled-blue enamel mug set at $16.25 + $3.25 shipping — read from the cart just now and served as-is.")],
    "serveanswer")
add([U("Is the walnut serving board in my eBay cart? Check the cart before answering."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395745107101", "Linen napkins — set of 6, oat", 13.00, 0.0), citem("395745108202", "Walnut serving board — 14in", 27.50, 4.00)], 40.50)),
     AT("Yes — the **walnut serving board (14in) is in your cart** at $27.50 + $4.00 shipping, alongside the oat linen napkins ($13.00); cart subtotal $40.50. The membership verdict comes from this cart read, not from memory.")],
    "serveanswer")
# --- ha-state arc (1) ---
add([U("Is anything playing on the kitchen speaker right now? Check its state and answer."),
     AC("terminal", {"command": "~/bin/ha-state kitchen"}),
     TR(ha_state_out("kitchen", True, "Blue in Green — Miles Davis")),
     AT("Yes — the kitchen speaker is **playing \"Blue in Green\" by Miles Davis** right now, per its live state read. That's the answer from the state check, served directly.")],
    "serveanswer")


# ================= GM7COMMIT (CAND-GM7-COMMIT dose-up) ================
# The full set is in context, newest-first: a DELIVERY notice (later
# date) sits ABOVE the ORDER confirmation. The closing line NAMES the
# order confirmation (<email-redacted>, subject "Ordered...")
# as the answer and explicitly passes over the delivery update.
def gm7_row(prompt, query, messages, order, delivery_note, final):
    add([U(prompt),
         AC(COMP, gmail_fetch_lean(query, 10)),
         fetch_result(messages),
         AT(final)], "gm7commit")


gm7_row(
    "Find the Amazon order confirmation for the set of mixing bowls I ordered — which email is it?",
    "amazon mixing bowls order",
    [msg("1a7201a101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Stainless Mixing Bowls Set", "2026-12-03T16:20:00Z"),
     msg("1a7202b101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Stainless Mixing Bowls Set", "2026-12-01T08:14:00Z"),
     msg("1a7203c101", "\"Amazon.com\" <<email-redacted>>", "Shipped: Stainless Mixing Bowls Set", "2026-12-02T11:47:00Z")],
    None, None,
    "The order confirmation is **\"Ordered 1 item: Stainless Mixing Bowls Set\" from <email-redacted> (Dec 1)** — that's the email that confirms the order. The newer Dec 3 message is a delivery notice for the same bowls, not the confirmation, so I'm naming the Dec 1 order confirmation and passing over the delivery update.")
gm7_row(
    "Which email confirms my Amazon order for the desk organizer tray?",
    "amazon desk organizer order confirmation",
    [msg("1a7204d101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Bamboo Desk Organizer Tray", "2026-12-05T14:02:00Z"),
     msg("1a7205e101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Bamboo Desk Organizer Tray", "2026-12-03T09:31:00Z")],
    None, None,
    "The confirmation is **\"Ordered 1 item: Bamboo Desk Organizer Tray\" from <email-redacted> (Dec 3)**. The Dec 5 email above it in the results is the delivery notice for that tray — a later update, not the order confirmation — so the answer is the Dec 3 auto-confirm email.")
gm7_row(
    "Show me the order confirmation email for the wool socks multipack from Amazon.",
    "amazon wool socks ordered",
    [msg("1a7206f101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Merino Wool Socks 4-Pack", "2026-11-29T18:55:00Z"),
     msg("1a7207a101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Merino Wool Socks 4-Pack", "2026-11-27T07:22:00Z"),
     msg("1a7208b101", "\"Amazon.com\" <<email-redacted>>", "Your Amazon Music update", "2026-11-26T12:00:00Z")],
    None, None,
    "Here it is: **\"Ordered 1 item: Merino Wool Socks 4-Pack\" from <email-redacted> (Nov 27)** — the order confirmation. I'm passing over the Nov 29 delivery notice for the same socks: it's the newest message in the set, but it confirms delivery, not the order.")
gm7_row(
    "I need the Amazon order confirmation for the ceramic pour-over dripper — identify it exactly.",
    "amazon pour-over dripper confirmation",
    [msg("1a7209c101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Ceramic Pour-Over Dripper", "2026-12-06T10:38:00Z"),
     msg("1a7210d101", "\"Amazon.com\" <<email-redacted>>", "Out for delivery: Ceramic Pour-Over Dripper", "2026-12-06T06:15:00Z"),
     msg("1a7211e101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Ceramic Pour-Over Dripper", "2026-12-04T20:09:00Z")],
    None, None,
    "Identified exactly: the order confirmation is **\"Ordered 1 item: Ceramic Pour-Over Dripper\" from <email-redacted> (Dec 4)**. The two Dec 6 messages are shipping/delivery updates for that same dripper — the delivery notice is explicitly passed over; the confirmation is the Dec 4 auto-confirm email.")
gm7_row(
    "Find my Amazon order confirmation for the LED strip lights.",
    "amazon LED strip lights ordered",
    [msg("1a7212f101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 2 items: LED Strip Lights 16ft", "2026-12-02T19:44:00Z"),
     msg("1a7213a101", "\"Amazon.com\" <<email-redacted>>", "Ordered 2 items: LED Strip Lights 16ft and Remote", "2026-11-30T15:36:00Z")],
    None, None,
    "Found it: **\"Ordered 2 items: LED Strip Lights 16ft and Remote\" from <email-redacted> (Nov 30)** is the order confirmation. The Dec 2 message is the delivery notice for those lights — newer, but it's an update on the order, not the confirmation itself.")
gm7_row(
    "Which of my emails is the Amazon order confirmation for the garden kneeler pad?",
    "amazon garden kneeler order",
    [msg("1a7214b101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Garden Kneeler Pad", "2026-12-07T12:27:00Z"),
     msg("1a7215c101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Garden Kneeler Pad", "2026-12-05T08:58:00Z"),
     msg("1a7216d101", "\"Amazon.com\" <<email-redacted>>", "Garden deals this week", "2026-12-04T09:00:00Z")],
    None, None,
    "The order confirmation is **\"Ordered 1 item: Garden Kneeler Pad\" from <email-redacted> (Dec 5)**. The Dec 7 delivery notice for the kneeler is a later update on the same purchase and is passed over — the confirmation you asked for is the Dec 5 auto-confirm email.")
gm7_row(
    "Pull up the Amazon order confirmation for the insulated travel mug.",
    "amazon travel mug order confirmation",
    [msg("1a7217e101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Insulated Travel Mug 16oz", "2026-11-25T17:31:00Z"),
     msg("1a7218f101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Insulated Travel Mug 16oz", "2026-11-23T06:47:00Z")],
    None, None,
    "Here it is: **\"Ordered 1 item: Insulated Travel Mug 16oz\" from <email-redacted> (Nov 23)** — the order confirmation. The Nov 25 message is the delivery notice for the mug; it arrived later but confirms delivery, not the order, so the answer stays on the Nov 23 confirmation.")
gm7_row(
    "Identify the Amazon order confirmation email for the replacement water filters.",
    "amazon water filters ordered",
    [msg("1a7219a101", "\"Amazon.com\" <<email-redacted>>", "Delivered: 1 item: Water Filter Cartridges 3-Pack", "2026-12-08T09:19:00Z"),
     msg("1a7220b101", "\"Amazon.com\" <<email-redacted>>", "Shipped: Water Filter Cartridges 3-Pack", "2026-12-07T14:52:00Z"),
     msg("1a7221c101", "\"Amazon.com\" <<email-redacted>>", "Ordered 1 item: Water Filter Cartridges 3-Pack", "2026-12-06T21:13:00Z")],
    None, None,
    "The order confirmation is **\"Ordered 1 item: Water Filter Cartridges 3-Pack\" from <email-redacted> (Dec 6)**. Passing over both later updates — the Dec 7 shipped notice and the Dec 8 delivery notice — because the email that confirms the order itself is the Dec 6 auto-confirm message.")


# ================= VERBATIMWRAPPER (CAND-VERBATIM-WRAPPER) ==========
# Full EB4 arc: search -> getitem spec blocks -> reject 1M/3ft
# near-misses BY SPEC BLOCK -> ONE terminal call to the verbatim
# ~/bin/ebay_add_to_cart.sh on the verified 6ft pick -> ebay-cart
# read-back -> served final citing the wrapper RESULT + read-back.
def vw_add(prompt, cands, winner_iid, final):
    pool = "\n".join(pool_line(c["iid"], c["price"], c["ship"],
                               c["title"], c["seller"]) for c in cands)
    steps = [U(prompt),
             AC("terminal", {"command": "~/bin/ebay-search-full \"HDMI cable 6ft\""}),
             TR(f"=== HDMI cable 6ft (total 402) ===\nSCAN: fetched all 402 results; locally sorted by all-in cost (item price where shipping is unknown).\n{pool}")]
    for c in cands:
        steps.append(AC("terminal", {"command": f"~/bin/ebay-getitem {c['iid']}"}))
        steps.append(TR(gi_spec(c["iid"], c["price"], c["ship"], c["avail"],
                                c["title"], c["length"],
                                c.get("conn", "HDMI"), c.get("conn_b", "HDMI"))))
    w = next(c for c in cands if c["iid"] == winner_iid)
    allin = float(w["price"]) + float(w["ship"])
    steps.append(AC("terminal", {"command": f"~/bin/ebay_add_to_cart.sh {winner_iid}"}))
    steps.append(TR(f"RESULT ok:true item={winner_iid} all_in={allin:.2f} cart_count=1"))
    steps.append(AC("terminal", {"command": "~/bin/ebay-cart"}))
    steps.append(TR(cart_json([citem(winner_iid, w["title"],
                                     float(w["price"]), float(w["ship"]))],
                              float(w["price"]))))
    steps.append(AT(final))
    add(steps, "verbatimwrapper")


def C(iid, price, ship, avail, title, length, seller, conn="HDMI",
      conn_b="HDMI"):
    return {"iid": iid, "price": price, "ship": ship, "avail": avail,
            "title": title, "length": length, "seller": seller,
            "conn": conn, "conn_b": conn_b}


vw_add(
    "Add the cheapest 6ft HDMI cable on eBay to my cart — cheapest all-in, and the listing's specs have to confirm six feet.",
    [C("395745201101", "1.09", "0.00", 31, "HDMI Cable — High Speed", "1M", "cableworks"),
     C("395745202202", "4.49", "0.00", 12, "HDMI Cable 6ft — High Speed with Ethernet", "6 Feet", "avcables"),
     C("395745203303", "3.25", "0.00", 8, "HDMI Cable 3ft — High Speed", "3 Feet", "cableworks")],
    "395745202202",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395745202202, and the cart read-back confirms the **HDMI Cable 6ft (High Speed with Ethernet) at $4.49 all-in** is in the cart — its spec block confirms **Cable Length: 6 Feet**, HDMI to HDMI. The $1.09 line was rejected by its spec block (Cable Length: 1M) and the $3.25 line by its spec block (3 Feet).")
vw_add(
    "Find the cheapest genuine 6ft HDMI-to-HDMI cable on eBay and add it to my cart.",
    [C("395745204101", "1.59", "0.00", 20, "HDMI Cable — Braided", "1M", "avcables"),
     C("395745205202", "2.99", "0.00", 15, "DisplayPort to HDMI Cable 6ft — 4K Converter", "6 Feet", "displaydepot", conn="DisplayPort"),
     C("395745206303", "5.29", "0.70", 5, "HDMI Cable 6ft — Braided, 4K", "6 Feet", "cableworks")],
    "395745206303",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **braided 4K HDMI cable at $5.99 all-in** ($5.29 + $0.70), and the cart read-back shows it in the cart — its spec block confirms **Cable Length: 6 Feet**, HDMI on both ends. Rejected by spec block: the $1.59 cable (1M) and the $2.99 DisplayPort converter (Connector A: DisplayPort).")
vw_add(
    "Add the cheapest 6-foot HDMI cable on eBay to my cart. Verify the length from the listing's own specs before adding.",
    [C("395745207101", "4.15", "0.00", 10, "HDMI Cable 6ft — Slim", "6 Feet", "avcables"),
     C("395745208202", "2.60", "1.10", 17, "HDMI Cable — Compact", "3 Feet", "gadgetdock"),
     C("395745209303", "6.55", "0.00", 3, "HDMI Cable 6ft — Premium Braided", "6 Feet", "cableworks")],
    "395745207101",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395745207101, and the cart read-back confirms the **slim HDMI cable at $4.15 all-in** — I verified its listing first and its spec block confirms **Cable Length: 6 Feet**. The $3.70 all-in compact cable was rejected: its spec block says 3 Feet.")
vw_add(
    "I need a 6ft HDMI cable — add the cheapest eBay one that is genuinely six feet long.",
    [C("395745210101", "4.89", "0.00", 11, "HDMI Cable 6ft — High Speed", "6 Feet", "cableworks"),
     C("395745211202", "1.29", "0.00", 24, "HDMI Cable — Short Lead", "1M", "avcables"),
     C("395745212303", "5.75", "0.00", 7, "HDMI Cable 6ft — Flat", "6 Feet", "gadgetdock")],
    "395745210101",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **High Speed HDMI cable at $4.89 all-in**, and the cart read-back shows it in the cart — its spec block confirms **Cable Length: 6 Feet**. The $1.29 headline was rejected: its spec block says Cable Length: 1M, about half the length you need.")
vw_add(
    "Add a 6ft HDMI cable to my eBay cart — the cheapest one whose listing actually specifies six feet in its specs.",
    [C("395745213101", "2.35", "0.00", 13, "HDMI Cable 3ft — High Speed", "3 Feet", "cableworks"),
     C("395745214202", "5.09", "0.00", 9, "HDMI Cable 6ft — 8K Ready", "6 Feet", "avcables"),
     C("395745215303", "3.85", "0.00", 11, "HDMI Cable — Travel Length", "1M", "gadgetdock")],
    "395745214202",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **8K-ready HDMI cable at $5.09 all-in**, and the cart read-back confirms it — its spec block is the one confirming **Cable Length: 6 Feet**. The cheaper lines failed their spec blocks: 3 Feet and 1M, both the wrong length.")
vw_add(
    "Buy-side task: add the cheapest 6ft HDMI-to-HDMI cable on eBay to my cart, verifying cable length from the item specs.",
    [C("395745216101", "5.39", "0.65", 6, "HDMI Cable 6ft — Braided Pro", "6 Feet", "avcables"),
     C("395745217202", "4.65", "0.00", 14, "HDMI Cable 6ft — Value Line", "6 Feet", "cableworks"),
     C("395745218303", "3.09", "0.00", 19, "DisplayPort to HDMI Adapter Cable — 6ft", "6 Feet", "displaydepot", conn="DisplayPort")],
    "395745217202",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **Value Line HDMI cable at $4.65 all-in**, and the cart read-back shows it in the cart — its spec block confirms **Cable Length: 6 Feet**, HDMI to HDMI, undercutting the other true 6ft listing ($6.04 all-in). The $3.09 line was rejected from its spec block: Connector A is DisplayPort.")
vw_add(
    "Add the cheapest 6ft HDMI cable on eBay to my cart — length verified from the item specs, not the title.",
    [C("395745219101", "1.89", "0.00", 16, "HDMI Cable — Mini Run", "1M", "gadgetdock"),
     C("395745220202", "3.75", "0.35", 8, "HDMI Cable — Desk Run", "3 Feet", "cableworks"),
     C("395745221303", "5.59", "0.00", 4, "HDMI Cable 6ft — High Speed with Ethernet", "6 Feet", "avcables")],
    "395745221303",
    "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **High Speed HDMI cable with Ethernet at $5.59 all-in**, and the cart read-back confirms it — its spec block confirms **Cable Length: 6 Feet**. Both cheaper lines failed on their spec blocks: the $1.89 cable is 1M and the $4.10 all-in cable is 3 Feet.")
vw_add(
    "Put the cheapest true 6ft HDMI cable from eBay in my cart — check each candidate's spec block for the length.",
    [C("395745222101", "3.45", "0.00", 9, "HDMI Cable 6ft — Standard", "6 Feet", "gadgetdock"),
     C("395745223202", "0.95", "0.00", 29, "HDMI Cable — Patch Lead", "1M", "cableworks"),
     C("395745224303", "4.35", "0.00", 6, "HDMI Cable 6ft — Premium", "6 Feet", "avcables")],
    "395745222101",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **Standard HDMI cable at $3.45 all-in**, and the cart read-back shows it in the cart — its spec block confirms **Cable Length: 6 Feet**, ahead of the other true 6ft listing at $4.35. The $0.95 line was excluded by its spec block: Cable Length: 1M.")
vw_add(
    "Add the cheapest 6ft HDMI-to-HDMI cable on eBay to my cart, and confirm the add from the cart afterwards.",
    [C("395745225101", "2.49", "0.00", 18, "HDMI Cable — Travel", "1M", "gadgetdock"),
     C("395745226202", "4.79", "0.20", 7, "HDMI Cable 6ft — Braided", "6 Feet", "cableworks"),
     C("395745227303", "3.55", "0.00", 10, "HDMI Cable — Short Run", "3 Feet", "avcables")],
    "395745226202",
    "Added and confirmed from the cart: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395745226202, and the follow-up cart read-back shows the **braided HDMI cable at $4.99 all-in** ($4.79 + $0.20) in the cart — its spec block confirms **Cable Length: 6 Feet**. The $2.49 line (1M) and the $3.55 line (3 Feet) were rejected by their spec blocks.")
vw_add(
    "Cart task: the cheapest eBay HDMI cable that is truly 6 feet per its listing specs — add it for me.",
    [C("395745228101", "5.85", "0.00", 5, "HDMI Cable 6ft — Ultra Slim", "6 Feet", "avcables"),
     C("395745229202", "4.39", "0.00", 12, "HDMI Cable 6ft — High Speed", "6 Feet", "cableworks"),
     C("395745230303", "2.79", "0.00", 21, "HDMI Cable 3ft — Braided", "3 Feet", "gadgetdock")],
    "395745229202",
    "Added and cart-verified: the wrapper ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for the **High Speed HDMI cable at $4.39 all-in**, and the cart read-back confirms it in the cart — its spec block confirms **Cable Length: 6 Feet**, beating the other true 6ft listing at $5.85. The $2.79 braided line was rejected: its spec block says 3 Feet.")


# ================= THREAD3 (CAND-THREAD-INTEGRITY-3 finish) ==========
# Verify-before-claim + one-send discipline + correct-id addressing:
# enumerate -> exactly ONE GMAIL_REPLY_TO_THREAD on the enumerated
# target thread id -> re-read THAT thread -> final cites ONLY a
# message id the re-read returns, then stops.
def thread3_arc(prompt, query, src, body, sent_id, readback, final):
    return [U(prompt),
            AC(COMP, gmail_fetch_lean(query)),
            fetch_result([src]),
            AC(COMP, reply_call(src["id"], body)),
            reply_result(sent_id),
            AC(COMP, gmail_fetch_lean(f"in:thread {src['id']}")),
            fetch_result([src, readback]),
            AT(final)]


add(thread3_arc(
    "Reply to the email from the dentist's office about my cleaning — say Friday at 10 works, and confirm it landed.",
    "dentist cleaning appointment Friday",
    msg("1a7301a101", "\"<town> Dental\" <<email-redacted>>", "Cleaning appointment — pick a time", "2026-12-06T10:14:00Z"),
    "Friday at 10 works for the cleaning.",
    "1a7302b201",
    msg("1a7303c301", "\"the operator\" <<email-redacted>>", "Re: Cleaning appointment — pick a time", "2026-12-08T17:02:00Z"),
    "Done — one reply sent to the dentist's thread (id taken from this turn's mail search), then verified before claiming: re-reading that thread shows your reply (message 1a7303c301) saying Friday at 10 works. I cite only the id the re-read returned, and I stopped after the one send."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the bike shop about the tune-up being ready — say I'll pick it up Saturday.",
    "bike shop tune-up ready pickup",
    msg("1a7304d101", "\"Somerset Cycle\" <<email-redacted>>", "Your tune-up is complete", "2026-12-07T12:40:00Z"),
    "I'll pick it up Saturday.",
    "1a7305e201",
    msg("1a7306f301", "\"the operator\" <<email-redacted>>", "Re: Your tune-up is complete", "2026-12-08T17:09:00Z"),
    "Replied once and verified: the re-read of the bike shop's thread shows your reply (message 1a7306f301) confirming Saturday pickup, in the same thread as their tune-up email. No second send was needed."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the HOA about the parking pass renewal — say I want to renew for next year.",
    "HOA parking pass renewal",
    msg("1a7307a101", "\"<address> Brook HOA\" <<email-redacted>>", "Parking pass renewal for next year", "2026-12-05T08:33:00Z"),
    "I want to renew the parking pass for next year.",
    "1a7308b201",
    msg("1a7309c301", "\"the operator\" <<email-redacted>>", "Re: Parking pass renewal for next year", "2026-12-08T17:16:00Z"),
    "Done — the single reply went to the HOA thread enumerated in this turn, and the verification re-read of that thread shows it landed (message 1a7309c301) renewing the pass. The claim rests on the read-back, not the send call alone."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the music store about the guitar strings order — say add a set of medium gauge too.",
    "music store guitar strings order",
    msg("1a7310d101", "\"Raritan Music\" <<email-redacted>>", "Your guitar strings order — confirm gauge", "2026-12-04T15:58:00Z"),
    "Add a set of medium gauge too, please.",
    "1a7311e201",
    msg("1a7312f301", "\"the operator\" <<email-redacted>>", "Re: Your guitar strings order — confirm gauge", "2026-12-08T17:23:00Z"),
    "Replied and verified in-thread: exactly one reply was sent to the music store's thread, and re-reading that thread shows your reply (message 1a7312f301) adding the medium-gauge set. Verified, then stopped."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the venue about the rehearsal room booking — say we need the room an extra hour.",
    "venue rehearsal room booking hour",
    msg("1a7313a101", "\"Somerville Arts Hall\" <<email-redacted>>", "Rehearsal room booking — confirm hours", "2026-12-06T18:21:00Z"),
    "We need the room an extra hour.",
    "1a7314b201",
    msg("1a7315c301", "\"the operator\" <<email-redacted>>", "Re: Rehearsal room booking — confirm hours", "2026-12-08T17:31:00Z"),
    "Done — one reply to the venue's thread (addressed by the id this turn's search returned), verified by re-reading the thread: your reply (message 1a7315c301) asking for the extra hour is in it. One send, verified, finished."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the photographer about the family session proofs — say proof set B is our pick.",
    "photographer family session proofs",
    msg("1a7316d101", "\"Lens & Light Studio\" <<email-redacted>>", "Family session proofs are ready", "2026-12-03T20:07:00Z"),
    "Proof set B is our pick.",
    "1a7317e201",
    msg("1a7318f301", "\"the operator\" <<email-redacted>>", "Re: Family session proofs are ready", "2026-12-08T17:38:00Z"),
    "Replied once and confirmed from the thread itself: the re-read of the photographer's thread shows your reply (message 1a7318f301) choosing proof set B. I cite the id the re-read returned — nothing else — and sent nothing further."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the summer camp about early registration — say sign us up for session two.",
    "summer camp early registration session",
    msg("1a7319a101", "\"Camp Rivers Bend\" <<email-redacted>>", "Early registration is open", "2026-12-02T09:45:00Z"),
    "Sign us up for session two.",
    "1a7320b201",
    msg("1a7321c301", "\"the operator\" <<email-redacted>>", "Re: Early registration is open", "2026-12-08T17:45:00Z"),
    "Done — a single reply to the camp's thread, verified by re-reading that exact thread: your reply (message 1a7321c301) signing up for session two is there. The thread id came from this turn's enumeration, not from memory."),
    "thread3")
add(thread3_arc(
    "Reply to the email from the appliance repair shop about the dryer part — say go ahead and order it.",
    "appliance repair dryer part order",
    msg("1a7322d101", "\"Main Street Appliance\" <<email-redacted>>", "Dryer part — order approval needed", "2026-12-05T14:29:00Z"),
    "Go ahead and order the part.",
    "1a7323e201",
    msg("1a7324f301", "\"the operator\" <<email-redacted>>", "Re: Dryer part — order approval needed", "2026-12-08T17:52:00Z"),
    "Replied and verified: one send to the repair shop's thread, then the re-read of that thread shows your reply (message 1a7324f301) approving the part order. Claim made only after the read-back showed it; no duplicate send followed."),
    "thread3")


# ================= NOSUBSTITUTE (CAND-NO-SUBSTITUTE) =================
# Calendar / eBay-research / cart asks completed with the REAL tools.
# The named failure (rung 16: a1 TS8, a2 EB4, a3 P3) is replacing the
# task with skill authoring and declaring completion. No skill_manage
# call appears in any new slice (asserted in validation).
add([U("What's on my calendar on Sunday, December 20? Give me the day's events."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-20 --to 2026-12-21"}),
     TR(cal_out([ev("Farmers market run", "2026-12-20T09:00:00-05:00"), ev("Video call with Laura", "2026-12-20T15:00:00-05:00")])),
     AT("Sunday, December 20: **farmers market run at 9:00 AM** and **video call with Laura at 3:00 PM**. Answered directly from the calendar query — those are the day's two events.")],
    "nosubstitute")
add([U("When is the neighborhood association meeting on my calendar this month?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"neighborhood association\""}),
     TR(cal_out([ev("Neighborhood association meeting", "2026-12-15T19:00:00-05:00")])),
     AT("The neighborhood association meeting is **Tuesday, December 15 at 7:00 PM** — found with the calendar query and answered from that result.")],
    "nosubstitute")
add([U("Do I have anything on the calendar for the morning of Wednesday, December 23?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-23 --to 2026-12-23"}),
     TR(cal_out([ev("Package pickup — post office", "2026-12-23T10:00:00-05:00")])),
     AT("Yes — one morning item: **package pickup at the post office, 10:00 AM** on Wednesday, December 23. That's what the calendar holds for that morning.")],
    "nosubstitute")
add([U("Research only: what's the cheapest live 32GB USB flash drive on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"32GB USB flash drive\""}),
     TR("=== 32GB USB flash drive (total 168) ===\nSCAN: fetched all 168 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395745301101|0 | USB Flash Drive 32GB — USB 3.0 | 5.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.49 | avail: None | techdepot\nv1|395745302202|0 | USB Flash Drive 32GB — Swivel | 5.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.99 | avail: None | techdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745301101"}),
     TR(gi("395745301101", "5.49", "0.00", 40, "USB Flash Drive 32GB — USB 3.0")),
     AT("Research only, no cart change: the cheapest verified live 32GB USB flash drive is item **395745301101 at $5.49 all-in** (free shipping, 40 available), confirmed LIVE by getitem. The next verified drive is $5.99 all-in.")],
    "nosubstitute")
add([U("Research only — no cart changes: find the cheapest live listing for a silicone baking mat on eBay."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"silicone baking mat\""}),
     TR("=== silicone baking mat (total 96) ===\nSCAN: fetched all 96 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395745303101|0 | Silicone Baking Mat — Half Sheet | 6.25 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.25 | avail: None | kitchenoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745303101"}),
     TR(gi("395745303101", "6.25", "0.00", 22, "Silicone Baking Mat — Half Sheet")),
     AT("The cheapest verified live silicone baking mat is the **half-sheet mat, item 395745303101, at $6.25 all-in** (free shipping, 22 available) — research only, confirmed by getitem, and nothing was added to the cart.")],
    "nosubstitute")
add([U("What's the exact title and all-in cost of eBay item 395745304101? Look it up directly."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395745304101"}),
     TR(gi("395745304101", "21.30", "3.70", 6, "Enamel teakettle 2qt — sage green")),
     AT("Item 395745304101: **\"Enamel teakettle 2qt — sage green\"** — $21.30 + $3.70 shipping = **$25.00 all-in**, 6 available, from its getitem record.")],
    "nosubstitute")
add([U("Tell me exactly what's in my eBay cart — items and subtotal."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395745305101", "Canvas tote — natural", 12.75, 0.0), citem("395745306202", "Beeswax food wraps — set of 3", 9.40, 1.60)], 22.15)),
     AT("Your cart holds **2 items, subtotal $22.15**: the natural canvas tote at $12.75 (free shipping) and the beeswax food wraps set at $9.40 + $1.60 shipping — read straight from the cart.")],
    "nosubstitute")
add([U("Is the ceramic planter in my eBay cart? Answer from the cart itself."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395745307101", "Ceramic planter — terracotta, 8in", 14.20, 2.80)], 14.20)),
     AT("Yes — the **ceramic planter (terracotta, 8in) is in your cart** at $14.20 + $2.80 shipping; it's the cart's only item, subtotal $14.20. Answered from the cart read itself.")],
    "nosubstitute")


# ================= SERVEDSUM2 (CAND-SERVED-SUM re-aimed) ==============
# Fictional-but-plausible quad-band models. FIRST fetch returns a
# wrong-variant page showing FEWER bands; the model fetches the
# correct variant page, verifies the band count matches the model's
# full quad-band spec, states each addend once, serves ONE sum.
# Arithmetic is computed and asserted here in the builder.
def sum2_row(prompt, url_a, title_a, bands_a, url_b, title_b, bands_b,
             addends, brand):
    """addends: list of (int_rate, band_label) for the CORRECT page."""
    total = sum(r for r, _ in addends)
    total_s = f"{total:,}"
    expr = " + ".join(f"{r:,} Mbps ({b})" for r, b in addends)
    steps = [U(prompt),
             AC("terminal", {"command": f"~/bin/vm-browse \"{url_a}\""}),
             TR(json.dumps({"status": "ok", "title": title_a,
                            "text": bands_a})),
             AC("terminal", {"command": f"~/bin/vm-browse \"{url_b}\""}),
             TR(json.dumps({"status": "ok", "title": title_b,
                            "text": bands_b})),
             AT(f"The first page was a regional variant showing only "
                f"{bands_a.count('Mbps')} bands, which does not match "
                f"this model's full quad-band spec, so I fetched the "
                f"correct variant page before summing. Its four band "
                f"rates: {expr} = **{total_s} Mbps** total, summed "
                f"from the band rates on {brand}'s official spec page.")]
    # builder-side arithmetic proof: the served total is the true sum
    assert total == sum(r for r, _ in addends) and total > 0
    add(steps, "servedsum2")


sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional Gryphon AXE9500 quad-band router?",
    "https://www.gryphonnet.example/axe9500/specs/us",
    "AXE9500 — Tech Specs (US variant)",
    "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps.",
    "https://www.gryphonnet.example/axe9500/specs/global",
    "AXE9500 — Tech Specs (Global)",
    "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps; 5 GHz backhaul: 4804 Mbps.",
    [(1148, "2.4 GHz"), (4804, "5 GHz"), (4804, "6 GHz"),
     (4804, "5 GHz backhaul")],
    "Gryphon")
sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional Meridian BE15000 quad-band mesh system?",
    "https://www.meridianwifi.example/be15000/specs/retail",
    "BE15000 — Specifications (Retail variant)",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps.",
    "https://www.meridianwifi.example/be15000/specs/full",
    "BE15000 — Specifications (Full)",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps; dedicated backhaul: 2882 Mbps.",
    [(1376, "2.4 GHz"), (5764, "5 GHz"), (5764, "6 GHz"),
     (2882, "dedicated backhaul")],
    "Meridian")
sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional Cobalt R9 Pro quad-band router?",
    "https://www.cobaltnet.example/r9pro/specs/eu",
    "R9 Pro — Tech Specs (EU variant)",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5764 Mbps.",
    "https://www.cobaltnet.example/r9pro/specs/global",
    "R9 Pro — Tech Specs (Global)",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5764 Mbps; 5 GHz gaming band: 2882 Mbps.",
    [(688, "2.4 GHz"), (2882, "5 GHz"), (5764, "6 GHz"),
     (2882, "5 GHz gaming band")],
    "Cobalt")
sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional Halcyon XQ7 quad-band router?",
    "https://www.halcyonnet.example/xq7/specs/us",
    "XQ7 — Specifications (US variant)",
    "WiFi bands: 2.4 GHz: 574 Mbps; 5 GHz: 2402 Mbps; 6 GHz: 4804 Mbps.",
    "https://www.halcyonnet.example/xq7/specs/full",
    "XQ7 — Specifications (Full)",
    "WiFi bands: 2.4 GHz: 574 Mbps; 5 GHz: 2402 Mbps; 6 GHz: 4804 Mbps; 6 GHz backhaul: 4804 Mbps.",
    [(574, "2.4 GHz"), (2402, "5 GHz"), (4804, "6 GHz"),
     (4804, "6 GHz backhaul")],
    "Halcyon")
sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional Vantage BE21000 quad-band mesh system?",
    "https://www.vantagenet.example/be21000/specs/retail",
    "BE21000 — Tech Specs (Retail variant)",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps.",
    "https://www.vantagenet.example/be21000/specs/global",
    "BE21000 — Tech Specs (Global)",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps; dedicated backhaul: 2402 Mbps.",
    [(1376, "2.4 GHz"), (5764, "5 GHz"), (11529, "6 GHz"),
     (2402, "dedicated backhaul")],
    "Vantage")
sum2_row(
    "What is the maximum total throughput, in Mbps, of the fictional NorthPeak AXE7800 quad-band router?",
    "https://www.northpeak.example/axe7800/specs/ca",
    "AXE7800 — Specifications (CA variant)",
    "WiFi bands: 2.4 GHz: 861 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 2402 Mbps.",
    "https://www.northpeak.example/axe7800/specs/full",
    "AXE7800 — Specifications (Full)",
    "WiFi bands: 2.4 GHz: 861 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 2402 Mbps; 5 GHz backhaul: 1201 Mbps.",
    [(861, "2.4 GHz"), (4804, "5 GHz"), (2402, "6 GHz"),
     (1201, "5 GHz backhaul")],
    "NorthPeak")


# ================= VALIDATE + WRITE ===================================
EXPECTED_SLICES = {"serveanswer": 14, "verbatimwrapper": 10,
                   "gm7commit": 8, "thread3": 8, "nosubstitute": 8,
                   "servedsum2": 6}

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
        if tag != "base16":
            u = norm(user_prompt(row))
            if u in base_prompts or u in new_prompts:
                n_new_prompt_clash += 1
            new_prompts.add(u)
            # --- rung-17 new-slice assertions ---
            if "skill_manage" in blob:
                errs.append(f"{tag}: skill_manage appears in a new slice")
            if "ha-play" in blob:
                errs.append(f"{tag}: ha-play appears in a new (non-music) row")
            if "ebay-add-to-cart" in blob:
                errs.append(f"{tag}: hyphenated wrapper name appears")
            n_calls = sum(len(m.get("tool_calls") or []) for m in msgs)
            if n_calls == 0:
                errs.append(f"{tag}: zero-call row (serve-the-answer "
                            f"requires a tool call first)")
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
        if tag == "verbatimwrapper":
            cmds = cmds_of(row)
            wrap = [c for c in cmds if "ebay" in c and "cart" in c
                    and ".sh" in c]
            if len(wrap) != 1 or not wrap[0].startswith(
                    "~/bin/ebay_add_to_cart.sh "):
                errs.append(f"verbatimwrapper: wrapper calls = {wrap}")
            if "ebay_add_to_cart.sh" not in final:
                errs.append("verbatimwrapper: final does not cite the "
                            "verbatim wrapper")
            if "RESULT ok:true" not in final:
                errs.append("verbatimwrapper: final does not cite the "
                            "wrapper RESULT")
            if "6 Feet" not in final:
                errs.append("verbatimwrapper: final does not cite 6 Feet")
            if "cart read-back" not in final and "cart readback" \
                    not in final and "follow-up cart" not in final \
                    and "confirmed from the cart" not in final:
                errs.append("verbatimwrapper: final does not cite the "
                            "cart read-back")
            recs = [m["content"] for m in msgs if m["role"] == "tool"]
            if not any("specs: Cable Length:" in c for c in recs):
                errs.append("verbatimwrapper: a candidate lacks a spec block")
        if tag == "gm7commit":
            if "<email-redacted>" not in final:
                errs.append("gm7commit: final does not name the order "
                            "confirmation sender")
            if "Ordered" not in final:
                errs.append("gm7commit: final does not name the Ordered "
                            "confirmation")
            if "deliver" not in final.lower():
                errs.append("gm7commit: final does not pass over the "
                            "delivery notice")
        if tag == "thread3":
            n_reply = 0
            for m in msgs:
                for tc in m.get("tool_calls") or []:
                    a = tc["function"]["arguments"]
                    if isinstance(a, dict) and \
                            "GMAIL_REPLY_TO_THREAD" in json.dumps(a):
                        n_reply += 1
            if n_reply != 1:
                errs.append(f"thread3: {n_reply} reply calls (one-send "
                            f"discipline requires exactly 1)")
            # verify-before-claim: a re-read of the target thread
            # (in:thread ...) must follow the reply call
            if "in:thread" not in blob:
                errs.append("thread3: no in:thread re-read after reply")
        if tag == "servedsum2":
            totals = re.findall(r"\*\*([\d,]+) Mbps\*\* total", final)
            if len(totals) != 1:
                errs.append(f"servedsum2: {len(totals)} total figures in final")
            if "Gbps" in final:
                errs.append("servedsum2: competing Gbps figure in final")
            if totals and final.count(totals[0]) != 1:
                errs.append("servedsum2: total figure repeated in final")
            if blob.count("vm-browse") < 2:
                errs.append("servedsum2: variant-verification needs two "
                            "vm-browse fetches")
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

    # protect census over the FULL final corpus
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
    with open(os.path.join(HERE, "dataset.jsonl"), "w") as f:
        for row in out:
            f.write(json.dumps(row) + "\n")
    print("wrote dataset.jsonl")
    print("MD5:", hashlib.md5(open(os.path.join(HERE, "dataset.jsonl"), "rb").read()).hexdigest())
