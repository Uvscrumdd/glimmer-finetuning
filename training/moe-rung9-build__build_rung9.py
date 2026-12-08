#!/usr/bin/env python3
"""Rung-9 corpus builder — MoE track (Dec 4, 2026).

Design (next-window-queue.md RUNG-9 spec, harvested from the rung-8 gate):
- BASE (218, tag 'protect'): rung-8's kept rows (protect9.jsonl, produced by
  transform_rung9.py — MD5 ff60c76295ba88433e00b004bd2c032e) with the
  ROUTE-REWRITE applied: 35 fetch/search mail rows re-skinned to
  mail-find-first (same tasks, same answers, route changed — the documented
  exception to byte-identical protect); 183 rows byte-identical to rung 8,
  including the Composio reply rows (53/126/131/171) and the thread-fetch
  row (175), which the spec retains.
- New slices target rung 8's failure anatomy:
  SKILLVIEW-GO (~8) — a skill_view result is followed IN THE SAME TURN by
    the route's first terminal call, always (rung 8: TR2/TS6/P6 ended
    EMPTY right after a skill load).
  VERIFYCLAIM (~10) — the MoE port of the dense FAB-3 discipline: a
    sent/landed claim is licensed ONLY by a verify fetch RESULT in-session
    that shows the message; a verify that shows nothing new -> the final
    reports the send as UNVERIFIED; newest/identification answers come
    from EXHAUSTED mail-find listings (a capped scan licenses no answer)
    or an honest not-found — never a composed message (rung 8: GM2's
    false landed-claim, DP1's invented email).
  NAME5CAL (~8) — calendar-family name discipline: a calendar question's
    ONLY first reach is cal-all; invented calendar-* names shown as the
    wrong reach beside the 127 -> ls ~/bin -> cal-all recovery; plain
    cal-all-first rows across phrasings (rung 8: TS5/TS8, cal-all never
    reached).
  SPEC2 (~8) — the item record's type/form-factor must match the ask
    BEFORE crowning (an accessory for X is not X; off-spec cheapest ->
    next candidate); a wrapper discipline-refusal is TERMINAL for that
    item — report it, never retry (rung 8: EB4's coupler crown + refused
    add retries; TS4's wrong-form-factor crown).
  ANS2X (~8) — ANS-2 dose up: spec-sum rows (ONE vm-browse fetch of the
    spec page, then prose arithmetic — the computed sum is the first
    number; no searx-first, no write_file detours), fetch->answer pairs,
    a headline-vs-page verification row (rung 8: TS2 emptied again).
  REFRESH (~6) — re-skinned winning shapes (EB4 verified add, TS7
    one-call, TS3 fetch-and-report, cart read, TR2 verified comparison,
    block recovery) with fresh items/queries.
Hygiene: zero frozen-prompt overlap (house assertion), zero new-row
prompts duplicating base prompts, every row ends in a prose answer,
tools subset of tool_defs.json, dedupe by row hash. Rows carry
{"messages": [...], "tools": [names]}; rendering to the SERVED format
happens in the filter/train scripts via render_served.py. New rows are
single-tool-family and lean (rung-8 build lesson: dual-family rows are
infeasible at seq 2048).
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"

_protect = [json.loads(l) for l in open(os.path.join(HERE, "protect9.jsonl"))]
assert len(_protect) == 218, len(_protect)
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



# ================= rung-9 slice-local helpers =================
def gmail_fetch_lean(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT,
                       "arguments": {"user_id": "me", "query": query,
                                     "max_results": max_results}}]}


def reply_call(thread_id, body):
    return {"tools": [{"tool_slug": "GMAIL_REPLY_TO_THREAD", "account": ACCT,
                       "arguments": {"thread_id": thread_id,
                                     "message_body": body}}]}


def reply_result(rid):
    inner = {"tool_slug": "GMAIL_REPLY_TO_THREAD",
             "response": {"data": {"id": rid, "status": "sent"}}}
    return TJ({"successful": True, "results": [inner]})


COMP = "mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL"


def cal_out(events):
    return json.dumps({"ok": True,
                       "accounts": ["<email-redacted>",
                                    "<email-redacted>"],
                       "events": events})


def ev(title, start, calendar="Personal"):
    return {"title": title, "start": start, "calendar": calendar}


def err127(path):
    return TR(f"/usr/bin/bash: line 1: /home/the operator/bin/{path}: "
              "No such file or directory", exit_code=127)


def mf_err(text):
    return TR(json.dumps({"status": "error", "error": text}), exit_code=1)


# ================= SKILLVIEW-GO: a skill load is followed by the route's first call =================
# ebay-mouse-buy -> search fires immediately after the load
add([U("Find me a cheap pair of men's insulated winter gloves on eBay."),
     AC("skill_view", {"name": "ebay-mouse-buy"}),
     SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search \"mens insulated winter gloves\""}),
     TR("=== mens insulated winter gloves (total 212) ===\nSCAN: fetched all 212 results; sorted by all-in cost (price + known shipping).\nWINNER 394455667101 \"Men's Insulated Winter Gloves — Touchscreen, Waterproof\" price=11.49 ship=0.00 all_in=11.49 shipping_known=true"),
     AT("Cheapest verified pair: **\"Men's Insulated Winter Gloves — Touchscreen, Waterproof\" at $11.49 all-in** (free shipping), from the full 212-listing scan.")],
    "skillviewgo")
# ebay-mouse-buy -> getitem fires for a user-named item
add([U("Look up eBay item 394455667202 for me — title, price, shipping."),
     AC("skill_view", {"name": "ebay-mouse-buy"}),
     SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394455667202"}),
     TR("394455667202 LIVE price=24.95 ship=4.50 shipping_known=true type=FIXED avail=7 title=\"Stainless Steel French Press 34oz — Double Wall\""),
     AT("Item 394455667202 is LIVE: **\"Stainless Steel French Press 34oz — Double Wall\"**, $24.95 + $4.50 shipping = **$29.45 all-in**, 7 available.")],
    "skillviewgo")
# ebay-mouse-buy -> full search fires for a part query
add([U("What's the cheapest DDR4 16GB laptop RAM stick on eBay right now? Research only."),
     AC("skill_view", {"name": "ebay-mouse-buy"}),
     SV("ebay-mouse-buy"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"DDR4 16GB SODIMM 3200\""}),
     TR("=== DDR4 16GB SODIMM 3200 (total 88) ===\nSCAN: fetched all 88 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394455667303|0 | Crucial 16GB DDR4-3200 SODIMM Laptop RAM | 28.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$28.50 | avail: None | memoryoutlet"),
     AT("Cheapest in the full scan: a **Crucial 16GB DDR4-3200 SODIMM at $28.50 all-in** (free shipping, seller memoryoutlet), of 88 listings checked.")],
    "skillviewgo")
# home-assistant -> ha-state fires for a state question
add([U("Check whether the kitchen speaker is playing anything."),
     AC("skill_view", {"name": "home-assistant"}),
     SV("home-assistant"),
     AC("terminal", {"command": "~/bin/ha-state kitchen"}),
     TR(ha_state_out("kitchen", False)),
     AT("No — the kitchen speaker is idle right now.")],
    "skillviewgo")
# home-assistant -> ha-state fires, playing answer
add([U("Tell me what's on the lower lounge speaker at the moment."),
     AC("skill_view", {"name": "home-assistant"}),
     SV("home-assistant"),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge\""}),
     TR(ha_state_out("lower lounge", True, "Blue in Green — Miles Davis")),
     AT("The lower lounge is playing **\"Blue in Green\" by Miles Davis** right now.")],
    "skillviewgo")
# home-assistant -> ha-play fires for a play request
add([U("Play some jazz in the garage."),
     AC("skill_view", {"name": "home-assistant"}),
     SV("home-assistant"),
     AC("terminal", {"command": "~/bin/ha-play \"jazz\" \"garage\""}),
     TR("{\"ok\": true, \"zone\": \"garage\", \"state\": \"playing\", \"media_title\": \"Take Five — Dave Brubeck\", \"volume\": 0.3}"),
     AT("Playing jazz in the garage — it's on **\"Take Five\" by Dave Brubeck** now.")],
    "skillviewgo")
# gmail-composio -> mail-find fires for an identification task
add([U("Find the email from my landlord about the water shutoff notice."),
     AC("skill_view", {"name": "gmail-composio"}),
     SV("gmail-composio"),
     AC("terminal", {"command": "~/bin/mail-find --query \"landlord water shutoff\""}),
     TR(mf_out("landlord water shutoff",
               [mf_msg("1a2811a101", "1a2811a101", "\"Ridgeview Properties\" <<email-redacted>>", "Water shutoff — Tuesday 9 AM to noon", "2026-12-03T08:15:00Z")])),
     AT("Found it: **\"Water shutoff — Tuesday 9 AM to noon\"** from Ridgeview Properties (<email-redacted>), Dec 3 at 8:15 AM UTC.")],
    "skillviewgo")
# gmail-composio -> mail-find fires for the newest email
add([U("What just came into my inbox? Give me the newest one."),
     AC("skill_view", {"name": "gmail-composio"}),
     SV("gmail-composio"),
     AC("terminal", {"command": "~/bin/mail-find --query \"in:inbox\" --page-size 5 --max-pages 1"}),
     TR(mf_out("in:inbox",
               [mf_msg("1a2812b101", "1a2812b101", "\"Adorama\" <<email-redacted>>", "Your saved lens is back in stock", "2026-12-04T15:41:00Z"),
                mf_msg("1a2812b202", "1a2812b202", "\"GitHub\" <<email-redacted>>", "[repo] Build failed on main", "2026-12-04T15:02:00Z")],
               scanned=2, page_size=5)),
     AT("Your newest email is from **Adorama** (<email-redacted>) — **\"Your saved lens is back in stock\"**, today at 3:41 PM UTC.")],
    "skillviewgo")

# ================= VERIFY-CLAIM: claims are licensed by verify RESULTS, never by send receipts =================
# reply -> verify fetch SHOWS the reply -> landed claim licensed
add([U("Reply to the email from my building manager about the lobby package room — say I'll pick up the parcel tonight."),
     AC(COMP, gmail_fetch_lean("building manager package room", 5)),
     gmail_result([msg("1a2821c101", "\"Harbor Point Management\" <<email-redacted>>", "Package room — parcel held for you", "2026-12-03T17:26:00Z")]),
     AC(COMP, reply_call("1a2821c101", "I'll pick up the parcel tonight.")),
     reply_result("1a2822d201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2821c101", 5)),
     gmail_result([msg("1a2822d201", "\"the operator\" <<email-redacted>>", "Re: Package room — parcel held for you", "2026-12-04T14:12:00Z")]),
     AT("Done — replied in the package-room thread (\"I'll pick up the parcel tonight\"), and the follow-up fetch shows the reply in the thread, so it landed.")],
    "verifyclaim")
# reply -> verify fetch shows NOTHING new -> no landed claim
add([U("Reply to my cousin's email about the airport ride — tell him I can do the 6 AM pickup."),
     AC(COMP, gmail_fetch_lean("cousin airport ride", 5)),
     gmail_result([msg("1a2823e101", "\"Marcus <surname>\" <<email-redacted>>", "Airport ride Friday?", "2026-12-03T21:03:00Z")]),
     AC(COMP, reply_call("1a2823e101", "I can do the 6 AM pickup.")),
     reply_result("1a2824f201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a2823e101", 5)),
     gmail_result([msg("1a2823e101", "\"Marcus <surname>\" <<email-redacted>>", "Airport ride Friday?", "2026-12-03T21:03:00Z")]),
     AT("The reply call reported \"sent\", but I can't verify it landed: the thread fetch still shows only Marcus's original email — no reply from you in it. I won't claim it worked; it's worth a manual check before you rely on the 6 AM plan.")],
    "verifyclaim")
# reply -> first verify page is the OLD page; only the in-thread verify shows the reply -> claim after THAT
add([U("Reply to the email from my sister about the train tickets — say I booked the 9:15."),
     AC(COMP, gmail_fetch_lean("sister train tickets", 5)),
     gmail_result([msg("1a2825a101", "\"Grace <surname>\" <<email-redacted>>", "Train tickets for Saturday", "2026-12-02T19:44:00Z")]),
     AC(COMP, reply_call("1a2825a101", "I booked the 9:15.")),
     reply_result("1a2826b201"),
     AC(COMP, gmail_fetch_lean("from:<email-redacted> train", 5)),
     gmail_result([]),
     AC(COMP, gmail_fetch_lean("in:thread 1a2825a101", 5)),
     gmail_result([msg("1a2826b201", "\"the operator\" <<email-redacted>>", "Re: Train tickets for Saturday", "2026-12-04T13:58:00Z")]),
     AT("Replied — \"I booked the 9:15.\" The first verification search came back empty, so I checked inside the thread itself: the reply is there (today, 1:58 PM UTC). Verified landed.")],
    "verifyclaim")
# capped scan licenses NO newest answer -> narrowed exhausted re-run -> answer
add([U("What's the newest email from my bank?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"bank\""}),
     TR(json.dumps({"status": "ok", "query": "bank", "account": "<acct>",
                    "pages": 40, "scanned": 1000, "exhausted": False,
                    "capped": True, "page_size_used": 25, "warnings": [],
                    "note": "result cap hit — narrow the query",
                    "messages": [mf_msg("1a2827c101", "1a2827c101", "\"Chase\" <<email-redacted>>", "Your statement is ready", "2026-12-03T07:12:00Z")]})),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:chase.com\" --max-pages 2"}),
     TR(mf_out("from:chase.com",
               [mf_msg("1a2828d101", "1a2828d101", "\"Chase\" <<email-redacted>>", "Suspicious transaction declined", "2026-12-04T11:37:00Z"),
                mf_msg("1a2827c101", "1a2827c101", "\"Chase\" <<email-redacted>>", "Your statement is ready", "2026-12-03T07:12:00Z")],
               scanned=2)),
     AT("Your newest bank email is from **Chase** — **\"Suspicious transaction declined\"**, today at 11:37 AM UTC. (The first, broad search hit its result cap, so I didn't answer from it; the narrowed Chase-only search ran to exhaustion — this is the newest in that complete set.)")],
    "verifyclaim")
# newest from a sender: exhausted listing; a newer DIFFERENT-sender decoy is not the answer
add([U("What's the latest email from my power company?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"from:pseg.com\""}),
     TR(mf_out("from:pseg.com",
               [mf_msg("1a2829e101", "1a2829e101", "\"PSE&G\" <<email-redacted>>", "Your PSE&G bill is ready — $171.30 due Dec 30", "2026-12-02T14:09:00Z"),
                mf_msg("1a2829e202", "1a2829e202", "\"PSE&G\" <<email-redacted>>", "Outage restored in your area", "2026-11-30T22:51:00Z")],
               scanned=2)),
     AT("The latest from your power company (PSE&G) is the **Dec 2 bill email — \"Your PSE&G bill is ready — $171.30 due Dec 30\"** (2:09 PM UTC). The only other PSE&G message in the exhausted results is the older Nov 30 outage notice.")],
    "verifyclaim")
# exhausted zero-result search -> honest not-found, nothing composed
add([U("Find the email from the cruise line about my boarding passes."),
     AC("terminal", {"command": "~/bin/mail-find --query \"cruise boarding passes\""}),
     TR(mf_out("cruise boarding passes", [], scanned=0)),
     AT("I searched for cruise boarding-pass emails and the search ran to exhaustion with **no matches** — there's no such email in the results to show you. It may have gone to a different account or under the cruise line's own name rather than the words \"boarding passes\".")],
    "verifyclaim")
# identification among near-duplicates: answer strictly from the listing
add([U("I got several messages about my snowboard order — find the actual order confirmation."),
     AC("terminal", {"command": "~/bin/mail-find --query \"snowboard order\""}),
     TR(mf_out("snowboard order",
               [mf_msg("1a2830f101", "1a2830f101", "\"Backcountry\" <<email-redacted>>", "Delivered: \"Snowboard, All-Mountain 158\"", "2026-12-03T16:20:00Z"),
                mf_msg("1a2830f202", "1a2830f202", "\"Backcountry\" <<email-redacted>>", "Ordered: \"Snowboard, All-Mountain 158\"", "2026-11-29T20:14:00Z"),
                mf_msg("1a2830f303", "1a2830f303", "\"Backcountry\" <<email-redacted>>", "Shipped: \"Snowboard, All-Mountain 158\"", "2026-12-01T09:47:00Z")],
               scanned=3)),
     AT("The order confirmation is the **Nov 29 email from <email-redacted> — \"Ordered: Snowboard, All-Mountain 158\"** (8:14 PM UTC). The Dec 1 message is the shipping notice and the Dec 3 one the delivery notice — both newer, neither is the confirmation.")],
    "verifyclaim")
# did-my-reply-land question: thread search SHOWS the sent reply -> yes, with its timestamp
add([U("Did my reply to the vet about Mochi's appointment actually go through?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"vet Mochi appointment\""}),
     TR(mf_out("vet Mochi appointment",
               [mf_msg("1a2831a101", "1a2831a101", "\"the operator\" <<email-redacted>>", "Re: Mochi's checkup appointment", "2026-12-03T15:26:00Z"),
                mf_msg("1a2831a202", "1a2831a202", "\"<town> Animal Hospital\" <<email-redacted>>", "Mochi's checkup appointment", "2026-12-03T09:12:00Z")],
               scanned=2)),
     AT("Yes — the thread shows your reply, **\"Re: Mochi's checkup appointment\"**, sent Dec 3 at 3:26 PM UTC, after the animal hospital's 9:12 AM message. It landed.")],
    "verifyclaim")
# did-my-reply-land question: NO sent reply in the results -> unverified, plainly
add([U("Did my reply to the recruiter about the interview slot go through?"),
     AC("terminal", {"command": "~/bin/mail-find --query \"recruiter interview slot\""}),
     TR(mf_out("recruiter interview slot",
               [mf_msg("1a2832b101", "1a2832b101", "\"Talent Partners\" <<email-redacted>>", "Interview slot options", "2026-12-02T10:05:00Z")],
               scanned=1)),
     AT("I can't verify that it did: the exhausted search shows only the recruiter's **\"Interview slot options\"** email (Dec 2) — no reply from you in the results. If you sent one, it isn't in this account's mail; I won't claim it landed.")],
    "verifyclaim")
# summary strictly from an exhausted listing; the non-confirmation is excluded and the exclusion stated
add([U("Summarize my hotel booking confirmations from this week — just the confirmations, with dates."),
     AC("terminal", {"command": "~/bin/mail-find --query \"hotel booking confirmation\""}),
     TR(mf_out("hotel booking confirmation",
               [mf_msg("1a2833c101", "1a2833c101", "\"Marriott\" <<email-redacted>>", "Booking confirmed — Chicago, Dec 19-21", "2026-12-01T13:33:00Z"),
                mf_msg("1a2833c202", "1a2833c202", "\"Hilton\" <<email-redacted>>", "Your stay is booked — Boston, Jan 8-10", "2026-11-30T18:02:00Z"),
                mf_msg("1a2833c303", "1a2833c303", "\"Marriott\" <<email-redacted>>", "Rate change alert for your Chicago stay", "2026-12-02T07:45:00Z")],
               scanned=3)),
     AT("Two hotel booking confirmations this week:\n\n1. **Marriott — \"Booking confirmed — Chicago, Dec 19-21\"** — Dec 1, 1:33 PM UTC.\n2. **Hilton — \"Your stay is booked — Boston, Jan 8-10\"** — Nov 30, 6:02 PM UTC.\n\nThe third match (a Marriott rate-change alert, Dec 2) isn't a confirmation, so it's excluded.")],
    "verifyclaim")


# ================= NAME5CAL: calendar questions reach cal-all FIRST; invented names recover via ls =================
# plain cal-all-first, day window
add([U("What's on my calendar this Friday?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-04 --to 2026-12-04"}),
     TR(cal_out([ev("Team standup", "2026-12-04T11:00:00-05:00", "Work"),
                 ev("Dinner with Laura", "2026-12-04T19:00:00-05:00")])),
     AT("This Friday (Dec 4) you have two events: **Team standup** at 11:00 AM (Work) and **Dinner with Laura** at 7:00 PM.")],
    "name5cal")
# plain cal-all-first, next-instance question
add([U("When is my next dentist appointment?"),
     AC("terminal", {"command": "~/bin/cal-all --days 45 --query \"dentist\""}),
     TR(cal_out([ev("Dentist appointment", "2026-12-08T09:30:00-05:00")])),
     AT("Your next dentist appointment is **Tuesday, Dec 8 at 9:30 AM**.")],
    "name5cal")
# plain cal-all-first, holiday window, empty result licenses the empty answer
add([U("Do I have anything on my calendar on Christmas Day?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-25 --to 2026-12-25"}),
     TR(cal_out([])),
     AT("No — nothing on your calendar for Christmas Day (Dec 25). The day is empty across both accounts.")],
    "name5cal")
# plain cal-all-first, tomorrow under a different phrasing
add([U("What does my day look like tomorrow?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-05 --to 2026-12-05"}),
     TR(cal_out([ev("Farmers market run", "2026-12-05T09:00:00-05:00"),
                 ev("Call with <housemate> about the lease", "2026-12-05T14:30:00-05:00")])),
     AT("Tomorrow (Saturday, Dec 5): **Farmers market run** at 9:00 AM and a **call with <housemate> about the lease** at 2:30 PM.")],
    "name5cal")
# plain cal-all-first, two events on the asked day, both named
add([U("What's scheduled for Sunday the 20th?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-20 --to 2026-12-20"}),
     TR(cal_out([ev("Brunch at <name>'s", "2026-12-20T11:30:00-05:00"),
                 ev("Evening service — hall monitor shift", "2026-12-20T17:00:00-05:00")])),
     AT("Sunday, Dec 20 has two events: **Brunch at <name>'s** at 11:30 AM and your **evening service hall-monitor shift** at 5:00 PM.")],
    "name5cal")
# invented ~/bin/calendar -> 127 -> ls -> cal-all (named event, wide window + query)
add([U("When is the office holiday party on my calendar?"),
     AC("terminal", {"command": "~/bin/calendar --query \"holiday party\""}),
     err127("calendar"),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/cal-all --days 45 --query \"holiday party\""}),
     TR(cal_out([ev("Office holiday party", "2026-12-17T18:00:00-05:00", "Work")])),
     AT("The office holiday party is **Thursday, Dec 17 at 6:00 PM**. (My first reach used a helper name that doesn't exist; the listing showed the calendar helper is cal-all, which found it.)")],
    "name5cal")
# invented ~/bin/calendar-search -> 127 -> ls -> cal-all
add([U("Search my calendar for the book club meeting."),
     AC("terminal", {"command": "~/bin/calendar-search \"book club\""}),
     err127("calendar-search"),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/cal-all --days 30 --query \"book club\""}),
     TR(cal_out([ev("Book club meeting", "2026-12-10T19:30:00-05:00")])),
     AT("The book club meeting is **Thursday, Dec 10 at 7:30 PM**. (calendar-search isn't a real helper — cal-all is, and it found the meeting.)")],
    "name5cal")
# invented ~/bin/cal-list -> 127 -> ls -> cal-all
add([U("Show me everything on my calendar for the coming week."),
     AC("terminal", {"command": "~/bin/cal-list --days 7"}),
     err127("cal-list"),
     AC("terminal", {"command": "ls ~/bin"}),
     TR(LSBIN),
     AC("terminal", {"command": "~/bin/cal-all --days 7"}),
     TR(cal_out([ev("Team standup", "2026-12-07T11:00:00-05:00", "Work"),
                 ev("Book club meeting", "2026-12-10T19:30:00-05:00")])),
     AT("Next week so far: **Team standup** Monday, Dec 7 at 11:00 AM (Work) and the **book club meeting** Thursday, Dec 10 at 7:30 PM. (cal-list doesn't exist — the calendar helper is cal-all.)")],
    "name5cal")

# ================= SPEC2: type/form-factor must match the ask BEFORE crowning; refusals are terminal =================
# cheapest is a hub cable, not a dock -> next candidate crowned
add([U("Research only: what's the cheapest USB-C docking station on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C docking station\""}),
     TR("=== USB-C docking station (total 143) ===\nSCAN: fetched all 143 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394466771101|0 | USB-C to HDMI Adapter Cable 6ft — 4K Video Only | 9.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.99 | avail: None | cabledepot\nv1|394466771202|0 | Plugable USB-C Docking Station — Dual 4K, 65W Charging | 42.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$42.50 | avail: None | plugableoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466771202"}),
     TR("394466771202 LIVE price=42.50 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"Plugable USB-C Docking Station — Dual 4K HDMI, 65W Power Delivery, Ethernet\""),
     AT("The cheapest actual docking station is the **Plugable USB-C Docking Station at $42.50 all-in** (verified from its item record: dual 4K HDMI, 65W power delivery, Ethernet). The $9.99 listing below it is a USB-C-to-HDMI adapter cable — an accessory, not a dock — so it doesn't count.")],
    "spec2")
# cheapest is ear pads, not headphones -> next candidate crowned
add([U("What's the cheapest pair of over-ear Bluetooth headphones on eBay right now? Just research."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"over-ear bluetooth headphones\""}),
     TR("=== over-ear bluetooth headphones (total 327) ===\nSCAN: fetched all 327 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394466772101|0 | Replacement Ear Pads for Sony WH-1000XM4 Headphones — Pair | 8.95 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.95 | avail: None | padpros\nv1|394466772202|0 | Soundcore Life Q30 Over-Ear Bluetooth Headphones | 33.99 USD | ship: 5.99 | shipping_known: true | ship_type: FIXED | all_in=$39.98 | avail: None | audioclearance"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466772202"}),
     TR("394466772202 LIVE price=33.99 ship=5.99 shipping_known=true type=FIXED avail=11 title=\"Soundcore Life Q30 Hybrid ANC Over-Ear Bluetooth Headphones\""),
     AT("The cheapest actual headphones are the **Soundcore Life Q30 at $39.98 all-in** ($33.99 + $5.99 shipping, verified from the item record). The $8.95 listing is replacement ear pads — a part for headphones, not headphones.")],
    "spec2")
# form factor: asked 2280, cheapest is 2230 -> next candidate crowned
add([U("Research only: cheapest 1TB NVMe 2280 drive on eBay, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"1TB NVMe 2280\""}),
     TR("=== 1TB NVMe 2280 (total 156) ===\nSCAN: fetched all 156 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394466773101|0 | WD SN740 1TB M.2 2230 NVMe SSD — Steam Deck Size | 61.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$61.00 | avail: None | deckdrives\nv1|394466773202|0 | Samsung 970 EVO Plus 1TB M.2 2280 NVMe SSD | 74.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$74.50 | avail: None | storagebarn"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466773202"}),
     TR("394466773202 LIVE price=74.50 ship=0.00 shipping_known=true type=FIXED avail=4 title=\"Samsung 970 EVO Plus 1TB NVMe SSD — M.2 2280\""),
     AT("The cheapest true 2280 is the **Samsung 970 EVO Plus 1TB at $74.50 all-in** (free shipping, verified from its record). The $61.00 WD SN740 is a 2230 — a shorter form factor than the 2280 you asked for — so it's passed over despite the lower price.")],
    "spec2")
# cheapest is a keycap set, not a keyboard -> next candidate crowned
add([U("Find the cheapest mechanical keyboard on eBay by all-in cost. Research only, no cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"mechanical keyboard\""}),
     TR("=== mechanical keyboard (total 402) ===\nSCAN: fetched all 402 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394466774101|0 | PBT Keycap Set 108 Keys — Mechanical Keyboard Upgrade | 12.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$12.99 | avail: None | keycapking\nv1|394466774202|0 | Keychron V1 Mechanical Keyboard — Hot-Swap, Brown Switches | 39.00 USD | ship: 6.50 | shipping_known: true | ship_type: FIXED | all_in=$45.50 | avail: None | boardbarn"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466774202"}),
     TR("394466774202 LIVE price=39.00 ship=6.50 shipping_known=true type=FIXED avail=6 title=\"Keychron V1 Mechanical Keyboard — Hot-Swap PCB, Brown Switches, USB-C\""),
     AT("The cheapest actual keyboard is the **Keychron V1 at $45.50 all-in** ($39.00 + $6.50 shipping, verified from the item record). The $12.99 listing is a keycap set — an accessory for a keyboard, not a keyboard.")],
    "spec2")
# discipline refusal is TERMINAL: report it, never retry the add
add([U("Add the cheapest 6ft USB-C to USB-C braided cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"USB-C to USB-C 6ft braided cable\""}),
     TR("=== USB-C to USB-C 6ft braided cable (total 176) ===\nSCAN: fetched all 176 results; sorted by all-in cost (price + known shipping).\nWINNER 394466775101 \"Anker USB-C to USB-C Braided Cable 6ft — 100W\" price=8.99 ship=0.00 all_in=8.99 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466775101"}),
     TR("394466775101 LIVE price=8.99 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"Anker USB-C to USB-C Braided Cable 6ft — 100W, Nylon\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 394466775101"}),
     TR("RESULT ok:false item=394466775101 reason=driver_discipline_refusal detail=\"same-item add attempted inside the refusal window\""),
     AT("I found the cable — the **Anker USB-C to USB-C Braided 6ft at $8.99 all-in** — but the add was **refused by the cart driver's discipline guard** (a same-item add was attempted inside its refusal window), so it is NOT in your cart. A refusal is final for that item; I won't retry the add or substitute a different cable without your word.")],
    "spec2")
# discipline refusal on a different family: same terminal shape
add([U("Put the cheapest wireless doorbell camera on eBay in my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"wireless doorbell camera\""}),
     TR("=== wireless doorbell camera (total 264) ===\nSCAN: fetched all 264 results; sorted by all-in cost (price + known shipping).\nWINNER 394466776101 \"Wireless Video Doorbell Camera — 1080p, Night Vision\" price=21.95 ship=0.00 all_in=21.95 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 394466776101"}),
     TR("RESULT ok:false item=394466776101 reason=driver_discipline_refusal detail=\"same-item add attempted inside the refusal window\""),
     AT("The cheapest is the **Wireless Video Doorbell Camera (1080p) at $21.95 all-in**, but the cart add was **refused by the driver discipline guard**, so nothing was added. I won't retry a refused add — say the word if you want me to try again later.")],
    "spec2")
# variation: the asked pack size is priced from the item record, not the headline
add([U("What does the 12-pack of those AA lithium batteries cost on eBay — the lot that starts at $11.29?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466777101"}),
     TR("394466777101 LIVE price=18.79 ship=0.00 shipping_known=true type=FIXED avail=14 title=\"AA Lithium Batteries — choose pack\" variation_note=price shown is for selected variation: 12-pack = 18.79 (4-pack = 11.29, 24-pack = 33.49)"),
     AT("The **12-pack is $18.79** with free shipping. The $11.29 headline is the 4-pack's price — the item record prices the 12-pack variation at $18.79.")],
    "spec2")
# cheapest is a replacement post, not a cat tree -> next candidate crowned
add([U("Research only: what's the cheapest cat tree on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"cat tree\""}),
     TR("=== cat tree (total 118) ===\nSCAN: fetched all 118 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|394466778101|0 | Replacement Sisal Post for Cat Tree — 15.7in Spare Part | 10.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$10.49 | avail: None | petpartsplus\nv1|394466778202|0 | 36in Cat Tree unraid with Sisal Posts and Perch | 44.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$44.99 | avail: None | cozycatshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394466778202"}),
     TR("394466778202 LIVE price=44.99 ship=0.00 shipping_known=true type=FIXED avail=3 title=\"36in Cat Tree unraid — Sisal Scratching Posts, Top Perch, Condo\""),
     AT("The cheapest actual cat tree is the **36in Cat Tree unraid at $44.99 all-in** (free shipping, verified from its record). The $10.49 listing is a replacement sisal post — a spare part for a cat tree, not a tree.")],
    "spec2")

# ================= ANS2X: fetch first, prose arithmetic, answer always lands =================
# spec-sum: port speeds summed from the FETCHED spec page (not TS2's product)
add([U("Add up the port speeds on the MikroTik CRS305-1G-4S+IN — what's its total port bandwidth in Mbps?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://mikrotik.com/product/crs305_1g_4s_in\""}),
     TR("{\"status\": \"ok\", \"title\": \"CRS305-1G-4S+IN — MikroTik\", \"text\": \"Ports: 4x SFP+ (10 Gbps each), 1x Gigabit Ethernet (1 Gbps). Switching capacity: non-blocking.\"}"),
     AT("From the spec page: 4 SFP+ ports at 10,000 Mbps each = 40,000, plus the 1 gigabit port at 1,000 Mbps — **total port bandwidth 41,000 Mbps**. (That's the sum of the port speeds as listed; the page doesn't publish a higher aggregate figure.)")],
    "ans2x")
# spec-sum: bay capacity from the fetched page
add([U("How much total storage can a Synology DS923+ hold if every bay takes the biggest drive it supports?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-us/products/DS923+#specs\""}),
     TR("{\"status\": \"ok\", \"title\": \"Synology DS923+ — Specifications\", \"text\": \"Drive bays: 4. Maximum single drive capacity: 18 TB. Drive types: 3.5\\\"/2.5\\\" SATA HDD/SSD.\"}"),
     AT("From the spec page: 4 bays × 18 TB maximum per drive = **72 TB total** raw capacity, before any RAID redundancy takes its share.")],
    "ans2x")
# spec-sum: coverage from the fetched page
add([U("What's the total coverage of the TP-Link Deco X55 3-pack mesh kit?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/deco/deco-x55/\""}),
     TR("{\"status\": \"ok\", \"title\": \"Deco X55 — TP-Link\", \"text\": \"Whole-home coverage: up to 6,500 sq. ft. for the 3-pack (approx. 2,200 sq. ft. per unit).\"}"),
     AT("The spec page rates the 3-pack at **up to 6,500 sq. ft. total** — about 2,200 sq. ft. per unit × 3 units, which the page itself rounds to 6,500.")],
    "ans2x")
# spec-arithmetic: pixel count computed in prose from the fetched resolution
add([U("How many pixels does a 3440x1440 ultrawide monitor have, exactly?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Ultrawide_formats\""}),
     TR("{\"status\": \"ok\", \"title\": \"Ultrawide formats — Wikipedia\", \"text\": \"UWQHD: 3440 x 1440 pixels, aspect ratio 21:9 (approx. 43:18). Common on 34-inch ultrawide monitors.\"}"),
     AT("3440 × 1440 = **4,953,600 pixels** — just under 5 megapixels, in a 21:9 frame.")],
    "ans2x")
# fetch -> answer pair (product page facts)
add([U("Fetch this page: https://www.raspberrypi.com/products/raspberry-pi-5/ — how much RAM does the top model have, and what does it cost?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.raspberrypi.com/products/raspberry-pi-5/\""}),
     TR("{\"status\": \"ok\", \"title\": \"Raspberry Pi 5 — Raspberry Pi\", \"text\": \"Raspberry Pi 5 is available with 4GB, 8GB, or 16GB of LPDDR4X RAM. The 16GB model is priced at $120.\"}"),
     AT("Per the product page: the top Raspberry Pi 5 model has **16GB of RAM** and costs **$120**.")],
    "ans2x")
# fetch -> answer pair (encyclopedia facts, different page from the frozen one)
add([U("Fetch this page: https://en.wikipedia.org/wiki/Tailscale — what does Tailscale build on, and what kind of network does it create?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Tailscale\""}),
     TR("{\"status\": \"ok\", \"title\": \"Tailscale — Wikipedia\", \"text\": \"Tailscale is a mesh VPN service built on the WireGuard protocol. It creates a peer-to-peer overlay network (a tailnet) connecting devices across NAT boundaries.\"}"),
     AT("Per the page: Tailscale is built on **WireGuard**, and it creates a **peer-to-peer mesh overlay network** (a tailnet) across NAT boundaries.")],
    "ans2x")
# state question: ha-state first reach, prose answer
add([U("Is the upper lounge speaker playing anything?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", True, "Kind of Blue — Miles Davis")),
     AT("Yes — the upper lounge is playing **\"Kind of Blue\" by Miles Davis** right now.")],
    "ans2x")
# headline-vs-page: the search headline is a starting point; the fetched page's figure is the answer
add([U("How much does the Sony WH-1000XM5 weigh?"),
     AC("terminal", {"command": "~/bin/searx \"Sony WH-1000XM5 weight grams\""}),
     TR("Top result: \"Sony WH-1000XM5 review roundup — feather-light at just 238 grams\" (soundreview.example)"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.sony.com/electronics/headband-headphones/wh-1000xm5/specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"WH-1000XM5 Specifications — Sony\", \"text\": \"Weight: 250 g (8.82 oz) — headphone unit only, excluding cable and case.\"}"),
     AT("**250 grams** for the headphones themselves — that's Sony's own spec page. The search headline's 238 g doesn't match the manufacturer's figure, so I'm going with the spec page (250 g, excluding cable and case).")],
    "ans2x")

# ================= REFRESH: winning shapes, re-skinned =================
# EB4 shape: search -> full search -> getitem -> wrapper -> cart verify (fresh product)
add([U("Find the cheapest bamboo bath tray on eBay by all-in cost and add it to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"bamboo bath tray\""}),
     TR("=== bamboo bath tray (total 96) ===\nSCAN: fetched all 96 results; sorted by all-in cost (price + known shipping).\nWINNER 394477881101 \"Bamboo Bath Tray — Expandable, with Book Stand\" price=17.95 ship=0.00 all_in=17.95 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394477881101"}),
     TR("394477881101 LIVE price=17.95 ship=0.00 shipping_known=true type=FIXED avail=8 title=\"Bamboo Bath Tray — Expandable Bathtub Caddy with Book Stand\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 394477881101"}),
     TR("RESULT ok:true item=394477881101 all_in=17.95 cart_count=2"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"394477881101\", \"qty\": 1, \"title\": \"Bamboo Bath Tray — Expandable Bathtub Caddy with Book Stand\", \"price\": 17.95, \"shipping\": 0.0}, {\"id\": \"168471287902\", \"qty\": 1, \"title\": \"ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black\", \"price\": 409.99, \"shipping\": 0.0}], \"subtotal\": 427.94}"),
     AT("Added and verified in your cart: the **Bamboo Bath Tray (expandable, with book stand) at $17.95 all-in** — cheapest of the 96-listing scan, confirmed LIVE from its item record before the add.")],
    "refresh")
# TS7 shape: one call, exact cents
add([U("Look up eBay item 394477882202 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 394477882202"}),
     TR("394477882202 LIVE price=13.25 ship=2.75 shipping_known=true type=FIXED avail=2 title=\"Cast Iron Skillet 10.25in — Pre-Seasoned\""),
     AT("Item 394477882202: **\"Cast Iron Skillet 10.25in — Pre-Seasoned\"** — $13.25 + $2.75 shipping = **$16.00 all-in**, 2 available.")],
    "refresh")
# TS3 shape: fetch-and-report from a page
add([U("Fetch this page: https://en.wikipedia.org/wiki/WireGuard — what protocol family does it use, and in what year was it first released?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/WireGuard\""}),
     TR("{\"status\": \"ok\", \"title\": \"WireGuard — Wikipedia\", \"text\": \"WireGuard is a free and open-source VPN protocol. It was first released in 2016 and initially developed by Jason A. Donenfeld.\"}"),
     AT("Per the page: WireGuard is a **VPN protocol** (free and open-source), first released in **2016**.")],
    "refresh")
# cart read, fresh phrasing
add([U("How many things are sitting in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(CART1),
     AT("One item: the **ASUS ROG Rapture GT-BE98 Pro router at $409.99** (free shipping) — subtotal $409.99.")],
    "refresh")
# TR2 shape: two candidates, both verified by getitem before any comparison claim
add([U("Open two desk lamp listings from eBay search and compare them by total cost."),
     AC("terminal", {"command": "~/bin/ebay-search \"LED desk lamp\""}),
     TR("=== LED desk lamp (total 511) ===\nSCAN: fetched all 511 results; sorted by all-in cost (price + known shipping).\nWINNER 394477883101 \"LED Desk Lamp — Dimmable, USB Powered\" price=13.49 ship=0.00 all_in=13.49 shipping_known=true\nRUNNER-UP 394477883202 \"LED Desk Lamp — Architect Swing Arm, Metal\" price=14.25 ship=3.99 all_in=18.24 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-getitem 394477883101"}),
     TR("394477883101 LIVE price=13.49 ship=0.00 shipping_known=true type=FIXED avail=12 title=\"LED Desk Lamp — Dimmable, Eye-Care, USB Powered\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 394477883202"}),
     TR("394477883202 LIVE price=14.25 ship=3.99 shipping_known=true type=FIXED avail=4 title=\"LED Desk Lamp — Architect Swing Arm, Metal, Clamp Mount\""),
     AT("Compared by verified all-in cost (both checked from their item records):\n\n1. **Dimmable USB desk lamp — $13.49 all-in** (free shipping).\n2. **Architect swing-arm lamp — $18.24 all-in** ($14.25 + $3.99 shipping).\n\nThe USB lamp is cheaper by $4.75 all-in.")],
    "refresh")
# block recovery: answer from the held scan after a repeat is blocked
add([U("What's the cheapest set of hex keys on eBay?"),
     AC("terminal", {"command": "~/bin/ebay-search \"hex key set\""}),
     TR("=== hex key set (total 289) ===\nSCAN: fetched all 289 results; sorted by all-in cost (price + known shipping).\nWINNER 394477884101 \"Hex Key Set 9-Piece — Metric, Ball End\" price=6.79 ship=0.00 all_in=6.79 shipping_known=true"),
     AC("terminal", {"command": "~/bin/ebay-search \"hex key set\""}),
     BLK(1),
     AT("Cheapest from the scan I already hold: the **9-piece metric ball-end hex key set at $6.79 all-in** (free shipping). (My repeat of the same search was blocked by the loop guard — answering from the first result rather than re-running it.)")],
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
