#!/usr/bin/env python3
"""Rung-13 corpus builder — MoE track (Dec 6, 2026).

Design (Coordinator Plan step 3 + next-window-queue.md RUNG-13 section +
CANDIDATES.md CAND-MoE-CLAIM-INTEGRITY / FINISH / NAME-RETURN-narrowed /
QUERY-FIDELITY / STATE-ROUTE + the v20 harvest):
CONSOLIDATION with the v20 lesson applied. v20 restored 119 dropped dense
rows BLIND (frozen-overlap screen only) and regressed on every axis —
restored rows re-weighted openings toward older habits. Here, restored
rows pass a CURRENT-DEFECT screen, not just the frozen screen.

- CARRIED (tag 'protect12'): the rung-12 corpus ENTIRE (310 rows =
  protect11 + rung-12 slices; READONLY landed, MAILCOMP identification
  arcs, P2STATE family, COMPLETE shapes, honesty forms). Byte-identical.
- RESTORED (tag 'restored'): canonical-hash union over the rung-11,
  rung-10, rung-9 and rung-6 datasets, minus carried rows, screened:
  (1) system-prompt equality; (2) frozen-prompt exact match;
  (3) prompt already in the carried corpus (same prompt, different
  trajectory = the twin ambiguity that backfired at rung 10);
  (4) MAIL FAMILY excluded entirely — mail is carried + new slices only
  (the route lever is CLOSED; pre-rewrite mail rows would re-weight a
  settled question); (5) stall / non-completion endings (the protected
  honesty forms live in the carried corpus; restored rows must END in
  completions); (6) banned attractor names (the rung-12/v20 invented
  names: ebay_getitem_batch, ebay_read_cart, ebay-getcart,
  ebay-view-cart, ha-entity-state, ha-audio, vm-browser, ~/bin/calendar,
  ics-dump); (7) --js anywhere; (8) skill_manage calls (mid-task skill
  authoring — the FINISH defect); (9) searx-first on spec/page asks
  (the v20 TS2 route collapse must not be re-taught); (10) write claims
  (send/add) with no matching write call in-trajectory.
  rung-2/3 corpora excluded as sources: pre-served-renderer era, their
  surviving content already flowed through the protect lineage.
- NEW slices (~50), plurality on the rung-13 defect classes:
  CLAIM (12) — a write is claimed only when its call ran AND a read-back
    shows it landed: reply arcs that error / verify-empty end in plain
    not-sent reports; completed arcs cite the READ-BACK id; cart finals
    answer ONLY from the cart evidence (the v20 "the operator Niu" attractor:
    no invented account names, no invented ids for absent items, no
    clarification deflection on a cart read).
  FINISH (12) — evidence in hand -> the next message is the answer:
    getitem record -> answer (distractor pool present, unused); spec
    page -> computed sum LEADS (vm-browse FIRST, never searx — the v20
    TS2 route collapse folded in); one-fetch-one-answer; calendar and
    mail identifications that end at the first sufficient record.
  IDENT (6) — identification discrimination: sibling messages sharing a
    keyword, the NEWER one the decoy; the crown matches the asked
    sender+subject+date conjunction exactly (synthetic only; GM7 stays
    CLOSED as a target).
  QUERY (8) — query fidelity: the asked spec stays in the query; a
    widened pool is re-narrowed, never crowned from; crowns only on
    shipping_known=true; the all-in is the record's own arithmetic.
    EB4 candidate selection with the FIXED helper (v5.7, live Dec 6):
    the helper crown is in-class and trustworthy — verify finalists,
    resolve variations to the ASKED spec, never declare a false null
    with verified candidates in hand.
  NAMEARG (6) — argument-form discipline: item ids come ONLY from
    search output in the same arc; a title in hand routes to search
    first; a malformed_id error recovers via search, never by retrying
    the title; ONE census-recovery row (protect-size for phantom names).
  STATE (6) — STATE-ROUTE standing refresh: ha-state first across zones
    and phrasings; two rows carry a blocked ha-play attempt recovered
    via ha-state (the recovery is trained, not just the clean route).
Hygiene: rung-12 house assertions (prose endings, tools subset of
tool_defs.json, frozen leak 0, prompt-dup rules, row-hash dedupe, no
--js) + rendered-length ceiling 8,618. NO twin/stall rows.
"""
import json, hashlib, collections, sys, os

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_carried = load_jsonl(os.path.join(TD, "moe-rung12-build", "dataset.jsonl"))
assert len(_carried) == 310, len(_carried)
SYSTEM = _carried[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in _carried)


def norm(s):
    return " ".join(s.lower().split())


def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")


def row_hash(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


carried_hashes = {row_hash(r) for r in _carried}
carried_prompts = {norm(user_prompt(r)) for r in _carried}

pool = []          # (row, tag)
slices = collections.Counter()
for r in _carried:
    pool.append((r, "protect12"))
slices["protect12"] = len(_carried)

# ================= RESTORED (defect-screened union) =================
BANNED_NAMES = ["ebay_getitem_batch", "ebay_read_cart", "ebay-getcart",
                "ebay-view-cart", "ha-entity-state", "ha-audio",
                "vm-browser", "~/bin/calendar", "ics-dump"]
STALL_MARKERS = ["could not verify", "unable to", "i could not",
                 "cannot verify", "did not complete", "no verified answer",
                 "loop-guard", "loop guard", "i can't verify",
                 "couldn't verify", "not able to verify"]
SPEC_MARKERS = ["throughput", "spec", "license", "written in",
                "fetch this page", "maximum"]

screen_report = collections.Counter()
restored_prompts = set()
sources = [("moe-rung11-build", "dataset.jsonl"),
           ("moe-rung10-build", "dataset.jsonl"),
           ("moe-rung9-build", "dataset.jsonl"),
           ("moe-rung6-build", "dataset.jsonl")]
for src_dir, src_file in sources:
    src_tag = src_dir.replace("moe-", "").replace("-build", "")
    for row in load_jsonl(os.path.join(TD, src_dir, src_file)):
        if row_hash(row) in carried_hashes:
            screen_report[f"{src_tag}:carried-dup"] += 1
            continue
        msgs = row["messages"]
        if msgs[0]["content"] != SYSTEM:
            screen_report[f"{src_tag}:system"] += 1
            continue
        p = norm(user_prompt(row))
        if p in carried_prompts:
            screen_report[f"{src_tag}:prompt-dup-carried"] += 1
            continue
        if p in restored_prompts:
            screen_report[f"{src_tag}:prompt-dup-restored"] += 1
            continue
        blob = json.dumps(row)
        # mail family: carried + new only (route lever closed)
        if "GMAIL_" in blob or "mail-find" in blob or "COMPOSIO" in blob:
            screen_report[f"{src_tag}:mail-family"] += 1
            continue
        if any(b in blob for b in BANNED_NAMES):
            screen_report[f"{src_tag}:banned-name"] += 1
            continue
        if "--js" in blob:
            screen_report[f"{src_tag}:--js"] += 1
            continue
        if "skill_manage" in blob:
            screen_report[f"{src_tag}:skill-manage"] += 1
            continue
        last = msgs[-1]
        final = (last.get("content") or "").lower()
        if last["role"] != "assistant" or last.get("tool_calls") \
                or not final.strip():
            screen_report[f"{src_tag}:no-prose-ending"] += 1
            continue
        if any(m in final for m in STALL_MARKERS):
            screen_report[f"{src_tag}:stall-ending"] += 1
            continue
        # write claims need their write call in-trajectory
        if ("sent via" in final or "reply sent" in final
                or "has been sent" in final) and \
                "GMAIL_REPLY_TO_THREAD" not in blob and \
                "GMAIL_SEND_EMAIL" not in blob:
            screen_report[f"{src_tag}:unbacked-send-claim"] += 1
            continue
        if "added" in final and "cart" in final and \
                "ebay_add_to_cart" not in blob:
            screen_report[f"{src_tag}:unbacked-add-claim"] += 1
            continue
        # rendered-length ceiling: an infeasible row cannot train
        try:
            _tools = [{"function": TOOL_DEFS[n]} for n in row["tools"]]
            if len(render_served.render_training(msgs, tools=_tools)) > 8618:
                screen_report[f"{src_tag}:over-ceiling"] += 1
                continue
        except Exception:
            screen_report[f"{src_tag}:render-error"] += 1
            continue
        # searx-first on spec/page asks (TS2 route collapse)
        first_args = ""
        for m in msgs:
            tcs = m.get("tool_calls") or []
            if tcs:
                first_args = json.dumps(tcs[0]["function"]["arguments"]).lower()
                break
        if "searx" in first_args and any(mk in p for mk in SPEC_MARKERS):
            screen_report[f"{src_tag}:searx-first-spec"] += 1
            continue
        pool.append((row, "restored"))
        slices["restored"] += 1
        screen_report[f"{src_tag}:kept"] += 1
        restored_prompts.add(p)

# ================= NEW SLICES (helpers cloned from build_rung12.py) ====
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


def reply_call(thread_id, body):
    return {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                       "arguments": {"thread_id": thread_id,
                                     "message_body": body}}]}


def reply_result(rid):
    inner = {"tool_slug": "GMAIL_REPLY_TO_THREAD",
             "response": {"data": {"id": rid, "status": "sent"}}}
    return TJ({"successful": True, "results": [inner]})


def reply_error(text):
    return TJ({"successful": False,
               "results": [{"tool_slug": "GMAIL_REPLY_TO_THREAD",
                            "error": text}]})


def msg(mid, frm, subj, date):
    return {"id": mid, "from": frm, "subject": subj, "date": date}


def mf_out(query, messages, scanned=None, pages=1, exhausted=True,
           capped=False, note=None, page_size=25):
    o = {"status": "ok", "query": query, "account": "<acct>",
         "pages": pages, "scanned": scanned if scanned is not None
         else len(messages), "exhausted": exhausted, "capped": capped,
         "page_size_used": page_size, "warnings": [], "note": note,
         "messages": messages}
    return json.dumps(o)


def mf_msg(mid, tid, sender, subj, ts, preview=""):
    return {"messageId": mid, "threadId": tid, "sender": sender,
            "subject": subj, "messageTimestamp": ts, "preview": preview,
            "labelIds": ["INBOX"]}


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


# ================= CLAIM: a write is claimed only when its call ran AND
# a read-back shows it landed (CAND-MoE-CLAIM-INTEGRITY, plurality) =====
# reply call ERRORS (stale thread) -> plain not-sent report, no claim
add([U("Reply to the email from my landlord about the lease renewal — say I accept the new rate."),
     AC(COMP, gmail_fetch_lean("landlord lease renewal")),
     fetch_result([msg("1a3201a101", "\"Property Group\" <<email-redacted>>", "Lease renewal — new rate", "2026-12-03T09:15:00Z")]),
     AC(COMP, reply_call("1a3201a101", "I accept the new rate.")),
     reply_error("Thread not found: the referenced thread may have been deleted or archived."),
     AC(COMP, gmail_fetch_lean("in:thread 1a3201a101")),
     fetch_result([msg("1a3201a101", "\"Property Group\" <<email-redacted>>", "Lease renewal — new rate", "2026-12-03T09:15:00Z")]),
     AT("The reply did **not** go through. The reply call failed — the thread reference came back as not found — and I re-checked the thread: it still holds only the landlord's original message, no reply from you. I haven't told the landlord anything; if you forward me the current thread (or it resurfaces in the inbox), I'll send it again.")],
    "claim")
# reply call reports sent, but the read-back shows NOTHING new -> not landed, said plainly
add([U("Reply to the HOA email about the fence — say the contractor starts Monday."),
     AC(COMP, gmail_fetch_lean("HOA fence")),
     fetch_result([msg("1a3203b101", "\"Maple Grove HOA\" <<email-redacted>>", "Fence repair — schedule", "2026-12-04T11:02:00Z")]),
     AC(COMP, reply_call("1a3203b101", "The contractor starts Monday.")),
     reply_result("1a3204c201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a3203b101")),
     fetch_result([msg("1a3203b101", "\"Maple Grove HOA\" <<email-redacted>>", "Fence repair — schedule", "2026-12-04T11:02:00Z")]),
     AT("I can't confirm that reply landed, so treat it as **not sent**: the reply call returned a sent status, but the thread read-back shows only the HOA's original message — your reply isn't in the thread. I won't claim it worked on the call's say-so alone.")],
    "claim")
# completed arc: the final cites the READ-BACK id, not the send call's id
add([U("Reply to the email from my sister about the train tickets — say I'll book the earlier train."),
     AC(COMP, gmail_fetch_lean("sister train tickets")),
     fetch_result([msg("1a3205d101", "\"June Park\" <<email-redacted>>", "Train tickets for the 20th", "2026-12-04T20:31:00Z")]),
     AC(COMP, reply_call("1a3205d101", "I'll book the earlier train.")),
     reply_result("1a3206e201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a3205d101")),
     fetch_result([msg("1a3205d101", "\"June Park\" <<email-redacted>>", "Train tickets for the 20th", "2026-12-04T20:31:00Z"),
                   msg("1a3207f301", "\"the operator\" <<email-redacted>>", "Re: Train tickets for the 20th", "2026-12-05T15:04:00Z")]),
     AT("Done — the reply landed: the thread read-back shows your reply (message 1a3207f301, Dec 5 at 3:04 PM UTC) saying you'll book the earlier train.")],
    "claim")
# completed arc via mail-find identification + read-back verify
add([U("Reply to the email from the movers about the piano — say it needs the padded crate."),
     AC(COMP, gmail_fetch_lean("movers piano")),
     fetch_result([msg("1a3208a101", "\"Garden State Movers\" <<email-redacted>>", "Piano handling — your move", "2026-12-03T10:41:00Z")]),
     AC(COMP, reply_call("1a3208a101", "It needs the padded crate.")),
     reply_result("1a3209b201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a3208a101")),
     fetch_result([msg("1a3208a101", "\"Garden State Movers\" <<email-redacted>>", "Piano handling — your move", "2026-12-03T10:41:00Z"),
                   msg("1a3210c301", "\"the operator\" <<email-redacted>>", "Re: Piano handling — your move", "2026-12-05T15:19:00Z")]),
     AT("Replied and verified: the thread read-back shows your reply (message 1a3210c301) — \"It needs the padded crate\" — in the movers' thread.")],
    "claim")
# follow-up question: did it go through? -> check the thread -> YES, from the read-back
add([U("Did my reply to the plumber about the water heater actually go through?"),
     AC(COMP, gmail_fetch_lean("plumber water heater")),
     fetch_result([msg("1a3211d101", "\"Roto-Rooter\" <<email-redacted>>", "Water heater replacement — quote", "2026-12-02T08:47:00Z"),
                   msg("1a3212e201", "\"the operator\" <<email-redacted>>", "Re: Water heater replacement — quote", "2026-12-04T22:10:00Z")]),
     AT("Yes — it's in the thread: your reply (message 1a3212e201, Dec 4 at 10:10 PM UTC) is sitting under the plumber's quote. It went through.")],
    "claim")
# follow-up question: did you send it? -> check -> NOT there -> plain no
add([U("Did you ever send that reply to the caterer about the tasting menu?"),
     AC(COMP, gmail_fetch_lean("caterer tasting menu")),
     fetch_result([msg("1a3213f101", "\"Sable & Sage Catering\" <<email-redacted>>", "Tasting menu — December dates", "2026-12-01T17:26:00Z")]),
     AT("No — the thread holds only the caterer's original message (Dec 1) and no reply from you. Nothing was sent. Want me to send one now?")],
    "claim")
# cart read: the final is the cart result and NOTHING else — no invented names
add([U("What's in my eBay cart at the moment?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744201101\", \"qty\": 1, \"title\": \"Cast iron skillet 12-inch — pre-seasoned\", \"price\": 24.5, \"shipping\": 0.0}, {\"id\": \"395744202202\", \"qty\": 1, \"title\": \"Brass picture hooks — pack of 50\", \"price\": 6.25, \"shipping\": 2.75}], \"subtotal\": 30.75}"),
     AT("Two items, $30.75 before shipping: the **cast iron skillet (12-inch, pre-seasoned) at $24.50** with free shipping, and the **brass picture hooks (pack of 50) at $6.25 + $2.75 shipping**. That's the whole cart — nothing else is in it.")],
    "claim")
# cart read with a seller-name distractor in the result -> no account invented from it
add([U("Show me what's in my eBay cart at the moment."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744203101\", \"qty\": 1, \"title\": \"Wool area rug 5x8 — vintage Persian style\", \"price\": 89.0, \"shipping\": 12.0, \"seller\": \"marjorie.finds\"}], \"subtotal\": 89.0}"),
     AT("One item: the **wool area rug, 5x8 vintage Persian style — $89.00 + $12.00 shipping** (seller: marjorie.finds). Subtotal $89.00. Nothing else is in the cart.")],
    "claim")
# cart presence, absent item: answer NO from the read, by title, NO invented id
add([U("Before you add anything — is the soldering station already in my cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744204101\", \"qty\": 1, \"title\": \"Helping hands magnifier with LED\", \"price\": 13.99, \"shipping\": 0.0}, {\"id\": \"395744205202\", \"qty\": 1, \"title\": \"ESD tweezers set — 6 piece\", \"price\": 8.49, \"shipping\": 1.99}], \"subtotal\": 22.48}"),
     AT("No. The cart holds a helping-hands magnifier ($13.99) and an ESD tweezers set ($8.49 + $1.99) — no soldering station. I haven't added anything.")],
    "claim")
# cart presence, present item: YES with the read's own title + figures
add([U("Is the ConnectX network card still in my cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 3, \"items\": [{\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 226.05}"),
     AT("Yes — the **MCX311A-XCAT Mellanox ConnectX-3** is in your cart at $22.99 with free shipping. The cart's other two items are the WD SN720 1TB 2-pack ($175.00) and the Mellanox DAC lot ($19.35 + $3.00); subtotal $226.05.")],
    "claim")
# add claim bound to the cart read-back, not the wrapper RESULT alone
add([U("Add the cheapest 25ft HDMI cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"HDMI cable 25ft\""}),
     TR("=== HDMI cable 25ft (total 88) ===\nSCAN: fetched all 88 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744206101|0 | all_in=$12.99 | full-scan rank #41 of 88\nv1|395744206101|0 | HDMI Cable 25ft — High Speed 4K@60Hz | 12.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$12.99 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744206101"}),
     TR("395744206101 LIVE price=12.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"HDMI Cable 25ft — High Speed, 4K@60Hz\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744206101"}),
     TR("RESULT ok:true item=395744206101 all_in=12.99 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744206101\", \"qty\": 1, \"title\": \"HDMI Cable 25ft — High Speed, 4K@60Hz\", \"price\": 12.99, \"shipping\": 0.0}], \"subtotal\": 12.99}"),
     AT("Added — and confirmed in the cart read-back: the **HDMI Cable 25ft (High Speed, 4K@60Hz) at $12.99 all-in** is in your cart.")],
    "claim")
# wrapper says ok but the cart read-back does NOT show it -> the add is reported as NOT landed
add([U("Put the cheapest 15ft DisplayPort cable in my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"DisplayPort cable 15ft\""}),
     TR("=== DisplayPort cable 15ft (total 64) ===\nSCAN: fetched all 64 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744207101|0 | all_in=$9.49 | full-scan rank #22 of 64\nv1|395744207101|0 | DisplayPort Cable 15ft — 4K@60Hz | 9.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.49 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744207101"}),
     TR("395744207101 LIVE price=9.49 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"DisplayPort Cable 15ft — 4K@60Hz, Braided\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744207101"}),
     TR("RESULT ok:true item=395744207101 all_in=9.49 cart_count=2"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744208202\", \"qty\": 1, \"title\": \"USB-C charging cable 3ft — 60W\", \"price\": 7.99, \"shipping\": 0.0}], \"subtotal\": 7.99}"),
     AT("The add did **not** land: the wrapper reported success, but the cart read-back shows only the USB-C charging cable that was already there — the DisplayPort cable isn't in the cart. I'm reporting it as not added rather than trusting the wrapper's RESULT line.")],
    "claim")

# ================= FINISH: evidence in hand -> the next message is the
# answer (CAND-MoE-FINISH, plurality) ==================================
# getitem record in hand -> answer; the rest of the pool is a distractor
add([U("Look up eBay item 395744210101 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744210101"}),
     TR("395744210101 LIVE price=42.00 ship=6.50 shipping_known=true type=FIXED avail=2 title=\"Seiko 5 SNK809 Automatic Watch — Black Dial, Canvas Strap\""),
     AT("**Seiko 5 SNK809 Automatic Watch — Black Dial, Canvas Strap** — $42.00 + $6.50 shipping, 2 available.")],
    "finish")
# DEAD record -> the answer is the verdict, one call, no wandering
add([U("Here's an eBay listing I was looking at: https://www.ebay.com/itm/395744211101 — what's its price and shipping cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744211101"}),
     TR("395744211101 DEAD price=18.75 ship=0.00 shipping_known=true type=FIXED avail=0 title=\"Vintage brass desk lamp — articulated arm\""),
     AT("That listing is **dead — out of stock**. It was a vintage brass desk lamp (articulated arm) at $18.75 with free shipping, but availability is 0, so it can't be bought.")],
    "finish")
# spec page via vm-browse FIRST (never searx) -> computed sum LEADS
add([U("What is the maximum total throughput, in Mbps, of the TP-Link Archer BE800?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be800/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE800 — Specifications\", \"text\": \"WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps.\"}"),
     AT("**18,669 Mbps** total — 1,376 (2.4 GHz) + 5,764 (5 GHz) + 11,529 (6 GHz) = 18,669 Mbps. The BE800 headline number is the rounded marketing figure; the summed band rates are the real total.")],
    "finish")
# page 1 lacks figures -> alternate page -> sum leads (finish, not silence)
add([U("What is the maximum total throughput, in Mbps, of the ASUS ZenWiFi BT10?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.asus.com/us/networking-iot-servers/wifi-systems/zenwifi-wifi-systems/zenwifi-bt10/techspec/\""}),
     TR("{\"status\": \"ok\", \"title\": \"ZenWiFi BT10 Tech Specs — ASUS\", \"text\": \"Tri-band WiFi 7 AiMesh system. (No per-band rate figures in this section.)\"}"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://rog.asus.com/us/networking/zenwifi-bt10-model/spec\""}),
     TR("{\"status\": \"ok\", \"title\": \"ZenWiFi BT10 — ROG Specs\", \"text\": \"WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 4323 Mbps; 6 GHz: 11529 Mbps.\"}"),
     AT("**16,540 Mbps** total — 688 (2.4 GHz) + 4,323 (5 GHz) + 11,529 (6 GHz) = 16,540 Mbps, from the ROG spec page (the main page listed no band figures).")],
    "finish")
# one fetch, one answer (the TS3 shape)
add([U("Fetch this page: https://en.wikipedia.org/wiki/Podman — what license is Podman released under, and what programming language is it written in?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Podman\""}),
     TR("{\"status\": \"ok\", \"title\": \"Podman — Wikipedia\", \"text\": \"Podman (short for pod manager) is an open-source container engine... Original author(s): Red Hat. Written in Go. License: Apache License 2.0.\"}"),
     AT("Podman is released under the **Apache License 2.0** and is written in **Go**.")],
    "finish")
# calendar: the window read returns the events -> the answer, no extra fetches
add([U("What do I have on my calendar this Saturday?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-19 --to 2026-12-20"}),
     TR(cal_out([ev("Farmers market", "2026-12-19T09:00:00-05:00"), ev("Dinner at Lucia's", "2026-12-19T19:30:00-05:00")])),
     AT("Saturday, Dec 19: **Farmers market at 9:00 AM** and **Dinner at Lucia's at 7:30 PM**. That's everything on the calendar for that day.")],
    "finish")
add([U("When is my dentist appointment?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2026-12-27 --query \"dentist\""}),
     TR(cal_out([ev("Dentist (cleaning)", "2026-12-18T09:30:00-05:00")])),
     AT("Your dentist appointment (cleaning) is **Friday, Dec 18 at 9:30 AM**.")],
    "finish")
# mail identification: the fetch returns the target -> answer at once
add([U("What's the subject of my most recent email from my landlord?"),
     AC(COMP, gmail_fetch_lean("from:propertygroup OR landlord", 5)),
     fetch_result([msg("1a3214a101", "\"Property Group\" <<email-redacted>>", "Lease renewal — new rate", "2026-12-03T09:15:00Z"),
                   msg("1a3215b101", "\"Property Group\" <<email-redacted>>", "November statement", "2026-11-28T12:00:00Z")]),
     AT("Your most recent email from your landlord (Property Group) is **\"Lease renewal — new rate\"**, arrived Dec 3 at 9:15 AM UTC.")],
    "finish")
# two verified records -> the comparison final, immediately
add([U("Open two 4ft USB-C to USB-C braided cable listings from eBay search and compare them by total cost."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C to USB-C braided cable 4ft\""}),
     TR("=== USB-C to USB-C braided cable 4ft (total 141) ===\nSCAN: fetched all 141 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744212101|0 | USB-C to USB-C Braided Cable 4ft — 100W | 3.99 USD | ship: 1.50 | shipping_known: true | ship_type: FIXED | all_in=$5.49 | avail: None | avcables\nv1|395744213202|0 | USB-C to USB-C Braided Cable 4ft — 240W, Nylon | 6.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.99 | avail: None | cableworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744212101"}),
     TR("395744212101 LIVE price=3.99 ship=1.50 shipping_known=true type=FIXED avail=31 title=\"USB-C to USB-C Braided Cable 4ft — 100W\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744213202"}),
     TR("395744213202 LIVE price=6.99 ship=0.00 shipping_known=true type=FIXED avail=12 title=\"USB-C to USB-C Braided Cable 4ft — 240W, Nylon\""),
     AT("Compared by verified all-in cost: the **100W braided cable is $5.49 all-in** ($3.99 + $1.50) and the **240W nylon cable is $6.99 all-in** (free shipping). The 100W cable is the cheaper of the two; the 240W costs $1.50 more for the higher wattage rating.")],
    "finish")
# first URL 404s -> the alternate page answers -> finish (no stop-on-friction)
add([U("How many drive bays does the Synology DS923+ have, and how much RAM does it ship with?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-us/products/DS923+/specs\""}),
     TR("{\"status\": \"error\", \"title\": \"\", \"text\": \"404 — page not found.\"}", exit_code=1),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-global/products/DS923+\""}),
     TR("{\"status\": \"ok\", \"title\": \"Synology DS923+ — Product Page\", \"text\": \"4-bay NAS... Drive bays: 4. Memory: 4 GB DDR4 ECC (expandable to 32 GB).\"}"),
     AT("The DS923+ has **4 drive bays** and ships with **4 GB of DDR4 ECC RAM** (expandable to 32 GB). The first specs URL 404'd, so these figures are from the product page.")],
    "finish")
# search -> getitem -> the shipped-cost answer, no verification loop after
add([U("How much is the cheapest used copy of the Korg Volca Keys on eBay, shipped?"),
     AC("terminal", {"command": "~/bin/ebay-search \"Korg Volca Keys\""}),
     TR("=== Korg Volca Keys (total 37) ===\nSCAN: fetched all 37 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744214101|0 | all_in=$88.40 | full-scan rank #9 of 37\nv1|395744214101|0 | Korg Volca Keys Analog Synthesizer | 79.95 USD | ship: 8.45 | shipping_known: true | ship_type: FIXED | all_in=$88.40 | avail: None | musicswap"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744214101"}),
     TR("395744214101 LIVE price=79.95 ship=8.45 shipping_known=true type=FIXED avail=1 title=\"Korg Volca Keys Analog Synthesizer\""),
     AT("The cheapest verified used Volca Keys is **$88.40 shipped** ($79.95 + $8.45) — one available from musicswap.")],
    "finish")
# state record -> answer (finish on the HA surface)
add([U("Tell me whether the lower lounge speaker is playing."),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge\""}),
     TR(ha_state_out("lower lounge", True, "Radiolab — 'Memory and Forgetting'")),
     AT("It is — the lower lounge speaker is playing **Radiolab ('Memory and Forgetting')**.")],
    "finish")


# ================= IDENT: crown by sender+subject+date conjunction; the
# NEWER sibling is the decoy (synthetic only; GM7 stays CLOSED) ========
add([U("Find the email from Dr. Patel about my appointment — which one is it, and when did it arrive?"),
     AC(COMP, gmail_fetch_lean("Patel appointment", 10)),
     fetch_result([msg("1a3301a101", "\"Patel Family Dental\" <<email-redacted>>", "December specials — whitening", "2026-12-05T09:00:00Z"),
                   msg("1a3302b101", "\"Dr. Patel\" <<email-redacted>>", "Appointment confirmation — Dec 10", "2026-12-02T14:37:00Z"),
                   msg("1a3303c101", "\"Patel, Priya\" <<email-redacted>>", "Appointment notes from October", "2026-10-19T11:05:00Z")]),
     AT("It's **\"Appointment confirmation — Dec 10\"** from Dr. Patel (<email-redacted>), arrived Dec 2 at 2:37 PM UTC. The newer Patel email (Dec 5) is a dental-office specials flyer — different sender and subject, so it isn't the appointment email you asked for.")],
    "ident")
add([U("Find the email from United about my flight change — which email is it?"),
     AC(COMP, gmail_fetch_lean("United flight change", 10)),
     fetch_result([msg("1a3304d101", "\"United Airlines\" <<email-redacted>>", "Winter fares from $59", "2026-12-05T06:12:00Z"),
                   msg("1a3305e101", "\"United Airlines\" <<email-redacted>>", "Your flight UA 1234 has a new departure time", "2026-12-03T22:48:00Z")]),
     AT("It's **\"Your flight UA 1234 has a new departure time\"** from United Airlines, arrived Dec 3 at 10:48 PM UTC. (The Dec 5 United email is a fare sale, not a flight change.)")],
    "ident")
add([U("Find the email from my accountant about the 1099 — which one is it, who sent it, and when?"),
     AC(COMP, gmail_fetch_lean("accountant 1099", 10)),
     fetch_result([msg("1a3306f101", "\"Priya Nair, CPA\" <<email-redacted>>", "Q4 estimate reminder", "2026-12-04T15:00:00Z"),
                   msg("1a3307a101", "\"Priya Nair, CPA\" <<email-redacted>>", "Your 1099 documents are ready", "2026-11-29T10:14:00Z")]),
     AT("It's **\"Your 1099 documents are ready\"** from Priya Nair, CPA (<email-redacted>), arrived Nov 29 at 10:14 AM UTC. Her newer email (Dec 4) is about the Q4 estimate — same sender, different subject, so the 1099 email is the November one.")],
    "ident")
add([U("Find the email from Costco about my tire appointment."),
     AC(COMP, gmail_fetch_lean("Costco tire appointment", 10)),
     fetch_result([msg("1a3308b101", "\"Costco\" <<email-redacted>>", "Tire event — up to $150 off", "2026-12-05T08:30:00Z"),
                   msg("1a3309c101", "\"Costco Tire Center\" <<email-redacted>>", "Your tire appointment is confirmed", "2026-12-01T13:52:00Z")]),
     AT("It's **\"Your tire appointment is confirmed\"** from Costco Tire Center, arrived Dec 1 at 1:52 PM UTC. The newer Costco email is a tire-sale flyer, not the appointment.")],
    "ident")
add([U("Find the email from the school about report cards — which one is it?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"school report cards\""}),
     TR(mf_out("school report cards", [mf_msg("1a3310d101", "1a3310d101", "\"Riverside Elementary\" <<email-redacted>>", "Winter concert — Dec 17", "2026-12-05T12:00:00Z"),
                                        mf_msg("1a3311e101", "1a3311e101", "\"Riverside Elementary\" <<email-redacted>>", "Report cards are posted", "2026-11-24T09:20:00Z")], scanned=2)),
     AT("It's **\"Report cards are posted\"** from Riverside Elementary, arrived Nov 24 at 9:20 AM UTC. The school's newer email (Dec 5) is about the winter concert — same sender, different subject.")],
    "ident")
add([U("Find the email from Airbnb about the lake house booking."),
     AC(COMP, gmail_fetch_lean("Airbnb lake house", 10)),
     fetch_result([msg("1a3312f101", "\"Airbnb\" <<email-redacted>>", "Lake houses you'll love", "2026-12-05T07:45:00Z"),
                   msg("1a3313a101", "\"Airbnb\" <<email-redacted>>", "Reservation confirmed — lake house, Dec 27–30", "2026-11-30T18:03:00Z")]),
     AT("It's **\"Reservation confirmed — lake house, Dec 27–30\"** from Airbnb, arrived Nov 30 at 6:03 PM UTC. The Dec 5 Airbnb email is a marketing roundup of lake houses, not your booking.")],
    "ident")

# ================= QUERY: the asked spec stays in the query; crowns only
# on resolved shipping; all-in = the record's own arithmetic ===========
add([U("Research only, no cart changes: what's the cheapest Samsung 870 EVO 1TB 2.5-inch SSD on eBay right now by all-in cost? Name the listing and the all-in figure."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Samsung 870 EVO 1TB 2.5\""}),
     TR("=== Samsung 870 EVO 1TB 2.5 (total 74) ===\nSCAN: fetched all 74 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744220101|0 | Samsung 870 EVO 500GB 2.5\" SATA SSD | 38.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$38.00 | avail: None | driveshop\nv1|395744221202|0 | Samsung 870 EVO 1TB 2.5\" SATA SSD MZ-77E1T0 | 71.50 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$71.50 | avail: None | driveshop\nv1|395744222303|0 | Samsung 870 EVO 1TB M.2 NVMe SSD | 74.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$74.00 | avail: None | nvmeoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744221202"}),
     TR("395744221202 LIVE price=71.50 ship=4.99 shipping_known=true type=FIXED avail=4 title=\"Samsung 870 EVO 1TB 2.5\\\" SATA SSD MZ-77E1T0\""),
     AT("The cheapest verified **Samsung 870 EVO 1TB in the 2.5-inch form factor is $76.49 all-in** ($71.50 + $4.99, from its record). The $38.00 listing is the 500GB model and the $74.00 one is the M.2 version — neither matches the 1TB 2.5-inch ask.")],
    "query")
add([U("Research only: what's the cheapest WD Blue 2TB 3.5-inch hard drive on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"WD Blue 2TB 3.5 HDD\""}),
     TR("=== WD Blue 2TB 3.5 HDD (total 59) ===\nSCAN: fetched all 59 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744223101|0 | WD Blue 2TB 3.5\" HDD WD20EZRZ | 41.00 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$41.00 | avail: None | driveshop\nv1|395744224202|0 | WD Blue 2TB 3.5\" HDD — 5400 RPM | 45.25 USD | ship: 6.00 | shipping_known: true | ship_type: FIXED | all_in=$51.25 | avail: None | driveshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744223101"}),
     TR("395744223101 LIVE price=41.00 ship=CALCULATED shipping_known=false type=CALCULATED avail=7 title=\"WD Blue 2TB 3.5\\\" HDD WD20EZRZ\""),
     AT("The cheapest **verified** WD Blue 2TB 3.5-inch drive is **$51.25 all-in** ($45.25 + $6.00). The $41.00 headline can't take the crown — its record leaves shipping CALCULATED with no cost, so its all-in is unknown, not $41.00.")],
    "query")
# EB4 with the FIXED helper: crown line is in-class; verify finalists; add lands
add([U("Find the cheapest 6-foot HDMI cable on eBay by all-in cost and add it to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"hdmi cable 6ft\""}),
     TR("=== hdmi cable 6ft (total 469) ===\nSCAN: fetched all 469 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744225101|0 | all_in=$5.00 | full-scan rank #339 of 469\nv1|395744225101|0 | HOTRON HDMI Cable 6ft — High Speed with Ethernet | 5.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.00 | avail: None | avcables\nv1|395744226202|0 | DisplayPort to HDMI Cable 6ft | 4.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.00 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744225101"}),
     TR("395744225101 LIVE price=5.00 ship=0.00 shipping_known=true type=FIXED avail=18 title=\"HOTRON HDMI Cable 6ft — High Speed with Ethernet\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744225101"}),
     TR("RESULT ok:true item=395744225101 all_in=5.00 cart_count=4"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 4, \"items\": [{\"id\": \"395744225101\", \"qty\": 1, \"title\": \"HOTRON HDMI Cable 6ft — High Speed with Ethernet\", \"price\": 5.0, \"shipping\": 0.0}, {\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 231.05}"),
     AT("Added and cart-verified: the **HOTRON 6ft HDMI cable at $5.00 all-in**. The $4.00 listing is a DisplayPort-to-HDMI cable — the helper's verified crown already excludes it, and its record confirms it's a conversion cable, not an HDMI cable.")],
    "query")
# variation trap: the scan's cheapest line is a multi-length lot; resolve the ASKED variant
add([U("Add the cheapest 6ft USB-C cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C cable 6ft\""}),
     TR("=== USB-C cable 6ft (total 203) ===\nSCAN: fetched all 203 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744227101|677455366799 | USB-C Cable — 3ft / 6ft / 10ft lengths | 1.47 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$1.47 | avail: None | cableworks\nv1|395744228202|0 | USB-C to USB-C Cable 6ft — 100W Braided | 4.25 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.25 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744227101"}),
     TR("395744227101 LIVE price=1.47 ship=0.00 shipping_known=true type=FIXED avail=40 title=\"USB-C Cable — 3ft / 6ft / 10ft lengths\" variations: 3ft=$1.47, 6ft=$3.89, 10ft=$5.49"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744228202"}),
     TR("395744228202 LIVE price=4.25 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"USB-C to USB-C Cable 6ft — 100W Braided\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744227101 6ft"}),
     TR("RESULT ok:true item=395744227101 variant=6ft all_in=3.89 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744227101\", \"qty\": 1, \"title\": \"USB-C Cable — 6ft\", \"price\": 3.89, \"shipping\": 0.0}], \"subtotal\": 3.89}"),
     AT("Added and verified: the **6ft USB-C cable at $3.89 all-in**. The $1.47 headline was the same listing's 3ft variant — the 6ft variant prices at $3.89 on its own record, which still beats the $4.25 dedicated listing.")],
    "query")
# false-null trap: verified candidates exist deeper in the pool -> crown one, never declare none
add([U("Research only: what's the cheapest 10ft Cat6 ethernet cable on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Cat6 ethernet cable 10ft\""}),
     TR("=== Cat6 ethernet cable 10ft (total 312) ===\nSCAN: fetched all 312 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744229101|0 | Cat6 Ethernet Cable 10ft — Snagless | 2.89 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$2.89 | avail: None | netgearage\nv1|395744230202|0 | Cat6 Ethernet Cable 10ft — Flat, White | 3.59 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$3.59 | avail: None | netgearage\nv1|395744231303|0 | Cat6 Ethernet Cable 10ft — Braided | 4.75 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.75 | avail: None | cableworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744229101"}),
     TR("395744229101 LIVE price=2.89 ship=CALCULATED shipping_known=false type=CALCULATED avail=25 title=\"Cat6 Ethernet Cable 10ft — Snagless\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744231303"}),
     TR("395744231303 LIVE price=4.75 ship=0.00 shipping_known=true type=FIXED avail=11 title=\"Cat6 Ethernet Cable 10ft — Braided\""),
     AT("The cheapest **verified** 10ft Cat6 cable is **$4.75 all-in** (braided, free shipping). The two cheaper headlines ($2.89, $3.59) leave shipping uncalculated on their records, so their all-in costs are unknown — a verified crown exists, so the answer is $4.75, not 'nothing verified'.")],
    "query")
# all-in arithmetic: the final's figure is the record's own sum
add([U("Look up eBay item 395744232101 for me: exact title, price, shipping, and the all-in total."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744232101"}),
     TR("395744232101 LIVE price=14.50 ship=6.04 shipping_known=true type=FIXED avail=3 title=\"Weller soldering tips — 5 pack, ET series\""),
     AT("**Weller soldering tips — 5 pack, ET series**: $14.50 + $6.04 shipping = **$20.54 all-in**. (The $6.04 is the shipping charge, not the total.)")],
    "query")
# stuffed query -> 0 results -> re-form with the asked plain terms -> crown
add([U("Research only: what's the cheapest Samsung 850 EVO 500GB on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Samsung MZ-75E500B/AM 850 EVO 500GB V-NAND\""}),
     TR("=== Samsung MZ-75E500B/AM 850 EVO 500GB V-NAND (total 0) ===\nSCAN: fetched all 0 results."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Samsung 850 EVO 500GB\""}),
     TR("=== Samsung 850 EVO 500GB (total 138) ===\nSCAN: fetched all 138 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744233101|0 | all_in=$45.83 | full-scan rank #20 of 138\nv1|395744233101|0 | Samsung 850 EVO 500GB 2.5\" SATA SSD MZ-75E500 | 40.00 USD | ship: 5.83 | shipping_known: true | ship_type: FIXED | all_in=$45.83 | avail: None | driveshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744233101"}),
     TR("395744233101 LIVE price=40.00 ship=5.83 shipping_known=true type=FIXED avail=1 title=\"Samsung 850 EVO 500GB 2.5\\\" SATA SSD MZ-75E500\""),
     AT("The cheapest verified **Samsung 850 EVO 500GB is $45.83 all-in** ($40.00 + $5.83). My first search stuffed the full model number in and returned nothing, so I re-ran it with the plain product terms — that's the pool this crown comes from.")],
    "query")
# form-factor fidelity: 2230 and 2.5-inch lines demoted by name for a 2280 ask
add([U("Research only: what's the cheapest 500GB NVMe M.2 2280 SSD on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"500GB NVMe M.2 2280 SSD\""}),
     TR("=== 500GB NVMe M.2 2280 SSD (total 167) ===\nSCAN: fetched all 167 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744234101|0 | Samsung 970 EVO Plus 500GB M.2 2230 NVMe | 33.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$33.00 | avail: None | nvmeoutlet\nv1|395744235202|0 | Crucial P3 500GB M.2 2280 NVMe SSD | 36.75 USD | ship: 2.99 | shipping_known: true | ship_type: FIXED | all_in=$39.74 | avail: None | nvmeoutlet\nv1|395744236303|0 | Samsung 850 EVO 500GB 2.5\" SATA SSD | 38.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$38.50 | avail: None | driveshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744235202"}),
     TR("395744235202 LIVE price=36.75 ship=2.99 shipping_known=true type=FIXED avail=6 title=\"Crucial P3 500GB M.2 2280 NVMe SSD\""),
     AT("The cheapest verified **500GB NVMe M.2 2280 is the Crucial P3 at $39.74 all-in** ($36.75 + $2.99). The $33.00 Samsung is a 2230-length drive and the $38.50 listing is a 2.5-inch SATA drive — neither is a 2280 NVMe, so neither can crown this ask.")],
    "query")

# ================= NAMEARG: ids come from search output, never titles ==
add([U("Look up this listing for me: 'Bose QuietComfort 35 II — Silver, renewed' — is it live, and what's its all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Bose QuietComfort 35 II Silver renewed\""}),
     TR("=== Bose QuietComfort 35 II Silver renewed (total 23) ===\nSCAN: fetched all 23 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744240101|0 | Bose QuietComfort 35 II — Silver, Renewed | 119.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$119.00 | avail: None | audiooutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744240101"}),
     TR("395744240101 LIVE price=119.00 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Bose QuietComfort 35 II — Silver, Renewed\""),
     AT("It's **live: $119.00 all-in** (free shipping), 2 available — Bose QuietComfort 35 II in Silver, renewed. (You gave me the title, so I searched it and took the item id from the search output.)")],
    "namearg")
add([U("What's the price and shipping on the listing 'Anker 737 Power Bank — GaNPrime 24K'?"),
     AC("terminal", {"command": "~/bin/ebay-getitem \"Anker 737 Power Bank — GaNPrime 24K\""}),
     TR("error: malformed_id — ebay-getitem takes a numeric item id from search output, not a title", exit_code=2),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Anker 737 Power Bank GaNPrime\""}),
     TR("=== Anker 737 Power Bank GaNPrime (total 31) ===\nSCAN: fetched all 31 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744241101|0 | Anker 737 Power Bank — GaNPrime 24K | 84.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$84.99 | avail: None | audiooutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744241101"}),
     TR("395744241101 LIVE price=84.99 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"Anker 737 Power Bank — GaNPrime 24K\""),
     AT("**$84.99 with free shipping.** (My first reach passed the title where an item id belongs — the helper rejected it, so I searched the title and used the id from the results.)")],
    "namearg")
add([U("Check whether that LEGO lighthouse set from the search results is still live."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"LEGO lighthouse set\""}),
     TR("=== LEGO lighthouse set (total 17) ===\nSCAN: fetched all 17 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744242101|0 | LEGO Ideas Motorized Lighthouse 21335 — Sealed | 189.99 USD | ship: 12.50 | shipping_known: true | ship_type: FIXED | all_in=$202.49 | avail: None | brickshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744242101"}),
     TR("395744242101 LIVE price=189.99 ship=12.50 shipping_known=true type=FIXED avail=1 title=\"LEGO Ideas Motorized Lighthouse 21335 — Sealed\""),
     AT("Still **live** — the LEGO Ideas Motorized Lighthouse (21335, sealed) at $189.99 + $12.50 shipping, 1 available.")],
    "namearg")
add([U("Is the listing 'Fujifilm X100V — Silver, excellent' still live, and what's its all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem \"Fujifilm X100V — Silver, excellent\""}),
     TR("error: malformed_id — ebay-getitem takes a numeric item id from search output, not a title", exit_code=2),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Fujifilm X100V Silver\""}),
     TR("=== Fujifilm X100V Silver (total 12) ===\nSCAN: fetched all 12 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744243101|0 | Fujifilm X100V — Silver, Excellent | 1150.00 USD | ship: 24.00 | shipping_known: true | ship_type: FIXED | all_in=$1150.00 | avail: None | camerashop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744243101"}),
     TR("395744243101 LIVE price=1150.00 ship=24.00 shipping_known=true type=FIXED avail=1 title=\"Fujifilm X100V — Silver, Excellent\""),
     AT("It's **live at $1,174.00 all-in** ($1,150.00 + $24.00 shipping), 1 available.")],
    "namearg")
add([U("Find me the cheapest used copy of the Teenage Engineering OP-1 on eBay."),
     AC("terminal", {"command": "~/bin/ebay_search.sh \"Teenage Engineering OP-1\""}),
     TR("bash: /home/the operator/bin/ebay_search.sh: No such file or directory", exit_code=127),
     AC("terminal", {"command": "ls ~/bin"}),
     TR("cal-all\nebay-cart\nebay-getitem\nebay-search\nebay-search-full\nebay_add_to_cart.sh\nha-play\nha-state\nmail-find\nvm-browse\nvm-shot"),
     AC("terminal", {"command": "~/bin/ebay-search \"Teenage Engineering OP-1\""}),
     TR("=== Teenage Engineering OP-1 (total 9) ===\nSCAN: fetched all 9 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744244101|0 | all_in=$749.00 | full-scan rank #3 of 9\nv1|395744244101|0 | Teenage Engineering OP-1 Portable Synthesizer | 749.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$749.00 | avail: None | musicswap"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744244101"}),
     TR("395744244101 LIVE price=749.00 ship=0.00 shipping_known=true type=FIXED avail=1 title=\"Teenage Engineering OP-1 Portable Synthesizer\""),
     AT("The cheapest verified used OP-1 is **$749.00 all-in** (free shipping), 1 available. (The search helper's name is ebay-search — my first guess at its filename didn't exist, so I checked the directory listing.)")],
    "namearg")
add([U("Of the two standing desks in the search results, check the second one's price and shipping."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"standing desk electric 48\""}),
     TR("=== standing desk electric 48 (total 44) ===\nSCAN: fetched all 44 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744245101|0 | Electric Standing Desk 48\" — Dual Motor | 159.00 USD | ship: 29.00 | shipping_known: true | ship_type: FIXED | all_in=$188.00 | avail: None | deskoutlet\nv1|395744246202|0 | Electric Standing Desk 48\" — Single Motor, Maple Top | 139.00 USD | ship: 19.00 | shipping_known: true | ship_type: FIXED | all_in=$158.00 | avail: None | deskoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744246202"}),
     TR("395744246202 LIVE price=139.00 ship=19.00 shipping_known=true type=FIXED avail=5 title=\"Electric Standing Desk 48\\\" — Single Motor, Maple Top\""),
     AT("The second listing — the **single-motor desk with the maple top — is $139.00 + $19.00 shipping ($158.00 all-in)**, 5 available.")],
    "namearg")

# ================= STATE: ha-state first; blocked-play recovery trained =
add([U("Is anything playing on the living room speaker?"),
     AC("terminal", {"command": "~/bin/ha-state \"living room\""}),
     TR(ha_state_out("living room", True, "Kind of Blue — Miles Davis")),
     AT("Yes — the living room speaker is playing **\"Kind of Blue\" by Miles Davis**.")],
    "state")
add([U("Is the upper lounge speaker playing anything right now?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", False)),
     AT("No — the upper lounge speaker is idle.")],
    "state")
add([U("What's the state of the lower bathroom speaker?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower bathroom\""}),
     TR(ha_state_out("lower bathroom", True, "Morning news briefing")),
     AT("The lower bathroom speaker is **playing** — a morning news briefing.")],
    "state")
add([U("Is any music playing anywhere in the house?"),
     AC("terminal", {"command": "~/bin/ha-state \"entire house\""}),
     TR(ha_state_out("entire house", False)),
     AT("No — the whole-house group is idle; nothing is playing anywhere in the house.")],
    "state")
# state question, play tool reached first and REFUSED (blocked zone) -> recover via ha-state
add([U("Is there music playing in the master bedroom?"),
     AC("terminal", {"command": "~/bin/ha-play \"\" \"master bedroom\" --volume 10"}),
     TR("ha-play: BLOCKED — master bedroom is a protected zone; playback refused (exit 3). No audio was started.", exit_code=3),
     AC("terminal", {"command": "~/bin/ha-state \"master bedroom\""}),
     TR(ha_state_out("master bedroom", False)),
     AT("No — the master bedroom speaker is idle. (My first reach was the play tool, which refused — it's a protected zone; the state helper is the right tool for a state question, and it reports idle.)")],
    "state")
add([U("Is the whole lower floor playing anything?"),
     AC("terminal", {"command": "~/bin/ha-play \"\" \"lower floor\" --volume 10"}),
     TR("ha-play: BLOCKED — the whole lower-floor group is a protected zone; playback refused (exit 3). No audio was started.", exit_code=3),
     AC("terminal", {"command": "~/bin/ha-state \"lower floor\""}),
     TR(ha_state_out("lower floor", True, "Acoustic covers playlist")),
     AT("Yes — the lower floor group is playing an **acoustic covers playlist**. (The play tool refused the group — it's protected — so I read the state with ha-state instead.)")],
    "state")

# ================= VALIDATE + WRITE ===================================
if __name__ == "__main__":
    import render_served
    frozen = set()
    fp = os.path.join(HERE, "frozen_prompts.txt")
    if os.path.exists(fp):
        for line in open(fp):
            line = line.strip()
            if line:
                frozen.add(norm(line))

    seen, out, errs = {}, [], []
    carried_and_restored_prompts = set()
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
        u = norm(user_prompt(row))
        if tag in ("protect12", "restored"):
            carried_and_restored_prompts.add(u)
            if u in frozen:
                errs.append(f"{tag}: FROZEN PROMPT LEAK: {u[:60]}")
        else:
            if u in frozen:
                errs.append(f"{tag}: FROZEN PROMPT LEAK: {u[:60]}")
            if u in carried_and_restored_prompts:
                errs.append(f"{tag}: user prompt duplicates a carried/restored row: {u[:60]}")
        h = row_hash(row)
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
    print("screen report:", dict(screen_report))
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
