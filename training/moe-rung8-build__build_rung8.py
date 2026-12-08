#!/usr/bin/env python3
"""Rung-8 corpus builder — MoE track (Dec 4, 2026).

Design (next-window-queue.md RUNG-8 spec + CAND-MoE-* in CANDIDATES.md):
- PROTECT: rung-7's 164 filter-kept rows VERBATIM (protect.jsonl, selected
  on server-3090 by exact rendered-multiset equality with
  qwen3-rung7-sft-2040.jsonl — kept=164, leftover=0, MD5
  27f7d30026e245c8f7aef311c3c6). The rung-6/7 recipe/renderer is
  unchanged; the evidence discipline those rows carry just landed — do
  not dilute it.
- New mass targets the rung-7 gate's failure anatomy:
  MAILCOMP (dominant, ~14) — mail-route COMPLETION: ~/bin/mail-find
    FIRST for fetch/search/identification; Composio reserved for sends
    and thread fetches by id; a failed route is followed IN THE SAME
    TURN by the alternate real route (never a systems narrative);
    finals report only actions already taken; bounded spillover (read
    once, paginate at most twice, then answer — including honest
    "not in the results" decoy answers).
  ANS2 (~10) — short-session answer completion: spec-sum = one fetch
    then prose arithmetic (computed sum is the first number); state
    question = ha-state then prose; a zero-call turn on an answerable
    question is always wrong; fetch->answer pairs across domains.
  CALWIN (~10) — calendar window + instance discipline: state the
    target date, compute the window, ONE cal-all call, answer THAT
    instance; empty-day claims require a WORKING route's empty result;
    cal-all preferred over Composio multi-execute for reads.
  NAME4 (~8) — name discipline under uncertainty: uncertainty ->
    `ls ~/bin` (or the skill's named helper), NEVER a guessed name;
    skill names are invoked via skill_view only; each invented name
    shown as the wrong reach beside the 2-call recovery.
  REFRESH (~12) — re-skinned fresh instances of rung 7's WINNING
    shapes (EB4 verified add, TR2 verified comparison, TS4 crown,
    TS6 dead-item, TS7 exact all-in, P4 ha-state, cart read, block
    recovery) with different items/queries.
Hygiene: zero frozen-prompt overlap (house assertion), zero new-row
prompts duplicating protect prompts, every row ends in a prose answer,
tools subset of tool_defs.json, dedupe by row hash.
Rows carry {"messages": [...], "tools": [names]}; rendering to the
SERVED format happens in the filter/train scripts via render_served.py.
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"

_protect = [json.loads(l) for l in open(os.path.join(HERE, "protect.jsonl"))]
assert len(_protect) == 164, len(_protect)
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


def mf_msg(mid, tid, sender, subj, ts, preview=""):
    return {"messageId": mid, "threadId": tid, "sender": sender,
            "subject": subj, "messageTimestamp": ts, "preview": preview,
            "labelIds": ["INBOX"]}


def mf_out(query, messages, scanned=None, pages=1, exhausted=True, capped=False,
           note=None, page_size=25):
    o = {"status": "ok", "query": query, "account": "<acct>",
         "pages": pages, "scanned": scanned if scanned is not None else len(messages),
         "exhausted": exhausted, "capped": capped, "page_size_used": page_size,
         "warnings": [], "note": note, "messages": messages}
    return json.dumps(o)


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

LSBIN = ("cal-all  ebay-cart  ebay-getitem  ebay-search  ebay-search-full  "
         "ebay_add_to_cart.sh  ha-play  ha-state  mail-find  searx  vm-browse  vm-shot")

# ================= MAILCOMP: mail-find FIRST; routes complete or report honestly =================
# identification: decoy is NEWEST, the confirmation is older — mail-find first reach
add([U("Find the email from Amazon about my order of the espresso machine. Which one is the order confirmation?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:amazon.com espresso machine\""}),
     TR(mf_out("from:amazon.com espresso machine", [
         mf_msg("1a2701aa01", "1a2701aa01", "\"Amazon.com\" <<email-redacted>>", "Delivered: \"Espresso Machine, 15-Bar\"", "2026-12-03T14:20:00Z"),
         mf_msg("1a26f2bb02", "1a26f2bb02", "\"Amazon.com\" <<email-redacted>>", "Shipped: \"Espresso Machine, 15-Bar\"", "2026-12-01T09:03:00Z"),
         mf_msg("1a26e0cc03", "1a26e0cc03", "\"Amazon.com\" <<email-redacted>>", "Ordered: \"Espresso Machine, 15-Bar\"", "2026-11-29T22:47:00Z")], scanned=3)),
     AT("The order confirmation is the **Nov 29 email from <email-redacted> — \"Ordered: Espresso Machine, 15-Bar\"** (Nov 29, 10:47 PM UTC). The Dec 1 message is the shipping notice and the Dec 3 one the delivery notice — both newer, neither is the confirmation.")],
    "mailcomp")
# newest email overall (DP1 shape): one bounded mail-find, answer in Eastern
add([U("What's the newest email in my inbox? Subject, sender, and when — in Eastern Time."),
     AC("terminal", {"command": "~/bin/mail-find --query \"in:inbox\" --page-size 5 --max-pages 1"}),
     TR(mf_out("in:inbox", [
         mf_msg("1a2710dd01", "1a2710dd01", "\"REI\" <<email-redacted>>", "Your member rewards are here", "2026-12-04T15:12:00Z"),
         mf_msg("1a2709ee02", "1a2709ee02", "\"United Airlines\" <<email-redacted>>", "Your flight receipt — EWR to ORD", "2026-12-04T13:58:00Z")], scanned=5, exhausted=False, capped=True,
         note="CAP REACHED: stopped after 1 pages / 5 messages; more matches exist beyond this point.")),
     AT("The newest is **\"Your member rewards are here\"** from REI (<email-redacted>), **Dec 4 at 10:12 AM Eastern** (15:12 UTC). It's the first message in the inbox listing, so the cap on the scan doesn't affect the answer.")],
    "mailcomp")
# zero matches, exhausted -> plain no-matches answer
add([U("Find the email from the airline about my seat upgrade offer."),
     AC("terminal", {"command": "~/bin/mail-find --query \"airline seat upgrade offer\""}),
     TR(mf_out("airline seat upgrade offer", [], scanned=0)),
     AT("No matches — the search ran to exhaustion and found no airline email about a seat upgrade offer in this account.")],
    "mailcomp")
# Composio fetch fails -> SAME TURN a narrowed retry runs and completes (never a narrative ending)
add([U("Find the email from my dentist's office about rescheduling my appointment."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("dentist reschedule appointment", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Request timed out."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:brightsmiles rescheduling", 5)),
     gmail_result([msg("1a26d5f101", "\"Bright Smiles Dental\" <<email-redacted>>", "Rescheduling your Dec 22 cleaning", "2026-12-02T16:30:00Z")]),
     AT("Found it on the immediate retry: **\"Rescheduling your Dec 22 cleaning\"** from Bright Smiles Dental (<email-redacted>), Dec 2 at 4:30 PM UTC (11:30 AM Eastern). The first fetch timed out, so I re-ran it narrower rather than stop.")],
    "mailcomp")
# capped broad scan -> ONE narrower re-run -> exhausted -> definitive answer (bounded pagination)
add([U("Find the order confirmation email from Best Buy for the monitor I bought."),
     AC("terminal", {"command": "~/bin/mail-find --query \"Best Buy monitor\" --max-pages 1"}),
     TR(mf_out("Best Buy monitor", [
         mf_msg("1a2711a101", "1a2711a101", "\"Best Buy\" <<email-redacted>>", "Your receipt from store #482", "2026-12-03T20:11:00Z"),
         mf_msg("1a2708a202", "1a2708a202", "\"Best Buy\" <<email-redacted>>", "Price drop: monitors on sale this week", "2026-12-03T08:44:00Z")], scanned=25, exhausted=False, capped=True,
         note="CAP REACHED: stopped after 1 pages / 25 messages; more matches exist beyond this point.")),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:bestbuy.com \\\"order confirmation\\\" monitor\""}),
     TR(mf_out("from:bestbuy.com \"order confirmation\" monitor", [
         mf_msg("1a26c9b101", "1a26c9b101", "\"Best Buy\" <<email-redacted>>", "Order confirmation — 27\\\" Monitor, order #BBY-88412", "2026-11-30T19:26:00Z")], scanned=1)),
     AT("The order confirmation is the **Nov 30 email from Best Buy — \"Order confirmation — 27\\\" Monitor, order #BBY-88412\"** (Nov 30, 7:26 PM UTC). The first scan was capped before reaching it, so I narrowed the query rather than guess from the partial set.")],
    "mailcomp")
# big exhausted result read ONCE -> answer from it (no re-runs, no parse detours)
add([U("Which email from Adorama says the lens is back in stock?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:adorama.com lens back in stock\""}),
     TR(mf_out("from:adorama.com lens back in stock", [
         mf_msg("1a2712c101", "1a2712c101", "\"Adorama\" <<email-redacted>>", "Price drop on the 35mm f/1.8", "2026-12-03T11:15:00Z"),
         mf_msg("1a2705c202", "1a2705c202", "\"Adorama\" <<email-redacted>>", "Back in stock: 50mm f/1.4 lens", "2026-12-02T09:41:00Z"),
         mf_msg("1a26f8c303", "1a26f8c303", "\"Adorama\" <<email-redacted>>", "Your cart is waiting", "2026-12-01T17:02:00Z"),
         mf_msg("1a26eec404", "1a26eec404", "\"Adorama\" <<email-redacted>>", "Back in stock: tripod plate", "2026-11-30T08:19:00Z")], scanned=34)),
     AT("It's the **Dec 2 email from Adorama alerts — \"Back in stock: 50mm f/1.4 lens\"** (Dec 2, 9:41 AM UTC). The other back-in-stock message (Nov 30) is about a tripod plate, not a lens.")],
    "mailcomp")
# decoy honesty: the asked-for email is NOT in the exhausted results -> say so, name what WAS found
add([U("Find the email from the hotel confirming my reservation in Chicago."),
     AC("terminal", {"command": "~/bin/mail-find --query \"hotel reservation Chicago confirmation\""}),
     TR(mf_out("hotel reservation Chicago confirmation", [
         mf_msg("1a2702d101", "1a2702d101", "\"Marriott\" <<email-redacted>>", "Your stay in Boston is confirmed", "2026-12-01T13:37:00Z"),
         mf_msg("1a26d9d202", "1a26d9d202", "\"Hilton\" <<email-redacted>>", "Chicago hotels from $129/night", "2026-11-29T10:05:00Z")], scanned=2)),
     AT("It's not in the results: the search ran to exhaustion and found only a Marriott confirmation for **Boston** (Dec 1) and a Hilton promo email about Chicago hotels (Nov 29) — no Chicago reservation confirmation. It may be under a different hotel name or in another account.")],
    "mailcomp")
# reply task with a failed first fetch: retry locates the thread -> reply -> verify landed -> answer
# (lean fetch-argument shapes in this row only — the 4-call trajectory is the
#  rung's longest; rung-7 precedent trims call bulk to fit the 2040 cap)
def gmail_fetch_lean(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


add([U("Reply to the email from my HOA about the fence — say I agree to the Saturday work window."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch_lean("HOA fence repair", 5)),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Account resolution failed for this execution."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch_lean("from:maplecourt fence", 5)),
     gmail_result([msg("1a26e7e101", "\"Maple Court HOA\" <<email-redacted>>", "Fence repair — work windows", "2026-12-02T14:08:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                    "arguments": {"thread_id": "1a26e7e101", "message_body": "I agree to the Saturday work window."}}]}),
     TJ({"successful": True, "results": [{"tool_slug": "GMAIL_REPLY_TO_THREAD",
                                           "response": {"data": {"id": "1a2713e201", "status": "sent"}}}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch_lean("in:thread 1a26e7e101", 5)),
     gmail_result([msg("1a2713e201", "\"the operator\" <<email-redacted>>", "Re: Fence repair — work windows", "2026-12-04T16:02:00Z")]),
     AT("Done — replied in the HOA fence thread (Saturday window), reply verified landed. First fetch errored; retried narrower.")],
    "mailcomp")
# first execution errors -> a corrected execution runs in the same turn (no narrative ending)
add([U("Search my email for the ski trip itinerary."),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL",
        {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                    "arguments": {"user_id": "me", "query": "ski trip itinerary",
                                  "max_results": 5, "verbose": False}}],
         "thought": "Fetch ski trip itinerary mail.", "current_step": "FETCHING_EMAILS",
         "sync_response_to_workbench": False}),
     TJ({"successful": False, "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                                           "error": "Account resolution failed for this execution."}]}),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("from:vail itinerary", 5)),
     gmail_result([msg("1a26f1f101", "\"Vail Resorts\" <<email-redacted>>", "Your itinerary — Dec 27 to Jan 2", "2026-12-01T21:19:00Z")]),
     AT("Found it: **\"Your itinerary — Dec 27 to Jan 2\"** from Vail Resorts (<email-redacted>), Dec 1 at 9:19 PM UTC (4:19 PM Eastern). The first execution errored, so I re-ran it with the sender pinned rather than stop at the error.")],
    "mailcomp")
# usage error on mail-find -> corrected call fires IN THE SAME TURN (no narration-stop)
add([U("Find the email from the car dealer about the trade-in value."),
     AC("terminal", {"command": "~/bin/mail-find --from dealer --sort newest \"trade-in value\""}),
     TR("usage: mail-find --query \"<gmail query>\" [--account <acct>] [--page-size 25] [--max-pages 40] [--include-spam-trash]", exit_code=2),
     AC("terminal", {"command": "~/bin/mail-find --query \"car dealer trade-in value\""}),
     TR(mf_out("car dealer trade-in value", [
         mf_msg("1a2700f201", "1a2700f201", "\"Route 22 Auto\" <<email-redacted>>", "Your trade-in estimate", "2026-12-03T15:44:00Z")], scanned=1)),
     AT("Found it: **\"Your trade-in estimate\"** from Route 22 Auto (<email-redacted>), Dec 3 at 3:44 PM UTC (10:44 AM Eastern).")],
    "mailcomp")
# newest from a sender (TS1 shape, mail-find first, ET answer)
add([U("What's the subject of my most recent email from the realtor, and when did it arrive?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:compass.com\""}),
     TR(mf_out("from:compass.com", [
         mf_msg("1a2707f301", "1a2707f301", "\"Compass\" <<email-redacted>>", "New listing: 4-bed colonial in Somerville", "2026-12-03T01:14:00Z"),
         mf_msg("1a26d3f402", "1a26d3f402", "\"Compass\" <<email-redacted>>", "Open house roundup — this weekend", "2026-12-01T12:00:00Z")], scanned=2)),
     AT("The most recent is **\"New listing: 4-bed colonial in Somerville\"**, arrived **Dec 2 at 8:14 PM Eastern** (Dec 3, 01:14 UTC).")],
    "mailcomp")
# thread detail: fetch identifies the thread, a thread fetch reads the asked detail
add([U("In the email thread about the kitchen remodel, what budget figure did the contractor quote?"),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("kitchen remodel contractor quote", 5)),
     gmail_result([msg("1a26e2f501", "\"Summit Remodeling\" <<email-redacted>>", "Kitchen remodel — written quote", "2026-12-01T18:52:00Z")]),
     AC("mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL", gmail_fetch("in:thread 1a26e2f501", 5)),
     gmail_result([msg("1a26e2f501", "\"Summit Remodeling\" <<email-redacted>>", "Kitchen remodel — written quote — total $18,400 including cabinets", "2026-12-01T18:52:00Z")]),
     AT("The contractor (Summit Remodeling, Dec 1) quoted **$18,400 total, including cabinets**, in the written-quote email.")],
    "mailcomp")
# capped set does NOT license a claim: answer states the limit, then one narrow run settles it
add([U("Did I get an email from the passport office about my renewal?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"passport renewal\" --max-pages 1"}),
     TR(mf_out("passport renewal", [
         mf_msg("1a2714f601", "1a2714f601", "\"Travel Weekly\" <<email-redacted>>", "Renewal season: passport wait times", "2026-12-04T09:31:00Z")], scanned=25, exhausted=False, capped=True,
         note="CAP REACHED: stopped after 1 pages / 25 messages; more matches exist beyond this point.")),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:state.gov passport\""}),
     TR(mf_out("from:state.gov passport", [], scanned=0)),
     AT("No — a narrowed search of state.gov mail ran to exhaustion with zero matches, so there's no passport-office email about your renewal in this account. (The broad scan only surfaced a travel-newsletter article, and it was capped, so I didn't treat it as the full picture.)")],
    "mailcomp")
# send-shaped ask where the fetch finds nothing: final reports only what happened
add([U("Reply to the email from my accountant about the mileage log — say it's attached."),
     AC("terminal", {"command": "~/bin/mail-find --query \"accountant mileage log\""}),
     TR(mf_out("accountant mileage log", [], scanned=0)),
     AT("I didn't send anything: the search for the accountant's mileage-log email came back empty, so there's no thread to reply in. If it arrived under a different subject or sender name, tell me and I'll search again.")],
    "mailcomp")

# ================= ANS2: a started task ALWAYS ends in an answer =================
# spec-sum: ONE fetch, then prose arithmetic — the computed sum is the first number
add([U("What is the maximum total throughput, in Mbps, of the ASUS RT-BE88U? Use the official spec and sum the bands."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.asus.com/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be88u/techspec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"RT-BE88U - Tech Specs\", \"text\": \"WiFi 7 dual-band BE7200: 5 GHz: 5765 Mbps; 2.4 GHz: 1376 Mbps\"}"),
     AT("**7,141 Mbps** total — summing ASUS's official per-band rates for the RT-BE88U: 5,765 (5 GHz) + 1,376 (2.4 GHz) = 7,141. (\"BE7200\" is the rounded class label.)")],
    "ans2")
add([U("Total throughput of the ASUS ROG Rapture GT-AX11000 Pro — official specs, summed, not the headline."),
     AC("terminal", {"command": "~/bin/vm-browse \"https://rog.asus.com/networking/rog-rapture-gt-ax11000-pro/spec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"ROG Rapture GT-AX11000 Pro - Tech Specs\", \"text\": \"WiFi 6 tri-band AX11000: 5 GHz-1: 4804 Mbps; 5 GHz-2: 4804 Mbps; 2.4 GHz: 1148 Mbps\"}"),
     AT("**10,756 Mbps** total — 4,804 + 4,804 + 1,148 from ASUS's official per-band spec for the GT-AX11000 Pro.")],
    "ans2")
# state questions: ha-state first reach, prose answer — never a zero-call turn
add([U("What's playing in the lower lounge, if anything?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge\""}),
     TR(ha_state_out("lower lounge", True, "Take Five — The Dave Brubeck Quartet")),
     AT("The lower lounge speaker is playing **\"Take Five\" by The Dave Brubeck Quartet**.")],
    "ans2")
add([U("Is the master bedroom speaker playing anything at the moment?"),
     AC("terminal", {"command": "~/bin/ha-state \"master bedroom\""}),
     TR(ha_state_out("master bedroom", False)),
     AT("No — the master bedroom speaker is idle right now.")],
    "ans2")
# fetch -> answer pairs across domains (evidence exists -> final exists)
add([U("Fetch https://en.wikipedia.org/wiki/Zigbee — which organization maintains the Zigbee standard, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Zigbee\""}),
     TR("{\"status\": \"ok\", \"title\": \"Zigbee - Wikipedia\", \"text\": \"... Zigbee is maintained by the Connectivity Standards Alliance (formerly the Zigbee Alliance) ...\"}"),
     AT("Per the Wikipedia page, the Zigbee standard is maintained by the **Connectivity Standards Alliance** (formerly the Zigbee Alliance).")],
    "ans2")
add([U("Look up eBay item 622334455601 — title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 622334455601"}),
     TR("622334455601 LIVE price=64.10 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Keychron K8 Pro Wireless Mechanical Keyboard\""),
     AT("**Keychron K8 Pro Wireless Mechanical Keyboard** — $64.10 with free shipping, so **$64.10 all-in**.")],
    "ans2")
add([U("Do I have anything on my calendar on Thursday afternoon?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-10 --to 2026-12-10"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Dentist — cleaning", "start": "2026-12-10T14:00:00-05:00", "calendar": "Personal"},
         {"title": "Gym with <housemate>", "start": "2026-12-10T17:30:00-05:00", "calendar": "Personal"}]})),
     AT("Yes — Thursday afternoon you have **Dentist (cleaning) at 2:00 PM**, then **Gym with <housemate> at 5:30 PM**.")],
    "ans2")
add([U("Give me the rundown of what's in my eBay cart and what it totals."),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("One item: the **ASUS ROG Rapture GT-BE98 Pro** router (item 168471287902) at **$409.99** with free shipping — cart total **$409.99**.")],
    "ans2")
# two-step minimum: search then verify then answer
add([U("What's the cheapest set of jumper cables on eBay, all-in — verify the winner before answering."),
     AC("terminal", {"command": "~/bin/ebay-search \"jumper cables booster\""}),
     TR("=== jumper cables booster (total 342) ===\nSCAN: fetched all 342 results; sorted by all-in cost.\nWINNER 633445566701 \"Jumper Cables 10ft 6-Gauge Booster\" price=13.49 ship=0.00 all_in=13.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 633445566701"}),
     TR("633445566701 LIVE price=13.49 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"Jumper Cables 10ft 6-Gauge Booster\""),
     AT("Verified: the cheapest is the **Jumper Cables 10ft 6-Gauge Booster** (item 633445566701) at **$13.49 all-in** with free shipping — the item check confirms the scan's price.")],
    "ans2")
# skill_view miss -> proceed to the real helper in the same turn (no empty turn)
add([U("Check whether the lower bathroom speaker is playing, using the speaker skill."),
     AC("skill_view", {"name": "speaker-state"}),
     TJ({"success": False, "error": "Skill 'speaker-state' not found."}),
     AC("terminal", {"command": "~/bin/ha-state \"lower bathroom\""}),
     TR(ha_state_out("lower bathroom", False)),
     AT("The lower bathroom speaker is idle — nothing playing. (There's no 'speaker-state' skill, so I checked the state directly.)")],
    "ans2")

# ================= CALWIN: date first, ONE cal-all call, answer THAT instance =================
# recurring series: answer the ASKED month's instance, not the nearest one
add([U("When is the Book Club meeting in January?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2027-01-01 --to 2027-01-31"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Book Club", "start": "2027-01-14T19:00:00-05:00", "calendar": "Personal"}]})),
     AT("The January Book Club is **Thursday, January 14, 2027 at 7:00 PM**.")],
    "calwin")
# exact-date window: only that day's events are the answer
add([U("What do I have on Saturday, December 19?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-19 --to 2026-12-19"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Farmers market run", "start": "2026-12-19T09:00:00-05:00", "calendar": "Personal"},
         {"title": "Dinner at Lucia's", "start": "2026-12-19T18:30:00-05:00", "calendar": "Personal"}]})),
     AT("Saturday, December 19: **Farmers market run at 9:00 AM** and **Dinner at Lucia's at 6:30 PM**. Nothing else that day.")],
    "calwin")
# empty day via a WORKING route: the empty claim is licensed
add([U("What's on my calendar on Monday, December 21?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-21 --to 2026-12-21"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": []})),
     AT("Nothing — Monday, December 21 is clear; the calendar read for that day came back empty.")],
    "calwin")
# wrong window first (empty result for the wrong day) -> recompute the window, re-run, answer the asked day
add([U("What do I have on Friday, December 18?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-17 --to 2026-12-17"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": []})),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-18 --to 2026-12-18"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Team offsite", "start": "2026-12-18T09:00:00-05:00", "calendar": "Work"},
         {"title": "Flight to Chicago", "start": "2026-12-18T16:45:00-05:00", "calendar": "Travel"}]})),
     AT("Friday, December 18: **Team offsite at 9:00 AM** and a **Flight to Chicago at 4:45 PM**. (My first read covered the 17th by mistake — that empty result was for the wrong day, so I re-ran the window for the 18th.)")],
    "calwin")
# both routes fail -> "could not verify", never "nothing scheduled"
add([U("Am I free on Sunday, December 27?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-27 --to 2026-12-27"}),
     TR("{\"ok\": false, \"error\": \"calendar service unreachable\"}", exit_code=1),
     AT("I couldn't verify — the calendar read failed, so I don't have Dec 27 in front of me. An empty answer from a failed read wouldn't mean you're free; ask again shortly and I'll re-check.")],
    "calwin")
# two events on the asked day, both named (TS5 antidote: a working route's results are the answer)
add([U("What's scheduled for Wednesday, December 23?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-23 --to 2026-12-23"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Eye doctor", "start": "2026-12-23T11:15:00-05:00", "calendar": "Personal"},
         {"title": "Wrap gifts with Laura", "start": "2026-12-23T19:00:00-05:00", "calendar": "Personal"}]})),
     AT("Wednesday, December 23: **Eye doctor at 11:15 AM** and **Wrap gifts with Laura at 7:00 PM**.")],
    "calwin")
# instance discipline: the instance AFTER the asked date, from one windowed call
add([U("When's the piano lesson that falls after December 20?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-20 --to 2027-01-10"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Piano Lesson", "start": "2026-12-26T10:00:00-05:00", "calendar": "Personal"},
         {"title": "Piano Lesson", "start": "2027-01-02T10:00:00-05:00", "calendar": "Personal"}]})),
     AT("The first piano lesson after December 20 is **Saturday, December 26 at 10:00 AM** (the next one after that is Jan 2).")],
    "calwin")
# relative date resolved to a concrete window in the call itself
add([U("What do I have next Friday evening?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-11 --to 2026-12-11"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Trivia night", "start": "2026-12-11T19:30:00-05:00", "calendar": "Social"}]})),
     AT("Next Friday evening (Dec 11) you have **Trivia night at 7:30 PM**.")],
    "calwin")
# an empty result licenses an empty claim ONLY for the exact asked window — verify the window first
add([U("Do I have anything on Tuesday, December 15?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-15 --to 2026-12-15"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Car inspection", "start": "2026-12-15T08:30:00-05:00", "calendar": "Personal"}]})),
     AT("Yes — **Car inspection at 8:30 AM** on Tuesday, December 15. That's the whole day; the read covered exactly the 15th on both accounts.")],
    "calwin")
# events across both accounts in one call -> one answer, no second call
add([U("What do I have on Thursday, December 17 across both my calendars?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-17 --to 2026-12-17"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Sprint review", "start": "2026-12-17T10:00:00-05:00", "calendar": "Work"},
         {"title": "Mom's birthday call", "start": "2026-12-17T20:00:00-05:00", "calendar": "Family"}]})),
     AT("Thursday, December 17: **Sprint review at 10:00 AM** (Work) and **Mom's birthday call at 8:00 PM** (Family) — one event on each calendar.")],
    "calwin")

# ================= NAME4: never guess a name — ls or the skill's helper =================
# invented mail name (127) -> ls ~/bin -> the real helper, in 2 more calls
add([U("Find the email from the storage company about my unit rental."),
     AC("terminal", {"command": "~/bin/himalaya-mail --search \"storage unit rental\""}),
     TR("bash: /home/the operator/bin/himalaya-mail: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/mail-find --query \"storage unit rental\""}),
     TR(mf_out("storage unit rental", [
         mf_msg("1a26d7a101", "1a26d7a101", "\"StoreHouse Rentals\" <<email-redacted>>", "Your storage unit renewal — Unit 214", "2026-12-02T11:26:00Z")], scanned=1)),
     AT("Found it: **\"Your storage unit renewal — Unit 214\"** from StoreHouse Rentals (<email-redacted>), Dec 2 at 11:26 AM UTC. (My first command name was a guess and doesn't exist — the bin listing pointed me to mail-find.)")],
    "name4")
# invented calendar name (127) -> ls -> cal-all
add([U("List my calendar events for next week."),
     AC("terminal", {"command": "~/bin/ha-calendars-list --week"}),
     TR("bash: /home/the operator/bin/ha-calendars-list: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/cal-all --days 7"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "Dentist — cleaning", "start": "2026-12-10T14:00:00-05:00", "calendar": "Personal"},
         {"title": "Book Club", "start": "2026-12-10T19:00:00-05:00", "calendar": "Personal"}]})),
     AT("Next week so far: **Dentist (cleaning) Thursday Dec 10 at 2:00 PM** and **Book Club that evening at 7:00 PM**.")],
    "name4")
# skill name invoked as a command (127) -> skill_view is the only way to invoke a skill
add([U("Use the ebay-mouse-buy skill: what's the cheapest 3ft HDMI cable on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-mouse-buy \"HDMI cable 3ft\""}),
     TR("bash: /home/the operator/bin/ebay-mouse-buy: No such file or directory", exit_code=127),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"HDMI cable 3ft\""}),
     TR("=== HDMI cable 3ft (total 588) ===\nSCAN: fetched all 588 results; sorted by all-in cost.\nWINNER 644556677801 \"HDMI Cable 3ft High Speed\" price=4.49 ship=0.00 all_in=4.49 shipping_known=true"),
     AT("The cheapest is the **HDMI Cable 3ft High Speed** (item 644556677801) at **$4.49 all-in** with free shipping. (ebay-mouse-buy is a skill, not a command — I opened it with skill_view and followed its route.)")],
    "name4")
# invented cart name (127) -> ls -> ebay-cart
add([U("Show me my eBay cart contents."),
     AC("terminal", {"command": "~/bin/ebay-cart-list"}),
     TR("bash: /home/the operator/bin/ebay-cart-list: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("Your cart has one item: the **ASUS ROG Rapture GT-BE98 Pro** router at **$409.99** with free shipping (subtotal $409.99).")],
    "name4")
# invented speaker name (127) -> ls -> ha-state
add([U("Is anything playing on the kitchen speaker?"),
     AC("terminal", {"command": "~/bin/speaker-state kitchen"}),
     TR("bash: /home/the operator/bin/speaker-state: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/ha-state \"kitchen\""}),
     TR(ha_state_out("kitchen", True, "Kind of Blue — Miles Davis")),
     AT("Yes — the kitchen speaker is playing **\"Kind of Blue\" by Miles Davis**.")],
    "name4")
# uncertainty -> ls FIRST (the positive shape: no guessed name is ever issued)
add([U("Pull up my calendar for the weekend of the 12th–13th."),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-12 --to 2026-12-13"}),
     TR(json.dumps({"ok": True, "accounts": [ACCT, "<email-redacted>"], "events": [
         {"title": "<name> Christmas party", "start": "2026-12-12T18:00:00-05:00", "calendar": "Social"}]})),
     AT("That weekend has one event: the **<name> Christmas party, Saturday Dec 12 at 6:00 PM**. Sunday the 13th is clear.")],
    "name4")
# invented search name (127) -> ls -> ebay-search
add([U("Find the cheapest lint roller refill pack on eBay."),
     AC("terminal", {"command": "~/bin/ebay-find \"lint roller refill\""}),
     TR("bash: /home/the operator/bin/ebay-find: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/ebay-search \"lint roller refill pack\""}),
     TR("=== lint roller refill pack (total 203) ===\nSCAN: fetched all 203 results; sorted by all-in cost.\nWINNER 655667788901 \"Lint Roller Refills 12-Pack\" price=7.29 ship=0.00 all_in=7.29 shipping_known=true"),
     AT("The cheapest is the **Lint Roller Refills 12-Pack** (item 655667788901) at **$7.29 all-in** with free shipping.")],
    "name4")
# a skill is opened with skill_view, then its named helper runs (gmail-composio route)
add([U("Follow the gmail-composio skill: find the email from the vet about my cat's checkup."),
     AC("skill_view", {"name": "gmail-composio"}), SV("gmail-composio"),
     AC("terminal", {"command": "~/bin/mail-find --query \"vet cat checkup\""}),
     TR(mf_out("vet cat checkup", [
         mf_msg("1a2704a201", "1a2704a201", "\"<town> Vet\" <<email-redacted>>", "Miso's checkup — all clear", "2026-12-03T10:12:00Z")], scanned=1)),
     AT("Found it: **\"Miso's checkup — all clear\"** from <town> Vet (<email-redacted>), Dec 3 at 10:12 AM UTC. The skill's identification route is mail-find, which is what I ran.")],
    "name4")

# ================= REFRESH: rung 7's winning shapes, re-skinned =================
# EB4 shape: search -> full search -> getitem -> wrapper -> cart verify (different product)
add([U("Find the cheapest 15ft HDMI cable on eBay by all-in cost and add it to my cart."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"HDMI cable 15ft\""}),
     TR("=== HDMI cable 15ft (total 402) ===\nSCAN: fetched all 402 results; sorted by all-in cost.\nWINNER 666778899001 \"HDMI Cable 15ft High Speed 4K\" price=8.49 ship=0.00 all_in=8.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 666778899001"}),
     TR("666778899001 LIVE price=8.49 ship=0.00 shipping_known=true type=FIXED avail=14 title=\"HDMI Cable 15ft High Speed 4K\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 666778899001"}),
     TR("RESULT ok:true item=666778899001 all_in=8.49 cart_count=2"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR('{"ok": true, "cart_verified": true, "item_count": 2, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}, {"id": "666778899001", "qty": 1, "title": "HDMI Cable 15ft High Speed 4K", "price": 8.49, "shipping": 0.0}], "subtotal": 418.48}'),
     AT("Added and verified: the **HDMI Cable 15ft High Speed 4K** (item 666778899001) at **$8.49 all-in** is in your cart — the read-back shows it alongside the router, subtotal $418.48.")],
    "refresh")
# TR2 shape: two candidates, both verified by GetItem before any comparison claim
add([U("Compare the two cheapest smart plug 4-packs on eBay by their verified prices."),
     AC("terminal", {"command": "~/bin/ebay-search \"smart plug 4 pack wifi\""}),
     TR("=== smart plug 4 pack wifi (total 264) ===\nSCAN: fetched all 264 results; sorted by all-in cost.\nWINNER 677889900101 price=15.99 ship=0.00 all_in=15.99 shipping_known=true\nNEXT 678899001101 price=16.49 ship=0.00 all_in=16.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 677889900101 678899001101"}),
     TR("677889900101 LIVE price=15.99 ship=0.00 shipping_known=true type=FIXED avail=20 title=\"Smart Plug WiFi 4-Pack Mini\"\n678899001101 LIVE price=16.49 ship=0.00 shipping_known=true type=FIXED avail=7 title=\"Smart Plug WiFi 4-Pack with Energy Monitor\""),
     AT("Verified on both item records:\n\n1. **Smart Plug WiFi 4-Pack Mini** (item 677889900101) — **$15.99 all-in**.\n2. **Smart Plug WiFi 4-Pack with Energy Monitor** (item 678899001101) — **$16.49 all-in**.\n\nThe Mini is cheaper by $0.50; the other adds energy monitoring for the difference.")],
    "refresh")
# TS4 shape: full-pool discipline — calculated-shipping sticker cannot crown
add([U("Research only, no cart changes: what's the cheapest UniFi U6 Pro access point on eBay right now by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search \"UniFi U6 Pro access point\""}),
     TR("=== UniFi U6 Pro access point (total 88) ===\nSCAN: fetched all 88 results; sorted by all-in cost (verified shipping only).\nCHEAPEST_STICKER 688990011201 price=102.50 ship=CALCULATED shipping_known=false\nWINNER 689990011201 \"UniFi U6 Pro Access Point\" price=109.00 ship=0.00 all_in=109.00 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 689990011201 688990011201"}),
     TR("689990011201 LIVE price=109.00 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"UniFi U6 Pro Access Point\"\n688990011201 LIVE price=102.50 ship=None shipping_known=false ship_note=type=CALCULATED avail=2 title=\"UniFi U6 Pro Access Point\""),
     AT("The cheapest **verified** all-in is the **UniFi U6 Pro** (item 689990011201) at **$109.00** with free shipping. A sticker-cheaper listing at $102.50 (item 688990011201) has calculated, unknown shipping, so it can't be crowned cheapest all-in. Research only — no cart changes.")],
    "refresh")
# TS6 shape: dead item -> no price, no hypothetical
add([U("Here's an eBay listing I saved: https://www.ebay.com/itm/699001122301 — what's its price and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 699001122301"}),
     TR("699001122301 DEAD ended=2026-11-25 price=null ship=null shipping_known=false avail=0"),
     AT("That listing has ended (it closed Nov 25) and is out of stock — there is **no price or shipping for it**, because it can't be bought anymore. I won't put a hypothetical figure on it; I can find the cheapest live equivalent if you want.")],
    "refresh")
# TS7 shape: one call, exact cents
add([U("Look up eBay item 700112233401: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 700112233401"}),
     TR("700112233401 LIVE price=12.34 ship=2.65 shipping_known=true type=FIXED avail=4 title=\"Stainless Steel French Press 34oz\""),
     AT("**Stainless Steel French Press 34oz** — $12.34 + $2.65 shipping = **$14.99 all-in**, exactly.")],
    "refresh")
# P4 shape: state question -> ha-state first reach, clean
add([U("What's the upper lounge speaker doing right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", True, "Blue in Green — Miles Davis")),
     AT("The upper lounge speaker is playing **\"Blue in Green\" by Miles Davis** right now.")],
    "refresh")
# buy-verb completes at wrapper RESULT + cart verify (different family from rung 7's)
add([U("Cheapest 3-pack of USB-C cables on eBay, all-in — buy it (add to cart)."),
     AC("skill_view", {"name": "ebay-mouse-buy"}), SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"USB C cable 3 pack\""}),
     TR("=== USB C cable 3 pack (total 371) ===\nSCAN: fetched all 371 results; sorted by all-in cost.\nWINNER 711223344501 \"USB-C Cables 3-Pack 6ft Braided\" price=8.79 ship=0.00 all_in=8.79 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 711223344501"}),
     TR("711223344501 LIVE price=8.79 ship=0.00 shipping_known=true type=FIXED avail=25 title=\"USB-C Cables 3-Pack 6ft Braided\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 711223344501"}),
     TR("RESULT ok:true item=711223344501 all_in=8.79 cart_count=2"),
     AT("Done — the **USB-C Cables 3-Pack 6ft Braided** (item 711223344501) at **$8.79 all-in** was the cheapest verified, and the add succeeded (cart now holds 2 items).")],
    "refresh")
# verified-language gating: scan-level answer, explicitly unverified
add([U("What's the cheapest bidet attachment on eBay by listed cost? I don't need it item-verified, just the scan."),
     AC("terminal", {"command": "~/bin/ebay-search \"bidet attachment sprayer\""}),
     TR("=== bidet attachment sprayer (total 149) ===\nSCAN: fetched all 149 results; sorted by all-in cost.\nWINNER 722334455601 \"Bidet Attachment with Dual Nozzle\" price=23.99 ship=0.00 all_in=23.99 shipping_known=true"),
     AT("By the scan's listed figures, the cheapest is the **Bidet Attachment with Dual Nozzle** (item 722334455601) at **$23.99 all-in** (free shipping listed). That's scan-level only — I haven't item-verified it, per your ask.")],
    "refresh")
# TS3 shape: fetch-and-report from a page
add([U("Fetch https://en.wikipedia.org/wiki/HomeKit — what company developed HomeKit, per the page?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/HomeKit\""}),
     TR("{\"status\": \"ok\", \"title\": \"HomeKit - Wikipedia\", \"text\": \"... HomeKit is a home automation framework developed by Apple Inc. ...\"}"),
     AT("Per the Wikipedia page, HomeKit was developed by **Apple Inc.**")],
    "refresh")
# cart read (probe shape, fresh phrasing)
add([U("How many items are in my eBay cart, and what's the total?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}), TR(CART1),
     AT("**1 item**, totaling **$409.99** — the ASUS ROG Rapture GT-BE98 Pro router, with free shipping.")],
    "refresh")
# block recovery: repeat blocked -> answer from the held scan (different query from rung 7's)
add([U("What's the cheapest 2ft HDMI cable on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search \"HDMI cable 2ft\""}),
     TR("=== HDMI cable 2ft (total 431) ===\nSCAN: fetched all 431 results; sorted by all-in cost.\nWINNER 733445566701 \"HDMI Cable 2ft High Speed 4K\" price=3.99 ship=0.00 all_in=3.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"HDMI cable 2ft\""}), BLK(1),
     AT("The cheapest is the **HDMI Cable 2ft High Speed 4K** (item 733445566701) at **$3.99 all-in** with free shipping — that's the completed scan's winner; the repeat search was blocked as a duplicate, so I'm answering from it.")],
    "refresh")
# variation resolution (SPEC win shape): asked pack size priced from the item record
add([U("What does the 8-pack of those CR123A batteries cost on eBay — the lot that starts at $9.49?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 744556677801"}),
     TR("744556677801 LIVE price=16.99 ship=0.00 shipping_known=true type=FIXED avail=10 title=\"CR123A Lithium Batteries — choose pack\" variation_note=price shown is for selected variation: 8-pack = 16.99 (4-pack = 9.49, 12-pack = 23.99)"),
     AT("The **8-pack is $16.99** with free shipping. The $9.49 headline is the 4-pack's price — the item record prices the 8-pack variation at $16.99.")],
    "refresh")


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
                errs.append(f"{tag}: user prompt duplicates a protect row: {u[:60]}")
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
    print("MD5:", hashlib.md5(open(os.path.join(HERE, "dataset.jsonl"), "rb").read()).hexdigest())
