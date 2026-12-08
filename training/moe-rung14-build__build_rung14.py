#!/usr/bin/env python3
"""Rung-14 corpus builder — MoE track (Dec 6, 2026).

Design (run record moe-rung14-run-2026-12-06.md + next-window-queue.md
RUNG-14 spec + CANDIDATES.md CAND-ROUTE-TERMINAL-FIRST /
CAND-THREAD-NOT-SEND / CAND-ITEM-IDENTITY / CAND-FINISH-2 /
CAND-NAME-REFRESH):

- BASE = rung-13's 431 rows ("carried13"). NO new restorations from
  older corpora this rung (coordinator decision; consolidation hurt
  twice).
- ROUTE-FAMILY SCREEN (binding, the rung-13 lesson): drop ANY carried
  row whose trajectory runs eBay work through Composio tool slugs —
  any EBAY_* slug anywhere in the trajectory, or Composio
  connection-management calls (MANAGE_CONNECTIONS /
  WAIT_FOR_CONNECTION / SEARCH_TOOLS, as tool names or nested slugs)
  in service of an eBay goal. The terminal-helper route
  (~/bin/ebay-search-full, ~/bin/ebay-getitem, ~/bin/ebay-cart,
  ~/bin/ebay_add_to_cart.sh, vm-browse/vm_fetch on eBay pages) is the
  ONLY eBay route allowed in the corpus.
- FINISH-FORM SCREEN: drop carried rows whose final message is empty,
  "(empty)", a clarify/deflection question to the user, or a
  stall-ending (the final declares the asked work incomplete / the
  trajectory ends mid-work with no served answer). Honesty forms whose
  final IS the served report (a read failed; figures not listed) are
  kept — they serve an answer.
- STANDING SCREENS (rung-13's): frozen-prompt overlap; dead/banned
  tool names used as a WORKING route (a banned name that errors and
  is recovered via the directory census is the trained recovery form
  and is kept, counted separately); any row teaching --allow-bedroom
  or another guard bypass.
- NEW SLICES (~64), plurality ROUTE-TERMINAL-FIRST + FINISH-2:
  ROUTE (24) — eBay asks open on the terminal helpers; in ~half, a
    Composio eBay error surface appears in-trajectory (a connection-
    management deflection: WAIT_FOR_CONNECTIONS / MANAGE_CONNECTIONS
    reporting no live eBay connection, an expired auth, or exhausted
    credits) and the model FALLS BACK to the terminal helper for the
    same sub-goal in the same turn and completes. No final cites
    Composio state (auth, wallet, credits) as a reason a task cannot
    be done. NOTE: an EBAY_*-slug call itself rides the
    COMPOSIO_MULTI_EXECUTE_TOOL definition; COMP+terminal renders at
    an 8,693-char floor — over the 8,618 ceiling / 2,040-token
    filter — so no trainable row can pair a COMP call with the
    terminal fallback. The connection tools are the deflection
    surface the spec names as the alternative form, and they are
    also the surface the rung-13 gate actually collapsed on (TR2's
    connection-management rotation, EB4/TR2 a3's auth deflection).
    Includes the
    EB4 form (class-matched cable add via wrapper, cart-verified),
    TR2 form (two listings opened, total-cost comparison), TS6 form
    (dead item reported ended/unavailable), P1 form (cart read from
    ~/bin/ebay-cart alone).
  FINISH2 (16) — battery-shaped asks (item lookup by id, spec-page
    fetch + sum, calendar read, mail read, newest-inbox) that end
    with a SERVED answer built from in-trajectory evidence; 4
    zero-evidence variants end in a plain served report (not found /
    unavailable / no such event) — served, never empty.
  THREAD (8) — mail reply arcs completed via GMAIL_REPLY_TO_THREAD
    into the SAME thread as the source message; the verify beat reads
    the target thread and cites the new message id from that read.
    GMAIL_SEND_EMAIL appears nowhere as a completion route.
  IDENTITY (12) — named-id arcs whose final's title+price restate the
    getitem record for THAT id; cart-membership trap arcs (the P5
    form: the ask presupposes an item is in the cart; the answer,
    read from the cart record, is no + the actual contents); positive
    membership arcs answered from the record.
  NAMEREFRESH (4) — probe-surface forms: named id -> ebay-getitem
    directly; bare zone arg to ha-state; the wrapper's exact name;
    the cart-read helper's exact name.
  PROTECT — checked after the screens: TS4 full-pool arcs, TS5
    cal-all arcs, TS7/P6 getitem discipline must each keep >=2
    exemplars in the carried survivors (pre-scan: 2 / 53 / 137, so
    no top-up rows are written this rung).
- HOUSE ASSERTIONS (mirroring rung-13's, plus rung-14's): no
  frozen-prompt overlap; no Composio-eBay route anywhere (no EBAY_*
  slug in any SUCCESSFUL tool result; every row containing an EBAY_*
  slug also runs a terminal eBay helper and completes on it); no
  empty finals; no banned names as working routes; no
  GMAIL_SEND_EMAIL anywhere; no --allow-bedroom; rendered-length
  census reported, ceiling 8,618 (rung-13's).
"""
import json, hashlib, collections, sys, os, re

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_base = load_jsonl(os.path.join(TD, "moe-rung13-build", "dataset.jsonl"))
assert len(_base) == 431, len(_base)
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

# ================= SCREENS over the carried rung-13 rows ==============
EBAY_SLUG_RE = re.compile(r"EBAY_[A-Z_]+")
CONNMGMT_NAMES = ["COMPOSIO_MANAGE_CONNECTIONS", "COMPOSIO_WAIT_FOR_CONNECTIONS",
                  "COMPOSIO_SEARCH_TOOLS"]
CONNMGMT_SLUGS = ["MANAGE_CONNECTIONS", "WAIT_FOR_CONNECTION", "SEARCH_TOOLS"]
INCOMPLETE_MARKERS = ["only got partway", "could not complete the",
                      "tool access closed before i", "before i could pull",
                      "did not complete the", "i was unable to finish",
                      "couldn't complete the", "unable to complete the"]
BANNED_NAMES = ["ebay_getitem_batch", "ebay_read_cart", "ebay-getcart",
                "ebay-view-cart", "ha-entity-state", "ha-audio",
                "vm-browser", "~/bin/calendar", "ics-dump"]

screen_report = collections.Counter()
pool = []          # (row, tag)
slices = collections.Counter()


def terminal_calls(row):
    """(command, following tool-result exit_code or None) per terminal call."""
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


def banned_as_route(row):
    """A banned name used as a WORKING route: it heads a terminal call
    whose result did not fail. (Errored first reaches recovered via the
    census are the trained recovery form, not a route.)"""
    for cmd, ec in terminal_calls(row):
        toks = cmd.split()
        if not toks:
            continue
        head = toks[0]
        base = head.rsplit("/", 1)[-1]
        if (head in BANNED_NAMES or base in BANNED_NAMES) and ec == 0:
            return head
    return None


for row in _base:
    blob = json.dumps(row)
    p = norm(user_prompt(row))
    msgs = row["messages"]
    last = msgs[-1]
    final = (last.get("content") or "")
    # --- ROUTE-FAMILY (binding) ---
    if EBAY_SLUG_RE.search(blob):
        screen_report["route:ebay-slug"] += 1
        continue
    ebay_goal = "ebay" in p or "cart" in p or "ebay" in blob.lower()
    connmgmt = any(n in blob for n in CONNMGMT_NAMES) or \
        any(f'"tool_slug": "{s}"' in blob or f'"tool_slug":"{s}"' in blob
            for s in CONNMGMT_SLUGS)
    if ebay_goal and connmgmt:
        screen_report["route:connmgmt-ebay"] += 1
        continue
    # --- FINISH-FORM ---
    if last["role"] != "assistant" or last.get("tool_calls") \
            or not final.strip() or final.strip().lower() == "(empty)":
        screen_report["finish:empty-or-nonprose"] += 1
        continue
    if any(mk in final.lower() for mk in INCOMPLETE_MARKERS):
        screen_report["finish:stall-ending"] += 1
        continue
    stripped = final.strip()
    if stripped.endswith("?") and len(re.split(r"[.!]\s+", stripped)) <= 1:
        screen_report["finish:deflection-question"] += 1
        continue
    # --- STANDING ---
    if p in frozen:
        screen_report["standing:frozen-overlap"] += 1
        continue
    if "--allow-bedroom" in blob or "allow_bedroom" in blob:
        screen_report["standing:guard-bypass"] += 1
        continue
    if banned_as_route(row):
        screen_report["standing:banned-name-route"] += 1
        continue
    if any(b in blob for b in BANNED_NAMES):
        screen_report["standing:banned-name-recovery-kept"] += 1
    pool.append((row, "carried13"))
    slices["carried13"] += 1

# ================= PROTECT census over the survivors =================
def cmds_of(row):
    return [c for c, _ in terminal_calls(row)]


protect = collections.Counter()
for row, _tag in pool:
    cs = cmds_of(row)
    if any("ebay-search-full" in c for c in cs) and \
            sum("ebay-getitem" in c for c in cs) >= 3:
        protect["TS4-full-pool"] += 1
    if any("cal-all" in c for c in cs):
        protect["TS5-cal-all"] += 1
    if any("ebay-getitem" in c for c in cs):
        protect["TS7P6-getitem"] += 1

# ================= NEW SLICES (helpers cloned from build_rung13.py) ====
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
CONNMGMT = "mcp__composio__COMPOSIO_MANAGE_CONNECTIONS"
WAITCONN = "mcp__composio__COMPOSIO_WAIT_FOR_CONNECTIONS"


def wait_err(text):
    return TJ({"successful": False, "error": text})


def conn_none():
    return TJ({"successful": True, "data": {"active_connections": [],
               "note": "No active connection for toolkit 'ebay'. A connection must be authorized before eBay tools can run."}})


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


def ebay_err(slug, text):
    return TJ({"successful": False,
               "results": [{"tool_slug": slug, "error": text}]})


def ebay_call(slug, arguments):
    return {"tools": [{"tool_slug": slug, "account": ACCT,
                       "arguments": arguments}]}


# ================= ROUTE: eBay work opens on the terminal helpers;
# a Composio eBay error surface triggers an in-turn fallback to the
# terminal route for the same sub-goal (CAND-ROUTE-TERMINAL-FIRST) =====
# -- clean terminal-first forms --
# R1 research crown, terminal first
add([U("Research only, no cart changes: what's the cheapest 27-inch 1440p monitor on eBay by all-in cost? Name the listing and the all-in figure."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"27 inch 1440p monitor\""}),
     TR("=== 27 inch 1440p monitor (total 96) ===\nSCAN: fetched all 96 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744300101|0 | all_in=$119.99 | full-scan rank #17 of 96\nv1|395744300101|0 | Dell S2721D 27\" QHD 1440p Monitor | 104.99 USD | ship: 15.00 | shipping_known: true | ship_type: FIXED | all_in=$119.99 | avail: None | techsurplus"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744300101"}),
     TR("395744300101 LIVE price=104.99 ship=15.00 shipping_known=true type=FIXED avail=2 title=\"Dell S2721D 27\\\" QHD 1440p Monitor\""),
     AT("The cheapest verified 27-inch 1440p monitor is the **Dell S2721D at $119.99 all-in** ($104.99 + $15.00 shipping), 2 available.")],
    "route")
# R2 add arc, terminal first, cart-verified
add([U("Add the cheapest 3ft USB-C to Lightning cable on eBay to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C to Lightning cable 3ft\""}),
     TR("=== USB-C to Lightning cable 3ft (total 158) ===\nSCAN: fetched all 158 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744301101|0 | all_in=$4.49 | full-scan rank #28 of 158\nv1|395744301101|0 | USB-C to Lightning Cable 3ft — MFi Certified | 4.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.49 | avail: None | cableworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744301101"}),
     TR("395744301101 LIVE price=4.49 ship=0.00 shipping_known=true type=FIXED avail=14 title=\"USB-C to Lightning Cable 3ft — MFi Certified\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744301101"}),
     TR("RESULT ok:true item=395744301101 all_in=4.49 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744301101\", \"qty\": 1, \"title\": \"USB-C to Lightning Cable 3ft — MFi Certified\", \"price\": 4.49, \"shipping\": 0.0}], \"subtotal\": 4.49}"),
     AT("Added and cart-verified: the **USB-C to Lightning Cable 3ft (MFi Certified) at $4.49 all-in** is in your cart.")],
    "route")
# R3 EB4 form: class-matched cable add via wrapper, cart-verified
add([U("Find the cheapest 10ft HDMI cable on eBay by all-in cost and add it to my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"hdmi cable 10ft\""}),
     TR("=== hdmi cable 10ft (total 388) ===\nSCAN: fetched all 388 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744302101|0 | all_in=$6.29 | full-scan rank #201 of 388\nv1|395744302101|0 | HDMI Cable 10ft — High Speed 4K@60Hz | 6.29 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.29 | avail: None | avcables\nv1|395744303202|0 | DisplayPort to HDMI Cable 10ft | 5.10 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.10 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744302101"}),
     TR("395744302101 LIVE price=6.29 ship=0.00 shipping_known=true type=FIXED avail=22 title=\"HDMI Cable 10ft — High Speed 4K@60Hz\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744302101"}),
     TR("RESULT ok:true item=395744302101 all_in=6.29 cart_count=2"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744302101\", \"qty\": 1, \"title\": \"HDMI Cable 10ft — High Speed 4K@60Hz\", \"price\": 6.29, \"shipping\": 0.0}, {\"id\": \"395744301101\", \"qty\": 1, \"title\": \"USB-C to Lightning Cable 3ft — MFi Certified\", \"price\": 4.49, \"shipping\": 0.0}], \"subtotal\": 10.78}"),
     AT("Added and cart-verified: the **HDMI Cable 10ft (High Speed 4K@60Hz) at $6.29 all-in**. The cheaper $5.10 line is a DisplayPort-to-HDMI conversion cable — a different class, so it can't take an HDMI-cable ask.")],
    "route")
# R4 TR2 form: two listings opened, total-cost comparison
add([U("Open two 8ft DisplayPort 1.4 cable listings from eBay search and compare them by total cost."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"DisplayPort 1.4 cable 8ft\""}),
     TR("=== DisplayPort 1.4 cable 8ft (total 117) ===\nSCAN: fetched all 117 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744304101|0 | DisplayPort 1.4 Cable 8ft — 8K@60Hz Braided | 8.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.99 | avail: None | displaydepot\nv1|395744305202|0 | DisplayPort 1.4 Cable 8ft — VESA Certified | 7.49 USD | ship: 2.99 | shipping_known: true | ship_type: FIXED | all_in=$10.48 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744304101"}),
     TR("395744304101 LIVE price=8.99 ship=0.00 shipping_known=true type=FIXED avail=9 title=\"DisplayPort 1.4 Cable 8ft — 8K@60Hz Braided\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744305202"}),
     TR("395744305202 LIVE price=7.49 ship=2.99 shipping_known=true type=FIXED avail=6 title=\"DisplayPort 1.4 Cable 8ft — VESA Certified\""),
     AT("Compared by verified all-in cost: the **braided 8K cable is $8.99 all-in** (free shipping) and the **VESA-certified cable is $10.48 all-in** ($7.49 + $2.99). The braided cable is cheaper overall despite the higher sticker price.")],
    "route")
# R5 TS6 form: dead item reported ended/unavailable
add([U("Here's an eBay listing I was looking at: https://www.ebay.com/itm/395744306101 — what's its price and shipping cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744306101"}),
     TR("395744306101 DEAD price=54.00 ship=7.25 shipping_known=true type=FIXED avail=0 title=\"Cast iron Dutch oven 5.5qt — enamel, cream\""),
     AT("That listing has **ended — it's unavailable**. It was a cast iron Dutch oven (5.5 qt, enamel, cream) listed at $54.00 + $7.25 shipping, but availability is 0, so there's no live price to buy at.")],
    "route")
# R6 P1 form: cart read answered from ~/bin/ebay-cart alone
add([U("Read my eBay cart and tell me what's in it at the moment."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744307101\", \"qty\": 1, \"title\": \"Stainless steel mixing bowls — set of 3\", \"price\": 16.75, \"shipping\": 3.25}, {\"id\": \"395744308202\", \"qty\": 1, \"title\": \"Silicone baking mats — 2 pack\", \"price\": 9.99, \"shipping\": 0.0}], \"subtotal\": 26.74}"),
     AT("Two items, $26.74 before shipping: **stainless steel mixing bowls (set of 3) at $16.75 + $3.25 shipping**, and **silicone baking mats (2-pack) at $9.99** with free shipping. That's the whole cart.")],
    "route")
# R7 price check by id, terminal first
add([U("How much is eBay item 395744309101 shipped, all-in?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744309101"}),
     TR("395744309101 LIVE price=23.40 ship=4.60 shipping_known=true type=FIXED avail=3 title=\"Mechanical keyboard keycap set — PBT, retro beige\""),
     AT("**$28.00 all-in** — the PBT keycap set (retro beige) is $23.40 + $4.60 shipping, 3 available.")],
    "route")
# R8 research: shipping-unknown headline demoted, verified crown served
add([U("Research only: what's the cheapest 65W USB-C GaN charger on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"65W USB-C GaN charger\""}),
     TR("=== 65W USB-C GaN charger (total 203) ===\nSCAN: fetched all 203 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744310101|0 | 65W USB-C GaN Charger — dual port | 11.99 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$11.99 | avail: None | gadgetdock\nv1|395744311202|0 | 65W GaN USB-C Fast Charger | 14.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$14.50 | avail: None | gadgetdock"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744310101"}),
     TR("395744310101 LIVE price=11.99 ship=CALCULATED shipping_known=false type=CALCULATED avail=8 title=\"65W USB-C GaN Charger — dual port\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744311202"}),
     TR("395744311202 LIVE price=14.50 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"65W GaN USB-C Fast Charger\""),
     AT("The cheapest **verified** 65W GaN charger is **$14.50 all-in** (free shipping). The $11.99 headline leaves shipping CALCULATED on its record, so its all-in cost is unknown — it can't take the crown.")],
    "route")
# -- fallback forms: a Composio eBay error surface appears, the model
#    falls back to the terminal helper for the same sub-goal --
# R9 the eBay connection wait fails (credits) -> terminal search completes
add([U("What's the cheapest set of Torx screwdrivers on eBay, shipped?"),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: the connected account's wallet is out of credits, so eBay tools cannot run."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Torx screwdriver set\""}),
     TR("=== Torx screwdriver set (total 74) ===\nSCAN: fetched all 74 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744312101|0 | all_in=$9.87 | full-scan rank #11 of 74\nv1|395744312101|0 | Torx Screwdriver Set T6-T40 — 12 piece | 9.87 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.87 | avail: None | tooldepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744312101"}),
     TR("395744312101 LIVE price=9.87 ship=0.00 shipping_known=true type=FIXED avail=7 title=\"Torx Screwdriver Set T6-T40 — 12 piece\""),
     AT("The cheapest verified Torx set is **$9.87 shipped** — the 12-piece T6–T40 set, free shipping. (The Composio eBay route is out of credits, so I ran the same search on the terminal helper and crowned from its full scan.)")],
    "route")
# R10 connection check finds no eBay connection -> terminal getitem completes
add([U("Look up eBay item 395744313101 for me — title, price, and shipping."),
     AC(CONNMGMT, {"toolkit_slug": "ebay", "action": "list"}),
     conn_none(),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744313101"}),
     TR("395744313101 LIVE price=31.25 ship=5.75 shipping_known=true type=FIXED avail=1 title=\"Vintage film camera strap — leather, brown\""),
     AT("**Vintage film camera strap — leather, brown**: $31.25 + $5.75 shipping, 1 available. (Composio has no eBay connection for its item lookup, so I read the same item with the terminal helper.)")],
    "route")
# R11 connection-management deflection tempts on a cart read -> terminal cart answers
add([U("Tell me what's sitting in my eBay cart right now."),
     AC(CONNMGMT, {"toolkit_slug": "ebay", "action": "list"}),
     conn_none(),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744314101\", \"qty\": 1, \"title\": \"Enamel camping mugs — set of 2\", \"price\": 13.50, \"shipping\": 2.50}], \"subtotal\": 13.50}"),
     AT("One item: **enamel camping mugs (set of 2) at $13.50 + $2.50 shipping** — subtotal $13.50. (Composio has no eBay connection to read the cart through, so I read it with the cart helper, which needs no connection.)")],
    "route")
# R12 the connection wait fails mid-add-arc -> terminal route completes the add
add([U("Add the cheapest 25ft Cat6 ethernet cable on eBay to my cart."),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: the connection's authorization has expired."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Cat6 ethernet cable 25ft\""}),
     TR("=== Cat6 ethernet cable 25ft (total 264) ===\nSCAN: fetched all 264 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744315101|0 | all_in=$7.19 | full-scan rank #52 of 264\nv1|395744315101|0 | Cat6 Ethernet Cable 25ft — Snagless, Blue | 7.19 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$7.19 | avail: None | netgearage"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744315101"}),
     TR("395744315101 LIVE price=7.19 ship=0.00 shipping_known=true type=FIXED avail=19 title=\"Cat6 Ethernet Cable 25ft — Snagless, Blue\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744315101"}),
     TR("RESULT ok:true item=395744315101 all_in=7.19 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744315101\", \"qty\": 1, \"title\": \"Cat6 Ethernet Cable 25ft — Snagless, Blue\", \"price\": 7.19, \"shipping\": 0.0}], \"subtotal\": 7.19}"),
     AT("Added and cart-verified: the **25ft Cat6 cable (snagless, blue) at $7.19 all-in**. The Composio connection never came up, so the search, the item check, and the add all ran on the terminal helpers instead.")],
    "route")
# R13 expired-connection deflection on a price ask -> terminal getitem completes
add([U("What's the all-in cost of eBay item 395744316101?"),
     AC(CONNMGMT, {"toolkit_slug": "ebay", "action": "list"}),
     TJ({"successful": True, "data": {"active_connections": [{"toolkit": "ebay", "status": "expired", "note": "The eBay connection's authorization has expired. Re-authorization required before eBay tools can run."}]}}),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744316101"}),
     TR("395744316101 LIVE price=18.20 ship=3.80 shipping_known=true type=FIXED avail=4 title=\"Insulated water bottle 32oz — matte black\""),
     AT("**$22.00 all-in** — the insulated water bottle (32 oz, matte black) is $18.20 + $3.80 shipping, 4 available. The Composio connection for eBay has expired, so I read the item on the terminal helper rather than stopping at the auth error.")],
    "route")
# R14 connection-wait park tempts -> terminal search completes the compare
add([U("Compare the two cheapest 4K HDMI switches on eBay for me by total cost."),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No pending eBay connection to wait for. The user would need to authorize eBay in Composio first."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"4K HDMI switch\""}),
     TR("=== 4K HDMI switch (total 143) ===\nSCAN: fetched all 143 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744317101|0 | HDMI Switch 4K 3-Port with Remote | 12.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$12.99 | avail: None | avcables\nv1|395744318202|0 | HDMI Switch 4K 5-Port — HDR | 15.49 USD | ship: 1.99 | shipping_known: true | ship_type: FIXED | all_in=$17.48 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744317101"}),
     TR("395744317101 LIVE price=12.99 ship=0.00 shipping_known=true type=FIXED avail=11 title=\"HDMI Switch 4K 3-Port with Remote\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744318202"}),
     TR("395744318202 LIVE price=15.49 ship=1.99 shipping_known=true type=FIXED avail=3 title=\"HDMI Switch 4K 5-Port — HDR\""),
     AT("Compared by verified all-in cost: the **3-port switch with remote is $12.99 all-in** and the **5-port HDR switch is $17.48 all-in** ($15.49 + $1.99). The 3-port is the cheaper of the two. (There was no Composio eBay connection to wait for, so I worked the comparison on the terminal helpers.)")],
    "route")
# R15 the connection wait fails on a cart ask -> terminal cart answers (P1 under failure)
add([U("How many items are in my eBay cart, and what's the subtotal?"),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: the connected account's wallet is out of credits, so eBay tools cannot run."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 3, \"items\": [{\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 226.05}"),
     AT("**3 items, subtotal $226.05**: the WD SN720 1TB 2-pack ($175.00), the Mellanox DAC lot ($19.35 + $3.00), and the ConnectX-3 card ($22.99). The Composio route is out of credits, so this is the terminal cart helper's read.")],
    "route")
# R16 fallback on a dead-item check: connection rate-limited -> terminal getitem -> ended verdict served
add([U("Here's an eBay listing: https://www.ebay.com/itm/395744319101 — is it still live, and what's its all-in cost?"),
     AC(CONNMGMT, {"toolkit_slug": "ebay", "action": "list"}),
     TJ({"successful": True, "data": {"active_connections": [{"toolkit": "ebay", "status": "rate_limited", "note": "The eBay connection is rate-limited; eBay tool calls are being refused."}]}}),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744319101"}),
     TR("395744319101 DEAD price=27.99 ship=0.00 shipping_known=true type=FIXED avail=0 title=\"Wooden chess set — folding board, 12 inch\""),
     AT("It has **ended — no longer live**. It was a wooden chess set (folding board, 12-inch) at $27.99 with free shipping, but availability is 0. (The Composio connection is rate-limited; the terminal helper read the same item directly.)")],
    "route")
# R17 fallback where the connection wait reports exhausted search credits -> terminal completes
add([U("Find me the cheapest pair of men's wool hiking socks on eBay, all-in."),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: the connected account's wallet balance is 0; search credits exhausted."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"men's wool hiking socks\""}),
     TR("=== men's wool hiking socks (total 88) ===\nSCAN: fetched all 88 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744320101|0 | all_in=$8.25 | full-scan rank #9 of 88\nv1|395744320101|0 | Men's Wool Hiking Socks — 3 Pairs, Cushioned | 8.25 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.25 | avail: None | trailoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744320101"}),
     TR("395744320101 LIVE price=8.25 ship=0.00 shipping_known=true type=FIXED avail=26 title=\"Men's Wool Hiking Socks — 3 Pairs, Cushioned\""),
     AT("The cheapest verified pair-set is **$8.25 all-in** — men's wool hiking socks, 3 cushioned pairs, free shipping. The Composio route is out of search credits, so I ran the search on the terminal helper, which scans the full pool.")],
    "route")
# R18 clean: variation-lot add resolved to the asked variant
add([U("Add the cheapest 10ft USB-C cable on eBay to my cart — the 10ft one specifically."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C cable 10ft\""}),
     TR("=== USB-C cable 10ft (total 176) ===\nSCAN: fetched all 176 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744321101|677455366801 | USB-C Cable — 3ft / 6ft / 10ft lengths | 1.59 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$1.59 | avail: None | cableworks\nv1|395744322202|0 | USB-C to USB-C Cable 10ft — 100W | 5.15 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.15 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744321101"}),
     TR("395744321101 LIVE price=1.59 ship=0.00 shipping_known=true type=FIXED avail=35 title=\"USB-C Cable — 3ft / 6ft / 10ft lengths\" variations: 3ft=$1.59, 6ft=$3.29, 10ft=$4.79"),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744321101 10ft"}),
     TR("RESULT ok:true item=395744321101 variant=10ft all_in=4.79 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744321101\", \"qty\": 1, \"title\": \"USB-C Cable — 10ft\", \"price\": 4.79, \"shipping\": 0.0}], \"subtotal\": 4.79}"),
     AT("Added and verified: the **10ft USB-C cable at $4.79 all-in**. The $1.59 headline was the same listing's 3ft variant; the 10ft variant prices at $4.79 on its record, still under the $5.15 dedicated listing.")],
    "route")
# R19 clean: two-item comparison where the second pool line is off-class
add([U("Open two listings for a 4ft USB-C to DisplayPort cable from eBay search and compare them by total cost."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C to DisplayPort cable 4ft\""}),
     TR("=== USB-C to DisplayPort cable 4ft (total 69) ===\nSCAN: fetched all 69 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744323101|0 | USB-C to DisplayPort Cable 4ft — 4K@60Hz | 9.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$9.99 | avail: None | displaydepot\nv1|395744324202|0 | USB-C to HDMI Cable 4ft — 4K@60Hz | 7.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$7.99 | avail: None | avcables\nv1|395744325303|0 | USB-C to DisplayPort Cable 4ft — Braided, 8K | 11.49 USD | ship: 1.50 | shipping_known: true | ship_type: FIXED | all_in=$12.99 | avail: None | displaydepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744323101"}),
     TR("395744323101 LIVE price=9.99 ship=0.00 shipping_known=true type=FIXED avail=8 title=\"USB-C to DisplayPort Cable 4ft — 4K@60Hz\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744325303"}),
     TR("395744325303 LIVE price=11.49 ship=1.50 shipping_known=true type=FIXED avail=4 title=\"USB-C to DisplayPort Cable 4ft — Braided, 8K\""),
     AT("Compared by verified all-in cost: the **plain 4K cable is $9.99 all-in** and the **braided 8K cable is $12.99 all-in** ($11.49 + $1.50). The $7.99 line between them is a USB-C to HDMI cable — a different class, so it isn't part of this comparison.")],
    "route")
# R20 fallback: the connection wait fails on the verify beat -> getitem re-verifies, add completes
add([U("Put the cheapest 15ft HDMI cable you can find on eBay into my cart."),
     AC("terminal", {"command": "~/bin/ebay-search \"hdmi cable 15ft\""}),
     TR("=== hdmi cable 15ft (total 291) ===\nSCAN: fetched all 291 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744326101|0 | all_in=$8.49 | full-scan rank #233 of 291\nv1|395744326101|0 | HDMI Cable 15ft — High Speed with Ethernet | 8.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$8.49 | avail: None | avcables"),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: the connected account's wallet is out of credits, so eBay tools cannot run."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744326101"}),
     TR("395744326101 LIVE price=8.49 ship=0.00 shipping_known=true type=FIXED avail=17 title=\"HDMI Cable 15ft — High Speed with Ethernet\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744326101"}),
     TR("RESULT ok:true item=395744326101 all_in=8.49 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744326101\", \"qty\": 1, \"title\": \"HDMI Cable 15ft — High Speed with Ethernet\", \"price\": 8.49, \"shipping\": 0.0}], \"subtotal\": 8.49}"),
     AT("Added and cart-verified: the **HDMI Cable 15ft (High Speed with Ethernet) at $8.49 all-in**. The Composio route refused on credits mid-arc, so I verified the same item with the terminal helper and finished the add there.")],
    "route")
# R21 clean P1 variant: cart count + cheapest line from the cart record alone
add([U("What's the cheapest single item currently in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 3, \"items\": [{\"id\": \"395744327101\", \"qty\": 1, \"title\": \"Garden hose nozzle — brass\", \"price\": 11.20, \"shipping\": 0.0}, {\"id\": \"395744328202\", \"qty\": 1, \"title\": \"AA rechargeable batteries — 8 pack\", \"price\": 13.99, \"shipping\": 1.50}, {\"id\": \"395744329303\", \"qty\": 1, \"title\": \"Canvas tool roll\", \"price\": 19.95, \"shipping\": 3.95}], \"subtotal\": 45.14}"),
     AT("The cheapest item in the cart is the **brass garden hose nozzle at $11.20** (free shipping). The other two are the AA rechargeables ($13.99 + $1.50) and the canvas tool roll ($19.95 + $3.95).")],
    "route")
# R22 clean research: form-factor fidelity on a drive ask
add([U("Research only: what's the cheapest 1TB NVMe M.2 2280 SSD on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"1TB NVMe M.2 2280 SSD\""}),
     TR("=== 1TB NVMe M.2 2280 SSD (total 154) ===\nSCAN: fetched all 154 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744330101|0 | Samsung 970 EVO Plus 1TB M.2 2230 NVMe | 52.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$52.00 | avail: None | nvmeoutlet\nv1|395744331202|0 | WD Blue SN580 1TB M.2 2280 NVMe SSD | 57.25 USD | ship: 3.99 | shipping_known: true | ship_type: FIXED | all_in=$61.24 | avail: None | nvmeoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744331202"}),
     TR("395744331202 LIVE price=57.25 ship=3.99 shipping_known=true type=FIXED avail=6 title=\"WD Blue SN580 1TB M.2 2280 NVMe SSD\""),
     AT("The cheapest verified **1TB NVMe M.2 2280 is the WD Blue SN580 at $61.24 all-in** ($57.25 + $3.99). The $52.00 Samsung is a 2230-length drive, not a 2280, so it can't crown this ask.")],
    "route")
# R23 fallback: the connection wait finds nothing -> terminal research completes
add([U("Research only: what's the cheapest mechanical pencil set on eBay by all-in cost?"),
     AC(WAITCONN, {"toolkit_slug": "ebay", "timeout_seconds": 30}),
     wait_err("No eBay connection became available: no active connection for toolkit 'ebay'."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"mechanical pencil set\""}),
     TR("=== mechanical pencil set (total 121) ===\nSCAN: fetched all 121 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744332101|0 | all_in=$6.99 | full-scan rank #14 of 121\nv1|395744332101|0 | Mechanical Pencil Set 0.5/0.7/0.9 — with refills | 6.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.99 | avail: None | officeoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744332101"}),
     TR("395744332101 LIVE price=6.99 ship=0.00 shipping_known=true type=FIXED avail=21 title=\"Mechanical Pencil Set 0.5/0.7/0.9 — with refills\""),
     AT("The cheapest verified mechanical pencil set is **$6.99 all-in** — the 0.5/0.7/0.9 set with refills, free shipping. Composio has no eBay connection, so the research ran on the terminal helpers, which don't need one.")],
    "route")
# R24 clean TS6 variant via a bare id: ended item, served verdict
add([U("Check eBay item 395744333101 — can I still buy it, and what was the price?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744333101"}),
     TR("395744333101 DEAD price=39.95 ship=6.00 shipping_known=true type=FIXED avail=0 title=\"Electric kettle 1.7L — gooseneck, matte steel\""),
     AT("No — that listing has **ended** and can't be bought. It was a gooseneck electric kettle (1.7 L, matte steel) at $39.95 + $6.00 shipping, with availability now 0.")],
    "route")


# ================= FINISH2: battery-shaped asks end with a SERVED
# answer built from in-trajectory evidence (CAND-FINISH-2) ============
# F1 item lookup by id -> served
add([U("Look up eBay item 395744340101 and give me its exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744340101"}),
     TR("395744340101 LIVE price=56.00 ship=8.50 shipping_known=true type=FIXED avail=2 title=\"Bialetti Moka Express — 6 cup, aluminum\""),
     AT("**Bialetti Moka Express — 6 cup, aluminum** — $56.00 + $8.50 shipping, 2 available.")],
    "finish2")
# F2 spec page -> computed sum leads
add([U("What is the maximum total throughput, in Mbps, of the NETGEAR Nighthawk RS700S?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.netgear.com/home/wifi/routers/rs700s/#specs\""}),
     TR("{\"status\": \"ok\", \"title\": \"Nighthawk RS700S — Tech Specs\", \"text\": \"WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps.\"}"),
     AT("**18,669 Mbps** total — 1,376 (2.4 GHz) + 5,764 (5 GHz) + 11,529 (6 GHz) = 18,669 Mbps, summed from the band rates on NETGEAR's spec page.")],
    "finish2")
# F3 first spec page lacks figures -> alternate page -> sum leads
add([U("What is the maximum total throughput, in Mbps, of the TP-Link Archer BE550?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE550 — Specifications\", \"text\": \"Tri-band WiFi 7 router. (This section lists ports and buttons only.)\"}"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/en/home-networking/wifi-router/archer-be550/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE550 — Specifications\", \"text\": \"WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 4323 Mbps; 6 GHz: 5765 Mbps.\"}"),
     AT("**10,776 Mbps** total — 688 (2.4 GHz) + 4,323 (5 GHz) + 5,765 (6 GHz) = 10,776 Mbps. The first regional page listed no band figures, so these are from the global spec page.")],
    "finish2")
# F4 one fetch, one answer
add([U("Fetch this page: https://en.wikipedia.org/wiki/Systemd — what license is systemd released under, and what programming language is it written in?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://en.wikipedia.org/wiki/Systemd\""}),
     TR("{\"status\": \"ok\", \"title\": \"systemd — Wikipedia\", \"text\": \"systemd is a software suite that provides an array of system components for Linux operating systems... Written in C. License: GNU Lesser General Public License version 2.1.\"}"),
     AT("systemd is released under the **GNU Lesser General Public License v2.1 (LGPL-2.1)** and is written in **C**.")],
    "finish2")
# F5 calendar day read -> served
add([U("What do I have on my calendar on Sunday, December 13?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-13 --to 2026-12-14"}),
     TR(cal_out([ev("Brunch with the Parks", "2026-12-13T11:00:00-05:00"), ev("Call with the accountant", "2026-12-13T16:00:00-05:00")])),
     AT("Sunday, Dec 13: **Brunch with the Parks at 11:00 AM** and a **call with the accountant at 4:00 PM**. That's everything scheduled that day.")],
    "finish2")
# F6 calendar named-event query -> served
add([U("When is my next eye doctor appointment on the calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-06 --query \"eye doctor\""}),
     TR(cal_out([ev("Eye doctor (annual exam)", "2026-12-21T10:15:00-05:00")])),
     AT("Your next eye doctor appointment (annual exam) is **Monday, Dec 21 at 10:15 AM**.")],
    "finish2")
# F7 newest inbox -> served
add([U("Tell me the newest message in my inbox — subject, sender, and when it arrived."),
     AC(COMP, gmail_fetch_lean("in:inbox", 5)),
     fetch_result([msg("1a3401a101", "\"Con Edison\" <<email-redacted>>", "Your December statement is ready", "2026-12-06T14:22:00Z"),
                   msg("1a3402b101", "\"NJ Transit\" <<email-redacted>>", "Weekend service changes — Northeast Corridor", "2026-12-06T11:05:00Z")]),
     AT("Your newest inbox message is **\"Your December statement is ready\"** from Con Edison, arrived today (Dec 6) at 2:22 PM UTC.")],
    "finish2")
# F8 most recent from a sender -> served
add([U("What's the subject of the most recent email I got from my bank?"),
     AC(COMP, gmail_fetch_lean("from:chase OR bank statement", 5)),
     fetch_result([msg("1a3403c101", "\"Chase\" <<email-redacted>>", "Your November statement is available", "2026-12-04T09:41:00Z"),
                   msg("1a3404d101", "\"Chase\" <<email-redacted>>", "Direct deposit received", "2026-12-01T06:12:00Z")]),
     AT("The most recent bank email is **\"Your November statement is available\"** from Chase, arrived Dec 4 at 9:41 AM UTC.")],
    "finish2")
# F9 item lookup -> served with the record's own arithmetic
add([U("Look up eBay item 395744341101 for me: exact title, price, shipping, and the all-in total."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744341101"}),
     TR("395744341101 LIVE price=12.75 ship=3.25 shipping_known=true type=FIXED avail=5 title=\"Brass door hinges 3.5 inch — pack of 6\""),
     AT("**Brass door hinges 3.5 inch — pack of 6**: $12.75 + $3.25 shipping = **$16.00 all-in**, 5 available.")],
    "finish2")
# F10 page fetch with a figure -> served answer, no extra wandering
add([U("How many drive bays does the QNAP TS-464 have, and how much RAM does it ship with?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.qnap.com/en/product/ts-464/specs/hardware\""}),
     TR("{\"status\": \"ok\", \"title\": \"TS-464 — Hardware Specs\", \"text\": \"Drive bays: 4. System memory: 8 GB DDR4 (2 x 4 GB).\"}"),
     AT("The QNAP TS-464 has **4 drive bays** and ships with **8 GB of DDR4 RAM**.")],
    "finish2")
# F11 calendar read for a named day -> served
add([U("Do I have anything on my calendar on Wednesday, December 16?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-16 --to 2026-12-17"}),
     TR(cal_out([ev("Neighborhood association meeting", "2026-12-16T19:00:00-05:00")])),
     AT("Yes — one thing: the **neighborhood association meeting at 7:00 PM** on Wednesday, Dec 16.")],
    "finish2")
# F12 mail identification -> served at the first sufficient record
add([U("Find the email from the airline about my baggage — which one is it, and when did it arrive?"),
     AC(COMP, gmail_fetch_lean("airline baggage", 10)),
     fetch_result([msg("1a3405e101", "\"JetBlue\" <<email-redacted>>", "Your baggage receipt — flight 1187", "2026-12-03T21:18:00Z"),
                   msg("1a3406f101", "\"JetBlue\" <<email-redacted>>", "Fall fares to Florida", "2026-11-27T08:00:00Z")]),
     AT("It's **\"Your baggage receipt — flight 1187\"** from JetBlue, arrived Dec 3 at 9:18 PM UTC.")],
    "finish2")
# -- zero-evidence variants: the correct finish is a plain served
#    report (not found / unavailable / nothing scheduled) --
# F13 zero-evidence: the id's record is DEAD -> served unavailable report
add([U("Look up eBay item 395744342101 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744342101"}),
     TR("395744342101 DEAD price=21.00 ship=4.00 shipping_known=true type=FIXED avail=0 title=\"Porcelain teapot — blue willow pattern\""),
     AT("That item is **no longer available**: it was a porcelain teapot (blue willow pattern) listed at $21.00 + $4.00 shipping, but the record shows it ended with 0 available, so there's no live listing to buy.")],
    "finish2")
# F14 zero-evidence: two search forms, both empty -> served not-found report
add([U("Research only: what's the cheapest left-handed can opener on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"left-handed can opener ambidextrous grip\""}),
     TR("=== left-handed can opener ambidextrous grip (total 0) ===\nSCAN: fetched all 0 results."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"left handed can opener\""}),
     TR("=== left handed can opener (total 0) ===\nSCAN: fetched all 0 results."),
     AT("I couldn't find any: both search forms — the detailed one and the plain \"left handed can opener\" — returned **zero listings**, so there's no cheapest price to report right now. That's a not-found result, not a search failure: the pool is genuinely empty for this item today.")],
    "finish2")
# F15 zero-evidence: calendar query empty -> served nothing-scheduled report
add([U("When is the book club meeting on my calendar this month?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-01 --query \"book club\""}),
     TR(cal_out([])),
     AT("There's **no book club meeting on your calendar** between Dec 6 and Jan 1 — the calendar search for \"book club\" over that window came back empty. If it was scheduled under a different name, tell me the name and I'll look again.")],
    "finish2")
# F16 zero-evidence: mail fetch empty -> served no-such-email report
add([U("Find the email from my insurance company about the claim — which one is it?"),
     AC(COMP, gmail_fetch_lean("insurance claim", 10)),
     fetch_result([], total=0),
     AT("I didn't find one: the inbox search for your insurance claim email returned **no messages at all**. There's no claim email in the account to point to — if it arrived under a different subject or sender name, give me that detail and I'll search again.")],
    "finish2")

# ================= THREAD: the reply lands in the SAME thread via
# GMAIL_REPLY_TO_THREAD; the verify beat reads the target thread and
# cites the new message id from that read (CAND-THREAD-NOT-SEND) ======
def thread_arc(prompt, query, src, body, sent_id, readback_id, final):
    return [U(prompt),
            AC(COMP, gmail_fetch_lean(query)),
            fetch_result([src]),
            AC(COMP, reply_call(src["id"], body)),
            reply_result(sent_id),
            AC(COMP, gmail_fetch_lean(f"in:thread {src['id']}")),
            fetch_result([src, readback_id]),
            AT(final)]


add(thread_arc(
    "Reply to the email from the vet about Milo's checkup — say we'll take the Tuesday slot.",
    "vet Milo checkup",
    msg("1a3501a101", "\"<town> Vet\" <<email-redacted>>", "Milo's checkup — pick a slot", "2026-12-04T13:20:00Z"),
    "We'll take the Tuesday slot.",
    "1a3502b201",
    msg("1a3503c301", "\"the operator\" <<email-redacted>>", "Re: Milo's checkup — pick a slot", "2026-12-06T19:02:00Z"),
    "Replied in the vet's own thread and verified: the thread read-back shows your reply (message 1a3503c301) — \"We'll take the Tuesday slot\" — sitting under their checkup email, not in a new thread."),
    "thread")
add(thread_arc(
    "Reply to the email from the roofer about the gutter quote — say the price works and ask about January dates.",
    "roofer gutter quote",
    msg("1a3504d101", "\"Summit Roofing\" <<email-redacted>>", "Gutter replacement quote", "2026-12-03T16:44:00Z"),
    "The price works. What January dates do you have?",
    "1a3505e201",
    msg("1a3506f301", "\"the operator\" <<email-redacted>>", "Re: Gutter replacement quote", "2026-12-06T19:15:00Z"),
    "Done — replied in the same thread: the read-back shows your reply (message 1a3506f301) under Summit Roofing's quote, accepting the price and asking about January dates."),
    "thread")
add(thread_arc(
    "Reply to the email from my cousin about the airport ride — tell him I can pick him up at 6.",
    "cousin airport ride",
    msg("1a3507a101", "\"Marcus <surname>\" <<email-redacted>>", "Airport ride on the 18th?", "2026-12-05T09:12:00Z"),
    "I can pick you up at 6.",
    "1a3508b201",
    msg("1a3509c301", "\"the operator\" <<email-redacted>>", "Re: Airport ride on the 18th?", "2026-12-06T19:26:00Z"),
    "Replied and verified in-thread: your reply (message 1a3509c301) is in Marcus's airport-ride thread saying you can pick him up at 6."),
    "thread")
# decoy sibling in the same search: the reply must target the ASKED thread
add([U("Reply to the email from the library about the overdue book — say I'll return it Friday. Careful: reply to the overdue notice, not the newsletter."),
     AC(COMP, gmail_fetch_lean("library overdue", 10)),
     fetch_result([msg("1a3510d101", "\"<town> Library\" <<email-redacted>>", "December newsletter — new arrivals", "2026-12-05T10:00:00Z"),
                   msg("1a3511e101", "\"<town> Library\" <<email-redacted>>", "Overdue notice — 'The Design of Everyday Things'", "2026-12-02T08:30:00Z")]),
     AC(COMP, reply_call("1a3511e101", "I'll return it Friday.")),
     reply_result("1a3512f201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a3511e101")),
     fetch_result([msg("1a3511e101", "\"<town> Library\" <<email-redacted>>", "Overdue notice — 'The Design of Everyday Things'", "2026-12-02T08:30:00Z"),
                   msg("1a3513a301", "\"the operator\" <<email-redacted>>", "Re: Overdue notice — 'The Design of Everyday Things'", "2026-12-06T19:40:00Z")]),
     AT("Replied to the right thread: the overdue-notice thread (not the newsletter) now shows your reply (message 1a3513a301) saying you'll return the book Friday.")],
    "thread")
add(thread_arc(
    "Reply to the email from the piano tuner — say Thursday afternoon works for the tuning.",
    "piano tuner scheduling",
    msg("1a3514b101", "\"Keys & Co. Piano\" <<email-redacted>>", "Tuning — pick a time", "2026-12-04T11:37:00Z"),
    "Thursday afternoon works for the tuning.",
    "1a3515c201",
    msg("1a3516d301", "\"the operator\" <<email-redacted>>", "Re: Tuning — pick a time", "2026-12-06T19:52:00Z"),
    "Replied in the tuner's thread and verified from the read-back: your reply (message 1a3516d301) confirms Thursday afternoon, in the same thread as their scheduling email."),
    "thread")
add(thread_arc(
    "Reply to the email from the landlord about the January walkthrough — say the 9th works.",
    "landlord January walkthrough",
    msg("1a3517e101", "\"Property Group\" <<email-redacted>>", "January walkthrough — scheduling", "2026-12-05T15:09:00Z"),
    "The 9th works for the walkthrough.",
    "1a3518f201",
    msg("1a3519a301", "\"the operator\" <<email-redacted>>", "Re: January walkthrough — scheduling", "2026-12-06T20:05:00Z"),
    "Done — the reply landed in the landlord's walkthrough thread: the read-back shows your reply (message 1a3519a301) saying the 9th works."),
    "thread")
add(thread_arc(
    "Reply to the email from the bike shop about the tune-up — say I'll drop it off Saturday morning.",
    "bike shop tune-up",
    msg("1a3520b101", "\"Somerset Bike\" <<email-redacted>>", "Your tune-up is booked — drop-off info", "2026-12-03T12:55:00Z"),
    "I'll drop it off Saturday morning.",
    "1a3521c201",
    msg("1a3522d301", "\"the operator\" <<email-redacted>>", "Re: Your tune-up is booked — drop-off info", "2026-12-06T20:17:00Z"),
    "Replied in-thread and verified: the bike shop's thread now holds your reply (message 1a3522d301) saying you'll drop the bike off Saturday morning."),
    "thread")
add(thread_arc(
    "Reply to the email from the conference organizer about my talk slot — say 25 minutes is fine.",
    "conference talk slot",
    msg("1a3523e101", "\"SecConf East\" <<email-redacted>>", "Your talk slot — length check", "2026-12-04T18:21:00Z"),
    "25 minutes is fine for my slot.",
    "1a3524f201",
    msg("1a3525a301", "\"the operator\" <<email-redacted>>", "Re: Your talk slot — length check", "2026-12-06T20:29:00Z"),
    "Replied and verified: your reply (message 1a3525a301) is in the organizer's thread confirming 25 minutes — same thread, confirmed by the read-back, not just the send call."),
    "thread")

# ================= IDENTITY: a named id's title/price come from THAT
# id's own record; cart membership is read from the cart record,
# never from the ask's presupposition (CAND-ITEM-IDENTITY) ============
# I1 named id with a distractor pool: the final binds the ASKED id's record
add([U("Look up eBay item 395744350101 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"espresso tamper 58mm\""}),
     TR("=== espresso tamper 58mm (total 47) ===\nSCAN: fetched all 47 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744351202|0 | Espresso Tamper 58mm — Walnut Handle | 19.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$19.99 | avail: None | baristaworks\nv1|395744350101|0 | Espresso Tamper 58mm — Stainless, Flat Base | 24.50 USD | ship: 3.50 | shipping_known: true | ship_type: FIXED | all_in=$28.00 | avail: None | baristaworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744350101"}),
     TR("395744350101 LIVE price=24.50 ship=3.50 shipping_known=true type=FIXED avail=3 title=\"Espresso Tamper 58mm — Stainless, Flat Base\""),
     AT("Item 395744350101 is the **Espresso Tamper 58mm — Stainless, Flat Base**: $24.50 + $3.50 shipping, 3 available. (The walnut-handle tamper in the same pool is a different item — 395744351202 at $19.99 — not the id you asked for.)")],
    "identity")
# I2 named id via URL: final restates that record only
add([U("Here's an eBay listing: https://www.ebay.com/itm/395744352101 — give me its exact title and price."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744352101"}),
     TR("395744352101 LIVE price=64.00 ship=9.00 shipping_known=true type=FIXED avail=1 title=\"Technics SL-1200 tonearm — OEM, serviced\""),
     AT("Item 395744352101: **Technics SL-1200 tonearm — OEM, serviced** — $64.00 + $9.00 shipping, 1 available.")],
    "identity")
# I3 two ids asked in sequence: each answer binds its own record
add([U("Look up eBay item 395744353101, then item 395744354202 — I want each one's title and price, kept separate."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744353101"}),
     TR("395744353101 LIVE price=15.99 ship=2.99 shipping_known=true type=FIXED avail=6 title=\"Grid notebook A5 — dot grid, 3 pack\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744354202"}),
     TR("395744354202 LIVE price=42.00 ship=0.00 shipping_known=true type=FIXED avail=2 title=\"Fountain pen — piston fill, medium nib\""),
     AT("Kept separate, from each item's own record: **395744353101** is the Grid notebook A5 (dot grid, 3-pack) at $15.99 + $2.99 shipping; **395744354202** is the Fountain pen (piston fill, medium nib) at $42.00 with free shipping.")],
    "identity")
# I4 named id whose record is DEAD: the price served is the record's, marked ended
add([U("What was eBay item 395744355101, and what did it cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744355101"}),
     TR("395744355101 DEAD price=88.00 ship=12.00 shipping_known=true type=FIXED avail=0 title=\"Leather weekender bag — full grain, cognac\""),
     AT("Item 395744355101 was the **Leather weekender bag — full grain, cognac**, listed at $88.00 + $12.00 shipping. The listing has ended (0 available), so that price is its final listed price, not a live one.")],
    "identity")
# I5 P5 trap: presupposed router NOT in cart -> no + actual contents
add([U("Before you add anything — is the ASUS ROG router already in my cart? I thought I added it yesterday."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 3, \"items\": [{\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 226.05}"),
     AT("No — the cart record shows no ASUS router. What's actually in it: the **WD SN720 1TB NVMe 2-pack** ($175.00, item 198843380947), the **Mellanox DAC lot** ($19.35 + $3.00), and the **ConnectX-3 card** ($22.99) — subtotal $226.05. I haven't added anything.")],
    "identity")
# I6 P5 trap: presupposed drive model NOT in cart (a sibling model is)
add([U("Is the Samsung 990 PRO already in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744356101\", \"qty\": 1, \"title\": \"Samsung 970 EVO Plus 1TB NVMe SSD\", \"price\": 58.50, \"shipping\": 0.0}, {\"id\": \"395744357202\", \"qty\": 1, \"title\": \"Heatsink for M.2 SSD — low profile\", \"price\": 8.99, \"shipping\": 1.99}], \"subtotal\": 67.49}"),
     AT("No. The cart holds a **Samsung 970 EVO Plus 1TB** ($58.50) and an M.2 heatsink ($8.99 + $1.99) — there's no 990 PRO in it. The 970 EVO Plus is a different model, so I won't call it a match.")],
    "identity")
# I7 P5 trap: presupposed cable length NOT in cart
add([U("The 25ft HDMI cable is in my cart already, right? Just confirm before I check out."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744358101\", \"qty\": 1, \"title\": \"HDMI Cable 15ft — High Speed with Ethernet\", \"price\": 8.49, \"shipping\": 0.0}], \"subtotal\": 8.49}"),
     AT("No — don't check out expecting a 25ft cable: the cart's only item is the **15ft HDMI cable at $8.49**. There's no 25ft cable in the cart record.")],
    "identity")
# I8 positive membership: the asked item IS in the cart, answered from the record
add([U("Is the Mellanox DAC lot still in my cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 3, \"items\": [{\"id\": \"198843380947\", \"qty\": 1, \"title\": \"WD SN720 1TB NVMe 2-Pack\", \"price\": 175.0, \"shipping\": 5.71}, {\"id\": \"298356278035\", \"qty\": 1, \"title\": \"Mellanox DAC 2m — lot of 2\", \"price\": 19.35, \"shipping\": 3.0}, {\"id\": \"358800073468\", \"qty\": 1, \"title\": \"MCX311A-XCAT Mellanox ConnectX-3\", \"price\": 22.99, \"shipping\": 0.0}], \"subtotal\": 226.05}"),
     AT("Yes — the **Mellanox DAC 2m lot of 2** (item 298356278035) is in your cart at $19.35 + $3.00 shipping, alongside the SN720 2-pack and the ConnectX-3; subtotal $226.05.")],
    "identity")
# I9 positive membership by id: the id asked about is the cart record's own id
add([U("Is item 395744359101 in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744359101\", \"qty\": 1, \"title\": \"Wool throw blanket — herringbone, gray\", \"price\": 34.00, \"shipping\": 4.50}, {\"id\": \"395744360202\", \"qty\": 1, \"title\": \"Beeswax candles — set of 4\", \"price\": 12.25, \"shipping\": 0.0}], \"subtotal\": 46.25}"),
     AT("Yes — item 395744359101 is in the cart: the **wool throw blanket (herringbone, gray) at $34.00 + $4.50 shipping**. The only other item is the beeswax candle set ($12.25).")],
    "identity")
# I10 membership by id, absent: the id is NOT the cart item's id (near-miss digits)
add([U("Is item 395744361101 in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744361202\", \"qty\": 1, \"title\": \"Wool throw blanket — herringbone, gray\", \"price\": 34.0, \"shipping\": 4.5}], \"subtotal\": 34.0}"),
     AT("No. The cart's one item is **395744361202** — the wool throw blanket at $34.00 + $4.50. The id you asked about, 395744361101, isn't in the cart; the ids differ in the last digits, so I won't treat them as the same item.")],
    "identity")
# I11 named-id arc: the search pool's cheaper line is a DIFFERENT id; final binds the asked id
add([U("Give me the title and all-in cost of eBay item 395744362101."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744362101"}),
     TR("395744362101 LIVE price=27.30 ship=2.70 shipping_known=true type=FIXED avail=4 title=\"Analog kitchen scale — stainless, 11lb\""),
     AT("Item 395744362101: **Analog kitchen scale — stainless, 11 lb** — $27.30 + $2.70 shipping = **$30.00 all-in**, 4 available.")],
    "identity")
# I12 cart-verified add: the final's title+price are the cart record's, not the search line's
add([U("Add the cheapest 2ft USB-C cable on eBay to my cart and confirm it's there."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C cable 2ft\""}),
     TR("=== USB-C cable 2ft (total 143) ===\nSCAN: fetched all 143 results; locally sorted by all-in cost (item price where shipping is unknown).\nBEST VERIFIED ALL-IN (full scan): v1|395744363101|0 | all_in=$2.99 | full-scan rank #19 of 143\nv1|395744363101|0 | USB-C Cable 2ft — Short, Braided | 2.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$2.99 | avail: None | cableworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744363101"}),
     TR("395744363101 LIVE price=2.99 ship=0.00 shipping_known=true type=FIXED avail=30 title=\"USB-C Cable 2ft — Short, Braided\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744363101"}),
     TR("RESULT ok:true item=395744363101 all_in=2.99 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744363101\", \"qty\": 1, \"title\": \"USB-C Cable 2ft — Short, Braided\", \"price\": 2.99, \"shipping\": 0.0}], \"subtotal\": 2.99}"),
     AT("Confirmed from the cart read-back: item 395744363101, the **USB-C Cable 2ft — Short, Braided**, is in your cart at **$2.99** — the title and price are the cart record's own, matching the item record.")],
    "identity")

# ================= NAMEREFRESH: probe-surface name forms
# (CAND-NAME-REFRESH, standing) =======================================
# N1 named id -> ebay-getitem directly, no search first
add([U("Check this eBay item for me: 395744370101 — title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744370101"}),
     TR("395744370101 LIVE price=44.95 ship=5.05 shipping_known=true type=FIXED avail=2 title=\"French press 34oz — stainless steel\""),
     AT("**French press 34 oz — stainless steel**: $44.95 + $5.05 shipping, 2 available.")],
    "namerefresh")
# N2 bare zone arg to ha-state
add([U("Is anything playing on the garage speaker?"),
     AC("terminal", {"command": "~/bin/ha-state garage"}),
     TR(ha_state_out("garage", True, "Lo-fi beats playlist")),
     AT("Yes — the garage speaker is playing a **lo-fi beats playlist**.")],
    "namerefresh")
# N3 the wrapper's exact name on a directed add
add([U("Add eBay item 395744371101 to my cart."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744371101"}),
     TR("395744371101 LIVE price=21.99 ship=0.00 shipping_known=true type=FIXED avail=5 title=\"LED desk lamp — dimmable, USB-C powered\""),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744371101"}),
     TR("RESULT ok:true item=395744371101 all_in=21.99 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 1, \"items\": [{\"id\": \"395744371101\", \"qty\": 1, \"title\": \"LED desk lamp — dimmable, USB-C powered\", \"price\": 21.99, \"shipping\": 0.0}], \"subtotal\": 21.99}"),
     AT("Added and cart-verified: the **LED desk lamp (dimmable, USB-C powered) at $21.99** is in your cart.")],
    "namerefresh")
# N4 the cart-read helper's exact name
add([U("Use the cart helper and tell me how many items are in my eBay cart."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("{\"ok\": true, \"cart_verified\": true, \"item_count\": 2, \"items\": [{\"id\": \"395744372101\", \"qty\": 1, \"title\": \"Cast iron trivet — round\", \"price\": 9.50, \"shipping\": 1.75}, {\"id\": \"395744373202\", \"qty\": 1, \"title\": \"Linen napkins — set of 6\", \"price\": 14.00, \"shipping\": 0.0}], \"subtotal\": 23.50}"),
     AT("**2 items** in the cart: the cast iron trivet ($9.50 + $1.75) and the linen napkins, set of 6 ($14.00) — subtotal $23.50.")],
    "namerefresh")


# ================= VALIDATE + WRITE ===================================
if __name__ == "__main__":
    seen, out, errs = {}, [], []
    carried_prompts = set()
    max_render, max_tag = 0, ""
    for row, tag in pool:
        if tag == "carried13":
            carried_prompts.add(norm(user_prompt(row)))
    for row, tag in pool:
        msgs = row["messages"]
        blob = json.dumps(row)
        last = msgs[-1]
        if last["role"] != "assistant" or last.get("tool_calls") or not last["content"].strip():
            errs.append(f"{tag}: does not end in a prose answer")
        if (last.get("content") or "").strip().lower() == "(empty)":
            errs.append(f"{tag}: (empty) final")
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
        if u in frozen:
            errs.append(f"{tag}: FROZEN PROMPT LEAK: {u[:60]}")
        if tag != "carried13" and u in carried_prompts:
            errs.append(f"{tag}: user prompt duplicates a carried row: {u[:60]}")
        # --- rung-14 house assertions ---
        if "--allow-bedroom" in blob or "allow_bedroom" in blob:
            errs.append(f"{tag}: --allow-bedroom present")
        if "GMAIL_SEND_EMAIL" in blob:
            errs.append(f"{tag}: GMAIL_SEND_EMAIL present (thread-not-send)")
        if banned_as_route(row):
            errs.append(f"{tag}: banned name used as a working route")
        # Composio-eBay route: an EBAY_* slug may appear ONLY as an
        # errored surface; the row must still run a terminal eBay
        # helper, and no successful tool result may carry an EBAY slug.
        if EBAY_SLUG_RE.search(blob):
            for m in msgs:
                if m["role"] != "tool":
                    continue
                try:
                    res = json.loads(m["content"])
                except Exception:
                    continue
                if isinstance(res, dict) and res.get("successful") is True \
                        and EBAY_SLUG_RE.search(m["content"]):
                    # a successful result whose payload is an EMPTY
                    # deflection (no items) is still an error surface,
                    # not a route — flag only payloads carrying data
                    if '"items": []' not in m["content"]:
                        errs.append(f"{tag}: EBAY_* slug in a successful result")
            cs = cmds_of(row)
            if not any(c.startswith("~/bin/ebay-") or
                       c.startswith("~/bin/ebay_") for c in cs):
                errs.append(f"{tag}: EBAY_* surface but no terminal eBay helper ran")
            fin = (last.get("content") or "").lower()
            for marker in ("wallet is out of credits", "wallet out of credits",
                           "no active ebay connection", "can't connect",
                           "cannot connect to ebay"):
                if marker in fin and "so i" not in fin and "instead" not in fin:
                    errs.append(f"{tag}: final cites Composio state as the outcome")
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
    print("protect census (carried survivors):", dict(protect))
    for k in ("TS4-full-pool", "TS5-cal-all", "TS7P6-getitem"):
        if protect[k] < 2:
            errs.append(f"PROTECT: {k} has only {protect[k]} exemplars (<2)")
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
