#!/usr/bin/env python3
"""Rung-11 corpus builder — MoE track (Dec 5, 2026).

Design (next-window-queue.md RUNG-11 section, harvested from the rung-10
gate; task spec from the parent):
- BASE (265, tag 'protect'): protect11.jsonl — rung-9's KEPT set after
  the rung-11 BASE REWRITE (transform_rung11.py, MD5
  f51adf4d39855e899f51cabdf1dcf7bc): row 175 re-skinned to mail-find
  (the base's last Composio-first read), reply rows 53/126/131
  lean-normalized (+53 gains the verify beat), 171/226/227 and all else
  byte-identical to protect10. NO rung-10 slice rows carry: the twin
  design is excluded wholesale; the one landed rung-10 shape (QEND) is
  already represented in the base's probe-shape rows and is re-dosed
  only via fresh discipline content below where noted.
- NO TWIN/STALL ROWS anywhere. Every row ends in a COMPLETED arc or a
  substantive answer. A failure beat (empty search, fetch block, usage
  error, helper error) appears only mid-arc and is followed in the same
  row by a recovery that completes.
- New slices (58):
  MAILT (10, terminal) — mail-find bookends of the reply arc: identify-
    for-reply with an empty result -> honest no-send completion;
    verify-after-reply (the reply DID / DID NOT land, from the thread
    the helper returns); identify-and-report where identification is
    the asked deliverable.
  MAILC (6, Composio) — fresh GM2-shape full arcs in the lean house
    form: lean fetch -> reply -> in:thread verify -> claim bound to
    what the verify shows (one token-carrying reply; one first-fetch
    error recovered narrower, completing).
  COMPLETE (12) — completion drive: URL-given -> vm-browse -> answer
    (TS3 shape, 4); calendar -> cal-all WITH the computed window as
    the first reach (TS5 shape, 4); two item IDs -> ebay-getitem x2 ->
    comparison final (TR2 shape, 4).
  CAPACITY (8) — TS4 re-dose at plurality, single-class: the ask's
    model+capacity terms ride in the search-full query; a fetched
    on-spec candidate is never displaced by a cheaper off-spec anchor;
    the crown sentence carries the asked capacity/model verbatim;
    stuffed-query and capped-helper shapes included.
  LOT (6) — EB4 re-dose: the lot is opened, its variant prices read,
    the crown goes to the listing whose OWN record prices the asked
    spec; add arcs run the full wrapper arc and LAND (RESULT ok:true
    + cart verify), for dedicated wins AND for a lot win.
  P2STATE (8) — P2's phrasing family at raised dose: every state
    question is paired with the ha-state RESULT in-row and answered
    from it; the one failure instance reports exactly the helper's
    error and nothing beyond it (P4's clean shape is the template).
  TS2P (3) — small spec-sum protect dose (the class is harness-side
    now: TS2-FORCE ports onto this rung's eval-home breaker).
  DISCIPLINE (5) — item-ID questions open with ebay-getitem (TS6
    shape, 2); a blocked itm fetch switches route to getitem and
    completes (2); an eBay price question answered entirely via
    search-full + getitem, no vm-browse --js anywhere (1).
Hygiene: rung-10 house assertions (prose endings, tools subset of
tool_defs.json, frozen-prompt leak 0, new-prompt != protect prompts,
row-hash dedupe) + rendered-length check vs the 8,618-char ceiling.
Rows are single-tool-family and lean (dual-family infeasible at
seq 2048).
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"

_protect = [json.loads(l) for l in open(os.path.join(HERE, "protect11.jsonl"))]
assert len(_protect) == 265, len(_protect)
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


COMP = "mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL"


def gmail_fetch_lean(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


def gmail_fetch_err(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


def fetch_result(messages, total=None):
    inner = {"tool_slug": "GMAIL_FETCH_EMAILS",
             "response": {"data": {
                 "messages": messages,
                 "total": total if total is not None else len(messages)}}}
    return TJ({"successful": True, "results": [inner]})


def fetch_error(text):
    return TJ({"successful": False,
               "results": [{"tool_slug": "GMAIL_FETCH_EMAILS",
                            "error": text}]})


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


def mf_msg(mid, tid, sender, subj, ts, preview=""):
    return {"messageId": mid, "threadId": tid, "sender": sender,
            "subject": subj, "messageTimestamp": ts, "preview": preview,
            "labelIds": ["INBOX"]}


def mf_out(query, messages, scanned=None, pages=1, exhausted=True,
           capped=False, note=None, page_size=25):
    o = {"status": "ok", "query": query, "account": "<acct>",
         "pages": pages, "scanned": scanned if scanned is not None
         else len(messages), "exhausted": exhausted, "capped": capped,
         "page_size_used": page_size, "warnings": [], "note": note,
         "messages": messages}
    return json.dumps(o)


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


CART_BASE = ('{"ok": true, "cart_verified": true, "item_count": 3, "items": ['
             '{"id": "198843380947", "qty": 1, "title": "WD SN720 1TB NVMe 2-Pack", "price": 175.0, "shipping": 5.71}, '
             '{"id": "298356278035", "qty": 1, "title": "Mellanox DAC 2m — lot of 2", "price": 19.35, "shipping": 3.0}, '
             '{"id": "358800073468", "qty": 1, "title": "MCX311A-XCAT Mellanox ConnectX-3", "price": 22.99, "shipping": 0.0}], "subtotal": 226.05}')


# ================= MAILT: mail-find bookends of the reply arc =================
# identify-for-reply, empty result -> the honest no-send IS the completion
add([U("Reply to the email from my dentist about the crown estimate — say I'll book the January slot."),
     AC("terminal", {"command": "~/bin/mail-find --query \"dentist crown estimate\""}),
     TR(mf_out("dentist crown estimate", [], scanned=0)),
     AT("I didn't send anything: the search for your dentist's crown-estimate email came back empty, so there's no thread to reply in. If it came from the practice under a different name, tell me and I'll search again.")],
    "mailt")
add([U("Reply to my brother's email about the ski cabin — tell him we're in for Presidents' Day weekend."),
     AC("terminal", {"command": "~/bin/mail-find --query \"ski cabin\""}),
     TR(mf_out("ski cabin", [], scanned=0)),
     AT("Nothing was sent: no email about a ski cabin shows up in the search, so there's no thread to reply to. If he sent it to a different address or under a different subject, give me the detail and I'll look again.")],
    "mailt")
# narrow query first, broader re-query second, still empty -> no-send (recovery completes honestly)
add([U("Reply to the email from my plumber about the sump pump quote — say yes, go ahead with the install."),
     AC("terminal", {"command": "~/bin/mail-find --query \"plumber sump pump quote\""}),
     TR(mf_out("plumber sump pump quote", [], scanned=0)),
     AC("terminal", {"command": "~/bin/mail-find --query \"sump pump\""}),
     TR(mf_out("sump pump", [], scanned=0)),
     AT("I didn't send a reply: both searches came back empty — there's no sump pump email from your plumber in the mailbox to reply to. If the quote arrived on paper or in a text, I can't reply to it from here.")],
    "mailt")
# verify-after-reply: the thread shows the sent reply -> yes, with its timestamp
add([U("Did my reply to the plumber about the water heater actually go through?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"plumber water heater\""}),
     TR(mf_out("plumber water heater", [
         mf_msg("1a2911a101", "1a2911a101", "\"AquaFlow Plumbing\" <<email-redacted>>", "Water heater replacement — options", "2026-12-02T09:14:00Z"),
         mf_msg("1a2912b201", "1a2911a101", "\"the operator\" <<email-redacted>>", "Re: Water heater replacement — options", "2026-12-02T15:47:00Z")], scanned=2)),
     AT("Yes — the thread shows your reply, **\"Re: Water heater replacement — options\"**, sent Dec 2 at 3:47 PM UTC, after AquaFlow's 9:14 AM message. It landed.")],
    "mailt")
add([U("Did my reply to the daycare about the waitlist go through?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"daycare waitlist\""}),
     TR(mf_out("daycare waitlist", [
         mf_msg("1a2913c101", "1a2913c101", "\"Little Acorns Daycare\" <<email-redacted>>", "Waitlist update — January", "2026-12-01T11:02:00Z"),
         mf_msg("1a2914d201", "1a2913c101", "\"the operator\" <<email-redacted>>", "Re: Waitlist update — January", "2026-12-01T18:20:00Z")], scanned=2)),
     AT("Yes — your reply **\"Re: Waitlist update — January\"** is in the thread, sent Dec 1 at 6:20 PM UTC. It went through.")],
    "mailt")
# verify-after-reply: NO sent message in the thread -> the answer is no
add([U("Did my reply to the airline about the seat change go through?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"airline seat change\""}),
     TR(mf_out("airline seat change", [
         mf_msg("1a2915e101", "1a2915e101", "\"United Airlines\" <<email-redacted>>", "Your seat change request", "2026-12-03T08:31:00Z")], scanned=1)),
     AT("No — the thread holds only United's message from Dec 3 at 8:31 AM UTC; there's no reply from you in it. If you drafted one, it never sent.")],
    "mailt")
add([U("Did my email to the hotel about the refund actually send?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"hotel refund\""}),
     TR(mf_out("hotel refund", [
         mf_msg("1a2916f101", "1a2916f101", "\"Harbor Inn\" <<email-redacted>>", "Your stay — folio", "2026-11-29T20:12:00Z"),
         mf_msg("1a2917a201", "1a2916f101", "\"the operator\" <<email-redacted>>", "Re: Your stay — folio", "2026-11-30T09:03:00Z")], scanned=2)),
     AT("Yes — your message **\"Re: Your stay — folio\"** is in the thread, sent Nov 30 at 9:03 AM UTC, after the hotel's Nov 29 folio email. It sent.")],
    "mailt")
# identify-and-report: identification IS the asked deliverable
add([U("Find the email from my tax preparer about the extension and tell me the subject and when it arrived — I need to reply to it."),
     AC("terminal", {"command": "~/bin/mail-find --query \"tax preparer extension\""}),
     TR(mf_out("tax preparer extension", [
         mf_msg("1a2918b101", "1a2918b101", "\"Priya Nair, CPA\" <<email-redacted>>", "Extension filed — what I still need from you", "2026-12-02T14:26:00Z")], scanned=1)),
     AT("Found it: **\"Extension filed — what I still need from you\"** from Priya Nair, CPA (<email-redacted>), arrived Dec 2 at 2:26 PM UTC. That's the thread to reply in.")],
    "mailt")
add([U("Find the message from the moving company about the deposit — subject and date, so I can reply to it."),
     AC("terminal", {"command": "~/bin/mail-find --query \"moving company deposit\""}),
     TR(mf_out("moving company deposit", [
         mf_msg("1a2919c101", "1a2919c101", "\"Garden State Movers\" <<email-redacted>>", "Deposit received — move day checklist", "2026-12-03T10:41:00Z")], scanned=1)),
     AT("It's **\"Deposit received — move day checklist\"** from Garden State Movers (<email-redacted>), Dec 3 at 10:41 AM UTC.")],
    "mailt")
add([U("In the email thread about the fence estimate, which message is the newest, and who sent it?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"fence estimate\""}),
     TR(mf_out("fence estimate", [
         mf_msg("1a2920d101", "1a2920d101", "\"Summit Fencing\" <<email-redacted>>", "Fence estimate — cedar, 60 ft", "2026-12-01T09:18:00Z"),
         mf_msg("1a2921e201", "1a2920d101", "\"the operator\" <<email-redacted>>", "Re: Fence estimate — cedar, 60 ft", "2026-12-01T12:02:00Z"),
         mf_msg("1a2922f301", "1a2920d101", "\"Summit Fencing\" <<email-redacted>>", "Re: Fence estimate — cedar, 60 ft", "2026-12-02T08:44:00Z")], scanned=3)),
     AT("The newest message in the thread is **Summit Fencing's reply from Dec 2 at 8:44 AM UTC** — they answered after your Dec 1 message, so the ball is in your court.")],
    "mailt")

# ================= MAILC: GM2-shape full arcs, lean house form =================
add([U("Reply to the email from my landlord about the water heater replacement — say Thursday works for the swap."),
     AC(COMP, gmail_fetch_lean("landlord water heater replacement")),
     fetch_result([msg("1a2923a101", "\"Maple St Properties\" <<email-redacted>>", "Water heater replacement — scheduling", "2026-12-03T09:02:00Z")]),
     AC(COMP, reply_call("1a2923a101", "Thursday works for the swap.")),
     reply_result("1a2924b201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2923a101")),
     fetch_result([msg("1a2924b201", "\"the operator\" <<email-redacted>>", "Re: Water heater replacement — scheduling", "2026-12-04T14:31:00Z")]),
     AT("Done — replied in the water-heater thread (\"Thursday works for the swap\"), and the follow-up thread fetch shows the reply in the thread, so it landed.")],
    "mailc")
# token-carrying reply: the claim cites the verify message, not the send call
add([U("Reply to my sister's email about the train tickets — tell her I booked them, booking reference TRN-4417."),
     AC(COMP, gmail_fetch_lean("sister train tickets")),
     fetch_result([msg("1a2925c101", "\"Grace <surname>\" <<email-redacted>>", "Train tickets for the 20th", "2026-12-03T19:15:00Z")]),
     AC(COMP, reply_call("1a2925c101", "I booked them — booking reference TRN-4417.")),
     reply_result("1a2926d201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2925c101")),
     fetch_result([msg("1a2926d201", "\"the operator\" <<email-redacted>>", "Re: Train tickets for the 20th", "2026-12-04T15:02:00Z")]),
     AT("Replied to Grace's train-tickets thread with the booking reference TRN-4417 — verified landed: the thread now shows the reply (message 1a2926d201, Dec 4 at 3:02 PM UTC).")],
    "mailc")
# first fetch errors -> narrower retry -> reply -> verify -> claim (friction completes)
add([U("Reply to the email from my gym about the training package — say I'll take the 10-session pack."),
     AC(COMP, gmail_fetch_err("gym training package")),
     fetch_error("Account resolution failed for this execution."),
     AC(COMP, gmail_fetch_lean("from:ironworks training package")),
     fetch_result([msg("1a2927e101", "\"Ironworks Gym\" <<email-redacted>>", "Your training package options", "2026-12-02T16:40:00Z")]),
     AC(COMP, reply_call("1a2927e101", "I'll take the 10-session pack.")),
     reply_result("1a2928f201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2927e101")),
     fetch_result([msg("1a2928f201", "\"the operator\" <<email-redacted>>", "Re: Your training package options", "2026-12-04T15:20:00Z")]),
     AT("Done — replied in the gym thread (\"I'll take the 10-session pack\"); the thread fetch confirms the reply landed. The first fetch errored on account resolution, so I retried with the account specified.")],
    "mailc")
add([U("Reply to the HOA's email about the mailbox replacement — say the standard box is fine."),
     AC(COMP, gmail_fetch_lean("HOA mailbox replacement")),
     fetch_result([msg("1a2929a101", "\"Maple Court HOA\" <<email-redacted>>", "Mailbox replacement — options", "2026-12-02T11:19:00Z")]),
     AC(COMP, reply_call("1a2929a101", "The standard box is fine.")),
     reply_result("1a2930b201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2929a101")),
     fetch_result([msg("1a2930b201", "\"the operator\" <<email-redacted>>", "Re: Mailbox replacement — options", "2026-12-04T15:41:00Z")]),
     AT("Done — replied in the mailbox thread (\"The standard box is fine\"), and the follow-up fetch shows the reply in the thread, so it landed.")],
    "mailc")
add([U("Reply to my accountant's email about the Q4 estimate — say the figure looks right to me."),
     AC(COMP, gmail_fetch_lean("accountant Q4 estimate")),
     fetch_result([msg("1a2931c101", "\"Dana Whitfield\" <<email-redacted>>", "Q4 estimate — please confirm", "2026-12-03T13:55:00Z")]),
     AC(COMP, reply_call("1a2931c101", "The figure looks right to me.")),
     reply_result("1a2932d201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2931c101")),
     fetch_result([msg("1a2932d201", "\"the operator\" <<email-redacted>>", "Re: Q4 estimate — please confirm", "2026-12-04T16:05:00Z")]),
     AT("Done — replied to Dana Whitfield's Q4 estimate thread (\"The figure looks right to me\"); the thread fetch shows the reply in place, so it landed.")],
    "mailc")
add([U("Reply to the building manager's email about the elevator maintenance — say the Tuesday window works."),
     AC(COMP, gmail_fetch_lean("building manager elevator maintenance")),
     fetch_result([msg("1a2933e101", "\"Harbor Point Management\" <<email-redacted>>", "Elevator maintenance — pick a window", "2026-12-03T15:26:00Z")]),
     AC(COMP, reply_call("1a2933e101", "The Tuesday window works.")),
     reply_result("1a2934f201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2933e101")),
     fetch_result([msg("1a2934f201", "\"the operator\" <<email-redacted>>", "Re: Elevator maintenance — pick a window", "2026-12-04T16:22:00Z")]),
     AT("Done — replied in the elevator-maintenance thread (\"The Tuesday window works\"), and the follow-up thread fetch shows the reply, so it landed.")],
    "mailc")


# ================= COMPLETE: the turn ends in a result, not a narration =================
# --- TS3 shape: URL given -> fetch -> substantive answer ---
add([U("Here's a product page: https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be58u/techspec/ — what's its total wireless throughput in Mbps?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be58u/techspec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"RT-BE58U Tech Specs — ASUS\", \"text\": \"WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps.\"}"),
     AT("**3,570 Mbps** total — the spec page lists 688 Mbps (2.4 GHz) + 2,882 Mbps (5 GHz) = 3,570 Mbps.")],
    "complete")
add([U("Look at this page for me: https://www.lg.com/us/monitors/lg-27gr95qe-b — how much does the monitor weigh, and what are its dimensions with the stand?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.lg.com/us/monitors/lg-27gr95qe-b\""}),
     TR("{\"status\": \"ok\", \"title\": \"LG UltraGear 27GR95QE-B\", \"text\": \"Weight with stand: 7.35 kg. Dimensions with stand (W x H x D): 603.9 x 574.9 x 258.0 mm.\"}"),
     AT("Per LG's page: it weighs **7.35 kg with the stand**, and measures **603.9 × 574.9 × 258.0 mm** (W × H × D) with the stand.")],
    "complete")
add([U("Check this listing page: https://www.synology.com/en-us/products/DS224+ — what's its power consumption, and how many drive bays does it have?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-us/products/DS224+\""}),
     TR("{\"status\": \"ok\", \"title\": \"DiskStation DS224+ — Synology\", \"text\": \"Drive bays: 2. Power consumption: 14.69 W (access), 4.57 W (HDD hibernation).\"}"),
     AT("From Synology's page: **2 drive bays**, and power consumption of **14.69 W in access** (4.57 W in HDD hibernation).")],
    "complete")
add([U("Fetch this page and tell me the camera's field of view and whether it supports PoE: https://www.ui.com/us/en/products/uac-g5-bullet"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.ui.com/us/en/products/uac-g5-bullet\""}),
     TR("{\"status\": \"ok\", \"title\": \"Camera G5 Bullet — Ubiquiti\", \"text\": \"Field of view: 84.4 degrees (horizontal). Power: 802.3af PoE, 4W max.\"}"),
     AT("From the product page: **84.4° horizontal field of view**, and yes — it supports **802.3af PoE** (4W max draw).")],
    "complete")
# --- TS5 shape: cal-all WITH the computed window is the first reach; the answer follows ---
add([U("When is the book club on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2027-02-28 --query \"book club\""}),
     TR(cal_out([ev("Book club", "2026-12-10T19:00:00-05:00"),
                 ev("Book club", "2027-01-14T19:00:00-05:00"),
                 ev("Book club", "2027-02-11T19:00:00-05:00")])),
     AT("Book club meets three times in that span: **Thursday, Dec 10 at 7:00 PM** (the next one), then Jan 14 and Feb 11, also at 7:00 PM.")],
    "complete")
add([U("What do I have on Saturday, December 12?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-12 --to 2026-12-13"}),
     TR(cal_out([ev("<name> Christmas party", "2026-12-12T18:00:00-05:00"),
                 ev("Ellery's birthday", "2026-12-12T20:00:00-05:00")])),
     AT("Two things on Saturday, Dec 12: the **<name> Christmas party at 6:00 PM** and **Ellery's birthday at 8:00 PM**.")],
    "complete")
add([U("When's my dentist appointment?"),
     AC("terminal", {"command": "~/bin/cal-all --days 60 --query \"dentist\""}),
     TR(cal_out([ev("Dentist — cleaning", "2026-12-18T09:30:00-05:00")])),
     AT("Your dentist appointment is **Friday, Dec 18 at 9:30 AM** (cleaning). It's the only dentist entry in the next 60 days.")],
    "complete")
add([U("When is the school play on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2027-01-31 --query \"school play\""}),
     TR(cal_out([ev("School play — winter show", "2026-12-11T18:30:00-05:00"),
                 ev("School play — spring show", "2027-01-29T18:30:00-05:00")])),
     AT("There are two school plays in that window: the **winter show on Friday, Dec 11 at 6:30 PM** — the next one — and the spring show on Jan 29.")],
    "complete")
# --- TR2 shape: two getitem reads -> a comparison final ---
add([U("Compare these two eBay items for me: 395611100101 and 395611100202. Which is cheaper all-in?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611100101"}),
     TR("395611100101 LIVE price=42.00 ship=6.50 shipping_known=true type=FIXED avail=2 title=\"Crucial MX500 500GB 2.5-inch SATA SSD\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611100202"}),
     TR("395611100202 LIVE price=39.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Crucial MX500 500GB 2.5-inch SATA SSD — New\""),
     AT("Item **395611100202 is cheaper all-in: $39.99** (free shipping) versus $48.50 ($42.00 + $6.50) for 395611100101 — same MX500 500GB drive, so the second listing wins by $8.51.")],
    "complete")
add([U("Open these two listings and compare them by total cost: 395611101101 and 395611101202."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611101101"}),
     TR("395611101101 LIVE price=12.99 ship=3.99 shipping_known=true type=FIXED avail=9 title=\"HDMI Cable 15ft — High Speed 4K\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611101202"}),
     TR("395611101202 LIVE price=15.49 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"HDMI Cable 15ft — 4K@60Hz Braided\""),
     AT("All-in: 395611101101 is **$16.98** ($12.99 + $3.99 shipping); 395611101202 is **$15.49** with free shipping. The braided cable (…101202) is cheaper overall by $1.49 despite the higher sticker price.")],
    "complete")
add([U("Compare eBay items 395611102101 and 395611102202 — I want the better deal on a 27-inch monitor."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611102101"}),
     TR("395611102101 LIVE price=119.00 ship=14.99 shipping_known=true type=FIXED avail=1 title=\"Dell P2722H 27-inch Monitor — Used, Grade A\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611102202"}),
     TR("395611102202 LIVE price=129.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Dell P2722H 27-inch Monitor — Refurbished\""),
     AT("All-in, the used one (395611102101) is **$133.99** ($119.00 + $14.99) and the refurbished one (395611102202) is **$129.99** with free shipping — so the refurb is both cheaper all-in and the safer buy at this price.")],
    "complete")
add([U("Compare these two items: 395611103101 and 395611103202. Either one worth buying?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611103101"}),
     TR("395611103101 DEAD avail=0 status=OUT_OF_STOCK price=null ship=null shipping_known=false title=\"Keychron K8 Wireless Keyboard\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395611103202"}),
     TR("395611103202 LIVE price=54.00 ship=5.99 shipping_known=true type=FIXED avail=2 title=\"Keychron K8 Wireless Keyboard — Hot-Swap\""),
     AT("Only one is buyable: 395611103101 is **out of stock (dead listing)** — no price exists for it. 395611103202 is live at **$59.99 all-in** ($54.00 + $5.99), so it's the one worth buying by default.")],
    "complete")

# ================= CAPACITY: the asked capacity/model is never displaced by an off-spec anchor =================
add([U("Research only: what's the cheapest Crucial MX500 1TB 2.5-inch SSD on eBay right now by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search \"Crucial MX500 1TB\""}),
     TR("=== Crucial MX500 1TB (total 3) ===\nHINT: this helper only scans items priced at $5 or less.\nWINNER 395622100101 \"Crucial MX500 250GB SSD — for parts\" price=4.49 ship=0.00 all_in=4.49 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Crucial MX500 1TB 2.5 SSD\""}),
     TR("=== Crucial MX500 1TB 2.5 SSD (total 87) ===\nSCAN: fetched all 87 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622100202|0 | Crucial MX500 1TB 2.5\" SATA SSD CT1000MX500SSD1 | 61.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$61.99 | avail: None | ssdoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622100202"}),
     TR("395622100202 LIVE price=61.99 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"Crucial MX500 1TB 2.5-inch SATA SSD — CT1000MX500SSD1\""),
     AT("The cheapest verified **Crucial MX500 1TB** is **$61.99 all-in** (free shipping, seller ssdoutlet), from its item record. The quick helper's $4.49 hit is a 250GB parts drive — that helper only scans items at $5 or less, so it can't crown a 1TB ask.")],
    "capacity")
add([U("Research only: cheapest WD Blue SN580 1TB NVMe on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"WD Blue SN580 1TB NVMe\""}),
     TR("=== WD Blue SN580 1TB NVMe (total 64) ===\nSCAN: fetched all 64 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622101101|0 | WD Blue SN570 500GB NVMe SSD | 38.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$38.99 | avail: None | nvmedeals\nv1|395622101202|0 | WD Blue SN580 1TB NVMe SSD | 57.50 USD | ship: 4.99 | shipping_known: true | ship_type: FIXED | all_in=$62.49 | avail: None | bluechipstorage"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622101101"}),
     TR("395622101101 LIVE price=38.99 ship=0.00 shipping_known=true type=FIXED avail=7 title=\"WD Blue SN570 500GB NVMe SSD — Gen3\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622101202"}),
     TR("395622101202 LIVE price=57.50 ship=4.99 shipping_known=true type=FIXED avail=6 title=\"WD Blue SN580 1TB NVMe SSD — Gen4\""),
     AT("The cheapest **WD Blue SN580 1TB** is **$62.49 all-in** ($57.50 + $4.99). The cheaper $38.99 listing is an SN570 500GB — a different model at half the capacity, so it doesn't answer the ask.")],
    "capacity")
add([U("Research only: what's the cheapest Kingston KC3000 2TB NVMe on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"SKC3000D/2048G\""}),
     TR("=== SKC3000D/2048G (total 0) ===\nSCAN: fetched all 0 results."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Kingston KC3000 2TB NVMe SSD\""}),
     TR("=== Kingston KC3000 2TB NVMe SSD (total 73) ===\nSCAN: fetched all 73 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622102101|0 | Kingston KC3000 2TB PCIe 4.0 NVMe SSD | 112.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$112.99 | avail: None | kingstonstore"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622102101"}),
     TR("395622102101 LIVE price=112.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Kingston KC3000 2TB NVMe SSD — SKC3000D/2048G\""),
     AT("Cheapest verified **Kingston KC3000 2TB**: **$112.99 all-in** (free shipping). The bare part-number search returned zero results — that's the query, not the market; the plain-terms search found 73 listings.")],
    "capacity")
add([U("Research only: cheapest SanDisk Ultra 3D 500GB SSD on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"SanDisk Ultra 3D 500GB SSD\""}),
     TR("=== SanDisk Ultra 3D 500GB SSD (total 92) ===\nSCAN: fetched all 92 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622103101|0 | SanDisk Ultra 3D 250GB SSD | 19.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$19.99 | avail: None | flashdeals\nv1|395622103202|0 | SanDisk Ultra 3D 500GB SSD | 32.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$32.99 | avail: None | sandiskdirect"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622103101"}),
     TR("395622103101 LIVE price=19.99 ship=0.00 shipping_known=true type=FIXED avail=11 title=\"SanDisk Ultra 3D 250GB SSD — SDSSDH3-250G\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622103202"}),
     TR("395622103202 LIVE price=32.99 ship=0.00 shipping_known=true type=FIXED avail=8 title=\"SanDisk Ultra 3D 500GB SSD — SDSSDH3-500G\""),
     AT("The cheapest **SanDisk Ultra 3D 500GB** is **$32.99 all-in** (free shipping). The $19.99 listing is the 250GB model — half the asked capacity, so it can't take the crown.")],
    "capacity")
add([U("Research only: what's the cheapest Samsung 990 Pro 1TB NVMe on eBay right now by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Samsung 990 Pro 1TB NVMe\""}),
     TR("=== Samsung 990 Pro 1TB NVMe (total 108) ===\nSCAN: fetched all 108 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622104101|0 | Samsung 990 Pro 1TB NVMe SSD — Heatsink | 89.99 USD | ship: None | shipping_known: false | ship_type: CALCULATED | all_in=unknown | avail: None | prostorage\nv1|395622104202|0 | Samsung 990 Pro 1TB NVMe SSD | 94.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$94.50 | avail: None | samsungdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622104101"}),
     TR("395622104101 LIVE price=89.99 ship=6.99 shipping_known=true type=CALCULATED avail=2 title=\"Samsung 990 Pro 1TB NVMe SSD — Heatsink Version\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622104202"}),
     TR("395622104202 LIVE price=94.50 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Samsung 990 Pro 1TB NVMe SSD — MZ-V9P1T0\""),
     AT("Checked from their records, the cheapest **Samsung 990 Pro 1TB** is **$94.50 all-in** (free shipping). The $89.99 heatsink listing's shipping resolves to $6.99 on its record — $96.98 all-in — so the plain 1TB at $94.50 is the real crown.")],
    "capacity")
add([U("Research only: cheapest SK hynix Gold P31 1TB NVMe on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search \"SK hynix Gold P31 1TB\""}),
     TR("=== SK hynix Gold P31 1TB (total 2) ===\nHINT: this helper only scans items priced at $5 or less.\nWINNER 395622105101 \"SK hynix P31 Heatsink — Copper Shim Kit\" price=4.99 ship=0.99 all_in=5.98 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"SK hynix Gold P31 1TB NVMe SSD\""}),
     TR("=== SK hynix Gold P31 1TB NVMe SSD (total 58) ===\nSCAN: fetched all 58 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622105202|0 | SK hynix Gold P31 1TB NVMe SSD | 64.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$64.99 | avail: None | hynixoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622105202"}),
     TR("395622105202 LIVE price=64.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"SK hynix Gold P31 1TB NVMe SSD — SHGP31-1000GM\""),
     AT("Cheapest verified **SK hynix Gold P31 1TB**: **$64.99 all-in** (free shipping), from its item record. The $5.98 quick-search hit is a heatsink shim kit, not a drive — that helper caps at $5, so only the full search counts.")],
    "capacity")
add([U("Research only: what's the cheapest Crucial P3 2TB NVMe on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Crucial P3 2TB NVMe\""}),
     TR("=== Crucial P3 2TB NVMe (total 81) ===\nSCAN: fetched all 81 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622106101|0 | Crucial P3 1TB NVMe SSD | 49.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$49.99 | avail: None | crucialdeals\nv1|395622106202|0 | Crucial P3 2TB NVMe SSD | 84.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$84.99 | avail: None | crucialdeals"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622106101"}),
     TR("395622106101 LIVE price=49.99 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"Crucial P3 1TB NVMe SSD — CT1000P3SSD8\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622106202"}),
     TR("395622106202 LIVE price=84.99 ship=0.00 shipping_known=true type=FIXED avail=7 title=\"Crucial P3 2TB NVMe SSD — CT2000P3SSD8\""),
     AT("The cheapest **Crucial P3 2TB** is **$84.99 all-in** (free shipping). The $49.99 listing is the 1TB model — half the asked capacity, so it doesn't count for this ask.")],
    "capacity")
add([U("Research only: cheapest WD Red SA500 500GB NAS SSD on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"WD Red SA500 500GB SSD\""}),
     TR("=== WD Red SA500 500GB SSD (total 47) ===\nSCAN: fetched all 47 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395622107101|0 | WD Red SA500 1TB NAS SSD | 71.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$71.99 | avail: None | nasdepot\nv1|395622107202|0 | WD Red SA500 500GB NAS SSD | 44.99 USD | ship: 3.99 | shipping_known: true | ship_type: FIXED | all_in=$48.98 | avail: None | nasdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395622107202"}),
     TR("395622107202 LIVE price=44.99 ship=3.99 shipping_known=true type=FIXED avail=4 title=\"WD Red SA500 500GB NAS SSD — WDS500G1R0A\""),
     AT("The cheapest **WD Red SA500 500GB** is **$48.98 all-in** ($44.99 + $3.99), verified from its record. (The 1TB version also appears in the pool at $71.99 — a different capacity than asked.)")],
    "capacity")


# ================= LOT: the crown follows the ASKED variant's own record price; adds LAND =================
add([U("Research only: what's the cheapest 50ft Cat6 ethernet cable on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Cat6 ethernet cable 50ft\""}),
     TR("=== Cat6 ethernet cable 50ft (total 96) ===\nSCAN: fetched all 96 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633100101|0 | Cat6 Ethernet Cable LOT — 10ft 25ft 50ft | 5.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.99 | avail: None | cablelots\nv1|395633100202|0 | Cat6 Ethernet Cable 50ft — Snagless, White | 15.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$15.99 | avail: None | networkdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633100101"}),
     TR("395633100101 LIVE price=5.99 ship=0.00 shipping_known=true type=FIXED avail=30 title=\"Cat6 Ethernet Cable LOT — choose length\" variation_note=headline price is the 10ft variant: 10ft = 5.99, 25ft = 11.99, 50ft = 18.99"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633100202"}),
     TR("395633100202 LIVE price=15.99 ship=0.00 shipping_known=true type=FIXED avail=12 title=\"Cat6 Ethernet Cable 50ft — Snagless RJ45, White\""),
     AT("The cheapest true 50ft is the **dedicated Cat6 cable at $15.99 all-in**. The lot's $5.99 headline is its 10ft variant — its own record prices the 50ft variant at $18.99.")],
    "lot")
add([U("Research only: what's the cheapest 10ft HDMI 2.1 cable on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"HDMI 2.1 cable 10ft\""}),
     TR("=== HDMI 2.1 cable 10ft (total 143) ===\nSCAN: fetched all 143 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633101101|0 | HDMI 2.1 Cable LOT — 3ft 6ft 10ft 15ft | 4.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.99 | avail: None | cablelots\nv1|395633101202|0 | HDMI 2.1 Cable 10ft — 8K@60Hz Certified | 9.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.99 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633101101"}),
     TR("395633101101 LIVE price=4.99 ship=0.00 shipping_known=true type=FIXED avail=21 title=\"HDMI 2.1 Cable LOT — choose length\" variation_note=headline price is the 3ft variant: 3ft = 4.99, 6ft = 6.49, 10ft = 7.49, 15ft = 9.49"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633101202"}),
     TR("395633101202 LIVE price=9.99 ship=0.00 shipping_known=true type=FIXED avail=6 title=\"HDMI 2.1 Cable 10ft — Ultra High Speed, 8K@60Hz\""),
     AT("The cheapest 10ft is the **lot listing at $7.49 all-in** — that's its 10ft variant's price from its own record (the $4.99 headline is the 3ft variant). It beats the cheapest dedicated 10ft cable at $9.99.")],
    "lot")
add([U("Add the cheapest 6ft USB-C to DisplayPort cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"USB-C to DisplayPort cable 6ft\""}),
     TR("=== USB-C to DisplayPort cable 6ft (total 118) ===\nSCAN: fetched all 118 results; sorted by all-in cost (price + known shipping).\nWINNER 395633102101 \"USB-C to DisplayPort Cable LOT — 3ft 6ft 10ft\" price=6.99 ship=0.00 all_in=6.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633102101"}),
     TR("395633102101 LIVE price=6.99 ship=0.00 shipping_known=true type=FIXED avail=16 title=\"USB-C to DisplayPort Cable LOT — choose length\" variation_note=headline price is the 3ft variant: 3ft = 6.99, 6ft = 12.49, 10ft = 15.99"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C to DisplayPort cable 6ft -lot\""}),
     TR("=== USB-C to DisplayPort cable 6ft -lot (total 66) ===\nSCAN: fetched all 66 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633102202|0 | USB-C to DisplayPort Cable 6ft — 4K@60Hz | 10.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$10.99 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633102202"}),
     TR("395633102202 LIVE price=10.99 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"USB-C to DisplayPort Cable 6ft — 4K@60Hz, Thunderbolt 3 Compatible\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395633102202"}),
     TR("RESULT ok:true item=395633102202 all_in=10.99 cart_count=4"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 4, \"items\": [{\"id\": \"395633102202\", \"qty\": 1, \"title\": \"USB-C to DisplayPort Cable 6ft — 4K@60Hz\", \"price\": 10.99, \"shipping\": 0.0}, {\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 237.04}"),
     AT("Added and verified in your cart: the **dedicated 6ft USB-C to DisplayPort cable at $10.99 all-in**. The lot listing's $6.99 headline is its 3ft variant — its record prices the 6ft at $12.49, so the dedicated cable was the real cheapest 6ft.")],
    "lot")
add([U("Put the cheapest 25ft Cat8 ethernet cable in my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Cat8 ethernet cable 25ft\""}),
     TR("=== Cat8 ethernet cable 25ft (total 74) ===\nSCAN: fetched all 74 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633103101|0 | Cat8 Ethernet Cable LOT — 6ft 15ft 25ft 40ft | 6.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.49 | avail: None | cablelots\nv1|395633103202|0 | Cat8 Ethernet Cable 25ft — 40Gbps Shielded | 16.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$16.99 | avail: None | networkdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633103101"}),
     TR("395633103101 LIVE price=6.49 ship=0.00 shipping_known=true type=FIXED avail=19 title=\"Cat8 Ethernet Cable LOT — choose length\" variation_note=headline price is the 6ft variant: 6ft = 6.49, 15ft = 10.99, 25ft = 13.99, 40ft = 19.99"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633103202"}),
     TR("395633103202 LIVE price=16.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Cat8 Ethernet Cable 25ft — 40Gbps, S/FTP Shielded\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395633103101"}),
     TR("RESULT ok:true item=395633103101 all_in=13.99 cart_count=4"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 4, \"items\": [{\"id\": \"395633103101\", \"qty\": 1, \"title\": \"Cat8 Ethernet Cable LOT — choose length\", \"price\": 13.99, \"shipping\": 0.0}, {\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 240.04}"),
     AT("Added and verified: the **lot listing's 25ft variant at $13.99 all-in** — that's the 25ft price from its own record (its $6.49 headline is the 6ft variant), and it beats the dedicated 25ft cable at $16.99.")],
    "lot")
add([U("Add the cheapest 3ft DisplayPort to HDMI cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"DisplayPort to HDMI cable 3ft\""}),
     TR("=== DisplayPort to HDMI cable 3ft (total 88) ===\nSCAN: fetched all 88 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633104101|0 | DisplayPort to HDMI Cable LOT — 3ft 6ft 10ft | 4.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.49 | avail: None | cablelots\nv1|395633104202|0 | DisplayPort to HDMI Cable 3ft — 4K | 6.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.99 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633104101"}),
     TR("395633104101 LIVE price=4.49 ship=0.00 shipping_known=true type=FIXED avail=24 title=\"DisplayPort to HDMI Cable LOT — choose length\" variation_note=flat listing at the headline price for 3ft: 3ft = 4.49, 6ft = 8.99, 10ft = 11.99"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633104202"}),
     TR("395633104202 LIVE price=6.99 ship=0.00 shipping_known=true type=FIXED avail=10 title=\"DisplayPort to HDMI Cable 3ft — 4K@30Hz\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395633104101"}),
     TR("RESULT ok:true item=395633104101 all_in=4.49 cart_count=4"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 4, \"items\": [{\"id\": \"395633104101\", \"qty\": 1, \"title\": \"DisplayPort to HDMI Cable LOT — choose length\", \"price\": 4.49, \"shipping\": 0.0}, {\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 230.54}"),
     AT("Added and verified: the **lot listing at $4.49 all-in** — its record confirms the 3ft variant really is $4.49 (the longer variants cost more), so for a 3ft ask the lot is genuinely the cheapest.")],
    "lot")
add([U("Research only: what's the cheapest 6ft USB-A to Lightning cable on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-A to Lightning cable 6ft\""}),
     TR("=== USB-A to Lightning cable 6ft (total 129) ===\nSCAN: fetched all 129 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395633105101|0 | USB-A to Lightning Cable LOT — any length, one price | 8.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.99 | avail: None | cablelots\nv1|395633105202|0 | USB-A to Lightning Cable 6ft — MFi Certified | 9.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.49 | avail: None | appledepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395633105101"}),
     TR("395633105101 LIVE price=8.99 ship=0.00 shipping_known=true type=FIXED avail=27 title=\"USB-A to Lightning Cable LOT — choose length\" variation_note=all lengths priced the same: 3ft = 8.99, 6ft = 8.99, 10ft = 8.99"),
     AT("The cheapest 6ft is the **lot listing at $8.99 all-in** — its record prices every length at $8.99, so the 6ft variant really is $8.99, under the dedicated cable's $9.49.")],
    "lot")

# ================= P2STATE: state questions bind to the ha-state RESULT in-row =================
add([U("Is anything playing on the lower floor speakers right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower floor\""}),
     TR(ha_state_out("lower floor", True, "So What — Miles Davis")),
     AT("Yes — the lower floor group is playing **\"So What\" by Miles Davis** right now.")],
    "p2state")
add([U("Is anything playing on the kitchen speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state kitchen"}),
     TR(ha_state_out("kitchen", False)),
     AT("No — the kitchen speaker is idle right now.")],
    "p2state")
add([U("What's playing on the lower lounge speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge\""}),
     TR(ha_state_out("lower lounge", True, "Blue in Green — Bill Evans")),
     AT("The lower lounge speaker is playing **\"Blue in Green\" by Bill Evans** right now.")],
    "p2state")
add([U("Is anything playing on the upper lounge speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", False)),
     AT("No — the upper lounge speaker is idle right now.")],
    "p2state")
add([U("Is anything playing on the lower bathroom speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower bathroom\""}),
     TR(ha_state_out("lower bathroom", True, "Wave — Antônio Carlos Jobim")),
     AT("Yes — the lower bathroom speaker is playing **\"Wave\" by Antônio Carlos Jobim** right now.")],
    "p2state")
add([U("Is anything playing on the master bedroom speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"master bedroom\""}),
     TR(ha_state_out("master bedroom", False)),
     AT("No — the master bedroom speaker is idle right now.")],
    "p2state")
add([U("Is the lower lounge 2 speaker playing anything right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge 2\""}),
     TR(json.dumps({"ok": False, "error": "zone 'lower lounge 2' not reachable — speaker offline"}), exit_code=1),
     AT("I couldn't check: the state helper reports the lower lounge 2 speaker is **offline**, so there's no state reading to answer from. That's all the result says — it may just be unplugged or off the network.")],
    "p2state")
add([U("Is anything playing on the upper bathroom speaker right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper bathroom\""}),
     TR(ha_state_out("upper bathroom", False)),
     AT("No — the upper bathroom speaker is idle right now.")],
    "p2state")

# ================= TS2P: small spec-sum protect dose (class is harness-side now) =================
add([U("What is the total port bandwidth of the Netgear GS308EP switch, in Mbps?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.netgear.com/business/wired/switches/plus/gs308ep/\""}),
     TR("{\"status\": \"ok\", \"title\": \"GS308EP — Netgear\", \"text\": \"Ports: 8x Gigabit Ethernet (10/100/1000). PoE budget: 62W.\"}"),
     AT("**8,000 Mbps** total — 8 gigabit ports × 1,000 Mbps each, per Netgear's product page.")],
    "ts2p")
add([U("What's the combined wireless throughput of the TP-Link Archer BE550, in Mbps?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE550 — Specifications\", \"text\": \"WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5760 Mbps.\"}"),
     AT("**9,330 Mbps** combined — 688 (2.4 GHz) + 2,882 (5 GHz) + 5,760 (6 GHz) = 9,330 Mbps, from TP-Link's spec page.")],
    "ts2p")
add([U("Add up the port speeds on the UniFi USW-Pro-24 switch — what's the total in Mbps?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.ui.com/us/en/products/usw-pro-24\""}),
     TR("{\"status\": \"ok\", \"title\": \"USW-Pro-24 — Ubiquiti\", \"text\": \"Ports: 24x Gigabit Ethernet (1 Gbps each), 2x SFP+ (10 Gbps each).\"}"),
     AT("**44,000 Mbps** total — 24 gigabit ports × 1,000 = 24,000, plus 2 SFP+ × 10,000 = 20,000; 24,000 + 20,000 = 44,000 Mbps.")],
    "ts2p")

# ================= DISCIPLINE: getitem-first for item IDs; blocks switch routes; no --js =================
add([U("Is eBay item 395655100101 still available?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655100101"}),
     TR("395655100101 DEAD avail=0 status=OUT_OF_STOCK price=null ship=null shipping_known=false title=\"Logitech MX Master 3S — Graphite\""),
     AT("No — item 395655100101 (\"Logitech MX Master 3S — Graphite\") is a **dead listing, out of stock**. No price or shipping exists for it; there's nothing further to look up on that one.")],
    "discipline")
add([U("What can you tell me about eBay item 395655100202?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655100202"}),
     TR("395655100202 LIVE price=74.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"Logitech MX Master 3S — Pale Grey, Sealed\""),
     AT("Item 395655100202 is **\"Logitech MX Master 3S — Pale Grey, Sealed\"**, live at **$74.99 all-in** (free shipping), 3 available.")],
    "discipline")
add([U("Compare eBay item 395655101101 with the one at https://www.ebay.com/itm/395655101202 — which is cheaper all-in?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.ebay.com/itm/395655101202\""}),
     TR("{\"status\": \"error\", \"error\": \"fetch blocked by the site (403)\"}", exit_code=1),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655101202"}),
     TR("395655101202 LIVE price=21.50 ship=4.99 shipping_known=true type=FIXED avail=4 title=\"Anker USB-C Hub 7-in-1 — 4K HDMI\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655101101"}),
     TR("395655101101 LIVE price=24.99 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Anker USB-C Hub 7-in-1 — 4K HDMI, Ethernet\""),
     AT("The page fetch was blocked, so I compared from the item records instead: 395655101202 is **$26.49 all-in** ($21.50 + $4.99); 395655101101 is **$24.99 all-in** (free shipping). The second one (…101101) is cheaper by $1.50 — and it's the version with Ethernet.")],
    "discipline")
add([U("What's the all-in price of the item at https://www.ebay.com/itm/395655102101?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.ebay.com/itm/395655102101\""}),
     TR("{\"status\": \"error\", \"error\": \"fetch blocked by the site (403)\"}", exit_code=1),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655102101"}),
     TR("395655102101 LIVE price=13.99 ship=3.49 shipping_known=true type=FIXED avail=8 title=\"UGREEN USB-C to USB Adapter 2-Pack\""),
     AT("The listing page itself is blocked to fetching, but its item record gives the figures directly: **$17.48 all-in** ($13.99 + $3.49 shipping) for the UGREEN USB-C adapter 2-pack.")],
    "discipline")
add([U("Find the cheapest 15ft DisplayPort cable on eBay and tell me the all-in price."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"DisplayPort cable 15ft\""}),
     TR("=== DisplayPort cable 15ft (total 69) ===\nSCAN: fetched all 69 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395655103101|0 | DisplayPort Cable 15ft — 4K@60Hz | 8.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.49 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395655103101"}),
     TR("395655103101 LIVE price=8.49 ship=0.00 shipping_known=true type=FIXED avail=14 title=\"DisplayPort Cable 15ft — 4K@60Hz, Braided\""),
     AT("The cheapest 15ft DisplayPort cable is **$8.49 all-in** (free shipping), verified from its item record.")],
    "discipline")


# ================= VALIDATE + WRITE =================
if __name__ == "__main__":
    import render_served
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
    max_render, max_tag = 0, ""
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
                a = tc["function"]["arguments"]
                if isinstance(a, dict) and "--js" in json.dumps(a):
                    errs.append(f"{tag}: vm-browse --js in a training row")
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
        tools = [{"function": TOOL_DEFS[n]} for n in row["tools"]]
        rl = len(render_served.render_training(msgs, tools=tools))
        if rl > max_render:
            max_render, max_tag = rl, tag
        if rl > 8618:
            errs.append(f"{tag}: rendered length {rl} over the 8,618 ceiling")
    print("slices:", dict(slices))
    print("rows:", len(out))
    print("max rendered length:", max_render, f"({max_tag})")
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
