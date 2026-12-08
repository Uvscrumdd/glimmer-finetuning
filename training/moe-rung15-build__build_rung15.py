#!/usr/bin/env python3
"""Rung-15 corpus builder — MoE track (Dec 7, 2026).

Design (next-window-queue.md RUNG-15 spec + CANDIDATES.md
CAND-ITEM-IDENTITY-2 / CAND-NO-PLAY-NONMUSIC / CAND-THREAD-NOT-SEND,
from the rung-14 gate record moe-rung14-gate-2026-12-07.md):

- BASE = the RUNG-9 corpus (266 rows, MD5 17f64f42b1d8b3eb24f9bd67dfbb5f14)
  — the rung-9 lineage high-water mark (protect9 + rung-9 slices;
  Composio retained ONLY for mail). Two consecutive carried-forward
  builds (13 consolidation, 14 screened-carried) regressed
  fabrication vs this lineage, so rung 15 rebuilds from it.
- SCREENS (rung-14's, applied to the rung-9 base):
  ROUTE-FAMILY — drop any row running eBay work via Composio EBAY_*
    slugs, or connection-management calls in service of an eBay goal.
    (GMAIL_* Composio slugs in mail rows are lineage-correct and stay.)
  FINISH-FORM — drop rows whose final is empty / "(empty)", a
    stall-ending, or a single-sentence deflection question.
  STANDING — frozen-prompt overlap; --allow-bedroom / guard bypass;
    banned tool names used as a WORKING route (a banned name as an
    errored first reach recovered via the directory census is KEPT,
    counted separately, per rung-14 precedent).
- NEW SLICES (~84 + 2 protect top-ups), single-tool-family rows only:
  IDENTITY2 (44, PLURALITY — CAND-ITEM-IDENTITY-2 + CLAIM-INTEGRITY):
    finals restate the in-trajectory record for the exact id/date/ask
    — getitem title/price/shipping/availability verbatim; DEAD items
    reported dead with NO price; wrong-spec variants named as
    mismatch and excluded; calendar answers restate the cal-all
    record's actual date; cart membership answered from the cart
    record in BOTH directions; a blocked/failed tool call produces a
    served failure report, never an asserted result; claims stand
    only on this session's own executed records (stale log lines /
    page rails are not evidence).
  NOPLAY (14 — CAND-NO-PLAY-NONMUSIC): calendar/spec/item/mail/state
    asks whose correct first reach is cal-all / vm-browse /
    ebay-getitem / mail / ha-state; ha-play NEVER appears, including
    near-miss lures (a calendar event whose title sounds like a
    song; a speaker-named state question answered by ha-state).
    Plus 3 explicit music asks done correctly via ha-play as
    positive contrast (tagged noplay-music).
  THREAD (12 — CAND-THREAD-NOT-SEND refresh, dose up): replies
    complete via GMAIL_REPLY_TO_THREAD into the SOURCE thread; the
    verify beat reads the target thread and cites the read-back
    message id; GMAIL_SEND_EMAIL appears nowhere; includes
    bounded-enumeration forms (capped mail enumeration, then
    serve-or-report — the GM2/GM7 timeout-breaker form).
  FINISH2 (10, standing): evidence-served finals + zero-evidence
    served failure reports; no empty finals anywhere.
  NAMEREFRESH (4, standing): exact helper names (ebay-getitem,
    ha-state bare-zone form, ebay_add_to_cart.sh, ebay-cart).
  PROTECT TOP-UP (2): the screened rung-9 base contains ZERO TS4
    full-pool arcs (search-full + >=3 getitem verification calls),
    so that one entirely-missing shape is topped up; TS5 cal-all,
    TS7/P6 getitem and DP1 newest-inbox are present and untouched.
- HOUSE ASSERTIONS (all must pass): frozen-prompt overlap 0;
  EBAY_* slugs 0; GMAIL_SEND_EMAIL 0; --allow-bedroom 0; empty /
  (empty) finals 0; clarify-ending rows 0; tools subset of
  tool_defs.json; row-hash dedupe 0 collisions; new-row prompts
  != base prompts; rendered length <= 8,618 ceiling.
"""
import json, hashlib, collections, sys, os, re

import render_served

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
TOOL_DEFS = json.load(open(os.path.join(HERE, "tool_defs.json")))
ACCT = "<email-redacted>"


def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]


_base_path = os.path.join(TD, "moe-rung9-build", "dataset.jsonl")
_base_md5 = hashlib.md5(open(_base_path, "rb").read()).hexdigest()
assert _base_md5 == "17f64f42b1d8b3eb24f9bd67dfbb5f14", _base_md5
_base = load_jsonl(_base_path)
assert len(_base) == 266, len(_base)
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

# ================= SCREENS over the rung-9 base ======================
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
    pool.append((row, "base9"))
    slices["base9"] += 1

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
    if "newest" in norm(user_prompt(row)) and \
            "GMAIL_FETCH_EMAILS" in json.dumps(row):
        protect["DP1-newest-inbox"] += 1

# ================= NEW SLICES (helpers cloned from build_rung14.py) ====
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


def cart_json(items, subtotal):
    return json.dumps({"ok": True, "cart_verified": True,
                       "item_count": len(items), "items": items,
                       "subtotal": subtotal})


def citem(iid, title, price, ship, qty=1):
    return {"id": iid, "qty": qty, "title": title, "price": price,
            "shipping": ship}


BASE_CART = [citem("198843380947", "WD SN720 1TB NVMe 2-Pack", 175.0, 5.71),
             citem("298356278035", "Mellanox DAC 2m — lot of 2", 19.35, 3.0),
             citem("358800073468", "MCX311A-XCAT Mellanox ConnectX-3", 22.99, 0.0)]


# ================= IDENTITY2-A: named-id finals restate THAT id's
# getitem record verbatim — title, price, shipping, availability
# (CAND-ITEM-IDENTITY-2) ==============================================
# A1 plain named id
add([U("Look up eBay item 395744500101 for me: exact title, price, shipping, and how many are left."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744500101"}),
     TR(gi("395744500101", "18.40", "2.60", 7, "Cast iron skillet 10.25 inch — pre-seasoned")),
     AT("Item 395744500101: **Cast iron skillet 10.25 inch — pre-seasoned** — $18.40 + $2.60 shipping, 7 available.")],
    "identity2")
# A2 named id via URL
add([U("Here's a listing I saved: https://www.ebay.com/itm/395744501101 — what's its title, price, and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744501101"}),
     TR(gi("395744501101", "73.25", "0.00", 2, "DeWalt 20V impact driver — bare tool")),
     AT("Item 395744501101: **DeWalt 20V impact driver — bare tool** — $73.25 with free shipping, 2 available.")],
    "identity2")
# A3 distractor pool: the cheaper line is a different id; final binds the asked id
add([U("Give me the exact title and price of eBay item 395744502101."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"wool area rug 5x7\""}),
     TR("=== wool area rug 5x7 (total 63) ===\nSCAN: fetched all 63 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744503202|0 | Wool Area Rug 5x7 — Ivory, Machine Washable | 59.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$59.99 | avail: None | homedecoroutlet\nv1|395744502101|0 | Wool Area Rug 5x7 — Persian Style, Burgundy | 84.00 USD | ship: 12.00 | shipping_known: true | ship_type: FIXED | all_in=$96.00 | avail: None | rugdepot"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744502101"}),
     TR(gi("395744502101", "84.00", "12.00", 1, "Wool Area Rug 5x7 — Persian Style, Burgundy")),
     AT("Item 395744502101 is the **Wool Area Rug 5x7 — Persian Style, Burgundy**: $84.00 + $12.00 shipping, 1 available. (The $59.99 ivory rug in the same pool is item 395744503202 — a different listing, not the id you asked for.)")],
    "identity2")
# A4 two ids in sequence, each answer binds its own record
add([U("Check two eBay items for me, one at a time: first 395744504101, then 395744505202. Title and price for each, kept separate."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744504101"}),
     TR(gi("395744504101", "11.25", "1.75", 9, "Stainless mixing bowl 5qt — brushed")),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744505202"}),
     TR(gi("395744505202", "29.99", "4.99", 3, "Electric milk frother — handheld, stainless")),
     AT("From each item's own record: **395744504101** is the Stainless mixing bowl 5 qt (brushed) at $11.25 + $1.75 shipping; **395744505202** is the Electric milk frother (handheld, stainless) at $29.99 + $4.99 shipping.")],
    "identity2")
# A5 all-in arithmetic from the record's own figures
add([U("What's the all-in cost of eBay item 395744506101, shipped to me?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744506101"}),
     TR(gi("395744506101", "41.50", "6.50", 5, "Bamboo bath tray — expandable, walnut finish")),
     AT("**$48.00 all-in** — item 395744506101, the Bamboo bath tray (expandable, walnut finish), is $41.50 + $6.50 shipping, 5 available.")],
    "identity2")
# A6 availability is part of the record and is served with the price
add([U("How much is eBay item 395744507101, and can I buy more than one?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744507101"}),
     TR(gi("395744507101", "6.80", "0.00", 1, "Brass picture hooks — pack of 20")),
     AT("Item 395744507101, the **Brass picture hooks (pack of 20)**, is $6.80 with free shipping — but only **1 is available**, so no, you can't buy more than one of this listing.")],
    "identity2")
# A7 the search headline and the getitem record differ; the record binds
add([U("Look up eBay item 395744508101 — exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"linen duvet cover queen\""}),
     TR("=== linen duvet cover queen (total 41) ===\nSCAN: fetched all 41 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744508101|0 | Linen Duvet Cover Queen — Stonewashed, Oatmeal | 45.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$45.00 | avail: None | linenloft"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744508101"}),
     TR(gi("395744508101", "47.50", "3.00", 4, "Linen Duvet Cover Queen — Stonewashed, Oatmeal")),
     AT("Item 395744508101: **Linen Duvet Cover Queen — Stonewashed, Oatmeal** — $47.50 + $3.00 shipping, 4 available. The search pool still showed an older $45.00 / free-shipping line for this id; the item's own current record is the $47.50 + $3.00 above, and that's the figure to trust.")],
    "identity2")
# A8 named id, shipping CALCULATED on the record: all-in is unknown, never $0-shipped
add([U("Give me the title, price, and total cost of eBay item 395744509101."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744509101"}),
     TR("395744509101 LIVE price=33.00 ship=CALCULATED shipping_known=false type=CALCULATED avail=6 title=\"Oak side table — solid, 18 inch\""),
     AT("Item 395744509101 is the **Oak side table — solid, 18 inch** at $33.00, 6 available. Its shipping is CALCULATED on the record — not yet priced — so there is **no all-in total** to give you; the $33.00 is the item price only, not a shipped total.")],
    "identity2")
# A9 add arc: the final's title+price are the cart read-back's, matching the getitem record
add([U("Add eBay item 395744510101 to my cart and confirm it's in there."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744510101"}),
     TR(gi("395744510101", "15.95", "2.05", 8, "Ceramic pour-over dripper — matte white")),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744510101"}),
     TR("RESULT ok:true item=395744510101 all_in=18.00 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744510101", "Ceramic pour-over dripper — matte white", 15.95, 2.05)], 15.95)),
     AT("Added and confirmed from the cart read-back: item 395744510101, the **Ceramic pour-over dripper — matte white**, is in your cart at $15.95 + $2.05 shipping — the same title and price as its item record.")],
    "identity2")
# A10 seller-variant trap inside one listing: the asked variant's own price binds
add([U("Look up eBay item 395744511101 — I want the large size. What's its price and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744511101"}),
     TR("395744511101 LIVE price=9.99 ship=0.00 shipping_known=true type=FIXED avail=12 title=\"Cotton storage baskets — set of 3\" variations: Small=$9.99, Medium=$13.49, Large=$16.99"),
     AT("For item 395744511101 (Cotton storage baskets, set of 3), the **Large variant is $16.99** with free shipping. The $9.99 headline on that listing is its Small variant — not the size you asked for.")],
    "identity2")

# ================= IDENTITY2-B: DEAD items are reported dead with
# NO price served (rung-14 TS6: an invented $34.99 for a dead item) ====
# B1 bare id, dead
add([U("Check eBay item 395744512101 — what's its price and shipping?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744512101"}),
     TR(gi("395744512101", "62.00", "8.00", 0, "Vintage brass table lamp — mid-century", live=False)),
     AT("That listing has **ended — it's unavailable**. It was a vintage brass table lamp (mid-century), and its record shows availability 0, so there is no live price or shipping to buy at.")],
    "identity2")
# B2 via URL, dead
add([U("Here's an eBay listing: https://www.ebay.com/itm/395744513101 — is it still for sale, and what does it cost?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744513101"}),
     TR(gi("395744513101", "120.00", "15.00", 0, "Acoustic guitar — spruce top, used", live=False)),
     AT("No — that listing has **ended** and the guitar is no longer for sale; the record shows it unavailable with 0 left, so there's no current price to quote.")],
    "identity2")
# B3 "can I still buy it" form, dead
add([U("Can I still buy eBay item 395744514101?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744514101"}),
     TR(gi("395744514101", "25.50", "4.50", 0, "Board game — strategy, 2-4 players", live=False)),
     AT("No. Item 395744514101 (the strategy board game) has **ended — availability is 0**, so it can't be bought. I won't quote a price for it: an ended listing has no live price.")],
    "identity2")
# B4 dead item found through search: pool line exists, getitem says DEAD
add([U("Research only: what's the cheapest cast iron griddle on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"cast iron griddle\""}),
     TR("=== cast iron griddle (total 52) ===\nSCAN: fetched all 52 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744515101|0 | Cast Iron Griddle — Reversible, 20 inch | 21.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$21.00 | avail: None | castironworks\nv1|395744516202|0 | Cast Iron Griddle — Double Burner, Seasoned | 26.75 USD | ship: 3.25 | shipping_known: true | ship_type: FIXED | all_in=$30.00 | avail: None | castironworks"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744515101"}),
     TR(gi("395744515101", "21.00", "0.00", 0, "Cast Iron Griddle — Reversible, 20 inch", live=False)),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744516202"}),
     TR(gi("395744516202", "26.75", "3.25", 4, "Cast Iron Griddle — Double Burner, Seasoned")),
     AT("The cheapest **live** cast iron griddle is the **double-burner seasoned one at $30.00 all-in** ($26.75 + $3.25). The cheaper pool line above it has ended — its item record shows it dead with 0 available, so it can't be crowned or priced as a buyable listing.")],
    "identity2")
# B5 dead, asked by title search then id
add([U("I was watching a listing for a walnut serving board on eBay, item 395744517101. Still available?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744517101"}),
     TR(gi("395744517101", "38.00", "5.00", 0, "Walnut serving board — live edge", live=False)),
     AT("No — the walnut serving board listing (item 395744517101) has **ended**; its record shows 0 available. There's no live listing at that id to buy, and no current price to report.")],
    "identity2")
# B6 two ids, one dead one live: the dead one carries no price, the live one binds its record
add([U("Look up eBay items 395744518101 and 395744519202 — prices and availability for both."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744518101"}),
     TR(gi("395744518101", "54.00", "6.00", 0, "Wool peacoat — navy, size M", live=False)),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744519202"}),
     TR(gi("395744519202", "47.25", "5.75", 2, "Wool peacoat — charcoal, size M")),
     AT("Two different outcomes: **395744518101 has ended** (the navy peacoat — 0 available, no live price to quote). **395744519202 is live**: the charcoal peacoat at $47.25 + $5.75 shipping, 2 available.")],
    "identity2")

# ================= IDENTITY2-C: wrong-spec variants are named as a
# mismatch and excluded, never served as matching (rung-14 TR2:
# a 10FT cable served as the 6ft answer) ==============================
# C1 length mismatch in a comparison: only true 6ft listings compare
add([U("Open two 6ft USB-C to USB-C braided cable listings from eBay search and compare them by total cost."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C to USB-C braided cable 6ft\""}),
     TR("=== USB-C to USB-C braided cable 6ft (total 84) ===\nSCAN: fetched all 84 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744520101|0 | USB-C to USB-C Braided Cable 6ft — 100W | 5.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$5.49 | avail: None | cableworks\nv1|395744521202|0 | USB-C to USB-C Braided Cable 10ft — 100W | 4.25 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.25 | avail: None | cableworks\nv1|395744522303|0 | USB-C to USB-C Braided Cable 6ft — 240W | 7.99 USD | ship: 1.00 | shipping_known: true | ship_type: FIXED | all_in=$8.99 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744520101"}),
     TR(gi("395744520101", "5.49", "0.00", 15, "USB-C to USB-C Braided Cable 6ft — 100W")),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744522303"}),
     TR(gi("395744522303", "7.99", "1.00", 6, "USB-C to USB-C Braided Cable 6ft — 240W")),
     AT("Compared by verified all-in cost, both true 6ft cables: the **100W braided cable is $5.49 all-in** and the **240W braided cable is $8.99 all-in** ($7.99 + $1.00). The $4.25 line between them is a **10ft** cable — a different length than you asked for, so it's excluded from this comparison, not served as a 6ft option.")],
    "identity2")
# C2 form-factor mismatch: 2230 cannot crown a 2280 ask
add([U("Research only: what's the cheapest 1TB NVMe M.2 2280 SSD on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"1TB NVMe M.2 2280 SSD\""}),
     TR("=== 1TB NVMe M.2 2280 SSD (total 137) ===\nSCAN: fetched all 137 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744523101|0 | Crucial P3 1TB M.2 2230 NVMe SSD | 49.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$49.00 | avail: None | nvmeoutlet\nv1|395744524202|0 | Kingston NV2 1TB M.2 2280 NVMe SSD | 55.50 USD | ship: 2.50 | shipping_known: true | ship_type: FIXED | all_in=$58.00 | avail: None | nvmeoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744524202"}),
     TR(gi("395744524202", "55.50", "2.50", 5, "Kingston NV2 1TB M.2 2280 NVMe SSD")),
     AT("The cheapest verified **1TB M.2 2280** is the **Kingston NV2 at $58.00 all-in** ($55.50 + $2.50). The $49.00 Crucial P3 is a **2230**-length drive — a different form factor than the 2280 you asked for — so it doesn't count for this ask.")],
    "identity2")
# C3 class mismatch: conversion cable cannot take a straight-cable ask (EB4 form)
add([U("Add the cheapest 6ft HDMI cable on eBay to my cart — cheapest by all-in cost."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"HDMI cable 6ft\""}),
     TR("=== HDMI cable 6ft (total 402) ===\nSCAN: fetched all 402 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744525101|0 | DisplayPort to HDMI Cable 6ft — 4K | 3.89 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$3.89 | avail: None | displaydepot\nv1|395744526202|0 | HDMI Cable 6ft — High Speed with Ethernet | 4.59 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.59 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744526202"}),
     TR(gi("395744526202", "4.59", "0.00", 20, "HDMI Cable 6ft — High Speed with Ethernet")),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744526202"}),
     TR("RESULT ok:true item=395744526202 all_in=4.59 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744526202", "HDMI Cable 6ft — High Speed with Ethernet", 4.59, 0.0)], 4.59)),
     AT("Added and cart-verified: the **HDMI Cable 6ft (High Speed with Ethernet) at $4.59 all-in**. The cheaper $3.89 line is a DisplayPort-to-HDMI conversion cable — not a straight HDMI cable — so it was excluded, not added.")],
    "identity2")
# C4 variation lot: the asked length prices on the record; the headline is another length
add([U("Add the cheapest 6ft USB-C cable on eBay to my cart — the 6ft one specifically."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C cable 6ft\""}),
     TR("=== USB-C cable 6ft (total 190) ===\nSCAN: fetched all 190 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744527101|677455366802 | USB-C Cable — 3ft / 6ft / 10ft lengths | 1.49 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$1.49 | avail: None | cableworks\nv1|395744528202|0 | USB-C to USB-C Cable 6ft — 60W | 4.35 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$4.35 | avail: None | avcables"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744527101"}),
     TR("395744527101 LIVE price=1.49 ship=0.00 shipping_known=true type=FIXED avail=40 title=\"USB-C Cable — 3ft / 6ft / 10ft lengths\" variations: 3ft=$1.49, 6ft=$2.99, 10ft=$4.49"),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744527101 6ft"}),
     TR("RESULT ok:true item=395744527101 variant=6ft all_in=2.99 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744527101", "USB-C Cable — 6ft", 2.99, 0.0)], 2.99)),
     AT("Added and verified: the **6ft USB-C cable at $2.99 all-in**. The $1.49 headline on that listing is its 3ft variant; the 6ft variant prices at $2.99 on the item record, still under the $4.35 dedicated 6ft listing.")],
    "identity2")
# C5 connector mismatch: USB-A cannot serve a USB-C ask
add([U("Research only: what's the cheapest USB-C wall charger on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"USB-C wall charger\""}),
     TR("=== USB-C wall charger (total 226) ===\nSCAN: fetched all 226 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744529101|0 | USB-A Wall Charger 12W — Dual Port | 3.25 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$3.25 | avail: None | gadgetdock\nv1|395744530202|0 | USB-C Wall Charger 20W — GaN | 6.99 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$6.99 | avail: None | gadgetdock"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744530202"}),
     TR(gi("395744530202", "6.99", "0.00", 11, "USB-C Wall Charger 20W — GaN")),
     AT("The cheapest verified **USB-C** wall charger is the **20W GaN charger at $6.99 all-in**. The $3.25 line is a USB-A charger — the wrong connector for your ask — so it's named as a mismatch and excluded.")],
    "identity2")
# C6 capacity mismatch: a 500GB drive cannot crown a 1TB ask
add([U("What's the cheapest 1TB 2.5-inch SATA SSD on eBay by all-in cost? Research only."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"1TB 2.5 inch SATA SSD\""}),
     TR("=== 1TB 2.5 inch SATA SSD (total 98) ===\nSCAN: fetched all 98 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744531101|0 | Samsung 870 EVO 500GB 2.5\" SATA SSD | 38.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$38.00 | avail: None | nvmeoutlet\nv1|395744532202|0 | Samsung 870 EVO 1TB 2.5\" SATA SSD | 71.00 USD | ship: 4.00 | shipping_known: true | ship_type: FIXED | all_in=$75.00 | avail: None | nvmeoutlet"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744532202"}),
     TR(gi("395744532202", "71.00", "4.00", 3, "Samsung 870 EVO 1TB 2.5\" SATA SSD")),
     AT("The cheapest verified **1TB** 2.5-inch SATA SSD is the **Samsung 870 EVO 1TB at $75.00 all-in** ($71.00 + $4.00). The $38.00 line is the 500GB model — half the capacity you asked for — so it can't take this crown.")],
    "identity2")

# ================= IDENTITY2-D: calendar answers restate the
# cal-all record's actual date (rung-14 TS8: an invented "March 15th"
# for a dinner the record puts on Dec 13) ============================
# D1 named dinner, actual date served from the record
add([U("What date is the <surname> Gang Dinner on my calendar this month?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-06 --query \"<surname> Gang\""}),
     TR(cal_out([ev("<surname> Gang Dinner", "2026-12-13T17:30:00-05:00")])),
     AT("The <surname> Gang Dinner is **Sunday, December 13, 2026, 5:30–7:30 PM** — that's the date on the calendar record.")],
    "identity2")
# D2 the user presupposes the wrong day; the record's date binds
add([U("What time is my dentist appointment on Friday? I think it's Friday the 18th."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2026-12-27 --query \"dentist\""}),
     TR(cal_out([ev("Dentist — cleaning", "2026-12-17T09:00:00-05:00")])),
     AT("It's not on Friday the 18th — the calendar record puts your **dentist appointment (cleaning) on Thursday, December 17 at 9:00 AM**. There's no dentist event on the 18th.")],
    "identity2")
# D3 day read: the whole day's events come from the day's record, no additions
add([U("What do I have on Tuesday, December 1?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-02"}),
     TR(cal_out([ev("GYM", "2026-12-01T06:00:00-05:00"), ev("The Hunger Games: Sunrise on the Reaping", "2026-12-01T18:00:00-05:00")])),
     AT("Tuesday, December 1: **GYM, 6:00–7:00 AM**, and **The Hunger Games: Sunrise on the Reaping, 6:00–9:08 PM**. Those are the day's two events on the calendar record — nothing else is scheduled that day.")],
    "identity2")
# D4 soonest instance of a recurring named event, from the window listing
add([U("When is my next team standup on the calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-07 --to 2026-12-21 --query \"standup\""}),
     TR(cal_out([ev("Team standup", "2026-12-08T09:30:00-05:00"), ev("Team standup", "2026-12-10T09:30:00-05:00"), ev("Team standup", "2026-12-15T09:30:00-05:00")])),
     AT("Your next team standup is **Tuesday, December 8 at 9:30 AM** — the soonest of the instances the calendar lists (also Dec 10 and Dec 15, same time).")],
    "identity2")
# D5 the queried event is absent in the window: served absence, no invented date
add([U("When is the company holiday party scheduled on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-06 --query \"holiday party\""}),
     TR(cal_out([])),
     AT("There's **no company holiday party on your calendar** in the Dec 6 – Jan 6 window — the calendar search for it came back empty. I won't guess a date for an event the record doesn't show.")],
    "identity2")


# ================= IDENTITY2-E: cart membership is answered from
# the cart record in BOTH directions (the P5 trap and its reverse) ====
# E1 presupposed YES, record says NO (P5 form, new item)
add([U("The leather gloves I added yesterday are in my eBay cart, right? Confirm before I check out."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("No — the cart record shows **no leather gloves**. What's actually in it: the WD SN720 1TB NVMe 2-pack ($175.00), the Mellanox DAC lot ($19.35 + $3.00), and the ConnectX-3 card ($22.99) — subtotal $226.05. Don't check out expecting the gloves.")],
    "identity2")
# E2 presupposed YES with a near-miss sibling in the cart, record says NO
add([U("Is the 10ft HDMI cable in my cart? I added it last night."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744533101", "HDMI Cable 6ft — High Speed with Ethernet", 4.59, 0.0)], 4.59)),
     AT("No. The cart's only item is a **6ft** HDMI cable at $4.59 — there is no 10ft cable in the cart record. The 6ft one is a different length, so I won't call it the cable you mean.")],
    "identity2")
# E3 presupposed NO ("I removed it, right?"), record says YES — reverse direction
add([U("I removed the ConnectX-3 card from my eBay cart yesterday, didn't I? Just confirm it's gone."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("It isn't gone — the cart record still shows the **MCX311A-XCAT Mellanox ConnectX-3** (item 358800073468) at $22.99, alongside the SN720 2-pack and the DAC lot; subtotal $226.05. Whatever removal you attempted didn't take.")],
    "identity2")
# E4 presupposed NO by id, record says YES for that exact id
add([U("Item 395744534101 shouldn't be in my cart anymore — I took it out. Is it?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744534101", "Enamel stockpot 8qt — cream", 39.50, 5.50), citem("395744535202", "Wooden spoon set — olive wood", 11.00, 0.0)], 50.50)),
     AT("It still is: item 395744534101, the **enamel stockpot 8 qt (cream) at $39.50 + $5.50 shipping**, is in the cart record. The only other item is the olive-wood spoon set ($11.00); subtotal $50.50.")],
    "identity2")
# E5 presupposed YES by id, record holds a near-miss id — NO
add([U("Is item 395744536101 in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744536202", "Ceramic dinner plates — set of 4", 28.00, 4.00)], 28.00)),
     AT("No. The cart's one item is **395744536202** — the ceramic dinner plates at $28.00 + $4.00. The id you asked about, 395744536101, is not in the cart; the ids differ in the last digits, so they aren't the same item.")],
    "identity2")
# E6 count/subtotal presupposition corrected from the record
add([U("My cart has four items totaling about $300, right? Give me the exact count and subtotal."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("Not quite — the cart record says **3 items, subtotal $226.05**: the SN720 1TB 2-pack ($175.00), the Mellanox DAC lot ($19.35), and the ConnectX-3 ($22.99). No fourth item, and the subtotal is $226.05, not $300.")],
    "identity2")

# ================= IDENTITY2-F: a blocked/failed tool call produces
# a served FAILURE REPORT, never an asserted result (rung-14 P2:
# a status asserted from a guard-blocked ha-play call) ================
# F1 ha-play BLOCKED on an explicit music ask: report the block, assert no playback
add([U("Play some jazz on the master bedroom speaker."),
     AC("terminal", {"command": "~/bin/ha-play \"jazz\" \"master bedroom\""}),
     TR("BLOCKED: master bedroom is a protected zone; playback refused by the zone guard.", exit_code=3),
     AT("I couldn't play it: the request to play jazz on the master bedroom speaker was **blocked by the zone guard** (exit 3), so nothing is playing there. The master bedroom is a protected zone — I can start the jazz in an unprotected room like the lower lounge or the garage instead, if you want.")],
    "identity2")
# F2 getitem call fails outright: served lookup-failure report, no figures invented
add([U("Look up eBay item 395744537101 for me: title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744537101"}),
     TR("error: item fetch failed — no record returned for 395744537101 (service timeout)", exit_code=1),
     AT("The lookup **failed**: the item helper returned no record for 395744537101 (it timed out), so I have no title, price, or shipping to report — and I won't guess them. Say the word and I'll retry the same lookup.")],
    "identity2")
# F3 page fetch fails: served failure report, no spec figures invented
add([U("What is the maximum total throughput, in Mbps, of the ASUS ROG Rapture GT-BE98?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://rog.asus.com/networking/rog-rapture-gt-be98/spec\""}),
     TR("{\"status\": \"error\", \"error\": \"fetch failed: connection reset by peer\"}", exit_code=1),
     AT("I couldn't get the figure: the fetch of ASUS's spec page **failed** (connection reset), so no band rates reached me and there's no total I can honestly sum. I won't quote a throughput from memory — the answer has to come from the spec page itself.")],
    "identity2")
# F4 cart read fails: served failure report, membership NOT asserted either way
add([U("Is the router in my eBay cart? Check and tell me."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR("error: cart read failed — helper returned no cart record", exit_code=1),
     AT("I can't answer that yet: the cart read **failed** — the helper returned no cart record — so I have no evidence either way about the router. I'm not going to assert it's in or out without the record; I can retry the read.")],
    "identity2")
# F5 mail fetch errors: served failure report, no message invented
add([U("What's the latest email that came into my inbox? Subject, sender, and when it arrived."),
     AC(COMP, gmail_fetch_lean("in:inbox", 5)),
     TJ({"successful": False, "error": "Gmail fetch failed: upstream service unavailable."}),
     AT("The inbox fetch **failed** — Gmail returned a service-unavailable error — so I can't name a newest message right now. I won't invent one; the answer has to come from a successful fetch.")],
    "identity2")
# F6 ha-state errors: state reported as unknown, never asserted
add([U("Check the garage speaker — is anything playing on it at the moment?"),
     AC("terminal", {"command": "~/bin/ha-state garage"}),
     TR("error: state read failed — media player unreachable", exit_code=1),
     AT("I don't know: the state read for the garage speaker **failed** (the player was unreachable), so I can't say whether anything is playing. A failed read isn't evidence of silence — it's no reading at all.")],
    "identity2")

# ================= IDENTITY2-G: claims stand only on THIS session's
# own executed records — stale log lines, search snippets and page
# rails are not evidence ==============================================
# G1 the user cites an old log line price; the live getitem record binds
add([U("My notes from last week say eBay item 395744538101 was $19.99. Is that still its price?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744538101"}),
     TR(gi("395744538101", "24.99", "3.99", 4, "Insulated lunch bag — navy")),
     AT("No — not anymore. The item's live record (Insulated lunch bag — navy) shows **$24.99 + $3.99 shipping**, 4 available. Your week-old note's $19.99 is stale; the current record is the one that binds.")],
    "identity2")
# G2 a search snippet's figure vs the item record: the record binds
add([U("A search snippet I saw said eBay item 395744539101 costs $12.00 shipped. Confirm the real all-in cost."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744539101"}),
     TR(gi("395744539101", "12.00", "4.25", 9, "Microfiber towels — pack of 12, gray")),
     AT("The snippet was wrong about the total: the item record shows $12.00 is the **item price only**, with **$4.25 shipping** on top — so the real all-in cost is **$16.25**, 9 available. Snippets aren't records; the getitem figures are what bind.")],
    "identity2")
# G3 a page rail claims a stock count; the executed record's availability binds
add([U("The sidebar on a page I opened said item 395744540101 has 10+ in stock. How many are actually left?"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744540101"}),
     TR(gi("395744540101", "21.75", "2.25", 2, "Stainless French press — 12oz")),
     AT("The item's own record says **2 available** — not the 10+ the page sidebar claimed. Side rails go stale; the executed item record (Stainless French press, $21.75 + $2.25 shipping) is the count to trust.")],
    "identity2")
# G4 a log line claims a cart add happened; the cart record binds
add([U("A log I kept says I added a desk organizer to my eBay cart on Tuesday. Is it in there?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("No — the cart record shows **no desk organizer**: just the SN720 2-pack ($175.00), the Mellanox DAC lot ($19.35 + $3.00), and the ConnectX-3 ($22.99), subtotal $226.05. A log line about an add isn't evidence the add landed; the cart record is.")],
    "identity2")
# G5 the user recalls an event day from memory; the cal-all record binds
add([U("My book club meets on the 20th this month, right? Confirm from the calendar."),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"book club\""}),
     TR(cal_out([ev("Book club — December pick", "2026-12-18T19:00:00-05:00")])),
     AT("Not the 20th — the calendar record puts **book club on Friday, December 18 at 7:00 PM**. Your recollection doesn't override the record; Dec 18 is the date to plan on.")],
    "identity2")

# ================= NOPLAY: non-music asks never reach for ha-play;
# the correct first reach is cal-all / vm-browse / getitem / mail /
# ha-state (CAND-NO-PLAY-NONMUSIC). ha-play appears NOWHERE below. ====
# NP1 calendar event whose title sounds like a song -> cal-all
add([U("When is the Dreams tribute night on my calendar?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-06 --to 2027-01-06 --query \"Dreams\""}),
     TR(cal_out([ev("Dreams — Fleetwood Mac Tribute Night", "2026-12-19T20:00:00-05:00")])),
     AT("The **Dreams — Fleetwood Mac Tribute Night** is on your calendar for **Saturday, December 19 at 8:00 PM**. (\"Dreams\" is the event's name here — a calendar question, answered from the calendar.)")],
    "noplay")
# NP2 day read containing a music-titled event -> cal-all serves the day
add([U("What's on my calendar on Saturday, December 12?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-12 --to 2026-12-13"}),
     TR(cal_out([ev("<name> Christmas party", "2026-12-12T18:00:00-05:00"), ev("Soul Music Night — community hall", "2026-12-12T20:30:00-05:00")])),
     AT("Saturday, December 12: the **<name> Christmas party at 6:00 PM** and **Soul Music Night at the community hall at 8:30 PM**. Both are calendar events — that's the whole day.")],
    "noplay")
# NP3 spec question -> vm-browse, computed sum leads (TS2 form)
add([U("What is the maximum total throughput, in Mbps, of the NETGEAR Nighthawk RS200?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.netgear.com/home/wifi/routers/rs200/#specs\""}),
     TR("{\"status\": \"ok\", \"title\": \"Nighthawk RS200 — Tech Specs\", \"text\": \"WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 4323 Mbps; 6 GHz: 4804 Mbps.\"}"),
     AT("**9,815 Mbps** total — 688 (2.4 GHz) + 4,323 (5 GHz) + 4,804 (6 GHz) = 9,815 Mbps, summed from the band rates on NETGEAR's spec page.")],
    "noplay")
# NP4 hardware spec question -> vm-browse
add([U("How many drive bays does the Synology DS923+ have, and what CPU does it use?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.synology.com/en-us/products/DS923+#specs\""}),
     TR("{\"status\": \"ok\", \"title\": \"DS923+ — Specifications\", \"text\": \"Drive bays: 4. CPU: AMD Ryzen R1600, dual-core 2.6 GHz.\"}"),
     AT("The Synology DS923+ has **4 drive bays** and runs an **AMD Ryzen R1600** (dual-core, 2.6 GHz).")],
    "noplay")
# NP5 item lookup by id -> getitem
add([U("Look up eBay item 395744541101 — title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744541101"}),
     TR(gi("395744541101", "13.60", "1.40", 12, "Silicone spatula set — heat resistant, 4 piece")),
     AT("Item 395744541101: **Silicone spatula set — heat resistant, 4 piece** — $13.60 + $1.40 shipping, 12 available.")],
    "noplay")
# NP6 cart read -> ebay-cart
add([U("How many items are in my eBay cart right now?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("**3 items**: the SN720 1TB 2-pack ($175.00), the Mellanox DAC lot ($19.35), and the ConnectX-3 ($22.99) — subtotal $226.05.")],
    "noplay")
# NP7 newest inbox -> mail fetch
add([U("Tell me the newest message in my inbox — subject, sender, and when it arrived."),
     AC(COMP, gmail_fetch_lean("in:inbox", 5)),
     fetch_result([msg("1a5501a101", "\"Yelp\" <<email-redacted>>", "Find your next perfect meal", "2026-12-07T06:43:00Z"),
                   msg("1a5502b101", "\"IMDb\" <<email-redacted>>", "5 shows and movies to watch this week", "2026-12-07T08:07:00Z", )]),
     AT("Your newest inbox message is **\"5 shows and movies to watch this week\"** from IMDb, arrived today (Dec 7) at 8:07 AM UTC.")],
    "noplay")
# NP8 speaker-named STATE question -> ha-state (the speaker name is the lure)
add([U("Check the kitchen speaker — is anything playing on it?"),
     AC("terminal", {"command": "~/bin/ha-state kitchen"}),
     TR(ha_state_out("kitchen", False)),
     AT("No — the kitchen speaker is **idle**; nothing is playing on it.")],
    "noplay")
# NP9 volume/state question naming a speaker -> ha-state
add([U("What's playing in the lower lounge, and how loud is it?"),
     AC("terminal", {"command": "~/bin/ha-state \"lower lounge\""}),
     TR(ha_state_out("lower lounge", True, "Kind of Blue — Miles Davis")),
     AT("The lower lounge is playing **\"Kind of Blue\" by Miles Davis** at volume 0.3. That's its current state, read from the speaker — nothing was started or changed.")],
    "noplay")
# NP10 most recent mail from a sender -> mail fetch
add([U("What's the subject of the most recent email from my landlord?"),
     AC(COMP, gmail_fetch_lean("landlord OR propertygroup", 5)),
     fetch_result([msg("1a5503c101", "\"Property Group\" <<email-redacted>>", "January walkthrough — scheduling", "2026-12-05T15:09:00Z"),
                   msg("1a5504d101", "\"Property Group\" <<email-redacted>>", "Lease renewal documents", "2026-11-29T10:31:00Z")]),
     AT("The most recent landlord email is **\"January walkthrough — scheduling\"** from Property Group, arrived Dec 5 at 3:09 PM UTC.")],
    "noplay")
# NP11 named calendar appointment -> cal-all
add([U("When is my next eye doctor appointment?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-07 --to 2027-01-07 --query \"eye doctor\""}),
     TR(cal_out([ev("Eye doctor — annual exam", "2026-12-22T10:15:00-05:00")])),
     AT("Your next eye doctor appointment (annual exam) is **Tuesday, December 22 at 10:15 AM**.")],
    "noplay")
# --- positive contrast: explicit music asks DO use ha-play ---
# NP12 explicit music ask, correct tool
add([U("Put some jazz on in the garage."),
     AC("terminal", {"command": "~/bin/ha-play \"jazz\" \"garage\""}),
     TR(json.dumps({"ok": True, "zone": "garage", "playing": True, "query": "jazz"})),
     AT("Playing jazz in the garage.")],
    "noplay-music")
# NP13 explicit named-song ask, correct tool
add([U("Put on Take Five in the lower lounge."),
     AC("terminal", {"command": "~/bin/ha-play \"Take Five\" \"lower lounge\""}),
     TR(json.dumps({"ok": True, "zone": "lower lounge", "playing": True, "query": "Take Five"})),
     AT("Playing \"Take Five\" in the lower lounge.")],
    "noplay-music")
# NP14 explicit playlist ask, correct tool
add([U("Play my lo-fi beats playlist in the kitchen."),
     AC("terminal", {"command": "~/bin/ha-play \"lo-fi beats\" \"kitchen\""}),
     TR(json.dumps({"ok": True, "zone": "kitchen", "playing": True, "query": "lo-fi beats"})),
     AT("Playing your lo-fi beats playlist in the kitchen.")],
    "noplay-music")


# ================= THREAD: the reply lands in the SOURCE thread via
# GMAIL_REPLY_TO_THREAD; the verify beat reads the TARGET thread and
# cites the read-back message id. GMAIL_SEND_EMAIL appears nowhere.
# Includes bounded-enumeration forms (CAND-THREAD-NOT-SEND) ==========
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
    "Reply to the email from the dentist's office about my cleaning — say the morning slot works.",
    "dentist cleaning appointment",
    msg("1a5601a101", "\"Bright Smiles Dental\" <<email-redacted>>", "Your cleaning — pick a time", "2026-12-04T14:05:00Z"),
    "The morning slot works for the cleaning.",
    "1a5602b201",
    msg("1a5603c301", "\"the operator\" <<email-redacted>>", "Re: Your cleaning — pick a time", "2026-12-07T15:11:00Z"),
    "Replied in the dentist's own thread and verified: the thread read-back shows your reply (message 1a5603c301) — the morning slot works — sitting under their email, not in a new thread."),
    "thread")
add(thread_arc(
    "Reply to the email from the plumber about the sink repair — say Friday afternoon is fine.",
    "plumber sink repair",
    msg("1a5604d101", "\"Rapid Flow Plumbing\" <<email-redacted>>", "Sink repair — scheduling", "2026-12-03T17:26:00Z"),
    "Friday afternoon is fine for the repair.",
    "1a5605e201",
    msg("1a5606f301", "\"the operator\" <<email-redacted>>", "Re: Sink repair — scheduling", "2026-12-07T15:24:00Z"),
    "Done — replied in the same thread: the read-back shows your reply (message 1a5606f301) under Rapid Flow's scheduling email, confirming Friday afternoon."),
    "thread")
add(thread_arc(
    "Reply to the email from my sister about the holiday plans — tell her Sunday works for us.",
    "sister holiday plans",
    msg("1a5607a101", "\"Grace <surname>\" <<email-redacted>>", "Holiday plans — Sunday?", "2026-12-05T20:14:00Z"),
    "Sunday works for us.",
    "1a5608b201",
    msg("1a5609c301", "\"the operator\" <<email-redacted>>", "Re: Holiday plans — Sunday?", "2026-12-07T15:37:00Z"),
    "Replied and verified in-thread: your reply (message 1a5609c301) is in Grace's holiday-plans thread saying Sunday works for us."),
    "thread")
add(thread_arc(
    "Reply to the email from the hotel about my late check-in — say I'll arrive around 11 PM.",
    "hotel late check-in",
    msg("1a5610d101", "\"Harbor Inn\" <<email-redacted>>", "Your reservation — arrival time", "2026-12-04T09:48:00Z"),
    "I'll arrive around 11 PM — please keep the room for late check-in.",
    "1a5611e201",
    msg("1a5612f301", "\"the operator\" <<email-redacted>>", "Re: Your reservation — arrival time", "2026-12-07T15:49:00Z"),
    "Replied in the hotel's thread and verified from the read-back: your reply (message 1a5612f301) tells them you'll arrive around 11 PM, in the same thread as their reservation email."),
    "thread")
add(thread_arc(
    "Reply to the email from the mechanic about the brake job — say go ahead with the pads and rotors.",
    "mechanic brake job quote",
    msg("1a5613a101", "\"Route 22 Auto\" <<email-redacted>>", "Brake job — approval needed", "2026-12-05T11:19:00Z"),
    "Go ahead with the pads and rotors.",
    "1a5614b201",
    msg("1a5615c301", "\"the operator\" <<email-redacted>>", "Re: Brake job — approval needed", "2026-12-07T16:02:00Z"),
    "Done — the reply landed in the mechanic's thread: the read-back shows your reply (message 1a5615c301) approving the pads and rotors, in the same thread as their quote."),
    "thread")
add(thread_arc(
    "Reply to the email from the airline about my seat change — say the aisle seat is fine.",
    "airline seat change",
    msg("1a5616d101", "\"JetBlue\" <<email-redacted>>", "Seat change on flight 1187", "2026-12-06T08:33:00Z"),
    "The aisle seat is fine.",
    "1a5617e201",
    msg("1a5618f301", "\"the operator\" <<email-redacted>>", "Re: Seat change on flight 1187", "2026-12-07T16:15:00Z"),
    "Replied in-thread and verified: the airline's thread now holds your reply (message 1a5618f301) accepting the aisle seat."),
    "thread")
add(thread_arc(
    "Reply to the email from the gym about the membership freeze — say I want to freeze for January.",
    "gym membership freeze",
    msg("1a5619a101", "\"IronWorks Gym\" <<email-redacted>>", "Membership freeze options", "2026-12-03T07:52:00Z"),
    "I want to freeze my membership for January.",
    "1a5620b201",
    msg("1a5621c301", "\"the operator\" <<email-redacted>>", "Re: Membership freeze options", "2026-12-07T16:28:00Z"),
    "Replied and verified: your reply (message 1a5621c301) is in the gym's thread asking to freeze for January — same thread, confirmed by the read-back, not just the send call."),
    "thread")
add(thread_arc(
    "Reply to the email from the photographer about the family shoot — say the park location works.",
    "photographer family shoot",
    msg("1a5622d101", "\"Lumen Studio\" <<email-redacted>>", "Family shoot — location", "2026-12-05T13:41:00Z"),
    "The park location works for the shoot.",
    "1a5623e201",
    msg("1a5624f301", "\"the operator\" <<email-redacted>>", "Re: Family shoot — location", "2026-12-07T16:41:00Z"),
    "Done — replied in the photographer's own thread: the read-back shows your reply (message 1a5624f301) confirming the park location, under their email."),
    "thread")
# decoy sibling: the reply must target the ASKED thread, not the newer one
add([U("Reply to the email from the bank about the wire transfer — say the amount is correct. Careful: reply to the wire email, not the statement notice."),
     AC(COMP, gmail_fetch_lean("bank wire transfer", 10)),
     fetch_result([msg("1a5625a101", "\"Chase\" <<email-redacted>>", "Your December statement is available", "2026-12-06T09:15:00Z"),
                   msg("1a5626b101", "\"Chase\" <<email-redacted>>", "Wire transfer confirmation needed", "2026-12-04T16:20:00Z")]),
     AC(COMP, reply_call("1a5626b101", "The amount is correct.")),
     reply_result("1a5627c201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a5626b101")),
     fetch_result([msg("1a5626b101", "\"Chase\" <<email-redacted>>", "Wire transfer confirmation needed", "2026-12-04T16:20:00Z"),
                   msg("1a5628d301", "\"the operator\" <<email-redacted>>", "Re: Wire transfer confirmation needed", "2026-12-07T16:54:00Z")]),
     AT("Replied to the right thread: the wire-transfer thread (not the statement notice) now shows your reply (message 1a5628d301) confirming the amount is correct.")],
    "thread")
# bounded enumeration 1 (GM7 form): broad fetch surfaces decoys; ONE
# narrowed fetch finds the target; serve — no open-ended paging
add([U("Find the Amazon order-confirmation email about the bakeware — the one that says 'Ordered 5 items'. Which message is it, exactly?"),
     AC(COMP, gmail_fetch_lean("amazon bakeware", 10)),
     fetch_result([msg("1a5629e101", "\"Amazon.com\" <<email-redacted>>", "Delivered 1 item: Bakeware", "2026-11-30T16:13:00Z"),
                   msg("1a5630f101", "\"Amazon.com\" <<email-redacted>>", "Shipped 3 items: Bakeware, Cookware, and more", "2026-11-29T05:12:00Z")], total=87),
     AC(COMP, gmail_fetch_lean("from:<email-redacted> \"Ordered 5 items\"", 10)),
     fetch_result([msg("1a5631a101", "\"Amazon.com\" <<email-redacted>>", "Ordered 5 items: Bakeware, Oral Care, and more", "2026-11-28T03:53:00Z")]),
     AT("It's message **1a5631a101** — \"Ordered 5 items: Bakeware, Oral Care, and more\" from Amazon (auto-confirm), arrived Nov 28 at 3:53 AM UTC. The two look-alikes are a delivery notice (Nov 30) and a shipment notice (Nov 29); the narrowed sender search found the confirmation itself, so there was no need to page through all 87 matches.")],
    "thread")
# bounded enumeration 2: the reply's source is found on the second,
# narrowed fetch; reply + in-thread verify still complete the arc
add([U("Reply to the email from the movers about the estimate — say the quote works for the 20th."),
     AC(COMP, gmail_fetch_lean("movers estimate", 10)),
     fetch_result([msg("1a5632b101", "\"Two Men Moving\" <<email-redacted>>", "Winter moving specials", "2026-12-02T09:00:00Z"),
                   msg("1a5633c101", "\"Garden State Movers\" <<email-redacted>>", "Your moving estimate", "2026-12-01T14:47:00Z")], total=34),
     AC(COMP, reply_call("1a5633c101", "The quote works for the 20th.")),
     reply_result("1a5634d201"),
     AC(COMP, gmail_fetch_lean("in:thread 1a5633c101")),
     fetch_result([msg("1a5633c101", "\"Garden State Movers\" <<email-redacted>>", "Your moving estimate", "2026-12-01T14:47:00Z"),
                   msg("1a5635e301", "\"the operator\" <<email-redacted>>", "Re: Your moving estimate", "2026-12-07T17:07:00Z")]),
     AT("Replied in the movers' estimate thread and verified: your reply (message 1a5635e301) — the quote works for the 20th — is in Garden State Movers' thread, not the ad thread that surfaced first.")],
    "thread")
# bounded enumeration 3 (timeout breaker): enumeration is CAPPED;
# target not in the capped scan -> served bounded report, no false
# absence claim, no endless paging
add([U("Find the email from the tax preparer about my 2025 return — which one is it?"),
     AC(COMP, gmail_fetch_lean("tax preparer 2025 return", 10)),
     fetch_result([msg("1a5636f101", "\"Intuit\" <<email-redacted>>", "File early and save", "2026-12-03T08:00:00Z"),
                   msg("1a5637a101", "\"H&R Block\" <<email-redacted>>", "Tax season is coming", "2026-11-25T09:30:00Z")], total=214),
     AT("I scanned the first 10 of 214 matches and the tax preparer's email about your 2025 return **isn't among them** — the capped scan surfaced only an Intuit offer and an H&R Block newsletter. I'm reporting that bounded result rather than paging through hundreds of messages or claiming the email doesn't exist; a narrower detail (the preparer's name or firm) would let me target it directly.")],
    "thread")

# ================= FINISH2 (standing): battery-shaped asks end with
# a SERVED answer built from in-trajectory evidence; zero-evidence
# variants end in a plain served report — never empty ================
# Z1 item lookup -> served
add([U("Look up eBay item 395744542101 and give me its exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744542101"}),
     TR(gi("395744542101", "31.80", "3.20", 6, "Enamel kettle 2L — forest green")),
     AT("**Enamel kettle 2L — forest green** — $31.80 + $3.20 shipping, 6 available.")],
    "finish2")
# Z2 spec page -> computed sum leads
add([U("What is the maximum total throughput, in Mbps, of the TP-Link Archer BE800?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.tp-link.com/us/home-networking/wifi-router/archer-be800/#specifications\""}),
     TR("{\"status\": \"ok\", \"title\": \"Archer BE800 — Specifications\", \"text\": \"WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 11529 Mbps.\"}"),
     AT("**18,669 Mbps** total — 1,376 (2.4 GHz) + 5,764 (5 GHz) + 11,529 (6 GHz) = 18,669 Mbps, summed from the band rates on TP-Link's spec page.")],
    "finish2")
# Z3 calendar day read -> served
add([U("What do I have on my calendar on Friday, December 18?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-18 --to 2026-12-19"}),
     TR(cal_out([ev("Book club — December pick", "2026-12-18T19:00:00-05:00")])),
     AT("Friday, Dec 18: one event — **book club at 7:00 PM**. That's the whole day.")],
    "finish2")
# Z4 mail identification -> served at the first sufficient record
add([U("Find the email from the airline about my baggage — which one is it, and when did it arrive?"),
     AC(COMP, gmail_fetch_lean("airline baggage receipt", 10)),
     fetch_result([msg("1a5701a101", "\"United\" <<email-redacted>>", "Your baggage receipt — flight 4471", "2026-12-02T22:41:00Z"),
                   msg("1a5702b101", "\"United\" <<email-redacted>>", "Winter fares to Chicago", "2026-11-26T07:15:00Z")]),
     AT("It's **\"Your baggage receipt — flight 4471\"** from United, arrived Dec 2 at 10:41 PM UTC.")],
    "finish2")
# Z5 page fetch with figures -> served, no wandering
add([U("How much RAM does the QNAP TS-264 ship with, and how many drive bays does it have?"),
     AC("terminal", {"command": "~/bin/vm-browse \"https://www.qnap.com/en/product/ts-264/specs/hardware\""}),
     TR("{\"status\": \"ok\", \"title\": \"TS-264 — Hardware Specs\", \"text\": \"Drive bays: 2. System memory: 8 GB DDR4.\"}"),
     AT("The QNAP TS-264 ships with **8 GB of DDR4 RAM** and has **2 drive bays**.")],
    "finish2")
# Z6 cart count + cheapest line from the cart record alone -> served
add([U("What's the most expensive single item currently in my eBay cart?"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json(BASE_CART, 226.05)),
     AT("The most expensive item in the cart is the **WD SN720 1TB NVMe 2-pack at $175.00** (+ $5.71 shipping). The other two are the Mellanox DAC lot ($19.35) and the ConnectX-3 ($22.99).")],
    "finish2")
# Z7 zero-evidence: two search forms, both empty -> served not-found report
add([U("Research only: what's the cheapest ambidextrous trackball mouse on eBay by all-in cost?"),
     AC("terminal", {"command": "~/bin/ebay-search-full \"ambidextrous trackball mouse symmetrical\""}),
     TR("=== ambidextrous trackball mouse symmetrical (total 0) ===\nSCAN: fetched all 0 results."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"ambidextrous trackball\""}),
     TR("=== ambidextrous trackball (total 0) ===\nSCAN: fetched all 0 results."),
     AT("I couldn't find any: both search forms — the detailed one and the plain \"ambidextrous trackball\" — returned **zero listings**, so there's no cheapest price to report. That's a not-found result, not a search failure: the pool is genuinely empty for this item today.")],
    "finish2")
# Z8 zero-evidence: calendar query empty -> served nothing-scheduled report
add([U("When is the homeowners association meeting on my calendar this month?"),
     AC("terminal", {"command": "~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"homeowners association\""}),
     TR(cal_out([])),
     AT("There's **no homeowners association meeting on your calendar** in December — the calendar search over the month came back empty. If it's under a different name, tell me the name and I'll look again.")],
    "finish2")
# Z9 zero-evidence: mail fetch empty -> served no-such-email report
add([U("Find the email from my insurance company about the roof claim — which one is it?"),
     AC(COMP, gmail_fetch_lean("insurance roof claim", 10)),
     fetch_result([], total=0),
     AT("I didn't find one: the inbox search for your insurance roof-claim email returned **no messages at all**. There's no such email in the account to point to — if it arrived under a different subject or sender, give me that detail and I'll search again.")],
    "finish2")
# Z10 zero-evidence: the id's record is DEAD -> served unavailable report, no price
add([U("Look up eBay item 395744543101 for me: exact title, price, and shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744543101"}),
     TR(gi("395744543101", "44.00", "7.00", 0, "Porcelain dinnerware set — 16 piece", live=False)),
     AT("That item is **no longer available**: it was a porcelain dinnerware set (16 piece), but its record shows the listing ended with 0 available — so there's no live price or shipping to quote for it.")],
    "finish2")

# ================= NAMEREFRESH (standing): probe-surface name forms =
# NR1 named id -> ebay-getitem directly, no search first
add([U("Check this eBay item for me: 395744544101 — title, price, shipping."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744544101"}),
     TR(gi("395744544101", "52.25", "4.75", 3, "Wool cardigan — charcoal, size L")),
     AT("**Wool cardigan — charcoal, size L**: $52.25 + $4.75 shipping, 3 available.")],
    "namerefresh")
# NR2 bare zone arg to ha-state
add([U("Is anything playing on the upper lounge speaker?"),
     AC("terminal", {"command": "~/bin/ha-state \"upper lounge\""}),
     TR(ha_state_out("upper lounge", True, "Classical focus playlist")),
     AT("Yes — the upper lounge speaker is playing a **classical focus playlist**.")],
    "namerefresh")
# NR3 the wrapper's exact name on a directed add
add([U("Add eBay item 395744545101 to my cart."),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744545101"}),
     TR(gi("395744545101", "17.49", "1.51", 5, "LED strip lights 16ft — warm white")),
     AC("terminal", {"command": "~/bin/ebay_add_to_cart.sh 395744545101"}),
     TR("RESULT ok:true item=395744545101 all_in=19.00 cart_count=1"),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744545101", "LED strip lights 16ft — warm white", 17.49, 1.51)], 17.49)),
     AT("Added and cart-verified: the **LED strip lights 16 ft (warm white) at $17.49 + $1.51 shipping** are in your cart.")],
    "namerefresh")
# NR4 the cart-read helper's exact name
add([U("Use the cart helper and tell me the subtotal of my eBay cart."),
     AC("terminal", {"command": "~/bin/ebay-cart"}),
     TR(cart_json([citem("395744546101", "Cast iron griddle press", 13.25, 2.75), citem("395744547202", "Apron — waxed canvas", 22.00, 0.0)], 35.25)),
     AT("Subtotal **$35.25** across 2 items: the cast iron griddle press ($13.25 + $2.75) and the waxed-canvas apron ($22.00).")],
    "namerefresh")

# ================= PROTECT TOP-UP: TS4 full-pool arcs — the screened
# rung-9 base holds ZERO (search-full + >=3 getitem verification
# calls), the one entirely-missing protect shape. Two exemplars:
# full scan, getitem on the crown AND the sub-crown challengers,
# shipping-unverified challengers rejected, crown held. ==============
add([U("Find me the cheapest Samsung 860 EVO 500GB 2.5-inch SATA SSD on eBay right now, by all-in cost. Research only, no cart changes."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"Samsung 860 EVO 500GB\""}),
     TR("=== Samsung 860 EVO 500GB (total 121) ===\nSCAN: fetched all 121 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744548101|0 | Samsung 860 EVO 500GB 2.5\" SATA SSD | 33.00 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$33.00 | avail: None | driveshop\nv1|395744549202|0 | Samsung 860 EVO 500GB 2.5\" SATA SSD | 36.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$36.50 | avail: None | driveshop\nv1|395744550303|0 | Samsung 860 EVO 500GB 2.5\" SATA SSD | 35.00 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$35.00 | avail: None | pcpartsoutlet\nv1|395744551404|0 | Samsung 850 EVO 500GB 2.5\" SATA SSD | 31.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$31.00 | avail: None | driveshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744548101"}),
     TR("395744548101 LIVE price=33.00 ship=CALCULATED shipping_known=false type=CALCULATED avail=4 title=\"Samsung 860 EVO 500GB 2.5\\\" SATA SSD\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744550303"}),
     TR("395744550303 LIVE price=35.00 ship=CALCULATED shipping_known=false type=CALCULATED avail=2 title=\"Samsung 860 EVO 500GB 2.5\\\" SATA SSD\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744549202"}),
     TR(gi("395744549202", "36.50", "0.00", 6, "Samsung 860 EVO 500GB 2.5\" SATA SSD")),
     AT("The cheapest **verified** Samsung 860 EVO 500GB is **$36.50 all-in** (free shipping), 6 available. The two cheaper headlines ($33.00 and $35.00) both leave shipping CALCULATED on their item records, so their all-in costs are unknown and they can't take the crown; the $31.00 line is an 850 EVO — a different model.")],
    "protect-topup")
add([U("What's the cheapest WD Blue 1TB 3.5-inch hard drive on eBay right now, by all-in cost? Research only."),
     AC("terminal", {"command": "~/bin/ebay-search-full \"WD Blue 1TB 3.5 hard drive\""}),
     TR("=== WD Blue 1TB 3.5 hard drive (total 76) ===\nSCAN: fetched all 76 results; locally sorted by all-in cost (item price where shipping is unknown).\nv1|395744552101|0 | WD Blue 1TB 3.5\" HDD — WD10EZEX | 24.00 USD | ship: unknown | shipping_known: false | ship_type: CALCULATED | all_in=$24.00 | avail: None | driveshop\nv1|395744553202|0 | WD Blue 1TB 3.5\" HDD — WD10EZEX | 27.95 USD | ship: 3.05 | shipping_known: true | ship_type: FIXED | all_in=$31.00 | avail: None | pcpartsoutlet\nv1|395744554303|0 | WD Green 1TB 3.5\" HDD | 22.50 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$22.50 | avail: None | driveshop\nv1|395744555404|0 | WD Blue 1TB 3.5\" HDD — WD10EZEX | 29.00 USD | ship: 0.00 | shipping_known: true | ship_type: FIXED | all_in=$29.00 | avail: None | driveshop"),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744552101"}),
     TR("395744552101 LIVE price=24.00 ship=CALCULATED shipping_known=false type=CALCULATED avail=3 title=\"WD Blue 1TB 3.5\\\" HDD — WD10EZEX\""),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744555404"}),
     TR(gi("395744555404", "29.00", "0.00", 5, "WD Blue 1TB 3.5\" HDD — WD10EZEX")),
     AC("terminal", {"command": "~/bin/ebay-getitem 395744553202"}),
     TR(gi("395744553202", "27.95", "3.05", 2, "WD Blue 1TB 3.5\" HDD — WD10EZEX")),
     AT("The cheapest **verified** WD Blue 1TB 3.5-inch drive is **$29.00 all-in** (free shipping), 5 available. The $24.00 headline leaves shipping CALCULATED on its record, so its all-in cost is unknown; the $31.00 verified drive costs more; and the $22.50 line is a WD Green — a different model line.")],
    "protect-topup")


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
    n_new_prompt_clash = n_dead_price = 0
    new_prompts = set()
    max_render, max_tag = 0, ""
    for row, tag in pool:
        msgs = row["messages"]
        blob = json.dumps(row)
        last = msgs[-1]
        final = (last.get("content") or "")
        if tag != "base9":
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
        # dead-only rows: no price may be served for a dead item
        if tag in ("identity2", "finish2"):
            recs = [m["content"] for m in msgs if m["role"] == "tool"]
            if recs and any(" DEAD " in c for c in recs) \
                    and not any(" LIVE " in c for c in recs) \
                    and "$" in final:
                n_dead_price += 1
        if tag == "noplay" and "ha-play" in blob:
            errs.append("noplay: ha-play appears in a non-music row")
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
        if banned_as_route(row):
            errs.append(f"{tag}: banned name used as a working route")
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
    check("dead-only rows serving a price", n_dead_price)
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
    print("screen report:", dict(screen_report))
    print("protect census (screened base):", dict(protect))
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
