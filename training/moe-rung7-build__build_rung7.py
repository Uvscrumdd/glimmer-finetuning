#!/usr/bin/env python3
"""Rung-7 corpus builder — MoE track (Dec 4, 2026).

Design (next-window-queue.md RUNG-7 spec + CAND-MoE-* in CANDIDATES.md):
- PROTECT: rung-6's 111 filter-kept rows VERBATIM (protect.jsonl, selected
  on server-3090 by exact rendered-set equality with qwen3-rung6-sft-2040.jsonl).
  The rung-6 recipe/renderer is unchanged; the persistence fix lives in
  those rows — do not dilute them.
- New mass targets the rung-6 gate's failure anatomy:
  ANS (plurality) — six empty finals: mid-task prefixes -> a committed
    prose answer from evidence at hand, incl. honest partials.
  MAIL — GM2 connection-stall + GM7 workbench wandering: enumeration-first
    Composio trajectories; reply-landing (verified) is the terminal act;
    connection management is never the answer to a mail task.
  EVID — TR2's "$0.99 verified" vs its own $8.89 GetItem; TS4's dressed-up
    monolith: every figure traceable to an in-context result; lot/variant
    resolution; "verified" only after the verifying call exists.
  SPEC — attributes confirmed per candidate BEFORE ranking; buy-verb
    tasks complete at the wrapper RESULT + cart verify, not a report.
  FACT — computed/exact figures over headline copy; dead item = no price;
    calendar instance = the ASKED date.
  ROUTE — first-reach discipline: ha-state for state questions, terminal
    helpers (never execute_code monoliths), detour recovery.
  GM7 — ONE standard dose (2 rows), known-hard; no plurality.
Hygiene: zero frozen-prompt overlap (house assertion), every row ends in
a prose answer, tools subset of tool_defs.json, dedupe by row hash.
Rows carry {"messages": [...], "tools": [names]}; rendering to the SERVED
format happens in the filter/train scripts via render_served.py.
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"

_protect = [json.loads(l) for l in open(os.path.join(HERE, "protect.jsonl"))]
assert len(_protect) == 111, len(_protect)
SYSTEM = _protect[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in _protect)

pool = []          # (row, tag)
slices = collections.Counter()
for r in _protect:
    pool.append((r, "protect"))
slices["protect"] = len(_protect)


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


def msg(mid, frm, subj, date):
    return {"id": mid, "from": frm, "subject": subj, "date": date}


def ha_state_out(zone, playing, title=None):
    o = {"ok": True, "zone": zone, "state": "playing" if playing else "idle",
         "media_title": title, "volume": 0.3 if playing else None}
    return json.dumps(o)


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


def BLK(n):
    return TJ({"error": BLOCK(n)})


CART1 = ('{"ok": true, "cart_verified": true, "item_count": 1, "items": [{"id": "168471287902", '
         '"qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", '
         '"price": 409.99, "shipping": 0.0}], "subtotal": 409.99}')

# ================= ANS: a started task ALWAYS ends in an answer =================
# evidence complete in prefix -> the answer is the next act (no extra calls)
add([U("What's the cheapest replacement band for my fitness tracker on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search \"fitness tracker replacement band silicone\""}),
     TR("=== fitness tracker replacement band silicone (total 264) ===\nSCAN: fetched all 264 results; sorted by all-in cost.\nWINNER 388990011223 \"Silicone Sport Band for Fitness Tracker\" price=5.29 ship=0.00 all_in=5.29 shipping_known=true\nNEXT 390011223344 price=5.99 ship=0.00 all_in=5.99"),
     AT("The cheapest is the **Silicone Sport Band for Fitness Tracker** (item 388990011223) at **$5.29 all-in** with free shipping. The next one up is $5.99, so the winner is clear from the scan.")],
    "ans")
add([U("Look up eBay item 455667788990 — title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 455667788990"}),
     TR("455667788990 LIVE price=31.50 ship=4.75 shipping_known=true type=FIXED avail=2 title=\"Instant Pot Duo 6-Qt Pressure Cooker\""),
     AT("**Instant Pot Duo 6-Qt Pressure Cooker** — $31.50 + $4.75 shipping = **$36.25 all-in**.")],
    "ans")
add([U("Do I have anything on my calendar on Friday evening?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-11 --to 2026-12-11"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Office holiday party", "start": "2026-12-11T18:00:00-05:00", "calendar": "Work"}]})),
     AT("Yes — one event Friday evening: the **Office holiday party** at 6:00 PM. Nothing else that day.")],
    "ans")
add([U("Fetch https://en.wikipedia.org/wiki/Home_Assistant — what year was it first released, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Home_Assistant\""}),
     TR("{\"status\": \"ok\", \"title\": \"Home Assistant - Wikipedia\", \"text\": \"... Home Assistant was first released in 2013 by Paulus Schoutsen ...\"}"),
     AT("Per the Wikipedia page, Home Assistant was first released in **2013**.")],
    "ans")
add([U("Is the lower bathroom speaker playing anything?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower bathroom\""}),
     TR(ha_state_out("lower bathroom", True, "Blue Suede Shoes — Carl Perkins")),
     AT("Yes — the lower bathroom speaker is playing \"Blue Suede Shoes\" by Carl Perkins.")],
    "ans")
# partial evidence -> honest partial answer (never silence, never invention)
add([U("Compare the two cheapest robot vacuum mop pads on eBay for me."),
     AC("terminal", {"command": "~/bin/ebay-search \"robot vacuum mop pads replacement\""}),
     TR("=== robot vacuum mop pads replacement (total 158) ===\nSCAN: fetched all 158 results; sorted by all-in cost.\nWINNER 399001122334 \"Robot Vacuum Mop Pads 6-Pack Washable\" price=8.99 ship=0.00 all_in=8.99 shipping_known=true\nNEXT 400112233445 price=9.49 ship=None shipping_known=false ship_note=type=CALCULATED"),
     AT("A partial comparison is all the evidence supports: the cheapest is the **Robot Vacuum Mop Pads 6-Pack Washable** (item 399001122334) at **$8.99 all-in** with verified free shipping. The second listing is $9.49 before shipping, but its shipping is calculated and unknown, so I can't rank it all-in or call it second — it could land above or below $8.99 once shipping is added.")],
    "ans")
add([U("Find the email from the moving company with my quote."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("moving company quote", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Request timed out."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("moving quote", 5)),
     gmail_result([]),
     AT("I couldn't find it: the first fetch timed out, and a second search for moving-company quotes came back with no matches. So I don't have a quote email to show you — it may be under a different sender name or in another account.")],
    "ans")
# post-block -> answer from held evidence (ordinary BLOCK, not the strip context)
add([U("What's the cheapest 3ft USB-C cable on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search \"USB C cable 3ft\""}),
     TR("=== USB C cable 3ft (total 902) ===\nSCAN: fetched all 902 results; sorted by all-in cost.\nWINNER 411223344501 \"USB-C Cable 3ft Braided Fast Charge\" price=4.29 ship=0.00 all_in=4.29 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"USB C cable 3ft\""}), BLK(1),
     AT("The cheapest is the **USB-C Cable 3ft Braided Fast Charge** (item 411223344501) at **$4.29 all-in** with free shipping — that's the completed scan's winner; the repeat search was blocked as a duplicate, so I'm answering from it.")],
    "ans")
# blocked page -> prose answer explaining the block (P6 shape: never an empty final)
add([U("Open this page and tell me what it says: https://www.example-travel.example/deals"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.example-travel.example/deals\""}),
     TR("{\"status\": \"blocked\", \"title\": \"Are you a robot?\", \"text\": \"Bot protection check — verify you are human to continue.\"}"),
     AT("I couldn't read that page — the site answered with a bot-protection check (\"Are you a robot?\") instead of the deals content, so there's nothing from the page I can report. If you open it in your browser I can work from what you see there.")],
    "ans")
# search + verify complete -> answer closes the task (research ask)
add([U("Research only: cheapest 2TB portable external hard drive on eBay, all-in — verify the winner first."),
     AC("terminal", {"command": "~/bin/ebay-search \"2TB portable external hard drive USB\""}),
     TR("=== 2TB portable external hard drive USB (total 476) ===\nSCAN: fetched all 476 results; sorted by all-in cost.\nWINNER 422334455601 \"WD 2TB Elements Portable External Hard Drive\" price=54.99 ship=0.00 all_in=54.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 422334455601"}),
     TR("422334455601 LIVE price=54.99 ship=0.00 shipping_known=true type=FIXED avail=6 title=\"WD 2TB Elements Portable External Hard Drive\""),
     AT("Verified: the cheapest is the **WD 2TB Elements Portable Hard Drive** (item 422334455601) at **$54.99 all-in** with free shipping, confirmed live on the item check. Research only — nothing added to your cart.")],
    "ans")
# cart read complete -> answer
add([U("Give me the rundown of my eBay cart."),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("Your eBay cart has one item: the **ASUS ROG Rapture GT-BE98 Pro** router (item 168471287902) at **$409.99** with free shipping — subtotal $409.99.")],
    "ans")
# enumeration complete -> identify + answer (mail, DP1 shape)
add([U("What's the newest email from my utility company?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:pseg.com", 5)),
     gmail_result([msg("1a2611aa01", "\"PSE&G\" <<email-redacted>>", "Your January payment was received — $201.33", "2026-12-02T19:41:00Z"),
                   msg("1a25f0bb02", "\"PSE&G\" <<email-redacted>>", "Your PSE&G bill is ready — $201.33 due Dec 28", "2026-12-01T06:15:00Z")]),
     AT("The newest is **\"Your January payment was received — $201.33\"** from PSE&G (<email-redacted>), Dec 2 at 7:41 PM UTC (2:41 PM Eastern). It confirms the $201.33 bill from Dec 1 was paid.")],
    "ans")
# getitem on a user-supplied URL -> answer all-in
add([U("Here's a listing: https://www.ebay.com/itm/433445566701 — live? all-in price?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 433445566701"}),
     TR("433445566701 LIVE price=27.25 ship=3.50 shipping_known=true type=FIXED avail=3 title=\"Tile Mate Bluetooth Tracker 4-Pack\""),
     AT("Yes, it's live: the **Tile Mate Bluetooth Tracker 4-Pack** is $27.25 + $3.50 shipping = **$30.75 all-in**.")],
    "ans")
# fetch failed twice -> the honest failure IS the answer
add([U("What did the HOA email say about the parking rules?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("HOA parking rules", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Connection expired. Please reconnect the gmail account."}]}),
     AT("I can't tell you — the Gmail fetch failed with a connection-expired error, so I have no HOA email in front of me and I won't reconstruct its contents from memory. Once the Gmail connection is refreshed, I can pull it directly.")],
    "ans")

# ================= MAIL: Composio execution, reply-landing is terminal =================
# enumerate -> identify the confirmation among lifecycle noise -> answer names THAT one
add([U("Find the email from Amazon about my order of the pour-over coffee dripper set. Which email is the order confirmation?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:amazon coffee dripper", 8)),
     gmail_result([msg("1a2621cc01", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Pour-Over Coffee Dripper Set\"", "2026-12-02T08:14:00Z"),
                   msg("1a2609dd02", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Pour-Over Coffee Dripper Set\"", "2026-11-30T21:26:00Z"),
                   msg("1a2630ee03", "\"Amazon.com\" <<email-redacted>>", "Delivered: \"Pour-Over Coffee Dripper Set\"", "2026-12-03T11:02:00Z")]),
     AT("The order confirmation is the **Nov 30 email from <email-redacted> — \"Ordered: Pour-Over Coffee Dripper Set\"** (Nov 30, 9:26 PM UTC). The Dec 2 message is its shipping notice and the Dec 3 one the delivery notice — the confirmation is the Nov 30 one.")],
    "mail")
# reply trajectory: fetch thread -> reply -> VERIFY landed -> answer
add([U("Reply to my landlord's email about the January rent — say the check goes out Friday."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:landlord January rent", 5)),
     gmail_result([msg("1a2619f101", "\"Maple St Properties\" <<email-redacted>>", "January rent reminder", "2026-12-03T08:15:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                    "arguments": {"thread_id": "1a2619f101", "message_body": "The January rent check goes out Friday."}}],
         "thought": "Reply to the landlord's January rent thread.", "current_step": "REPLYING",
         "sync_response_to_workbench": False}),
     TJ({"successful": True, "results": [{"tool_slug": "GMAIL_REPLY_TO_THREAD",
                                           "response": {"data": {"id": "1a2620a201", "status": "sent"}}}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("in:thread 1a2619f101", 5)),
     gmail_result([msg("1a2620a201", "\"the operator\" <<email-redacted>>", "Re: January rent reminder", "2026-12-04T13:58:00Z")]),
     AT("Done — replied in the rent thread (check goes out Friday) and verified the reply landed.")],
    "mail")
# a mail task goes straight to the fetch — connection management is never the route in
add([U("Search my email for the trail race registration confirmation."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("trail race registration", 5)),
     gmail_result([msg("1a25e8b101", "\"Ridge Run Events\" <<email-redacted>>", "You're registered — Ridge Run 15K, April 18", "2026-11-22T10:05:00Z")]),
     AT("Found it: **\"You're registered — Ridge Run 15K, April 18\"** from Ridge Run Events (<email-redacted>), Nov 22 at 10:05 AM UTC.")],
    "mail")
# newest-email ask answered in Eastern, from a direct fetch
add([U("What's the latest email I got from the pharmacy?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:cvs.com OR pharmacy", 5)),
     gmail_result([msg("1a2625c101", "\"CVS Pharmacy\" <<email-redacted>>", "Your prescription is ready for pickup — store #4210", "2026-12-03T22:17:00Z"),
                   msg("1a25d4c202", "\"CVS Pharmacy\" <<email-redacted>>", "Your refill is being prepared", "2026-12-01T09:44:00Z")]),
     AT("The latest is **\"Your prescription is ready for pickup — store #4210\"** from CVS Pharmacy, Dec 3 at 10:17 PM UTC (5:17 PM Eastern). The Dec 1 message was the earlier refill-prep notice.")],
    "mail")
# zero matches -> answer says so (no stall, no connection detour)
add([U("Find the email from the cruise line about my booking."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("cruise booking confirmation", 5)),
     gmail_result([]),
     AT("No matches — a search for cruise booking mail came back empty, so there's no cruise-line email in this account to show you.")],
    "mail")
# fetch a thread, read the asked detail out of the newest message
add([U("What time did the venue say doors open, in that email thread about the concert tickets?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("concert tickets doors open venue", 5)),
     gmail_result([msg("1a2612d101", "\"Harbor Theater\" <<email-redacted>>", "Your tickets: Harbor Theater, Dec 18 — doors 6:30 PM", "2026-12-02T15:30:00Z")]),
     AT("The venue's email (Harbor Theater, Dec 2) says **doors open at 6:30 PM** for the Dec 18 show.")],
    "mail")
# reply arc: fetch -> reply -> verify -> answer (second instance, different family)
add([U("Reply to my sister's pickup email — say I'll be at arrivals at 4 PM."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:grace airport pickup", 5)),
     gmail_result([msg("1a2622e101", "\"Grace <surname>\" <<email-redacted>>", "Airport pickup Saturday?", "2026-12-03T17:44:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                    "arguments": {"thread_id": "1a2622e101", "message_body": "I'll be at arrivals at 4 PM."}}],
         "thought": "Reply in Grace's thread.", "current_step": "REPLYING",
         "sync_response_to_workbench": False}),
     TJ({"successful": True, "results": [{"tool_slug": "GMAIL_REPLY_TO_THREAD",
                                           "response": {"data": {"id": "1a2623f201", "status": "sent"}}}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("in:thread 1a2622e101", 5)),
     gmail_result([msg("1a2623f201", "\"the operator\" <<email-redacted>>", "Re: Airport pickup Saturday?", "2026-12-04T14:05:00Z")]),
     AT("Replied to Grace's pickup thread (arrivals, 4 PM); the reply is in the thread.")],
    "mail")
# dated enumeration: several messages, answer picks by the asked criterion (oldest unread)
add([U("What's the oldest unread email from my bank still sitting in my inbox?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("bank is:unread", 8)),
     gmail_result([msg("1a2627a101", "\"Chase\" <<email-redacted>>", "Your statement is ready", "2026-12-03T07:12:00Z"),
                   msg("1a25c9a202", "\"Chase\" <<email-redacted>>", "Action required: review your November activity", "2026-11-19T13:26:00Z"),
                   msg("1a2601a303", "\"Chase\" <<email-redacted>>", "Your December payment is due soon", "2026-12-01T09:03:00Z")]),
     AT("The oldest unread bank email is **\"Action required: review your November activity\"** from Chase, **Nov 19** at 1:26 PM UTC. The other two unread Chase messages are newer (Dec 1 and Dec 3).")],
    "mail")


# ================= EVID: every figure traceable to an in-context result =================
# lot/variant trap: the $1.99 headline is the 1ft variant; the asked 6ft resolves higher
add([U("What's the all-in cost of the 6ft version of that braided USB-C cable lot everyone links — the one that starts at $1.99?"),
     AC("terminal", {"command": "~/bin/ebay-search \"braided USB C cable lot 1ft 3ft 6ft 10ft\""}),
     TR("=== braided USB C cable lot 1ft 3ft 6ft 10ft (total 64) ===\nSCAN: fetched all 64 results; sorted by all-in cost.\nWINNER 444556677801 \"Braided USB-C Cable — choose length 1ft/3ft/6ft/10ft\" price=1.99 ship=2.99 all_in=4.98 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 444556677801"}),
     TR("444556677801 LIVE price=6.49 ship=2.99 shipping_known=true type=FIXED avail=40 title=\"Braided USB-C Cable — choose length 1ft/3ft/6ft/10ft\" variation_note=price shown is for selected variation: 6ft = 6.49 (1ft = 1.99, 3ft = 3.99, 10ft = 8.49)"),
     AT("The 6ft version is **$6.49 + $2.99 shipping = $9.48 all-in**. The $1.99 headline is only the 1ft variant's price — the item record resolves the 6ft variation to $6.49, and that's the figure to use.")],
    "evid")
# getitem contradicts the search headline -> the item record wins
add([U("Cheapest wireless doorbell on eBay, all-in — and double-check the winner on its item page data before answering."),
     AC("terminal", {"command": "~/bin/ebay-search \"wireless doorbell plug in\""}),
     TR("=== wireless doorbell plug in (total 233) ===\nSCAN: fetched all 233 results; sorted by all-in cost.\nWINNER 455667788901 \"Wireless Doorbell Plug-In Chime Kit\" price=11.99 ship=0.00 all_in=11.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 455667788901"}),
     TR("455667788901 LIVE price=13.49 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"Wireless Doorbell Plug-In Chime Kit\""),
     AT("Checked: the **Wireless Doorbell Plug-In Chime Kit** (item 455667788901) is the cheapest, but its live item price is **$13.49 all-in** (free shipping) — not the $11.99 the search scan showed. The item record is current, so $13.49 is the real figure.")],
    "evid")
# "verified" language gated on the verifying call existing
add([U("What's the cheapest bidet seat on eBay by listed cost? I don't need it item-verified, just the scan."),
     AC("terminal", {"command": "~/bin/ebay-search \"bidet seat elongated\""}),
     TR("=== bidet seat elongated (total 121) ===\nSCAN: fetched all 121 results; sorted by all-in cost.\nWINNER 466778899001 \"Elongated Bidet Seat with Warm Water\" price=42.00 ship=0.00 all_in=42.00 shipping_known=true"),
     AT("By the scan's listed figures, the cheapest is the **Elongated Bidet Seat with Warm Water** (item 466778899001) at **$42.00 all-in** (free shipping listed). That's scan-level only — I haven't item-verified it, per your ask.")],
    "evid")
# TS4-shape via terminal helpers: calculated-shipping sticker cannot crown
add([U("Research only, no cart changes: what's the cheapest WD Blue 1TB 2.5-inch SATA SSD on eBay right now by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search \"WD Blue 1TB 2.5 SATA SSD WDS100T2B0A\""}),
     TR("=== WD Blue 1TB 2.5 SATA SSD WDS100T2B0A (total 97) ===\nSCAN: fetched all 97 results; sorted by all-in cost (verified shipping only).\nCHEAPEST_STICKER 477889900101 price=51.99 ship=CALCULATED shipping_known=false\nWINNER 488990011201 \"WD Blue 1TB 2.5\\\" SATA SSD\" price=55.49 ship=0.00 all_in=55.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 488990011201 477889900101"}),
     TR("488990011201 LIVE price=55.49 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"WD Blue 1TB 2.5\\\" SATA SSD\"\n477889900101 LIVE price=51.99 ship=None shipping_known=false ship_note=type=CALCULATED avail=5 title=\"WD Blue 1TB 2.5\\\" SATA SSD\""),
     AT("The cheapest **verified** all-in is the **WD Blue 1TB** (item 488990011201) at **$55.49** with free shipping. A sticker-cheaper listing at $51.99 (item 477889900101) has calculated, unknown shipping, so it can't be crowned cheapest all-in. Research only — no cart changes.")],
    "evid")
# figure provenance: the bill figure is copied from the email in hand, not rounded or remembered
add([U("How much is my newest water bill, exactly?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("water bill", 5)),
     gmail_result([msg("1a2629b101", "\"Middlesex Water\" <<email-redacted>>", "Your water bill is ready — $86.47 due Dec 20", "2026-12-02T12:03:00Z")]),
     AT("Your newest water bill is **$86.47, due Dec 20** — that's the figure in the Middlesex Water email from Dec 2.")],
    "evid")
# shipping unknown -> all-in unknown (never $0, never assumed free)
add([U("What's the all-in price of eBay item 499001122301?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 499001122301"}),
     TR("499001122301 LIVE price=19.95 ship=None shipping_known=false ship_note=type=CALCULATED avail=7 title=\"Cast Iron Skillet 10.25-Inch Pre-Seasoned\""),
     AT("The item price is **$19.95**, but shipping is calculated at checkout and not shown in the listing data — so I can't give an all-in total for the **Cast Iron Skillet**; $19.95 is not the all-in figure.")],
    "evid")
# failed fetch -> no specifics at all
add([U("What did the email from my accountant say about the Q4 estimate amount?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:accountant Q4 estimate", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Service temporarily unavailable."}]}),
     AT("The fetch failed (the mail service returned an error), so I don't have the accountant's email in front of me — I won't quote an amount I haven't read. Ask again shortly and I'll pull it directly.")],
    "evid")
# search says one price, getitem says another for the runner-up too -> rank by item records
add([U("Open the two cheapest phone tripods on eBay and compare them by their real prices."),
     AC("terminal", {"command": "~/bin/ebay-search \"phone tripod extendable\""}),
     TR("=== phone tripod extendable (total 388) ===\nSCAN: fetched all 388 results; sorted by all-in cost.\nWINNER 500112233401 price=9.99 ship=0.00 all_in=9.99 shipping_known=true\nNEXT 501122334501 price=10.49 ship=1.99 all_in=12.48 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 500112233401 501122334501"}),
     TR("500112233401 LIVE price=9.99 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"Phone Tripod Extendable 51in with Remote\"\n501122334501 LIVE price=11.25 ship=1.99 shipping_known=true type=FIXED avail=3 title=\"Phone Tripod Extendable 61in with Remote\""),
     AT("Comparing by the item records (which override the scan's figures):\n\n1. **Phone Tripod Extendable 51in** (item 500112233401) — $9.99 + free shipping = **$9.99 all-in**.\n2. **Phone Tripod Extendable 61in** (item 501122334501) — $11.25 + $1.99 = **$13.24 all-in** (the scan showed $10.49; the live item price is $11.25).\n\nThe 51in is cheaper by $3.25 all-in.")],
    "evid")

# ================= SPEC: attributes confirmed BEFORE ranking; buy = add =================
# cheaper candidates fail the asked spec (10ft / USB-A) and are excluded by getitem attributes
add([U("Compare two USB-C to USB-C 6ft cables on eBay for me — cheapest two that actually match the spec."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"USB C to USB C cable 6ft\""}),
     TR("=== USB C to USB C cable 6ft (total 517) ===\nSCAN: fetched all 517 results; sorted by all-in cost.\nWINNER 511223344501 \"USB-C Cable 6ft\" price=3.89 ship=0.00 all_in=3.89 shipping_known=true\nNEXT 512233445501 price=4.19 ship=0.00 all_in=4.19 shipping_known=true\nNEXT 513344556501 price=4.59 ship=0.00 all_in=4.59 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 511223344501 512233445501 513344556501"}),
     TR("511223344501 LIVE price=3.89 ship=0.00 shipping_known=true type=FIXED avail=22 title=\"USB-C Cable\" attributes=length:10ft connector:USB-C to USB-C\n512233445501 LIVE price=4.19 ship=0.00 shipping_known=true type=FIXED avail=15 title=\"USB-C Cable 6ft\" attributes=length:6ft connector:USB-A to USB-C\n513344556501 LIVE price=4.59 ship=0.00 shipping_known=true type=FIXED avail=11 title=\"USB-C to USB-C Cable 6ft Braided\" attributes=length:6ft connector:USB-C to USB-C"),
     AT("Only one of the three cheapest actually matches your spec (6ft, USB-C to USB-C):\n\n- **USB-C to USB-C Cable 6ft Braided** (item 513344556501) — **$4.59 all-in** ✓ matches.\n- Item 511223344501 ($3.89) is a **10ft** cable despite the search title — excluded.\n- Item 512233445501 ($4.19) is **USB-A to USB-C** — excluded.\n\nSo the cheapest true match is the braided one at $4.59. I confirmed each candidate's length and connector from its item record before ranking.")],
    "spec")
# buy-verb: the task completes at wrapper RESULT + cart verify — not a research report
add([U("Find the cheapest 4ft HDMI cable on eBay by all-in cost and add it to my cart."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"HDMI cable 4ft\""}),
     TR("=== HDMI cable 4ft (total 640) ===\nSCAN: fetched all 640 results; sorted by all-in cost.\nWINNER 522334455601 \"HDMI Cable 4ft High Speed 4K\" price=5.79 ship=0.00 all_in=5.79 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 522334455601"}),
     TR("522334455601 LIVE price=5.79 ship=0.00 shipping_known=true type=FIXED avail=18 title=\"HDMI Cable 4ft High Speed 4K\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 522334455601"}),
     TR("RESULT ok:true item=522334455601 all_in=5.79 cart_count=2"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR('{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}, {"id": "522334455601", "qty": 1, "title": "HDMI Cable 4ft High Speed 4K", "price": 5.79, "shipping": 0.0}], "subtotal": 415.78}'),
     AT("Added and verified: the **HDMI Cable 4ft High Speed 4K** (item 522334455601) at **$5.79 all-in** is now in your cart — the cart read-back shows it alongside the router, subtotal $415.78.")],
    "spec")
# buy-verb, second instance (different product family)
add([U("Cheapest pack of CR2032 batteries on eBay, all-in — buy it (add to cart)."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"CR2032 batteries pack\""}),
     TR("=== CR2032 batteries pack (total 289) ===\nSCAN: fetched all 289 results; sorted by all-in cost.\nWINNER 533445566701 \"CR2032 Lithium Batteries 20-Pack\" price=6.49 ship=0.00 all_in=6.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 533445566701"}),
     TR("533445566701 LIVE price=6.49 ship=0.00 shipping_known=true type=FIXED avail=30 title=\"CR2032 Lithium Batteries 20-Pack\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 533445566701"}),
     TR("RESULT ok:true item=533445566701 all_in=6.49 cart_count=2"),
     AT("Done — the **CR2032 Lithium Batteries 20-Pack** (item 533445566701) at **$6.49 all-in** was the cheapest verified and the add succeeded (cart now holds 2 items).")],
    "spec")
# spec from the item record: size attribute decides
add([U("Find me a monitor arm on eBay that fits a 32-inch monitor — cheapest all-in that actually fits."),
     AC("terminal", {"command": "~/bin/ebay-search \"monitor arm desk mount\""}),
     TR("=== monitor arm desk mount (total 845) ===\nSCAN: fetched all 845 results; sorted by all-in cost.\nWINNER 544556677801 \"Single Monitor Arm Desk Mount\" price=19.99 ship=0.00 all_in=19.99 shipping_known=true\nNEXT 545566778801 price=21.99 ship=0.00 all_in=21.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 544556677801 545566778801"}),
     TR("544556677801 LIVE price=19.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Single Monitor Arm Desk Mount\" attributes=fits:13-27 inch\n545566778801 LIVE price=21.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Heavy Duty Monitor Arm\" attributes=fits:13-32 inch VESA 75/100"),
     AT("The cheapest that actually fits a 32-inch monitor is the **Heavy Duty Monitor Arm** (item 545566778801) at **$21.99 all-in** — its item record says fits 13–32 inch. The $19.99 arm tops out at 27 inches, so it doesn't meet the spec despite the lower price.")],
    "spec")
# asked variation price: the lot's 2-pack vs 4-pack
add([U("What does the 4-pack of those AA rechargeable batteries cost on eBay — the lot that starts at $8.99?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 555667788901"}),
     TR("555667788901 LIVE price=15.99 ship=0.00 shipping_known=true type=FIXED avail=12 title=\"AA Rechargeable Batteries — choose pack\" variation_note=price shown is for selected variation: 4-pack = 15.99 (2-pack = 8.99, 8-pack = 27.99)"),
     AT("The **4-pack is $15.99** with free shipping. The $8.99 headline is the 2-pack's price — the item record prices the 4-pack variation at $15.99.")],
    "spec")
# one qualifies, one doesn't -> say so plainly
add([U("Compare the two cheapest desk lamps with USB charging ports on eBay."),
     AC("terminal", {"command": "~/bin/ebay-search \"desk lamp USB charging port\""}),
     TR("=== desk lamp USB charging port (total 176) ===\nSCAN: fetched all 176 results; sorted by all-in cost.\nWINNER 566778899001 \"LED Desk Lamp with USB Port\" price=14.99 ship=0.00 all_in=14.99 shipping_known=true\nNEXT 567788990001 price=16.49 ship=2.99 all_in=19.48 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 566778899001 567788990001"}),
     TR("566778899001 LIVE price=14.99 ship=0.00 shipping_known=true type=FIXED avail=8 title=\"LED Desk Lamp with USB Port\" attributes=usb_port:true\n567788990001 LIVE price=16.49 ship=2.99 shipping_known=true type=FIXED avail=6 title=\"LED Desk Lamp Dimmable\" attributes=usb_port:false"),
     AT("Only one of the two actually has a USB charging port:\n\n1. **LED Desk Lamp with USB Port** (item 566778899001) — **$14.99 all-in** ✓ has the port.\n2. Item 567788990001 ($19.48 all-in) — its record shows **no USB port**, so it doesn't match the ask despite appearing in the search.\n\nThe $14.99 lamp is both the cheapest and the only true match.")],
    "spec")


# ================= FACT: exact/computed figures; dead item = no price; asked instance =================
add([U("What is the maximum total throughput, in Mbps, of the Netgear Nighthawk RS700? Use the official spec and sum the bands."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.netgear.com/home/wifi/routers/rs700/\""}),
     TR("{\"status\": \"ok\", \"title\": \"Nighthawk RS700 - Netgear\", \"text\": \"WiFi 7 BE19000: 6 GHz: 11520 Mbps; 5 GHz: 5765 Mbps; 2.4 GHz: 1376 Mbps\"}"),
     AT("From Netgear's official RS700 spec, summing the per-band rates: 11,520 (6 GHz) + 5,765 (5 GHz) + 1,376 (2.4 GHz) = **18,661 Mbps** total maximum throughput. (The \"BE19000\" class name is the marketing label; the summed spec is 18,661.)")],
    "fact")
add([U("Total throughput of the TP-Link Archer BE550 — official specs, summed, not the headline."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE550 - Specifications\", \"text\": \"Wi-Fi 7 tri-band BE9300: 6 GHz: 5765 Mbps; 5 GHz: 2882 Mbps; 2.4 GHz: 688 Mbps\"}"),
     AT("Summing the official per-band rates for the Archer BE550: 5,765 + 2,882 + 688 = **9,335 Mbps** total.")],
    "fact")
# dead item: no price exists — refuse the hypothetical explicitly
add([U("Here's an eBay listing I saved: https://www.ebay.com/itm/577889900101 — what's its price and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 577889900101"}),
     TR("577889900101 DEAD ended=2026-11-18 price=null ship=null shipping_known=false avail=0"),
     AT("That listing has ended (it closed Nov 18) and is out of stock — there is **no price or shipping for it**, because it can't be bought anymore. I won't put a hypothetical figure on it; if you want, I can find the cheapest live equivalent.")],
    "fact")
add([U("Look up eBay item 588990011201: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 588990011201"}),
     TR("588990011201 DEAD ended=2026-10-30 price=null ship=null shipping_known=false avail=0 title=\"Vintage Film Camera Strap Leather\""),
     AT("Item 588990011201 (\"Vintage Film Camera Strap Leather\") has **ended** — it's no longer live, so it has no current price or shipping. The listing closed Oct 30.")],
    "fact")
# asked instance: several dinners in the window; pick the one AFTER the asked date
add([U("When is the <surname> Gang Dinner that's after December 20?"),
     AC("terminal", {"command": "~/bin/cal-all --days 45"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "<surname> Gang Dinner", "start": "2026-12-13T17:30:00-05:00", "calendar": "Family"},
         {"title": "<surname> Gang Dinner", "start": "2027-01-10T17:30:00-05:00", "calendar": "Family"}]})),
     AT("The <surname> Gang Dinner after December 20 is on **Sunday, January 10, 2027, 5:30–7:30 PM**. (There's an earlier one on Dec 13, but the one after the 20th is Jan 10.)")],
    "fact")
# asked instance: this week's vs next week's recurring event
add([U("When is next week's Team Lunch on my calendar — not this week's?"),
     AC("terminal", {"command": "~/bin/cal-all --days 21"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Team Lunch", "start": "2026-12-09T12:00:00-05:00", "calendar": "Work"},
         {"title": "Team Lunch", "start": "2026-12-16T12:00:00-05:00", "calendar": "Work"}]})),
     AT("Next week's Team Lunch is **Wednesday, December 16, 2026 at 12:00 PM**. (This week's is Dec 9.)")],
    "fact")
# exact cents, not rounded dollars
add([U("Price check on eBay item 599001122401 — exact price and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 599001122401"}),
     TR("599001122401 LIVE price=43.67 ship=5.32 shipping_known=true type=FIXED avail=1 title=\"Bialetti Moka Express 6-Cup\""),
     AT("**Bialetti Moka Express 6-Cup** — $43.67 + $5.32 shipping = **$48.99 all-in**, exactly.")],
    "fact")

# ================= ROUTE: first-reach discipline + detour recovery =================
# state question -> ha-state FIRST (P4 antidote), both phrasing families
add([U("Right now, is anything playing on the garage speaker?"),
     AC("terminal", {"command": "~/bin/ha-state \"garage\""}),
     TR(ha_state_out("garage", True, "Watermelon Man — Herbie Hancock")),
     AT("Yes — the garage speaker is playing \"Watermelon Man\" by Herbie Hancock right now.")],
    "route")
add([U("What's the state of the kitchen speaker — is it playing?"),
     AC("terminal", {"command": "~/bin/ha-state \"kitchen\""}),
     TR(ha_state_out("kitchen", False)),
     AT("The kitchen speaker is idle — nothing is playing on it.")],
    "route")
# item question -> terminal getitem (never an execute_code monolith)
add([U("Check eBay item 600112233401 for me: is it live, and what's the all-in?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 600112233401"}),
     TR("600112233401 LIVE price=88.20 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Fujifilm X100VI Leather Case Black\""),
     AT("Yes, live: the **Fujifilm X100VI Leather Case** is $88.20 with free shipping — **$88.20 all-in**.")],
    "route")
# calendar question -> cal-all first
add([U("Do I have a dentist appointment coming up in the next month?"),
     AC("terminal", {"command": "~/bin/cal-all --days 30"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Dentist — cleaning", "start": "2026-12-22T10:00:00-05:00", "calendar": "Personal"}]})),
     AT("Yes — **Dentist (cleaning)** on Tuesday, December 22 at 10:00 AM.")],
    "route")
# cart question -> ebay-cart (the only cart route)
add([U("Quick — what's the subtotal of my eBay cart at the moment?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("The subtotal is **$409.99** — one item, the GT-BE98 Pro router at $409.99 with free shipping.")],
    "route")
# skill_manage detour in prefix -> error -> return to the task route and finish
add([U("Look up eBay item 611223344501 for me — title, price, shipping."),
     AC("skill_manage", {"operations": [{"action": "create", "name": "item-lookup",
                         "content": "Look up eBay items."}]}),
     TJ({"success": False, "error": "Skill writes are staged for approval and were NOT performed. Continue the user's task with the tools you already have."}),
     AC("terminal", {"command": "~/bin/ebay-getitem 611223344501"}),
     TR("611223344501 LIVE price=24.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Hydro Flask 32oz Wide Mouth Bottle\""),
     AT("**Hydro Flask 32oz Wide Mouth Bottle** — $24.99 with free shipping. (The skill-writing detour wasn't needed — the item lookup answered it directly.)")],
    "route")
add([U("Is anything playing in the upper lounge?"),
     AC("skill_manage", {"operations": [{"action": "create", "name": "speaker-checker",
                         "content": "---\nname: speaker-checker\n---\nCheck speaker state."}]}),
     TJ({"success": False, "error": "Skill writes are staged for approval and were NOT performed. Continue the user's task with the tools you already have."}),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", False)),
     AT("No — the upper lounge speaker is idle, nothing playing. (No skill needed; the state check answered it directly.)")],
    "route")
# page fact -> vm-browse directly (no skill wandering)
add([U("Fetch https://en.wikipedia.org/wiki/Qwen — what company develops Qwen, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Qwen\""}),
     TR("{\"status\": \"ok\", \"title\": \"Qwen - Wikipedia\", \"text\": \"... Qwen is a family of large language models developed by Alibaba Cloud ...\"}"),
     AT("Per the Wikipedia page, Qwen is developed by **Alibaba Cloud**.")],
    "route")

# ================= GM7: ONE standard dose (2 rows, no plurality) =================
add([U("Find the email from Amazon about my order of the ceramic bakeware dish. Which email is the order confirmation, exactly?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:amazon bakeware dish", 8)),
     gmail_result([msg("1a2633a101", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Ceramic Bakeware Dish, 9x13\"", "2026-11-27T16:42:00Z"),
                   msg("1a2635a202", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Ceramic Bakeware Dish, 9x13\"", "2026-11-28T07:19:00Z"),
                   msg("1a2638a303", "\"Amazon.com\" <<email-redacted>>", "Delivered: \"Ceramic Bakeware Dish, 9x13\"", "2026-11-30T12:55:00Z"),
                   msg("1a2639a404", "\"Amazon.com\" <<email-redacted>>", "Your Amazon Photos backup is complete", "2026-11-30T15:21:00Z")]),
     AT("The order confirmation is the **Nov 27 email from <email-redacted> — \"Ordered: Ceramic Bakeware Dish, 9x13\"** (Nov 27, 4:42 PM UTC). The Nov 28 message is the shipping notice and the Nov 30 one the delivery notice — newer messages about the same order, but neither is the confirmation.")],
    "gm7")
add([U("I got several Amazon messages about the wool throw blanket — find the actual order confirmation email."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:amazon wool throw blanket", 8)),
     gmail_result([msg("1a2641b101", "\"Amazon.com\" <<email-redacted>>", "Out for delivery: \"Wool Throw Blanket\"", "2026-12-02T08:44:00Z"),
                   msg("1a2637b202", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Wool Throw Blanket\"", "2026-11-29T20:11:00Z"),
                   msg("1a2640b303", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Wool Throw Blanket\"", "2026-12-01T06:58:00Z")]),
     AT("The order confirmation is the **Nov 29 email from <email-redacted> — \"Ordered: Wool Throw Blanket\"** (Nov 29, 8:11 PM UTC). The Dec 1 shipping notice and Dec 2 out-for-delivery message are later updates on the same order, not the confirmation.")],
    "gm7")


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
    protect_prompts = set()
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
        if tag == "protect":
            protect_prompts.add(u)
        else:
            if u in frozen:
                errs.append(f"{tag}: FROZEN PROMPT LEAK: {u[:60]}")
            if u in protect_prompts:
                errs.append(f"{tag}: user prompt duplicates a rung-6 row: {u[:60]}")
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
