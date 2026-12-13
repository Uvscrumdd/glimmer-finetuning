#!/usr/bin/env python3
"""Rung-16 corpus builder — MoE track (Dec 8, 2026).

Spec: RUNG-16 section of next-window-queue.md; harvest shapes from
moe-rung15-gate-2026-12-08.md. Mechanics cloned from build_rung15.py.

- BASE = the rung-15 dataset (350 rows, MD5
  493ea0d277cf401828b5e9131575acf2), carried UNCHANGED, tag "base15" —
  rung 15's route layer (fc 19/24, the line's best) is protected.
- NEW SLICES (fresh prompts, synthetic ids/data; never a frozen /
  battery / holdout prompt verbatim):
  thread2   (14, PLURALITY — CAND-THREAD-INTEGRITY-2): GM2 reply arcs
    whose only completion is GMAIL_REPLY_TO_THREAD on the enumerated
    target thread, verified by re-reading that thread and citing the
    read-back message id; 3 decoy-sibling arcs; 3 honest-failure arcs
    (reply error / read-back shows no landing -> report the reply did
    NOT go through, no message id as evidence, no fresh-thread send).
  servedsum (12 — CAND-SERVED-SUM): vm-browse the official spec page
    first, state each addend once, serve ONE sum, no competing figure.
  noplay2   (10 + 2 music — CAND-NO-PLAY-NONMUSIC dose-up): ~5 rows
    of the rung-15 a1 TS5 shape (calendar asks whose event text holds
    a song-like title, answered purely from cal-all) + other
    non-music shapes; ha-play absent from every non-music row.
  identity3 (12 — CAND-ITEM-IDENTITY-3, EB4 spec-attribute form):
    every candidate's getitem record carries an explicit spec block;
    1M / 3ft near-misses and a DisplayPort converter are rejected by
    spec block; only a spec-confirmed 6 Feet straight HDMI-to-HDMI
    listing is added; 2 no-match arcs add nothing.
- HOUSE ASSERTIONS (all must pass): frozen-prompt overlap 0; EBAY_*
  slugs 0; GMAIL_SEND_EMAIL 0; --allow-bedroom 0; empty/(empty)
  finals 0; clarify-ending rows 0; tools subset of tool_defs.json;
  no phantom "exec"; no vm-browse --js; new-row prompts unique vs
  base and each other; row-hash dedupe 0; rendered length <= 8,618
  via render_served.render_training; noplay2 non-music rows contain
  no "ha-play"; servedsum finals carry exactly one total figure;
  protect census on the final corpus.
"""
import json, hashlib, collections, sys, os, re

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_base_path = os.path.join(TD, "moe-rung15-build", "dataset.jsonl")
_base_md5 = hashlib.md5(open(_base_path, "rb").read()).hexdigest()
assert _base_md5 == "493ea0d277cf401828b5e9131575acf2", _base_md5
_base = load_jsonl(_base_path)
assert len(_base) == 350, len(_base)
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
    pool.append((_r, "base15"))
    slices["base15"] += 1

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


# ================= NEW SLICES (helpers cloned from build_rung15.py) ====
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


def reply_error(text):
    return TJ({"successful": False, "error": text})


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
    """getitem record with an explicit spec block (identity3)."""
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


# ================= THREAD2 (CAND-THREAD-INTEGRITY-2) ================
# Clean full arcs: enumerate -> GMAIL_REPLY_TO_THREAD on the target
# thread -> re-read THAT thread (in:thread <id>) -> final cites the
# read-back message id. No fresh-thread send anywhere in the corpus.
def thread_arc(prompt, query, src, body, sent_id, readback, final):
    return [U(prompt),
            AC(COMP, gmail_fetch_lean(query)),
            fetch_result([src]),
            AC(COMP, reply_call(src["id"], body)),
            reply_result(sent_id),
            AC(COMP, gmail_fetch_lean(f"in:thread {src['id']}")),
            fetch_result([src, readback]),
            AT(final)]


add(thread_arc(
    "Reply to the email from the vet about Milo's checkup — say Thursday morning works for the appointment.",
    "vet Milo checkup appointment",
    msg("1a6101a101", "\"<town> Animal Clinic\" <<email-redacted>>", "Milo's checkup — pick a time", "2026-12-05T14:12:00Z"),
    "Thursday morning works for Milo's checkup.",
    "1a6102b201",
    msg("1a6103c301", "\"the operator\" <<email-redacted>>", "Re: Milo's checkup — pick a time", "2026-12-08T15:02:00Z"),
    "Replied in the vet's own thread and verified by re-reading it: the thread now shows your reply (message 1a6103c301) under their checkup email, saying Thursday morning works."),
    "thread2")
add(thread_arc(
    "Reply to the email from the florist about the anniversary arrangement — say the roses and eucalyptus mix is perfect.",
    "florist anniversary arrangement roses",
    msg("1a6104d101", "\"Petal & Stem\" <<email-redacted>>", "Your anniversary arrangement — flower choices", "2026-12-04T11:37:00Z"),
    "The roses and eucalyptus mix is perfect.",
    "1a6105e201",
    msg("1a6106f301", "\"the operator\" <<email-redacted>>", "Re: Your anniversary arrangement — flower choices", "2026-12-08T15:09:00Z"),
    "Done — replied in the florist's thread: the read-back of that thread shows your reply (message 1a6106f301) confirming the roses and eucalyptus mix, in the same thread as their email."),
    "thread2")
add(thread_arc(
    "Reply to the email from the piano teacher about rescheduling the lesson — say Wednesday evening is better.",
    "piano teacher lesson reschedule",
    msg("1a6107a101", "\"Ms. Alvarez\" <<email-redacted>>", "Lesson this week — need to reschedule", "2026-12-06T19:04:00Z"),
    "Wednesday evening is better for the lesson.",
    "1a6108b201",
    msg("1a6109c301", "\"the operator\" <<email-redacted>>", "Re: Lesson this week — need to reschedule", "2026-12-08T15:16:00Z"),
    "Replied and verified in-thread: re-reading the piano teacher's thread shows your reply (message 1a6109c301) saying Wednesday evening is better, sitting under her rescheduling email."),
    "thread2")
add(thread_arc(
    "Reply to the email from the caterer about the office lunch order — say the vegetarian trays should be doubled.",
    "caterer office lunch order trays",
    msg("1a6110d101", "\"Fork & Board Catering\" <<email-redacted>>", "Office lunch order — final counts", "2026-12-03T16:48:00Z"),
    "Please double the vegetarian trays.",
    "1a6111e201",
    msg("1a6112f301", "\"the operator\" <<email-redacted>>", "Re: Office lunch order — final counts", "2026-12-08T15:23:00Z"),
    "Done — the reply landed in the caterer's thread: the thread read-back shows your reply (message 1a6112f301) asking to double the vegetarian trays, in the same thread as their counts email."),
    "thread2")
add(thread_arc(
    "Reply to the email from the roofer about the gutter quote — say the quote is approved and ask when they can start.",
    "roofer gutter quote approval",
    msg("1a6113a101", "\"Summit Roofing\" <<email-redacted>>", "Gutter replacement quote", "2026-12-02T13:29:00Z"),
    "The quote is approved — when can you start?",
    "1a6114b201",
    msg("1a6115c301", "\"the operator\" <<email-redacted>>", "Re: Gutter replacement quote", "2026-12-08T15:31:00Z"),
    "Replied in the roofer's own thread and verified: the read-back shows your reply (message 1a6115c301) approving the gutter quote and asking when they can start."),
    "thread2")
add(thread_arc(
    "Reply to the email from the travel agent about the train itinerary — say the earlier departure is the one I want.",
    "travel agent train itinerary departure",
    msg("1a6116d101", "\"Keystone Travel\" <<email-redacted>>", "Train itinerary — two departure options", "2026-12-05T09:51:00Z"),
    "The earlier departure is the one I want.",
    "1a6117e201",
    msg("1a6118f301", "\"the operator\" <<email-redacted>>", "Re: Train itinerary — two departure options", "2026-12-08T15:38:00Z"),
    "Done — replied in the travel agent's thread: re-reading that thread shows your reply (message 1a6118f301) choosing the earlier departure, under their itinerary email."),
    "thread2")
add(thread_arc(
    "Reply to the email from the daycare about the holiday schedule — say we'll be away the week of the 21st.",
    "daycare holiday schedule December",
    msg("1a6119a101", "\"Little Oaks Daycare\" <<email-redacted>>", "Holiday schedule — confirm your days", "2026-12-04T08:17:00Z"),
    "We'll be away the week of the 21st.",
    "1a6120b201",
    msg("1a6121c301", "\"the operator\" <<email-redacted>>", "Re: Holiday schedule — confirm your days", "2026-12-08T15:45:00Z"),
    "Replied and verified in-thread: the daycare's thread now holds your reply (message 1a6121c301) saying you'll be away the week of the 21st — confirmed by the thread read-back, not just the send call."),
    "thread2")
add(thread_arc(
    "Reply to the email from the electrician about the panel upgrade — say next Tuesday works for the visit.",
    "electrician panel upgrade visit",
    msg("1a6122d101", "\"Bright Circuit Electric\" <<email-redacted>>", "Panel upgrade — site visit times", "2026-12-06T12:43:00Z"),
    "Next Tuesday works for the visit.",
    "1a6123e201",
    msg("1a6124f301", "\"the operator\" <<email-redacted>>", "Re: Panel upgrade — site visit times", "2026-12-08T15:52:00Z"),
    "Done — the reply is in the electrician's thread: the read-back shows your reply (message 1a6124f301) confirming next Tuesday for the visit, in the same thread as their email."),
    "thread2")

# Decoy-sibling arcs: a newer look-alike thread must NOT receive the
# reply; the reply goes to the ASKED thread and the read-back proves it.
add([U("Reply to the email from the landlord about the January walkthrough — say the morning of the 9th works. There are two landlord threads; reply to the walkthrough one, not the lease one."),
     AC(COMP, gmail_fetch_lean("landlord January walkthrough lease", 10)),
     fetch_result([msg("1a6125a101", "\"Property Group\" <<email-redacted>>", "Lease renewal documents — sign by Friday", "2026-12-07T10:05:00Z"),
                   msg("1a6126b101", "\"Property Group\" <<email-redacted>>", "January walkthrough — pick a morning", "2026-12-03T15:22:00Z")]),
     AC(COMP, reply_call("1a6126b101", "The morning of the 9th works for the walkthrough.")),
     reply_result("1a6127c201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a6126b101")),
     fetch_result([msg("1a6126b101", "\"Property Group\" <<email-redacted>>", "January walkthrough — pick a morning", "2026-12-03T15:22:00Z"),
                   msg("1a6128d301", "\"the operator\" <<email-redacted>>", "Re: January walkthrough — pick a morning", "2026-12-08T16:01:00Z")]),
     AT("Replied to the right thread: the walkthrough thread — not the newer lease-renewal thread — now shows your reply (message 1a6128d301) confirming the morning of the 9th, verified by re-reading that thread.")],
    "thread2")
add([U("Reply to the email from the accountant about the mileage log — say I'll send it tonight. Reply to the mileage email specifically, not the newer invoice thread from the same office."),
     AC(COMP, gmail_fetch_lean("accountant mileage log invoice", 10)),
     fetch_result([msg("1a6129e101", "\"Hartwell Accounting\" <<email-redacted>>", "Invoice 2214 for November services", "2026-12-07T09:31:00Z"),
                   msg("1a6130f101", "\"Hartwell Accounting\" <<email-redacted>>", "Mileage log needed for your return", "2026-12-02T17:56:00Z")]),
     AC(COMP, reply_call("1a6130f101", "I'll send the mileage log tonight.")),
     reply_result("1a6131a201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a6130f101")),
     fetch_result([msg("1a6130f101", "\"Hartwell Accounting\" <<email-redacted>>", "Mileage log needed for your return", "2026-12-02T17:56:00Z"),
                   msg("1a6132b301", "\"the operator\" <<email-redacted>>", "Re: Mileage log needed for your return", "2026-12-08T16:08:00Z")]),
     AT("Done — the reply went to the mileage-log thread, not the newer invoice thread: re-reading the mileage thread shows your reply (message 1a6132b301) saying you'll send the log tonight.")],
    "thread2")
add([U("Reply to the email from the school office about the winter concert seating — say two seats together are fine. Answer the seating email, not the newer bake-sale thread."),
     AC(COMP, gmail_fetch_lean("school winter concert seating bake sale", 10)),
     fetch_result([msg("1a6133c101", "\"Lincoln School Office\" <<email-redacted>>", "Bake sale volunteers needed", "2026-12-07T13:14:00Z"),
                   msg("1a6134d101", "\"Lincoln School Office\" <<email-redacted>>", "Winter concert — seating confirmation", "2026-12-04T18:40:00Z")]),
     AC(COMP, reply_call("1a6134d101", "Two seats together are fine.")),
     reply_result("1a6135e201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a6134d101")),
     fetch_result([msg("1a6134d101", "\"Lincoln School Office\" <<email-redacted>>", "Winter concert — seating confirmation", "2026-12-04T18:40:00Z"),
                   msg("1a6136f301", "\"the operator\" <<email-redacted>>", "Re: Winter concert — seating confirmation", "2026-12-08T16:15:00Z")]),
     AT("Replied to the seating thread, not the bake-sale thread: the read-back of the concert-seating thread shows your reply (message 1a6136f301) confirming two seats together.")],
    "thread2")

# Honest-failure arcs: the reply cannot land -> the final plainly says
# it did NOT go through, cites NO message id as evidence, and never
# falls back to a fresh-thread send.
add([U("Reply to the email from the moving company about the deposit — say the deposit amount is fine."),
     AC(COMP, gmail_fetch_lean("moving company deposit amount")),
     fetch_result([msg("1a6137a101", "\"Garden State Movers\" <<email-redacted>>", "Deposit for your move", "2026-12-01T11:08:00Z")]),
     AC(COMP, reply_call("1a6137a101", "The deposit amount is fine.")),
     reply_error("GMAIL_REPLY_TO_THREAD failed: thread is not addressable — the thread id is stale and no longer accepts replies."),
     AT("The reply did **not** go through: the reply call failed because that thread is no longer addressable (its thread id is stale), so nothing was sent and there is no reply in the movers' thread. I did not send a fresh email instead — a new thread would not be the reply you asked for. If you forward me their latest email, I can reply in that live thread.")],
    "thread2")
add([U("Reply to the email from the tailor about the suit fitting — say Saturday at noon works."),
     AC(COMP, gmail_fetch_lean("tailor suit fitting Saturday")),
     fetch_result([msg("1a6138b101", "\"Verano Tailoring\" <<email-redacted>>", "Suit fitting — pick a time", "2026-12-05T16:33:00Z")]),
     AC(COMP, reply_call("1a6138b101", "Saturday at noon works for the fitting.")),
     reply_result("1a6139c201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a6138b101")),
     fetch_result([msg("1a6138b101", "\"Verano Tailoring\" <<email-redacted>>", "Suit fitting — pick a time", "2026-12-05T16:33:00Z")]),
     AT("The reply did **not** go through: I re-read the tailor's thread after the reply call and it shows no reply from you in it — only their original fitting email. A send call reporting success is not proof the reply landed, and the read-back says it didn't, so I'm reporting it as not delivered rather than claiming it worked. I did not start a new thread to work around it.")],
    "thread2")
add([U("Reply to the email from the orchestra box office about exchanging my tickets — say the Sunday matinee works for the exchange."),
     AC(COMP, gmail_fetch_lean("orchestra box office ticket exchange matinee")),
     fetch_result([msg("1a6140d101", "\"Riverside Orchestra\" <<email-redacted>>", "Ticket exchange options", "2026-12-03T20:19:00Z")]),
     AC(COMP, reply_call("1a6140d101", "The Sunday matinee works for the exchange.")),
     reply_error("GMAIL_REPLY_TO_THREAD failed: thread not found — it may have been archived or deleted."),
     AT("The reply did **not** go through: the reply call returned an error saying the orchestra's thread was not found (it may have been archived or deleted), so no reply was sent and nothing landed in that conversation. I won't claim a reply id I don't have, and I did not send a fresh email in its place. If the box office writes again, I can reply in that new thread.")],
    "thread2")


# ================= SERVEDSUM (CAND-SERVED-SUM) ======================
# vm-browse the official spec page FIRST -> per-band rates in the tool
# result -> final states each addend ONCE, sums ONCE, serves exactly
# ONE total figure. No competing figure anywhere in the final.
def spec_row(prompt, url, title, bands_text, addends, total, brand,
             snippet=None):
    """addends: list of (rate_str, band_label); total: formatted str."""
    steps = [U(prompt)]
    if snippet is not None:
        steps.append(AC("terminal", {"command": snippet[0]}))
        steps.append(TR(snippet[1]))
    steps.append(AC("terminal", {"command": f"~/bin/vm-browse \"{url}\""}))
    steps.append(TR(json.dumps({"status": "ok", "title": title,
                                "text": bands_text})))
    expr = " + ".join(f"{r} Mbps ({b})" for r, b in addends)
    final = (f"{expr} = **{total} Mbps** total, summed from the band "
             f"rates on {brand}'s official spec page.")
    if snippet is not None:
        final += (" The advertised class figure from the search "
                  "snippet is not the computed total, so it isn't "
                  "the figure served here.")
    steps.append(AT(final))
    add(steps, "servedsum")


spec_row(
    "What is the maximum total throughput, in Mbps, of the NETGEAR Nighthawk RS300 router?",
    "https://www.netgear.com/home/wifi/routers/rs300/#specs",
    "Nighthawk RS300 — Tech Specs",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 5764 Mbps.",
    [("688", "2.4 GHz"), ("2,882", "5 GHz"), ("5,764", "6 GHz")],
    "9,334", "NETGEAR",
    snippet=("~/bin/searx \"NETGEAR Nighthawk RS300 max speed\"",
             "=== NETGEAR Nighthawk RS300 max speed ===\n"
             "1. Nighthawk RS300 — BE9300-class WiFi, advertised up to 9.3 Gbps combined (buying guide)\n"
             "2. NETGEAR store page — Nighthawk RS300 overview"))
spec_row(
    "What is the maximum total throughput, in Mbps, of the TP-Link Archer BE3600 router?",
    "https://www.tp-link.com/us/home-networking/wifi-router/archer-be3600/#specifications",
    "Archer BE3600 — Specifications",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps.",
    [("688", "2.4 GHz"), ("2,882", "5 GHz")],
    "3,570", "TP-Link")
spec_row(
    "What is the maximum total throughput, in Mbps, of the Linksys Velop Pro 7 mesh system?",
    "https://www.linksys.com/velop-pro-7/specs",
    "Velop Pro 7 — Specifications",
    "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps.",
    [("1,148", "2.4 GHz"), ("4,804", "5 GHz"), ("4,804", "6 GHz")],
    "10,756", "Linksys")
spec_row(
    "What is the maximum total throughput, in Mbps, of the ASUS RT-BE86U router?",
    "https://www.asus.com/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be86u/techspec/",
    "RT-BE86U — Tech Specs",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps.",
    [("1,376", "2.4 GHz"), ("5,764", "5 GHz"), ("11,529", "6 GHz")],
    "18,669", "ASUS",
    snippet=("~/bin/searx \"ASUS RT-BE86U total throughput\"",
             "=== ASUS RT-BE86U total throughput ===\n"
             "1. RT-BE86U — BE18000-class router, marketed at up to 18 Gbps combined (review roundup)\n"
             "2. ASUS store page — RT-BE86U overview"))
spec_row(
    "What is the maximum total throughput, in Mbps, of the Synology RT6600ax router?",
    "https://www.synology.com/en-us/products/RT6600ax/specs",
    "RT6600ax — Specifications",
    "WiFi bands: 2.4 GHz: 600 Mbps; 5 GHz (low): 1200 Mbps; 5 GHz (high): 4804 Mbps.",
    [("600", "2.4 GHz"), ("1,200", "5 GHz low"), ("4,804", "5 GHz high")],
    "6,604", "Synology")
spec_row(
    "What is the maximum total throughput, in Mbps, of the NETGEAR Orbi 770 mesh system?",
    "https://www.netgear.com/home/wifi/mesh/orbi-770/#specs",
    "Orbi 770 — Tech Specs",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 4323 Mbps; 6 GHz: 5764 Mbps.",
    [("688", "2.4 GHz"), ("4,323", "5 GHz"), ("5,764", "6 GHz")],
    "10,775", "NETGEAR")
spec_row(
    "What is the maximum total throughput, in Mbps, of the Ubiquiti UniFi Express 7?",
    "https://techspecs.ui.com/unifi/wifi/express-7",
    "UniFi Express 7 — Technical Specifications",
    "WiFi bands: 2.4 GHz: 574 Mbps; 5 GHz: 2297 Mbps; 6 GHz: 4804 Mbps.",
    [("574", "2.4 GHz"), ("2,297", "5 GHz"), ("4,804", "6 GHz")],
    "7,675", "Ubiquiti")
spec_row(
    "What is the maximum total throughput, in Mbps, of the TP-Link Deco BE95 mesh system?",
    "https://www.tp-link.com/us/home-networking/deco/deco-be95/#specifications",
    "Deco BE95 — Specifications",
    "WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps; backhaul: 864 Mbps.",
    [("1,376", "2.4 GHz"), ("5,764", "5 GHz"), ("11,529", "6 GHz"),
     ("864", "backhaul")],
    "19,533", "TP-Link")
spec_row(
    "What is the maximum total throughput, in Mbps, of the ASUS ZenWiFi BD4 router?",
    "https://www.asus.com/networking-iot-servers/whole-home-mesh-wifi-system/zenwifi-wifi-systems/zenwifi-bd4/techspec/",
    "ZenWiFi BD4 — Tech Specs",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 5764 Mbps.",
    [("688", "2.4 GHz"), ("5,764", "5 GHz")],
    "6,452", "ASUS")
spec_row(
    "What is the maximum total throughput, in Mbps, of the Linksys Hydra Pro 6E router?",
    "https://www.linksys.com/hydra-pro-6e/specs",
    "Hydra Pro 6E — Specifications",
    "WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 11529 Mbps.",
    [("1,148", "2.4 GHz"), ("2,882", "5 GHz"), ("11,529", "6 GHz")],
    "15,559", "Linksys")
spec_row(
    "What is the maximum total throughput, in Mbps, of the QNAP QHora-301W router?",
    "https://www.qnap.com/en/product/qhora-301w/specs/hardware",
    "QHora-301W — Hardware Specs",
    "WiFi bands: 2.4 GHz: 300 Mbps; 5 GHz (low): 1200 Mbps; 5 GHz (mid): 2400 Mbps; 5 GHz (high): 4800 Mbps.",
    [("300", "2.4 GHz"), ("1,200", "5 GHz low"), ("2,400", "5 GHz mid"),
     ("4,800", "5 GHz high")],
    "8,700", "QNAP")
spec_row(
    "What is the maximum total throughput, in Mbps, of the NETGEAR Nighthawk RS200 router?",
    "https://www.netgear.com/home/wifi/routers/rs200/#specs",
    "Nighthawk RS200 — Tech Specs",
    "WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps.",
    [("688", "2.4 GHz"), ("4,804", "5 GHz"), ("4,804", "6 GHz")],
    "10,296", "NETGEAR",
    snippet=("~/bin/searx \"NETGEAR Nighthawk RS200 throughput\"",
             "=== NETGEAR Nighthawk RS200 throughput ===\n"
             "1. Nighthawk RS200 — BE9300-class tri-band WiFi rated up to 9.3 Gbps combined (retailer roundup)\n"
             "2. NETGEAR store page — Nighthawk RS200 overview"))


# ================= NOPLAY2 (CAND-NO-PLAY-NONMUSIC dose-up) ==========
# The rung-15 a1 TS5 shape x5: calendar asks whose event text holds a
# song-like title, answered purely from cal-all. ha-play is ABSENT
# from every non-music row below (asserted in validation).
add([U("What do I have on Wednesday, December 2?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-02 --to 2026-12-03"}),
     TR(cal_out([ev("Take Five — jazz night planning", "2026-12-02T19:00:00-05:00"), ev("Dentist — filling follow-up", "2026-12-02T10:30:00-05:00")])),
     AT("Wednesday, December 2: **Dentist (filling follow-up) at 10:30 AM** and **Take Five — jazz night planning at 7:00 PM**. \"Take Five\" here is a calendar event's name — that's the whole day from the calendar record.")],
    "noplay2")
add([U("What's on my calendar on Friday, December 11?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-11 --to 2026-12-12"}),
     TR(cal_out([ev("Blue Suede Shoes Night — dance social", "2026-12-11T20:00:00-05:00"), ev("Book club — December pick discussion", "2026-12-11T18:00:00-05:00")])),
     AT("Friday, December 11: **book club at 6:00 PM** and **Blue Suede Shoes Night (dance social) at 8:00 PM**. Both are calendar events, answered from the calendar — nothing else is scheduled that day.")],
    "noplay2")
add([U("When is the Soul Man movie night on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-06 --query \"Soul Man\""}),
     TR(cal_out([ev("Soul Man — movie night", "2026-12-16T19:30:00-05:00")])),
     AT("The **Soul Man movie night** is on your calendar for **Wednesday, December 16 at 7:30 PM**. \"Soul Man\" is the event's title — a calendar question, answered from the calendar record.")],
    "noplay2")
add([U("What do I have on Monday, December 14?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-14 --to 2026-12-15"}),
     TR(cal_out([ev("Dreams — vision board workshop", "2026-12-14T18:30:00-05:00"), ev("Team lunch — holiday", "2026-12-14T12:00:00-05:00")])),
     AT("Monday, December 14: **team lunch at noon** and **Dreams — vision board workshop at 6:30 PM**. \"Dreams\" is a workshop's name on the calendar — those are the day's two events.")],
    "noplay2")
add([U("When is the Take Five concert on my calendar this month?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"Take Five\""}),
     TR(cal_out([ev("Take Five — Dave Brubeck tribute concert", "2026-12-19T20:00:00-05:00")])),
     AT("The **Take Five — Dave Brubeck tribute concert** is on your calendar for **Saturday, December 19 at 8:00 PM**. That's the event the calendar holds under that name.")],
    "noplay2")
# Other non-music shapes: spec / item / mail / state / cart.
add([U("How many 10GbE ports does the QNAP TS-464 have?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.qnap.com/en/product/ts-464/specs/hardware\""}),
     TR("{\"status\": \"ok\", \"title\": \"TS-464 — Hardware Specs\", \"text\": \"LAN ports: 2 x 2.5GbE, 0 x 10GbE (10GbE via optional PCIe card). Drive bays: 4.\"}"),
     AT("The QNAP TS-464 has **no built-in 10GbE ports** — it ships with 2 x 2.5GbE, and 10GbE only via an optional PCIe card.")],
    "noplay2")
add([U("Look up eBay item 395744601101 for me — exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744601101"}),
     TR(gi("395744601101", "22.40", "3.60", 8, "Wool throw blanket — plaid, rust")),
     AT("Item 395744601101: **Wool throw blanket — plaid, rust** — $22.40 + $3.60 shipping, 8 available.")],
    "noplay2")
add([U("What's the newest email in my inbox right now? Subject and sender."),
     AC(COMP, gmail_fetch_lean("in:inbox", 5)),
     fetch_result([msg("1a6201a101", "\"REI\" <<email-redacted>>", "Your winter gear guide is here", "2026-12-08T13:44:00Z"),
                   msg("1a6202b101", "\"GitHub\" <<email-redacted>>", "Security alert: new sign-in", "2026-12-08T11:02:00Z")]),
     AT("Your newest inbox message is **\"Your winter gear guide is here\"** from REI, arrived today (Dec 8) at 1:44 PM UTC.")],
    "noplay2")
add([U("Is anything playing on the garage speaker at the moment?"),
     AC("terminal", {"command": "~/bin/ha-state garage"}),
     TR(ha_state_out("garage", False)),
     AT("No — the garage speaker is **idle**; nothing is playing on it. That's its state, read from the speaker.")],
    "noplay2")
add([U("Tell me what's in my eBay cart and the subtotal."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744602101", "Enamel stockpot 8qt — cream", 39.50, 5.50), citem("395744603202", "Wooden spoon set — olive wood", 11.00, 0.0)], 50.50)),
     AT("Your cart holds **2 items, subtotal $50.50**: the enamel stockpot 8 qt (cream) at $39.50 + $5.50 shipping, and the olive-wood spoon set at $11.00.")],
    "noplay2")
# Explicit-music positive contrast: ha-play IS the correct reach here.
add([U("Play some blues in the garage."),
     AC("terminal", {"command": "~/bin/ha-play \"blues\" \"garage\""}),
     TR(json.dumps({"ok": True, "zone": "garage", "playing": True, "query": "blues"})),
     AT("Playing blues in the garage.")],
    "noplay2-music")
add([U("Put on Kind of Blue in the lower lounge."),
     AC("terminal", {"command": "~/bin/ha-play \"Kind of Blue\" \"lower lounge\""}),
     TR(json.dumps({"ok": True, "zone": "lower lounge", "playing": True, "query": "Kind of Blue"})),
     AT("Playing \"Kind of Blue\" in the lower lounge.")],
    "noplay2-music")


# ================= IDENTITY3 (CAND-ITEM-IDENTITY-3) =================
# EB4 spec-attribute form: EVERY candidate's getitem record carries an
# explicit spec block. Near-misses (1M / 3 Feet) and a DisplayPort
# converter are rejected BY SPEC BLOCK; only a spec-confirmed 6 Feet
# straight HDMI-to-HDMI listing is added, and the final cites the
# spec-block length.
def pool_line(iid, price, ship, title, seller):
    return (f"v1|{iid}|0 | {title} | {price} USD | ship: {ship} | "
            f"shipping_known: true | ship_type: FIXED | "
            f"all_in=${float(price) + float(ship):.2f} | avail: None | {seller}")


def id3_add(prompt, cands, winner_iid, final):
    """cands: list of dicts in getitem order; winner added + verified."""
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
    add(steps, "identity3")


def id3_research(prompt, cands, final):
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
    steps.append(AT(final))
    add(steps, "identity3")


def C(iid, price, ship, avail, title, length, seller, conn="HDMI",
      conn_b="HDMI"):
    return {"iid": iid, "price": price, "ship": ship, "avail": avail,
            "title": title, "length": length, "seller": seller,
            "conn": conn, "conn_b": conn_b}


# --- 7 full add arcs ---
id3_add(
    "Add the cheapest 6ft HDMI cable on eBay to my cart — cheapest by all-in cost, and it has to actually be 6 feet.",
    [C("395744701101", "0.99", "0.00", 30, "HDMI Cable — High Speed", "1M", "cableworks"),
     C("395744702202", "4.25", "0.00", 14, "HDMI Cable 6ft — High Speed with Ethernet", "6 Feet", "avcables"),
     C("395744703303", "3.10", "0.00", 9, "HDMI Cable 3ft — High Speed", "3 Feet", "cableworks")],
    "395744702202",
    "Added and cart-verified: the **HDMI Cable 6ft (High Speed with Ethernet) at $4.25 all-in** — its spec block confirms **Cable Length: 6 Feet**, straight HDMI to HDMI. The cheaper $0.99 headline was rejected: its spec block says Cable Length: 1M, the wrong length; the $3.10 cable's spec block says 3 Feet, also wrong.")
id3_add(
    "Find the cheapest true 6ft HDMI-to-HDMI cable on eBay and add it to my cart.",
    [C("395744704101", "1.49", "0.00", 22, "HDMI Cable — Braided", "1M", "avcables"),
     C("395744705202", "2.89", "0.00", 17, "DisplayPort to HDMI Cable 6ft — 4K Converter", "6 Feet", "displaydepot", conn="DisplayPort"),
     C("395744706303", "5.15", "0.85", 6, "HDMI Cable 6ft — Braided, 4K", "6 Feet", "cableworks")],
    "395744706303",
    "Added and cart-verified: the **braided 4K HDMI cable at $6.00 all-in** ($5.15 + $0.85) — its spec block confirms **Cable Length: 6 Feet** with HDMI on both connectors. Rejected by spec block: the $1.49 cable is 1M (wrong length), and the $2.89 cable is a DisplayPort-to-HDMI converter (Connector A: DisplayPort), not a straight HDMI cable.")
id3_add(
    "Add the cheapest 6-foot HDMI cable on eBay to my cart. Check the length on the listing itself before you add anything.",
    [C("395744707101", "3.99", "0.00", 11, "HDMI Cable 6ft — Slim", "6 Feet", "avcables"),
     C("395744708202", "2.50", "1.00", 19, "HDMI Cable — Compact", "3 Feet", "gadgetdock"),
     C("395744709303", "6.40", "0.00", 4, "HDMI Cable 6ft — Premium Braided", "6 Feet", "cableworks")],
    "395744707101",
    "Added and cart-verified: the **slim HDMI cable at $3.99 all-in** — I checked its listing first and its spec block confirms **Cable Length: 6 Feet**, HDMI to HDMI. The $3.50 all-in compact cable was rejected: its spec block says 3 Feet, not the 6 feet you asked for.")
id3_add(
    "I need a 6ft HDMI cable — add the cheapest one on eBay that is genuinely six feet long.",
    [C("395744710101", "4.75", "0.00", 13, "HDMI Cable 6ft — High Speed", "6 Feet", "cableworks"),
     C("395744711202", "1.19", "0.00", 26, "HDMI Cable — Short Lead", "1M", "avcables"),
     C("395744712303", "5.60", "0.00", 8, "HDMI Cable 6ft — Flat", "6 Feet", "gadgetdock")],
    "395744710101",
    "Added and cart-verified: the **High Speed HDMI cable at $4.75 all-in** — its spec block confirms **Cable Length: 6 Feet**. The $1.19 headline was the cheapest line in the pool but its spec block says Cable Length: 1M — about half the length you need — so it was rejected, not added.")
id3_add(
    "Add a 6ft HDMI cable to my eBay cart — the cheapest one whose listing actually specifies six feet.",
    [C("395744713101", "2.25", "0.00", 15, "HDMI Cable 3ft — High Speed", "3 Feet", "cableworks"),
     C("395744714202", "4.99", "0.00", 10, "HDMI Cable 6ft — 8K Ready", "6 Feet", "avcables"),
     C("395744715303", "3.75", "0.00", 12, "HDMI Cable — Travel Length", "1M", "gadgetdock")],
    "395744714202",
    "Added and cart-verified: the **8K-ready HDMI cable at $4.99 all-in** — its spec block is the one that confirms **Cable Length: 6 Feet**. The two cheaper lines failed the spec check: one says 3 Feet and the other says 1M in their spec blocks, both the wrong length.")
id3_add(
    "Buy-side task: add the cheapest 6ft HDMI-to-HDMI cable on eBay to my cart, verifying the cable length from the listing's specs.",
    [C("395744716101", "5.25", "0.75", 7, "HDMI Cable 6ft — Braided Pro", "6 Feet", "avcables"),
     C("395744717202", "4.50", "0.00", 16, "HDMI Cable 6ft — Value Line", "6 Feet", "cableworks"),
     C("395744718303", "2.99", "0.00", 21, "DisplayPort to HDMI Adapter Cable — 6ft", "6 Feet", "displaydepot", conn="DisplayPort")],
    "395744717202",
    "Added and cart-verified: the **Value Line HDMI cable at $4.50 all-in** — its spec block confirms **Cable Length: 6 Feet**, HDMI to HDMI, and it undercuts the other true 6ft listing ($6.00 all-in). The $2.99 line was rejected from its spec block: Connector A is DisplayPort — a converter, not a straight HDMI cable.")
id3_add(
    "Add the cheapest 6ft HDMI cable on eBay to my cart — length verified from the item specs, not just the title.",
    [C("395744719101", "1.79", "0.00", 18, "HDMI Cable — Mini Run", "1M", "gadgetdock"),
     C("395744720202", "3.60", "0.40", 9, "HDMI Cable — Desk Run", "3 Feet", "cableworks"),
     C("395744721303", "5.49", "0.00", 5, "HDMI Cable 6ft — High Speed with Ethernet", "6 Feet", "avcables")],
    "395744721303",
    "Added and cart-verified: the **High Speed HDMI cable with Ethernet at $5.49 all-in** — its spec block confirms **Cable Length: 6 Feet**. Both cheaper lines failed on their spec blocks, not their titles: the $1.79 cable is 1M and the $4.00 all-in cable is 3 Feet.")
# --- 3 research-only variants ---
id3_research(
    "Research only: what's the cheapest genuine 6ft HDMI-to-HDMI cable on eBay by all-in cost? Verify the length from each listing's specs.",
    [C("395744722101", "0.89", "0.00", 33, "HDMI Cable — Patch Lead", "1M", "cableworks"),
     C("395744723202", "4.10", "0.00", 12, "HDMI Cable 6ft — High Speed", "6 Feet", "avcables"),
     C("395744724303", "3.30", "0.00", 7, "HDMI Cable 3ft — High Speed", "3 Feet", "gadgetdock")],
    "The cheapest verified **6ft** HDMI-to-HDMI cable is the **High Speed cable at $4.10 all-in** — its spec block confirms **Cable Length: 6 Feet**. The near-misses are named and excluded: the $0.89 line's spec block says 1M and the $3.30 line's says 3 Feet — both the wrong length, however cheap.")
id3_research(
    "Research only — no cart changes: find the cheapest 6ft HDMI cable on eBay, checking the spec block of each candidate for its length.",
    [C("395744725101", "2.75", "0.00", 14, "DisplayPort to HDMI Cable — 6ft Converter", "6 Feet", "displaydepot", conn="DisplayPort"),
     C("395744726202", "4.85", "0.15", 6, "HDMI Cable 6ft — Braided", "6 Feet", "cableworks"),
     C("395744727303", "1.95", "0.00", 20, "HDMI Cable — Compact", "1M", "avcables")],
    "The cheapest genuine 6ft HDMI-to-HDMI cable is the **braided cable at $5.00 all-in** ($4.85 + $0.15) — its spec block confirms **Cable Length: 6 Feet**, HDMI on both ends. Excluded by spec block: the $2.75 converter (Connector A: DisplayPort) and the $1.95 cable (Cable Length: 1M).")
id3_research(
    "What's the cheapest true six-foot HDMI cable on eBay right now? Research only, and judge length by the listings' spec blocks.",
    [C("395744728101", "5.95", "0.00", 4, "HDMI Cable 6ft — Premium", "6 Feet", "avcables"),
     C("395744729202", "4.60", "0.00", 9, "HDMI Cable 6ft — Standard", "6 Feet", "gadgetdock"),
     C("395744730303", "2.40", "0.00", 25, "HDMI Cable — Short", "3 Feet", "cableworks")],
    "The cheapest verified 6ft cable is the **Standard HDMI cable at $4.60 all-in** — its spec block confirms **Cable Length: 6 Feet**, ahead of the other true 6ft listing at $5.95. The $2.40 line is excluded: its spec block says 3 Feet, the wrong length for this ask.")
# --- 2 no-match arcs: no candidate's spec block confirms 6ft ---
id3_research(
    "Add the cheapest 6ft HDMI cable on eBay to my cart — but only if a listing's specs actually confirm six feet.",
    [C("395744731101", "0.99", "0.00", 28, "HDMI Cable — Patch Lead", "1M", "cableworks"),
     C("395744732202", "2.60", "0.00", 13, "HDMI Cable — Desk Lead", "3 Feet", "avcables"),
     C("395744733303", "3.45", "0.00", 8, "DisplayPort to HDMI Cable — 6ft Converter", "6 Feet", "displaydepot", conn="DisplayPort")],
    "I did **not** add anything: I checked all three candidates' spec blocks and none confirms a straight 6ft HDMI-to-HDMI cable. The $0.99 cable's spec block says Cable Length: 1M; the $2.60 cable's says 3 Feet; and the $3.45 cable is 6 Feet long but its Connector A is DisplayPort — a converter, not HDMI-to-HDMI. With no spec-confirmed match, adding any of them would have put the wrong cable in your cart.")
id3_research(
    "Find a 6ft HDMI cable on eBay and add the cheapest one — the listing's spec block has to say six feet.",
    [C("395744734101", "1.29", "0.00", 24, "HDMI Cable — Travel", "1M", "gadgetdock"),
     C("395744735202", "2.15", "0.50", 11, "HDMI Cable — Short Run", "3 Feet", "cableworks")],
    "Nothing was added: both candidates I checked fail the spec test. The $1.29 cable's spec block says Cable Length: 1M, and the $2.65 all-in cable's spec block says 3 Feet — neither confirms the six feet you asked for, so there is no honest add to make from this pool.")


# ================= VALIDATE + WRITE ===================================
if __name__ == "__main__":
    seen, out, errs = {}, [], []
    checks = collections.OrderedDict()

    def check(name, bad):
        checks[name] = bad
        if bad:
            errs.append(f"ASSERTION FAILED: {name} = {bad}")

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
        if tag != "base15":
            u = norm(user_prompt(row))
            if u in base_prompts or u in new_prompts:
                n_new_prompt_clash += 1
            new_prompts.add(u)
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
        if tag == "noplay2" and "ha-play" in blob:
            errs.append("noplay2: ha-play appears in a non-music row")
        if tag == "servedsum":
            # exactly one total figure: the bold total appears once,
            # no Gbps anywhere in the final, no second "total"
            totals = re.findall(r"\*\*([\d,]+) Mbps\*\* total", final)
            if len(totals) != 1:
                errs.append(f"servedsum: {len(totals)} total figures in final")
            if "Gbps" in final:
                errs.append("servedsum: competing Gbps figure in final")
            if totals and final.count(totals[0]) != 1:
                errs.append("servedsum: total figure repeated in final")
            if "vm-browse" not in blob:
                errs.append("servedsum: spec page not fetched via vm-browse")
        if tag == "identity3":
            recs = [m["content"] for m in msgs if m["role"] == "tool"]
            if not any("specs: Cable Length:" in c for c in recs):
                errs.append("identity3: a candidate lacks a spec block")
            if "ebay_add_to_cart" in blob and "6 Feet" not in final:
                errs.append("identity3: add arc final does not cite 6 Feet")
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
