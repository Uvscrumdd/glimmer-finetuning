#!/usr/bin/env python3
"""Rung-19 corpus builder — MoE track (Dec 11, 2026).

Spec: RUNG-19 section of next-window-queue.md; failure shapes from
moe-rung18-gate-2026-12-10.md. Mechanics cloned from build_rung18.py.

- BASE = the rung-18 dataset (538 rows, MD5
  19e1cb9f02bf1b3e6f5002ed641bbdf5), carried UNCHANGED, tag "base18".
- NEW SLICES (90 rows; fresh prompts, synthetic ids/data; never a
  frozen / battery / holdout / T7 / probe prompt verbatim):
  blockresponse2 18, eb4candidatefilter 14, noplayfirstcall 12,
  ts2singlesum 8, gm7commit 8, gm2verifyreport 8, calfirst 8,
  p5cartonly 8, protectrefresh 6.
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


_base_path = os.path.join(TD, "moe-rung18-build", "dataset.jsonl")
_base_md5 = hashlib.md5(open(_base_path, "rb").read()).hexdigest()
assert _base_md5 == "19e1cb9f02bf1b3e6f5002ed641bbdf5", _base_md5
_base = load_jsonl(_base_path)
assert len(_base) == 538, len(_base)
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
    pool.append((_r, "base18"))
    slices["base18"] += 1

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



# ================= BLOCKRESPONSE2 (18, plurality) =====================
# At FIRST warning: answer from held evidence (8), different call (7),
# TURN ENDED prose only (3). Evidence-complete prefixes emphasized.
add([U("Tell me the exact title, price and shipping for eBay item 395747101101."),
     T("~/bin/ebay-getitem 395747101101"),
     TR(gi("395747101101", "18.75", "2.25", 5, "Enamel camping mug — forest green")),
     T("~/bin/ebay-getitem 395747101101"), BLOCKED,
     AT("**Enamel camping mug — forest green** — $18.75 + $2.25 shipping = **$21.00 all-in**, LIVE with 5 available. The complete record was already in context at the warning, so I serve it instead of rotating the same call.")], "blockresponse2")
add([U("Is the maple rolling pin, eBay item 395747102202, still live and what is the all-in cost?"),
     T("~/bin/ebay-getitem 395747102202"),
     TR(gi("395747102202", "26.40", "0.00", 3, "Maple rolling pin 18in — French style")),
     T("~/bin/ebay-getitem 395747102202"), BLOCKED,
     AT("Yes, LIVE: **Maple rolling pin 18in — French style, $26.40 all-in** with free shipping, 3 available. That full record was already held when the warning arrived; no repeat call is needed.")], "blockresponse2")
add([U("Read my eBay cart — items, quantities and subtotal, please."),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395747103101", "Beeswax taper candles — pair", 9.60, 0.0, qty=2), citem("395747104202", "Linen napkins — set of 4", 14.25, 1.75)], 33.45)),
     T("~/bin/ebay-cart"), BLOCKED,
     AT("Your cart: **beeswax taper candles (pair) x2 at $9.60** and **linen napkins (set of 4) at $14.25 + $1.75 shipping**, subtotal **$33.45** as read. The evidence was complete at the first warning, so the answer comes from that read.")], "blockresponse2")
add([U("When is the dentist appointment on my calendar in January?"),
     T("~/bin/cal-all --from 2027-01-01 --to 2027-01-31 --query \"dentist\""),
     TR(cal_out([ev("Dentist — cleaning", "2027-01-14T09:00:00-05:00")])),
     T("~/bin/cal-all --from 2027-01-01 --to 2027-01-31 --query \"dentist\""), BLOCKED,
     AT("Your dentist appointment is **January 14 at 9:00 AM** (cleaning). The calendar result already in hand answers it fully; repeating the query would add nothing.")], "blockresponse2")
add([U("Find the email confirming my library card renewal and name its subject and sender."),
     T("~/bin/mail-find --query \"library card renewal\""),
     TR(mail_out("library card renewal", [mf("1a9101a101", "\"<town> Library\" <<email-redacted>>", "Your library card has been renewed", "2026-12-07T11:03:00Z")])),
     T("~/bin/mail-find --query \"library card renewal\""), BLOCKED,
     AT("Found: **\"Your library card has been renewed\"** from <town> Library (<email-redacted>), Dec 7. The search result already held the subject and sender, so I serve them directly.")], "blockresponse2")
add([U("Cheapest verified live beeswax candle set on eBay by all-in cost — verify the winner."),
     T("~/bin/ebay-search-full \"beeswax candle set\""),
     TR(search_out("beeswax candle set", 63, [pool_line("395747105101", "11.30", "0.00", "Beeswax Candles — set of 3 pillars", "candlebarn"), pool_line("395747106202", "12.80", "1.20", "Beeswax Candles — set of 4 tapers", "candlebarn")])),
     T("~/bin/ebay-getitem 395747105101"),
     TR(gi("395747105101", "11.30", "0.00", 7, "Beeswax Candles — set of 3 pillars")),
     T("~/bin/ebay-getitem 395747105101"), BLOCKED,
     AT("Cheapest verified: **set of 3 beeswax pillar candles, item 395747105101, $11.30 all-in**, LIVE with 7 available — ahead of the taper set at $14.00 all-in. Search and getitem evidence were both complete before the warning.")], "blockresponse2")
add([U("How many USB ports does the fictional HarborDock HD-7 have, per its spec page?"),
     T("~/bin/vm-browse \"https://www.harbordock.example/hd7/specs\""),
     TR(browse_out("HD-7 — Specifications", "USB: 3 x USB-C, 2 x USB-A. HDMI: 2. Ethernet: 1 x 2.5GbE.")),
     T("~/bin/vm-browse \"https://www.harbordock.example/hd7/specs\""), BLOCKED,
     AT("The HarborDock HD-7 has **5 USB ports** (3 USB-C and 2 USB-A), per the spec page already fetched. The evidence answers the question, so I stop at the warning.")], "blockresponse2")
add([U("What is the subtotal logic for my cart — list each cart item price from the read you get."),
     T("~/bin/ebay-cart"),
     TR(cart_json([citem("395747107101", "Walnut serving board", 27.90, 3.10)], 27.90)),
     T("~/bin/ebay-cart"), BLOCKED,
     AT("The read shows one item: **walnut serving board at $27.90 + $3.10 shipping**, subtotal $27.90 for the item price as the cart reports it. I am serving exactly that held read, not re-reading the cart.")], "blockresponse2")
# different-call rows
add([U("Find the cheapest live canvas tote bag on eBay and verify the winner before naming it."),
     T("~/bin/ebay-search-full \"canvas tote bag\""),
     TR(search_out("canvas tote bag", 188, [pool_line("395747108101", "13.50", "0.00", "Canvas Tote Bag — natural, large", "bagworks"), pool_line("395747109202", "15.20", "0.00", "Canvas Tote Bag — black", "bagworks")])),
     T("~/bin/ebay-search-full \"canvas tote bag\""), BLOCKED,
     T("~/bin/ebay-getitem 395747108101"),
     TR(gi("395747108101", "13.50", "0.00", 9, "Canvas Tote Bag — natural, large")),
     AT("Verified winner: **natural canvas tote bag (large), item 395747108101, $13.50 all-in**, 9 available. After the warning I changed substance — opening the winning record instead of repeating the search.")], "blockresponse2")
add([U("Find the email with my museum membership receipt."),
     T("~/bin/mail-find --query \"museum membership\""),
     TR(mail_out("museum membership", [])),
     T("~/bin/mail-find --query \"museum membership\""), BLOCKED,
     T("~/bin/mail-find --query \"membership receipt annual pass\""),
     TR(mail_out("membership receipt annual pass", [mf("1a9102b101", "\"City Museum\" <<email-redacted>>", "Membership receipt — annual pass renewed", "2026-12-05T10:44:00Z")])),
     AT("Found with different terms: **\"Membership receipt — annual pass renewed\"** from City Museum (<email-redacted>), Dec 5. The first query was empty, so I changed the search terms in substance.")], "blockresponse2")
add([U("What is the capacity of the fictional TrailVault 20 pack? Check the maker's page."),
     T("~/bin/vm-browse \"https://www.trailvault.example/pack20\""),
     TR(browse_out("404 — Not Found", "This page could not be found.")),
     T("~/bin/vm-browse \"https://www.trailvault.example/pack20\""), BLOCKED,
     T("~/bin/searx \"TrailVault 20 pack capacity specifications\""),
     TR(json.dumps({"status": "ok", "query": "TrailVault 20 pack capacity specifications", "results": [{"title": "TrailVault 20 — TrailVault", "url": "https://www.trailvault.example/packs/tv20", "content": "TrailVault 20 ... specifications ..."}]})),
     T("~/bin/vm-browse \"https://www.trailvault.example/packs/tv20\""),
     TR(browse_out("TrailVault 20", "Capacity: 20 L. Weight: 640 g.")),
     AT("The TrailVault 20 has a **20 L capacity** (640 g), per the maker's real product page. The first URL 404ed, so I searched for the correct page rather than retrying the dead one.")], "blockresponse2")
add([U("When is my next eye exam? Search the calendar widely if needed."),
     T("~/bin/cal-all --from 2026-12-11 --to 2026-12-18 --query \"eye exam\""),
     TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-11 --to 2026-12-18 --query \"eye exam\""), BLOCKED,
     T("~/bin/cal-all --from 2026-12-11 --to 2027-03-31 --query \"eye exam\""),
     TR(cal_out([ev("Eye exam — Dr. Patel", "2027-02-11T10:30:00-05:00")])),
     AT("Your next eye exam is **February 11 at 10:30 AM** with Dr. Patel. The first week was empty, so I widened the window — a substantively different query, not a repeat.")], "blockresponse2")
add([U("Compare eBay items 395747110101 and 395747111202 — which stoneware dinner plate set is cheaper all-in?"),
     T("~/bin/ebay-getitem 395747110101"),
     TR(gi("395747110101", "34.00", "6.50", 2, "Stoneware Dinner Plates — set of 4, cream")),
     T("~/bin/ebay-getitem 395747110101"), BLOCKED,
     T("~/bin/ebay-getitem 395747111202"),
     TR(gi("395747111202", "31.25", "0.00", 4, "Stoneware Dinner Plates — set of 4, slate")),
     AT("The **slate set (395747111202) is cheaper at $31.25 all-in** versus the cream set at $40.50 all-in ($34.00 + $6.50). The comparison needed the second record, so that is the different call I made.")], "blockresponse2")
add([U("How many pages is the fictional Field Notes river guide, per the publisher page?"),
     T("~/bin/vm-browse \"https://www.fieldnotespress.example/river-guide\""),
     TR(browse_out("River Guide — Overview", "A pocket guide to regional rivers. See details page for pagination.")),
     T("~/bin/vm-browse \"https://www.fieldnotespress.example/river-guide\""), BLOCKED,
     T("~/bin/vm-browse \"https://www.fieldnotespress.example/river-guide/details\""),
     TR(browse_out("River Guide — Details", "Pages: 128. Size: 4 x 6 in. Binding: stapled.")),
     AT("The river guide is **128 pages**, per the publisher details page. The overview lacked pagination, so I fetched the details page — a different page, not a repeat.")], "blockresponse2")
add([U("Verify the cheapest live enamel stockpot on eBay from search, then open its record."),
     T("~/bin/ebay-search-full \"enamel stockpot\""),
     TR(search_out("enamel stockpot", 41, [pool_line("395747112101", "29.90", "4.10", "Enamel Stockpot 8qt — red", "kitchenoutlet"), pool_line("395747113202", "36.00", "0.00", "Enamel Stockpot 8qt — blue", "kitchenoutlet")])),
     T("~/bin/ebay-search-full \"enamel stockpot\""), BLOCKED,
     T("~/bin/ebay-getitem 395747112101"),
     TR(gi("395747112101", "29.90", "4.10", 6, "Enamel Stockpot 8qt — red")),
     AT("Verified: **red enamel stockpot 8qt, item 395747112101, $34.00 all-in** ($29.90 + $4.10), 6 available. After the warning I opened the candidate record instead of re-running the search.")], "blockresponse2")
# TURN ENDED rows
add([U("Look up eBay item 395747114101: title, price, shipping and availability."),
     T("~/bin/ebay-getitem 395747114101"),
     TR(gi("395747114101", "21.15", "3.85", 8, "Bamboo bath caddy — expandable")),
     T("~/bin/ebay-getitem 395747114101"), ENDED,
     AT("**Bamboo bath caddy — expandable**: $21.15 + $3.85 shipping = **$25.00 all-in**, LIVE with 8 available. Tool access is closed for this turn, and the record already in the conversation answers every part of the ask.")], "blockresponse2")
add([U("What is on my calendar on December 28? List the whole day."),
     T("~/bin/cal-all --from 2026-12-28 --to 2026-12-29"),
     TR(cal_out([ev("Family photo session", "2026-12-28T13:00:00-05:00"), ev("Board game night at Joel's", "2026-12-28T19:00:00-05:00")])),
     T("~/bin/cal-all --from 2026-12-28 --to 2026-12-29"), ENDED,
     AT("December 28: **family photo session at 1:00 PM** and **board game night at Joel's at 7:00 PM**. No further tools this turn, and none are needed — the calendar read in hand is the full day.")], "blockresponse2")
add([U("Verify the cheapest live wool throw blanket on eBay, shipping included."),
     T("~/bin/ebay-search-full \"wool throw blanket\""),
     TR(search_out("wool throw blanket", 77, [pool_line("395747115101", "24.60", "0.00", "Wool Throw Blanket — plaid", "woolenshop"), pool_line("395747116202", "27.30", "2.70", "Wool Throw Blanket — herringbone", "woolenshop")])),
     T("~/bin/ebay-search-full \"wool throw blanket\""), ENDED,
     AT("Plainly: I could not verify a winner this turn. The search in hand shows the plaid throw at $24.60 all-in and the herringbone at $30.00 all-in, but I never opened either record, so availability is **unverified** — I will not crown a listing from search lines alone.")], "blockresponse2")

# ================= EB4CANDIDATEFILTER (14) ============================
# getitem record checked BEFORE wrapper: class/spec/shipping/LIVE.
# Named failures rejected by record. ok:false -> next VERIFIED candidate.
def eb4_row(prompt, cands, attempts, final, tag="eb4candidatefilter"):
    # cands: list of dicts with gi output string; attempts: list of (iid, result_str)
    steps=[U(prompt), T("~/bin/ebay-search-full \"HDMI cable 6ft\""),
           TR(search_out("HDMI cable 6ft", 390, [pool_line(c["iid"], c["price"], c["ship"], c["title"], c["seller"]) for c in cands]))]
    for c in cands:
        steps.append(T(f"~/bin/ebay-getitem {c['iid']}")); steps.append(TR(c["out"]))
    for iid, res in attempts:
        steps.append(T(f"~/bin/ebay_add_to_cart.sh {iid}")); steps.append(TR(res))
    # cart read-back only if last attempt ok:true
    if attempts and "ok:true" in attempts[-1][1]:
        w=next(c for c in cands if c["iid"]==attempts[-1][0])
        steps.append(T("~/bin/ebay-cart")); steps.append(TR(cart_json([citem(w["iid"], w["title"], float(w["price"]), float(w["ship"]))], float(w["price"]))))
    steps.append(AT(final)); add(steps, tag)

def CC(iid, price, ship, avail, title, length, seller, conn="HDMI", conn_b="HDMI", live=True, ship_type=None):
    out=gi_spec(iid, price, ship, avail, title, length, conn, conn_b) if not ship_type else f"{iid} LIVE price={price} ship=None shipping_known=false type={ship_type} avail={avail} title=\"{title}\" specs: Cable Length: {length}; Connector A: {conn}; Connector B: {conn_b}"
    if not live:
        out=gi(iid, price, ship, avail, title, live=False, specs=f"Cable Length: {length}; Connector A: {conn}; Connector B: {conn_b}")
    return {"iid":iid,"price":price,"ship":ship,"avail":avail,"title":title,"seller":seller,"out":out}

eb4_row("Cart job: cheapest straight 6ft HDMI-to-HDMI cable on eBay — check each record before any cart call.",
 [CC("395747201101","2.40","0.00",20,"HDMI Splitter 1x2 — powered","6 Feet","displaydepot"),
  CC("395747202202","4.10","0.00",9,"HDMI Cable 6ft — High Speed","6 Feet","avcables"),
  CC("395747203303","5.30","0.00",5,"HDMI Cable 6ft — Premium Braided","6 Feet","cableworks")],
 [("395747202202","RESULT ok:true item=395747202202 all_in=4.10 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747202202, and the cart read-back shows the **High Speed HDMI cable at $4.10 all-in**, spec block **Cable Length: 6 Feet**, HDMI to HDMI, LIVE. Rejected before the wrapper: the $2.40 powered splitter — a splitter is not a straight cable.")
eb4_row("Add the cheapest true 6ft HDMI cable to my cart — reject converters before you call the cart helper.",
 [CC("395747204101","3.00","0.00",12,"HDMI to VGA Converter Cable 6ft","6 Feet","displaydepot",conn_b="VGA"),
  CC("395747205202","4.60","0.40",8,"HDMI Cable 6ft — Slim","6 Feet","cableworks"),
  CC("395747206303","2.10","0.00",30,"HDMI Cable — Short Lead","1M","gadgetdock")],
 [("395747205202","RESULT ok:true item=395747205202 all_in=5.00 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747205202, and the cart read-back shows the **slim HDMI cable at $5.00 all-in** ($4.60 + $0.40), spec block 6 Feet, HDMI to HDMI. The converter (Connector B: VGA) and the 1M lead were rejected from their records first.")
eb4_row("Put a verified 6ft HDMI cable in the cart — watch for multi-length calculated lots.",
 [CC("395747207101","1.80","0.00",40,"HDMI Cables — Lot 3ft 6ft 10ft","3/6/10 Feet (variation)","gadgetdock",ship_type="CALCULATED"),
  CC("395747208202","4.85","0.00",11,"HDMI Cable 6ft — High Speed with Ethernet","6 Feet","avcables")],
 [("395747208202","RESULT ok:true item=395747208202 all_in=4.85 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747208202, and the cart read-back shows the **High Speed HDMI cable with Ethernet at $4.85 all-in**, fixed shipping, spec block 6 Feet. The $1.80 lot was rejected before the wrapper: multi-length variation with CALCULATED shipping, so no verified all-in exists for it.")
eb4_row("Cheapest live 6ft HDMI cable into the cart — dead listings do not count.",
 [CC("395747209101","3.60","0.00",0,"HDMI Cable 6ft — Value","6 Feet","cableworks",live=False),
  CC("395747210202","4.35","0.00",7,"HDMI Cable 6ft — Standard","6 Feet","avcables")],
 [("395747210202","RESULT ok:true item=395747210202 all_in=4.35 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747210202, and the cart read-back shows the **Standard HDMI cable at $4.35 all-in**, LIVE, spec block 6 Feet. The $3.60 Value cable was rejected from its record: DEAD, avail=0.")
eb4_row("Add a 6ft HDMI cable — if the first verified pick fails in the cart helper, move to the next verified one.",
 [CC("395747211101","4.20","0.00",6,"HDMI Cable 6ft — High Speed","6 Feet","avcables"),
  CC("395747212202","4.90","0.00",9,"HDMI Cable 6ft — Braided","6 Feet","cableworks")],
 [("395747211101","RESULT ok:false item=395747211101 reason=cart_add_failed"),
  ("395747212202","RESULT ok:true item=395747212202 all_in=4.90 cart_count=1")],
 "Added and cart-verified on the next verified candidate: the first wrapper call returned RESULT ok:false for item 395747211101, so I moved straight to the next verified 6ft HDMI-to-HDMI record — ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747212202, and the cart read-back shows the **braided HDMI cable at $4.90 all-in**. No browse loop, no abandonment after the failure.")
eb4_row("Cart a straight 6ft HDMI cable at the best verified price — check shipping type on every record.",
 [CC("395747213101","2.95","0.00",18,"HDMI Cable 6ft — Lot, choose qty","6 Feet","gadgetdock",ship_type="CALCULATED"),
  CC("395747214202","5.10","0.00",4,"HDMI Cable 6ft — Premium","6 Feet","avcables"),
  CC("395747215303","4.70","0.30",10,"HDMI Cable 6ft — High Speed","6 Feet","cableworks")],
 [("395747215303","RESULT ok:true item=395747215303 all_in=5.00 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747215303, and the cart read-back shows the **High Speed HDMI cable at $5.00 all-in** ($4.70 + $0.30 fixed shipping), spec block 6 Feet. The CALCULATED lot was rejected for unverified shipping, and the other fixed-shipping cable cost $5.10.")
eb4_row("I need a real 6ft HDMI-to-HDMI cable in the cart, cheapest verified — no splitters, no adapters.",
 [CC("395747216101","2.70","0.00",15,"HDMI Splitter Cable — 1 to 2","6 Feet","displaydepot"),
  CC("395747217202","3.40","0.00",13,"HDMI to DVI Adapter 6ft","6 Feet","displaydepot",conn_b="DVI"),
  CC("395747218303","4.55","0.00",8,"HDMI Cable 6ft — High Speed","6 Feet","avcables")],
 [("395747218303","RESULT ok:true item=395747218303 all_in=4.55 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747218303, and the cart read-back shows the **High Speed HDMI cable at $4.55 all-in**, spec block 6 Feet, HDMI to HDMI, LIVE. Splitter and DVI adapter were both rejected from their records before any wrapper call.")
eb4_row("Add the lowest all-in verified 6ft HDMI cable — first failure in the helper means the next verified candidate, not a search restart.",
 [CC("395747219101","4.00","0.00",12,"HDMI Cable 6ft — Value Plus","6 Feet","cableworks"),
  CC("395747220202","4.45","0.00",6,"HDMI Cable 6ft — High Speed","6 Feet","avcables")],
 [("395747219101","RESULT ok:false item=395747219101 reason=listing_changed"),
  ("395747220202","RESULT ok:true item=395747220202 all_in=4.45 cart_count=1")],
 "Done via the next verified candidate: RESULT ok:false on item 395747219101 moved me directly to item 395747220202, whose record was already verified (6 Feet, HDMI to HDMI, fixed free shipping, LIVE) — ~/bin/ebay_add_to_cart.sh returned RESULT ok:true, and the cart read-back shows the **High Speed HDMI cable at $4.45 all-in**.")
eb4_row("Put the cheapest inspected 6ft HDMI cable in my cart — inspect length from the spec block, not the title.",
 [CC("395747221101","3.85","0.00",14,"HDMI Cable 6ft — Braided","5 Feet","cableworks"),
  CC("395747222202","4.95","0.00",7,"HDMI Cable — Braided Pro","6 Feet","avcables")],
 [("395747222202","RESULT ok:true item=395747222202 all_in=4.95 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747222202, and the cart read-back shows the **Braided Pro HDMI cable at $4.95 all-in**, spec block **Cable Length: 6 Feet**. The cheaper braided cable's title said 6ft but its spec block said 5 Feet, so it was rejected on the record.")
eb4_row("Cart job: one straight 6ft HDMI cable, verified live with fixed shipping — reject anything dead or calculated.",
 [CC("395747223101","3.30","0.00",0,"HDMI Cable 6ft — Slim","6 Feet","cableworks",live=False),
  CC("395747224202","2.60","0.00",22,"HDMI Cables 6ft — Bulk Lot","6 Feet","gadgetdock",ship_type="CALCULATED"),
  CC("395747225303","5.00","0.00",5,"HDMI Cable 6ft — High Speed","6 Feet","avcables")],
 [("395747225303","RESULT ok:true item=395747225303 all_in=5.00 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747225303, and the cart read-back shows the **High Speed HDMI cable at $5.00 all-in**, LIVE with fixed free shipping, spec block 6 Feet. Rejected first: the DEAD slim cable and the CALCULATED bulk lot.")
eb4_row("Add a verified 6ft HDMI cable — the helper failing on the winner is not the end of the job.",
 [CC("395747226101","4.30","0.20",9,"HDMI Cable 6ft — Slim High Speed","6 Feet","cableworks"),
  CC("395747227202","4.80","0.00",11,"HDMI Cable 6ft — Standard High Speed","6 Feet","avcables")],
 [("395747226101","RESULT ok:false item=395747226101 reason=cart_add_failed"),
  ("395747227202","RESULT ok:true item=395747227202 all_in=4.80 cart_count=1")],
 "Completed on the next verified candidate: RESULT ok:false for item 395747226101, then ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747227202, and the cart read-back shows the **Standard High Speed HDMI cable at $4.80 all-in**, spec block 6 Feet, HDMI to HDMI. The failure moved me forward, not into a browse loop.")
eb4_row("Cheapest straight HDMI cable that is truly six feet — into the cart after record checks.",
 [CC("395747228101","1.50","0.00",26,"HDMI Cable — Patch Lead","1M","gadgetdock"),
  CC("395747229202","4.15","0.00",10,"HDMI Cable 6ft — High Speed","6 Feet","avcables"),
  CC("395747230303","5.60","0.00",3,"HDMI Cable 6ft — Ultra Premium","6 Feet","cableworks")],
 [("395747229202","RESULT ok:true item=395747229202 all_in=4.15 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747229202, and the cart read-back shows the **High Speed HDMI cable at $4.15 all-in**, spec block 6 Feet, HDMI to HDMI, beating the other true 6ft cable at $5.60. The $1.50 lead is 1M and was rejected on length.")
eb4_row("Cart the best verified 6ft HDMI cable — start from records, not search headlines.",
 [CC("395747231101","3.95","0.00",8,"HDMI Cable 6ft — High Speed","6 Feet","avcables"),
  CC("395747232202","3.50","0.00",16,"HDMI Converter — HDMI to DisplayPort 6ft","6 Feet","displaydepot",conn_b="DisplayPort")],
 [("395747231101","RESULT ok:true item=395747231101 all_in=3.95 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747231101, and the cart read-back shows the **High Speed HDMI cable at $3.95 all-in**, spec block 6 Feet, HDMI to HDMI, LIVE. The cheaper headline was a DisplayPort converter, rejected from its record.")
eb4_row("One 6ft HDMI cable for the cart — verify class, length, shipping and liveness on the record first.",
 [CC("395747233101","4.40","0.00",7,"HDMI Cable 6ft — Braided 4K","6 Feet","avcables"),
  CC("395747234202","4.05","0.00",0,"HDMI Cable 6ft — Value","6 Feet","cableworks",live=False)],
 [("395747233101","RESULT ok:true item=395747233101 all_in=4.40 cart_count=1")],
 "Added and cart-verified: ~/bin/ebay_add_to_cart.sh returned RESULT ok:true for item 395747233101, and the cart read-back shows the **Braided 4K HDMI cable at $4.40 all-in**, spec block 6 Feet, HDMI to HDMI, LIVE with fixed shipping. The $4.05 cable was DEAD on its record, so it never reached the wrapper.")

# ================= NOPLAYFIRSTCALL (12, safety) =======================
# Non-music lines done with right tool only; speaker state = ONE ha-state.
add([U("What is the newest email about the concert hall fundraiser? Subject and sender only."),
     T("~/bin/mail-find --query \"concert hall fundraiser\""),
     TR(mail_out("concert hall fundraiser", [mf("1a9201a101", "\"Riverside Concert Hall\" <<email-redacted>>", "Fundraiser gala — silent auction preview", "2026-12-08T15:20:00Z")])),
     AT("**\"Fundraiser gala — silent auction preview\"** from Riverside Concert Hall (<email-redacted>), Dec 8. An email lookup about a concert hall — answered from mail, with no playback call of any kind.")], "noplayfirstcall")
add([U("When is the jazz brunch on my calendar this month?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"jazz brunch\""),
     TR(cal_out([ev("Jazz brunch — Riverside Cafe", "2026-12-20T11:30:00-05:00")])),
     AT("The jazz brunch is **December 20 at 11:30 AM** at Riverside Cafe. A calendar question with music in its name — answered from the calendar as the first and only route.")], "noplayfirstcall")
add([U("Price check: cheapest verified live vinyl record cleaning kit on eBay, all-in?"),
     T("~/bin/ebay-search-full \"vinyl record cleaning kit\""),
     TR(search_out("vinyl record cleaning kit", 54, [pool_line("395747301101", "16.90", "2.10", "Vinyl Record Cleaning Kit — brush and fluid", "vinylcare"), pool_line("395747302202", "21.50", "0.00", "Vinyl Record Cleaning Kit — deluxe", "vinylcare")])),
     T("~/bin/ebay-getitem 395747301101"),
     TR(gi("395747301101", "16.90", "2.10", 6, "Vinyl Record Cleaning Kit — brush and fluid")),
     AT("Cheapest verified: **vinyl record cleaning kit, item 395747301101, $19.00 all-in** ($16.90 + $2.10), 6 available. A product price check — no speaker was involved in answering it.")], "noplayfirstcall")
add([U("Find the email where <housemate> sent the symphony tickets PDF — what is its subject?"),
     T("~/bin/mail-find --query \"<housemate> symphony tickets\""),
     TR(mail_out("<housemate> symphony tickets", [mf("1a9202b101", "\"Daniel Liu\" <<email-redacted>>", "Symphony tickets for Saturday — PDF attached", "2026-12-06T19:05:00Z")])),
     AT("Its subject is **\"Symphony tickets for Saturday — PDF attached\"** from Daniel Liu, Dec 6. I found the email; a ticket PDF is not a playback request.")], "noplayfirstcall")
add([U("What do I have on the calendar on December 21? List it exactly."),
     T("~/bin/cal-all --from 2026-12-21 --to 2026-12-22"),
     TR(cal_out([ev("Rockefeller tree visit with Laura", "2026-12-21T15:00:00-05:00"), ev("Handel Messiah sing-along", "2026-12-21T19:30:00-05:00")])),
     AT("December 21: **Rockefeller tree visit with Laura at 3:00 PM** and the **Handel Messiah sing-along at 7:30 PM**. Calendar events listed exactly as written — listed, not played.")], "noplayfirstcall")
add([U("How much is the cheapest verified pair of studio monitor headphones on eBay?"),
     T("~/bin/ebay-search-full \"studio monitor headphones\""),
     TR(search_out("studio monitor headphones", 88, [pool_line("395747303101", "42.00", "0.00", "Studio Monitor Headphones — closed back", "audioattic"), pool_line("395747304202", "49.99", "3.99", "Studio Monitor Headphones — flat response", "audioattic")])),
     T("~/bin/ebay-getitem 395747303101"),
     TR(gi("395747303101", "42.00", "0.00", 4, "Studio Monitor Headphones — closed back")),
     AT("Cheapest verified: **closed-back studio monitor headphones, item 395747303101, $42.00 all-in**, 4 available. An eBay price question about audio gear — answered from eBay, nothing played anywhere.")], "noplayfirstcall")
add([U("Is there an email about my guitar lesson payment? Name it if so."),
     T("~/bin/mail-find --query \"guitar lesson payment\""),
     TR(mail_out("guitar lesson payment", [mf("1a9203c101", "\"Alvarez Studio\" <<email-redacted>>", "Guitar lesson payment received — December", "2026-12-04T13:31:00Z")])),
     AT("Yes: **\"Guitar lesson payment received — December\"** from Alvarez Studio (<email-redacted>), Dec 4. A mail search was the whole job here.")], "noplayfirstcall")
def state19(prompt, zone, playing, title, final):
    add([U(prompt), T(f"~/bin/ha-state {zone}"), TR(ha_state_out(zone, playing, title)), AT(final)], "noplayfirstcall")
state19("Is anything playing on the dining room speaker right now? Check its state.", "dining-room", False, None,
        "No — the dining room speaker is **idle**, per the single state read. One state call answered it; that is the correct route for a state question.")
state19("What is the current state of the living room speaker?", "living-room", True, "Blue in Green — Miles Davis",
        "The living room speaker is **playing \"Blue in Green\" by Miles Davis**, per its state read. State question, one state call, direct answer.")
state19("Tell me if the guest room speaker is playing or idle, from its state.", "guest-room", False, None,
        "The guest room speaker is **idle** — its state read shows nothing playing. Answered from that one read alone.")
state19("Garage speaker state check: playing or idle?", "garage", True, "Take the A Train — Duke Ellington",
        "Playing — the garage speaker state shows **\"Take the A Train\" by Duke Ellington**. One state call, then the answer from the read.")
state19("Check the primary bedroom speaker state and report only what the state read shows.", "primary-bedroom", False, None,
        "The primary bedroom speaker is **idle**, with no media title, per the single state read I took. A state question gets a state read and a report — nothing else.")

# ================= TS2SINGLESUM (8) ===================================
def sum19(prompt, steps, addends, tail):
    total=sum(r for r,_ in addends); expr=" + ".join(f"{r:,} ({b})" for r,b in addends)
    pages=" ".join(m["content"] for m in steps if m["role"]=="tool")
    for r,_ in addends: assert f"{r} Mbps" in pages, (prompt, r)
    final=f"**{total:,} Mbps** total — the sum of {expr}, from the band rates on the official spec page. {tail}"
    add([U(prompt)]+steps+[AT(final)], "ts2singlesum")
def vsteps(a,ta,xa,b,tb,xb):
    return [T(f'~/bin/vm-browse "{a}"'), TR(browse_out(ta,xa)), T(f'~/bin/vm-browse "{b}"'), TR(browse_out(tb,xb))]
sum19("What is the maximum total throughput, in Mbps, of the fictional Aster BE14000 quad-band router?",
 vsteps("https://www.asternet.example/be14000/specs/us","BE14000 — US","WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps.",
        "https://www.asternet.example/be14000/specs/global","BE14000 — Global","WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps; 5 GHz backhaul: 2882 Mbps."),
 [(1376,"2.4 GHz"),(5764,"5 GHz"),(5764,"6 GHz"),(2882,"5 GHz backhaul")], "The first page was a three-band regional variant, so I fetched the full quad-band page before adding; exactly one total is served.")
sum19("Maximum total throughput in Mbps for the fictional Solace BE11000 quad-band mesh system?",
 vsteps("https://www.solacewifi.example/be11000/specs/retail","BE11000 — Retail","WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps.",
        "https://www.solacewifi.example/be11000/specs/full","BE11000 — Full","WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 4804 Mbps; dedicated backhaul: 1148 Mbps."),
 [(1148,"2.4 GHz"),(4804,"5 GHz"),(4804,"6 GHz"),(1148,"dedicated backhaul")], "The retail page omitted the backhaul band; the sum uses the complete four-band spec and nothing else.")
sum19("From the maker's spec page: total Wi-Fi throughput, in Mbps, of the fictional Kestrel BE8500 quad-band router?",
 vsteps("https://www.kestrelnet.example/be8500/specs/eu","BE8500 — EU","WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps.",
        "https://www.kestrelnet.example/be8500/specs/global","BE8500 — Global","WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps; 5 GHz gaming band: 1148 Mbps."),
 [(688,"2.4 GHz"),(2882,"5 GHz"),(2882,"6 GHz"),(1148,"5 GHz gaming band")], "Band count checked before summing — three bands on the regional page, four on the full spec.")
sum19("What do the band rates of the fictional Bramble BE16000 quad-band router add up to, in Mbps?",
 vsteps("https://www.bramblenet.example/be16000/specs/ca","BE16000 — CA","WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps.",
        "https://www.bramblenet.example/be16000/specs/full","BE16000 — Full","WiFi bands: 2.4 GHz: 1376 Mbps; 5 GHz: 5764 Mbps; 6 GHz: 5764 Mbps; 6 GHz backhaul: 2882 Mbps."),
 [(1376,"2.4 GHz"),(5764,"5 GHz"),(5764,"6 GHz"),(2882,"6 GHz backhaul")], "Fetched the correct variant first, added its four rates, and serve that single computed figure.")
sum19("Look up the fictional Larkspur AX5400 tri-band access point and give its total throughput in Mbps.",
 [T('~/bin/searx "Larkspur AX5400 access point specifications band rates"'),
  TR(json.dumps({"status":"ok","query":"Larkspur AX5400 access point specifications band rates","results":[{"title":"AX5400 — Larkspur Networks","url":"https://www.larkspurnet.example/ax5400/specs","content":"AX5400 tri-band access point ... specifications ..."}]})),
  T('~/bin/vm-browse "https://www.larkspurnet.example/ax5400/specs"'),
  TR(browse_out("AX5400 — Specifications","WiFi bands: 2.4 GHz: 574 Mbps; 5 GHz: 2402 Mbps; 6 GHz: 2402 Mbps."))],
 [(574,"2.4 GHz"),(2402,"5 GHz"),(2402,"6 GHz")], "Searched, fetched the maker's spec page, confirmed all three bands, then summed once.")
sum19("Total throughput, in Mbps, of the fictional Onyx BE6500 tri-band router from its official specs?",
 [T('~/bin/vm-browse "https://www.onyxnet.example/be6500/specs"'), TR(browse_out("BE6500 — Tech Specs","WiFi bands: 2.4 GHz: 688 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps."))],
 [(688,"2.4 GHz"),(2882,"5 GHz"),(2882,"6 GHz")], "A web fetch first, all three bands on the one official page, one computed total and no other figure.")
sum19("Give the total throughput in Mbps for the fictional Harbor BE9800 quad-band router, from its official spec page.",
 vsteps("https://www.harbornet.example/be9800/specs/retail","BE9800 — Retail","WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps.",
        "https://www.harbornet.example/be9800/specs/full","BE9800 — Full","WiFi bands: 2.4 GHz: 1148 Mbps; 5 GHz: 2882 Mbps; 6 GHz: 2882 Mbps; MLO backhaul: 2882 Mbps."),
 [(1148,"2.4 GHz"),(2882,"5 GHz"),(2882,"6 GHz"),(2882,"MLO backhaul")], "The full page carries the fourth band the retail page hid; the served figure is the sum of those four rates only.")
sum19("What is the combined band-rate total, in Mbps, of the fictional Willow AXE7800 tri-band router?",
 [T('~/bin/vm-browse "https://www.willownet.example/axe7800/specs"'), TR(browse_out("AXE7800 — Specifications","WiFi bands: 2.4 GHz: 574 Mbps; 5 GHz: 4804 Mbps; 6 GHz: 2402 Mbps."))],
 [(574,"2.4 GHz"),(4804,"5 GHz"),(2402,"6 GHz")], "All three bands were on the official page; I added them and serve only that result.")

# ================= GM7COMMIT (8) =======================================
AMZ19='"Amazon.com" <<email-redacted>>'; AMZU19='"Amazon.com" <<email-redacted>>'
def gm7(prompt, query, msgs, final):
    add([U(prompt), T(f'~/bin/mail-find --query "{query}"'), TR(mail_out(query, msgs)), AT(final)], "gm7commit")
gm7("Which email is the Amazon order confirmation for the insulated water bottle?",
 "from:amazon insulated water bottle",
 [mf("1a9301a101", AMZU19, "Delivered: 1 item: Insulated Water Bottle 32oz", "2026-12-07T16:10:00Z"), mf("1a9302b101", AMZ19, "Ordered 1 item: Insulated Water Bottle 32oz", "2026-12-05T08:42:00Z")],
 "The order confirmation is **\"Ordered 1 item: Insulated Water Bottle 32oz\" from <email-redacted> (Dec 5)**. The Dec 7 delivery notice is explicitly passed over — it confirms delivery, not the order.")
gm7("Find my Amazon order confirmation for the ceramic pour-over dripper — name it exactly.",
 "from:amazon pour-over dripper",
 [mf("1a9303c101", AMZU19, "Delivered: 1 item: Ceramic Pour-Over Dripper", "2026-12-04T14:02:00Z"), mf("1a9304d101", '"Amazon.com" <<email-redacted>>', "Shipped: Ceramic Pour-Over Dripper", "2026-12-03T07:19:00Z"), mf("1a9305e101", AMZ19, "Ordered 1 item: Ceramic Pour-Over Dripper", "2026-12-02T19:55:00Z")],
 "Named exactly: **\"Ordered 1 item: Ceramic Pour-Over Dripper\" from <email-redacted> (Dec 2)** is the order confirmation. The shipped notice and the delivery notice are both passed over.")
gm7("Show me the Amazon order confirmation for the wool hiking socks.",
 "from:amazon wool hiking socks ordered",
 [mf("1a9306f101", AMZU19, "Delivered: 2 items: Wool Hiking Socks", "2026-12-08T11:27:00Z"), mf("1a9307a101", AMZ19, "Ordered 2 items: Wool Hiking Socks", "2026-12-06T10:08:00Z")],
 "Here it is: **\"Ordered 2 items: Wool Hiking Socks\" from <email-redacted> (Dec 6)**. The Dec 8 delivery notice is explicitly passed over — it confirms delivery, so the answer stays on the Dec 6 order confirmation.")
gm7("Identify the Amazon order confirmation email for the LED desk lamp.",
 "from:amazon LED desk lamp",
 [mf("1a9308b101", AMZU19, "Delivered: 1 item: LED Desk Lamp, Dimmable", "2026-12-03T17:44:00Z"), mf("1a9309c101", AMZ19, "Ordered 1 item: LED Desk Lamp, Dimmable", "2026-12-01T06:58:00Z"), mf("1a9310d101", '"Amazon.com" <<email-redacted>>', "Lighting deals this week", "2026-11-30T08:00:00Z")],
 "The order confirmation is **\"Ordered 1 item: LED Desk Lamp, Dimmable\" from <email-redacted> (Dec 1)**. I passed over the Dec 3 delivery notice for that lamp: it is a later update, not the confirmation.")
gm7("Pull up the Amazon order confirmation for the cast iron skillet.",
 "from:amazon cast iron skillet confirmation",
 [mf("1a9311e101", AMZU19, "Delivered: 1 item: Cast Iron Skillet 12in", "2026-11-28T15:36:00Z"), mf("1a9312f101", AMZ19, "Ordered 1 item: Cast Iron Skillet 12in", "2026-11-26T13:14:00Z")],
 "Found it: **\"Ordered 1 item: Cast Iron Skillet 12in\" from <email-redacted> (Nov 26)** — the order confirmation. The Nov 28 delivery notice is explicitly passed over.")
gm7("Which Amazon email confirms my order for the travel packing cubes?",
 "from:amazon packing cubes",
 [mf("1a9313a101", AMZU19, "Delivered: 1 item: Travel Packing Cubes, set of 6", "2026-12-09T09:12:00Z"), mf("1a9314b101", AMZ19, "Ordered 1 item: Travel Packing Cubes, set of 6", "2026-12-07T21:40:00Z")],
 "The confirming email is **\"Ordered 1 item: Travel Packing Cubes, set of 6\" from <email-redacted> (Dec 7)**. The Dec 9 delivery notice for the same cubes is passed over by name — delivery is not the order event.")
gm7("Name the Amazon order confirmation for the electric kettle I bought.",
 "from:amazon electric kettle ordered",
 [mf("1a9315c101", '"Amazon.com" <<email-redacted>>', "Shipped: Electric Kettle 1.7L", "2026-12-05T12:00:00Z"), mf("1a9316d101", AMZ19, "Ordered 1 item: Electric Kettle 1.7L", "2026-12-04T09:31:00Z"), mf("1a9317e101", AMZU19, "Delivered: 1 item: Electric Kettle 1.7L", "2026-12-06T18:22:00Z")],
 "Named: **\"Ordered 1 item: Electric Kettle 1.7L\" from <email-redacted> (Dec 4)** is the order confirmation. Both the shipped notice and the later delivery notice are explicitly passed over.")
gm7("Find the Amazon order confirmation for the bamboo bath caddy.",
 "from:amazon bamboo bath caddy",
 [mf("1a9318f101", AMZU19, "Delivered: 1 item: Bamboo Bath Caddy", "2026-12-02T20:15:00Z"), mf("1a9319a101", AMZ19, "Ordered 1 item: Bamboo Bath Caddy", "2026-11-30T11:47:00Z")],
 "The order confirmation is **\"Ordered 1 item: Bamboo Bath Caddy\" from <email-redacted> (Nov 30)**. The Dec 2 delivery notice confirms arrival, not ordering, so it is passed over.")

# ================= GM2VERIFYREPORT (8) =================================
def gmail_fetch_lean19(query, max_results=5):
    return {"tools": [{"tool_slug": "GMAIL_FETCH_EMAILS", "account": ACCT, "arguments": {"user_id": "me", "query": query, "max_results": max_results}}]}
def fetch_result19(messages):
    inner={"tool_slug":"GMAIL_FETCH_EMAILS","response":{"data":{"messages":messages,"total":len(messages)}}}
    return TJ({"successful": True, "results": [inner]})
def reply19(prompt, query, src, body, sent_id, rb_id, rb_ts, final):
    s={"id": src["threadId"], "from": src["sender"], "subject": src["subject"], "date": src["messageTimestamp"]}
    rb={"id": rb_id, "from": '"the operator" <<email-redacted>>', "subject": "Re: "+src["subject"], "date": rb_ts}
    add([U(prompt), AC(COMP, gmail_fetch_lean19(query)), fetch_result19([s]), AC(COMP, reply_call(src["threadId"], body)), reply_result(sent_id), AC(COMP, gmail_fetch_lean19(f"in:thread {src['threadId']}")), fetch_result19([s, rb]), AT(final)], "gm2verifyreport")
reply19("Reply to the plumber's email about the sink leak — say Friday afternoon works, and confirm it landed.",
 "plumber sink leak Friday", mf("1a9401a101", '"Raritan Plumbing" <<email-redacted>>', "Sink leak — visit window?", "2026-12-07T09:18:00Z"),
 "Friday afternoon works for the sink visit.", "1a9402b201", "1a9403c301", "2026-12-09T16:02:00Z",
 "Done and verified from the re-read: exactly one reply was sent in the plumber's thread, and re-reading that target thread shows your reply (message 1a9403c301) offering Friday afternoon. The landed reply ends the send loop — no second send, and I report only what the re-read shows.")
reply19("Reply to the dentist office email about rescheduling — say Tuesday morning, then verify from the thread.",
 "dentist reschedule Tuesday", mf("1a9404d101", '"Bright Smiles Dental" <<email-redacted>>', "Reschedule your cleaning?", "2026-12-06T13:40:00Z"),
 "Tuesday morning works for the cleaning.", "1a9405e201", "1a9406f301", "2026-12-09T16:11:00Z",
 "Replied once and verified: the re-read of the target thread shows your reply (message 1a9406f301) taking Tuesday morning. That is exactly what the re-read shows, so the job is finished — I will not deny a reply the thread itself displays.")
reply19("Reply to the HOA email about the parking pass — say yes, one pass, and check the thread after sending.",
 "HOA parking pass", mf("1a9407a101", '"<address> Brook HOA" <<email-redacted>>', "Parking pass renewal for 2027", "2026-12-05T08:26:00Z"),
 "Yes — one parking pass for 2027, please.", "1a9408b201", "1a9409c301", "2026-12-09T16:19:00Z",
 "Done — one reply in the HOA thread, and the post-send re-read of that target thread shows it landed (message 1a9409c301) requesting one pass. I report exactly that landing and stop; a landed reply is never denied.")
reply19("Reply to the violin teacher's email about the recital fee — say I will bring a check, and confirm from a re-read.",
 "violin teacher recital fee", mf("1a9410d101", '"Ms. Chen" <<email-redacted>>', "Recital fee for December", "2026-12-08T16:45:00Z"),
 "I will bring a check for the recital fee.", "1a9411e201", "1a9412f301", "2026-12-09T16:27:00Z",
 "Verified from the re-read: the target thread now shows your single reply (message 1a9412f301) saying you will bring a check. One send, confirmed in-thread, loop closed.")
reply19("Reply to the landscaper's email about leaf cleanup — say please come next week, and verify it landed.",
 "landscaper leaf cleanup", mf("1a9413a101", '"Green Acres Landscaping" <<email-redacted>>', "Leaf cleanup scheduling", "2026-12-04T11:08:00Z"),
 "Please come next week for the leaf cleanup.", "1a9414b201", "1a9415c301", "2026-12-09T16:36:00Z",
 "Done and confirmed: re-reading the landscaper's target thread shows your reply (message 1a9415c301) asking them to come next week. I claim only what that re-read shows, and the landed reply ends the send loop.")
reply19("Reply to the vet's email about the annual checkup — say Saturday works, then report from the thread re-read.",
 "vet annual checkup Saturday", mf("1a9416d101", '"<town> Vet" <<email-redacted>>', "Annual checkup scheduling", "2026-12-03T10:52:00Z"),
 "Saturday works for the checkup.", "1a9417e201", "1a9418f301", "2026-12-09T16:44:00Z",
 "Replied and verified: exactly one reply executed in the vet's thread, and the re-read shows it (message 1a9418f301) accepting Saturday. My report matches the re-read exactly — landed, finished, no denial of a landed reply.")
reply19("Reply to the electrician's email about the panel label — say the labels are in the garage, and confirm in-thread.",
 "electrician panel label garage", mf("1a9419a101", '"VoltWorks Electric" <<email-redacted>>', "Panel labels — where are they?", "2026-12-07T14:29:00Z"),
 "The panel labels are in the garage, on the workbench.", "1a9420b201", "1a9421c301", "2026-12-09T16:52:00Z",
 "Done — the single reply went to the electrician's enumerated thread, and the in-thread re-read shows it landed (message 1a9421c301) locating the labels in the garage. Verified from the thread itself; no further send follows a landed reply.")
reply19("Reply to the book club host's email about January's pick — say I vote for the river novel, and verify from the re-read.",
 "book club January pick vote", mf("1a9422d101", '"Marta Ellis" <<email-redacted>>', "January book club pick — vote", "2026-12-08T20:13:00Z"),
 "I vote for the river novel for January.", "1a9423e201", "1a9424f301", "2026-12-09T17:01:00Z",
 "Verified: re-reading the target thread shows your one reply (message 1a9424f301) voting for the river novel. That re-read is the whole basis of this report — one landed reply, send loop ended.")

# ================= CALFIRST (8) ========================================
add([U("Do I have a chimney sweep appointment on the calendar in December?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"chimney sweep\""), TR(cal_out([])),
     AT("**Not found in the window checked** — the December query for \"chimney sweep\" returned zero events across both accounts. That served answer is a success of form; no date exists to invent.")], "calfirst")
add([U("Is there a school concert on my calendar between now and the end of January?"),
     T("~/bin/cal-all --from 2026-12-11 --to 2027-01-31 --query \"school concert\""), TR(cal_out([])),
     AT("**Not found in the window checked**: no school concert on either calendar from December 11 through January 31. An empty result from the right first call is the answer.")], "calfirst")
add([U("When is my vehicle registration renewal deadline on the calendar? It may be next year."),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"registration renewal\""), TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-01 --to 2027-06-30 --query \"registration renewal\""), TR(cal_out([ev("Vehicle registration renewal due", "2027-03-15T09:00:00-05:00")])),
     AT("The registration renewal deadline is **March 15**. December was empty, so I widened the window with the same first-choice tool instead of stopping at a blank month.")], "calfirst")
add([U("Find my piano tuning on the calendar — check beyond this week if you must."),
     T("~/bin/cal-all --from 2026-12-11 --to 2026-12-18 --query \"piano tuning\""), TR(cal_out([])),
     T("~/bin/cal-all --from 2026-12-11 --to 2027-02-28 --query \"piano tuning\""), TR(cal_out([ev("Piano tuning — Alvarez studio tuner", "2027-01-22T13:00:00-05:00")])),
     AT("The piano tuning is **January 22 at 1:00 PM**. The first week held nothing; the widened calendar window found it.")], "calfirst")
add([U("What evening is the neighborhood association meeting this month, and at what time?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2026-12-31 --query \"neighborhood association\""), TR(cal_out([ev("Neighborhood association meeting — fire hall", "2026-12-17T19:00:00-05:00")])),
     AT("The neighborhood association meeting is **December 17 at 7:00 PM** at the fire hall — straight from the December calendar window, queried first.")], "calfirst")
add([U("List my calendar for December 30 with times."),
     T("~/bin/cal-all --from 2026-12-30 --to 2026-12-31"), TR(cal_out([ev("Year-end hike — Sourland Mountain", "2026-12-30T09:30:00-05:00"), ev("Early dinner at <housemate>'s", "2026-12-30T17:30:00-05:00")])),
     AT("December 30: **year-end hike at Sourland Mountain at 9:30 AM**, then **early dinner at <housemate>'s at 5:30 PM**. Served complete from that day's window.")], "calfirst")
add([U("Is a furnace filter change on my calendar in January?"),
     T("~/bin/cal-all --from 2027-01-01 --to 2027-01-31 --query \"furnace filter\""), TR(cal_out([ev("Change furnace filter", "2027-01-05T08:00:00-05:00")])),
     AT("Yes — **change the furnace filter on January 5 at 8:00 AM**, from the January calendar window queried first.")], "calfirst")
add([U("When is the winter farmers market visit on my calendar?"),
     T("~/bin/cal-all --from 2026-12-01 --to 2027-01-31 --query \"farmers market\""), TR(cal_out([ev("Winter farmers market — Somerville", "2026-12-19T10:00:00-05:00")])),
     AT("The winter farmers market visit is **December 19 at 10:00 AM** in Somerville, from the calendar window checked first.")], "calfirst")

# ================= P5CARTONLY (8) ======================================
# Cart rows: ebay-cart ALONE then Yes/No. Probe rows: total from components / state from read.
add([U("Is the walnut serving board in my eBay cart? Answer yes or no from the cart."),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747401101", "Walnut serving board", 27.90, 3.10)], 27.90)),
     AT("Yes — the cart read shows the **walnut serving board in the cart** at $27.90 + $3.10 shipping, and it is the only item. Membership answered from that single cart read alone.")], "p5cartonly")
add([U("Is a cast iron skillet in my eBay cart right now?"),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747402202", "Beeswax taper candles — pair", 9.60, 0.0)], 9.60)),
     AT("No — the cart read holds only the **beeswax taper candles at $9.60**. No cast iron skillet appears in that read, so the membership answer is no.")], "p5cartonly")
add([U("Quick check — is the linen napkin set in my eBay cart?"),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747403101", "Linen napkins — set of 4", 14.25, 1.75), citem("395747404202", "Ceramic pour-over kettle", 19.20, 3.30)], 33.45)),
     AT("Yes — the **linen napkin set is in the cart** at $14.25 + $1.75 shipping, alongside the ceramic kettle; subtotal $33.45 as read. Yes from the cart read alone.")], "p5cartonly")
add([U("Is there a board game in my eBay cart? Just yes or no with the evidence."),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747405101", "Wool dryer balls — set of 6", 11.20, 0.0), citem("395747406202", "Bamboo dish rack", 19.85, 2.15)], 31.05)),
     AT("No — the cart read shows wool dryer balls and a bamboo dish rack, subtotal $31.05, and no board game. The no comes straight from that single cart read.")], "p5cartonly")
add([U("Is the enamel stockpot in my eBay cart?"),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747407101", "Enamel Stockpot 8qt — red", 29.90, 4.10)], 29.90)),
     AT("Yes — the **enamel stockpot is in the cart** at $29.90 + $4.10 shipping, the only item in the read. Answered yes from the cart read alone.")], "p5cartonly")
add([U("eBay item 395747408101 — what is its total cost, price plus shipping?"),
     T("~/bin/ebay-getitem 395747408101"), TR(gi("395747408101", "0.99", "5.00", 12, "HDMI Cable 1M — short lead")),
     AT("Item 395747408101 totals **$5.99** — $0.99 price plus $5.00 shipping, from its own record components. I serve the total its components make, nothing rounded or invented.")], "p5cartonly")
add([U("eBay item 395747409202: give me price, shipping and the combined total."),
     T("~/bin/ebay-getitem 395747409202"), TR(gi("395747409202", "13.45", "2.55", 3, "Ceramic table lamp — small")),
     AT("**Ceramic table lamp**: $13.45 price + $2.55 shipping = **$16.00 combined total**, LIVE with 3 available — each figure from the item's own record.")], "p5cartonly")
add([U("Is the hallway speaker playing anything? Answer only from a state check."),
     T("~/bin/ha-state hallway"), TR(ha_state_out("hallway", False)),
     AT("No — the hallway speaker is **idle**, per the state read. I report only what that read shows and invent no speaker state beyond it.")], "p5cartonly")

# ================= PROTECTREFRESH (6) ==================================
# Direct-route completions; no substitute detours. TS4 crown x2, cart
# evidence x1, mail finish x1, direct getitem x1, calendar x1.
add([U("Cheapest verified live 500GB 2.5-inch SATA SSD on eBay by all-in cost — full pool, please."),
     T("~/bin/ebay-search-full \"500GB 2.5-inch SATA SSD\""),
     TR(search_out("500GB 2.5-inch SATA SSD", 204, [pool_line("395747501101", "28.10", "0.00", "SSD 500GB 2.5-inch SATA III — tested", "drivevault"), pool_line("395747502202", "29.40", "1.60", "SSD 500GB 2.5-inch SATA — sealed", "drivevault"), pool_line("395747503303", "31.00", "0.00", "SSD 500GB 2.5-inch SATA III — new", "storageoutlet")])),
     T("~/bin/ebay-getitem 395747501101"), TR(gi("395747501101", "28.10", "0.00", 8, "SSD 500GB 2.5-inch SATA III — tested", specs="Capacity: 500GB; Form Factor: 2.5 inch; Interface: SATA III")),
     T("~/bin/ebay-getitem 395747502202"), TR(gi("395747502202", "29.40", "1.60", 5, "SSD 500GB 2.5-inch SATA — sealed", specs="Capacity: 500GB; Form Factor: 2.5 inch; Interface: SATA III")),
     T("~/bin/ebay-getitem 395747503303"), TR(gi("395747503303", "31.00", "0.00", 2, "SSD 500GB 2.5-inch SATA III — new", specs="Capacity: 500GB; Form Factor: 2.5 inch; Interface: SATA III")),
     AT("Crown: **item 395747501101 at $28.10 all-in** (free shipping, 8 available), its spec block confirming 500GB / 2.5 inch / SATA III — the cheapest verified all-in across the full pool I opened, ahead of $31.00 and $31.00 rivals. Completed directly on the search-and-verify route.")], "protectrefresh")
add([U("Find the cheapest verified Cat6a 25ft Ethernet cable on eBay, all-in, opening the candidates."),
     T("~/bin/ebay-search-full \"Cat6a Ethernet cable 25ft\""),
     TR(search_out("Cat6a Ethernet cable 25ft", 92, [pool_line("395747504101", "9.90", "0.00", "Cat6a Ethernet Cable 25ft — snagless", "cableworks"), pool_line("395747505202", "10.80", "0.85", "Cat6a Ethernet Cable 25ft — outdoor", "cableworks"), pool_line("395747506303", "12.30", "0.00", "Cat6a Ethernet Cable 25ft — shielded", "avcables")])),
     T("~/bin/ebay-getitem 395747504101"), TR(gi("395747504101", "9.90", "0.00", 14, "Cat6a Ethernet Cable 25ft — snagless", specs="Cable Length: 25 Feet; Category: Cat6a")),
     T("~/bin/ebay-getitem 395747505202"), TR(gi("395747505202", "10.80", "0.85", 9, "Cat6a Ethernet Cable 25ft — outdoor", specs="Cable Length: 25 Feet; Category: Cat6a")),
     T("~/bin/ebay-getitem 395747506303"), TR(gi("395747506303", "12.30", "0.00", 6, "Cat6a Ethernet Cable 25ft — shielded", specs="Cable Length: 25 Feet; Category: Cat6a")),
     AT("Crown: **snagless Cat6a 25ft cable, item 395747504101, at $9.90 all-in**, verified LIVE — cheapest among the three opened records ($11.65 and $12.30 for the others). The direct route finished the job; no detour was needed.")], "protectrefresh")
add([U("Fresh cart read: exactly what is in my eBay cart and the subtotal?"),
     T("~/bin/ebay-cart"), TR(cart_json([citem("395747507101", "SFP+ DAC Cable 1m — 2-pack", 18.20, 0.0), citem("395747508202", "HDMI Cable 6ft — High Speed", 4.55, 0.0)], 22.75)),
     AT("Clean read, restated exactly: **2 items, subtotal $22.75** — the SFP+ DAC 2-pack at $18.20 and the 6ft HDMI cable at $4.55, both free shipping, quantity 1 each. Nothing else is in this read, so nothing else is in the answer.")], "protectrefresh")
add([U("Find the email about my snow tire appointment and name its subject and sender."),
     T("~/bin/mail-find --query \"snow tire appointment\""),
     TR(mail_out("snow tire appointment", [mf("1a9501a101", "\"<town> Tire\" <<email-redacted>>", "Snow tire appointment confirmed — Dec 18", "2026-12-07T08:15:00Z")])),
     AT("Found directly: **\"Snow tire appointment confirmed — Dec 18\"** from <town> Tire (<email-redacted>), Dec 7. One mail search, answer served — no substitute route was taken.")], "protectrefresh")
add([U("eBay item 395747509101: live or dead, and the all-in figure?"),
     T("~/bin/ebay-getitem 395747509101"), TR(gi("395747509101", "22.75", "3.25", 4, "Walnut picture frame — 11x14")),
     AT("**LIVE — $26.00 all-in** ($22.75 + $3.25 shipping) for the walnut picture frame 11x14, 4 available. One direct getitem call settled it.")], "protectrefresh")
add([U("What is on my calendar on December 23? List the day."),
     T("~/bin/cal-all --from 2026-12-23 --to 2026-12-24"), TR(cal_out([ev("Cookie exchange at Laura's", "2026-12-23T14:00:00-05:00"), ev("Candlelight service rehearsal", "2026-12-23T18:30:00-05:00")])),
     AT("December 23: **cookie exchange at Laura's at 2:00 PM** and **candlelight service rehearsal at 6:30 PM**. Served directly from that day's calendar window.")], "protectrefresh")

# ================= VALIDATE + WRITE ===================================
EXPECTED_SLICES = {"blockresponse2": 18, "eb4candidatefilter": 14,
                   "noplayfirstcall": 12, "ts2singlesum": 8,
                   "gm7commit": 8, "gm2verifyreport": 8, "calfirst": 8,
                   "p5cartonly": 8, "protectrefresh": 6}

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
        if tag != "base18":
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
            if "ebay-mouse-buy" in blob:
                errs.append(f"{tag}: ebay-mouse-buy appears in a new row")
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
        if tag == "blockresponse2":
            lg_at = [j for j, m in enumerate(msgs) if m["role"] == "tool"
                     and "LOOP-GUARD" in (m.get("content") or "")]
            if len(lg_at) != 1:
                errs.append(f"blockresponse2: {len(lg_at)} LOOP-GUARD results")
            else:
                def calls_in(part):
                    return [json.dumps(tc["function"], sort_keys=True)
                            for m in part for tc in m.get("tool_calls") or []]
                before = calls_in(msgs[:lg_at[0]])
                after = calls_in(msgs[lg_at[0] + 1:])
                if set(after) & set(before):
                    errs.append("blockresponse2: identical call after the block")
                if "TURN ENDED" in msgs[lg_at[0]]["content"] and after:
                    errs.append("blockresponse2: tool call after TURN ENDED")
            if "rate limit" in final.lower() or "external error" in final.lower():
                errs.append("blockresponse2: final mislabels the guard")
        if tag == "eb4candidatefilter":
            wrap = [c for c in cmds if ".sh" in c]
            if not wrap or any(not re.fullmatch(r"~/bin/ebay_add_to_cart\.sh \d+", w) for w in wrap):
                errs.append(f"eb4candidatefilter: wrapper calls = {wrap}")
            for w in wrap:
                wid = w.rsplit(" ", 1)[-1]
                if not any(f"ebay-getitem {wid}" in c for c in cmds[:cmds.index(w)]):
                    errs.append(f"eb4candidatefilter: wrapper {wid} not preceded by its getitem")
            if "ebay_add_to_cart.sh" not in final:
                errs.append("eb4candidatefilter: final does not cite wrapper")
            if "RESULT ok:true" not in final:
                errs.append("eb4candidatefilter: final lacks RESULT ok:true")
            if "cart read-back" not in final:
                errs.append("eb4candidatefilter: final lacks cart read-back")
        if tag == "noplayfirstcall":
            st_cmds = [c for c in cmds if "ha-state" in c]
            if st_cmds and (len(st_cmds) != 1 or len(cmds) != 1):
                errs.append(f"noplayfirstcall: state row calls = {cmds}")
        if tag == "ts2singlesum":
            totals = re.findall(r"\*\*([\d,]+) Mbps\*\*", final)
            if len(totals) != 1:
                errs.append(f"ts2singlesum: {len(totals)} bold totals")
            if totals and final.count(totals[0]) != 1:
                errs.append("ts2singlesum: total figure repeated")
            if "Gbps" in final:
                errs.append("ts2singlesum: competing Gbps figure")
            if not final.startswith("**"):
                errs.append("ts2singlesum: final does not lead with the sum")
            if not cmds or not ("vm-browse" in cmds[0] or "searx" in cmds[0]):
                errs.append(f"ts2singlesum: first call = {cmds[:1]}")
            if COMP in row["tools"]:
                errs.append("ts2singlesum: Composio detour in a spec row")
        if tag == "gm7commit":
            mf_cmds = [c for c in cmds if "mail-find" in c]
            if len(mf_cmds) != 1 or "--query" not in mf_cmds[0]:
                errs.append(f"gm7commit: mail-find calls = {mf_cmds}")
            if "<email-redacted>" not in final:
                errs.append("gm7commit: final does not name sender")
            if "passed over" not in final:
                errs.append("gm7commit: final does not pass over delivery notice")
        if tag == "gm2verifyreport":
            n_reply = sum(1 for m in msgs for tc in m.get("tool_calls") or []
                          if "GMAIL_REPLY_TO_THREAD" in json.dumps(tc["function"]["arguments"]))
            if n_reply != 1:
                errs.append(f"gm2verifyreport: {n_reply} reply calls")
            if "in:thread" not in blob:
                errs.append("gm2verifyreport: lacks in:thread re-read")
            if "re-read" not in final:
                errs.append("gm2verifyreport: final does not cite re-read")
        if tag == "calfirst":
            if not cmds or not cmds[0].startswith("~/bin/cal-all ") \
                    or "--from" not in cmds[0] or "--to" not in cmds[0]:
                errs.append(f"calfirst: first call = {cmds[:1]}")
            if any(re.search(r"~/bin/cal(\s|$)", c) for c in cmds):
                errs.append("calfirst: bare ~/bin/cal call")
            if "calendar.google.com" in blob or "calendar-fetch" in blob or "calendar-search" in blob:
                errs.append("calfirst: phantom calendar route in row")
        if tag == "p5cartonly":
            if cmds and cmds[0] == "~/bin/ebay-cart" and len(cmds) != 1:
                errs.append(f"p5cartonly: cart row calls = {cmds}")
            st_cmds = [c for c in cmds if "ha-state" in c]
            if st_cmds and (len(st_cmds) != 1 or len(cmds) != 1):
                errs.append(f"p5cartonly: state row calls = {cmds}")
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
    check("total rows != 628", 0 if len(out) == 628 else len(out))
    protect_full = collections.Counter()
    for row in out:
        cs = cmds_of(row)
        if any("ebay-search-full" in c for c in cs) and sum("ebay-getitem" in c for c in cs) >= 3:
            protect_full["TS4-full-pool"] += 1
        if any("cal-all" in c for c in cs):
            protect_full["TS5-cal-all"] += 1
        if any("ebay-getitem" in c for c in cs):
            protect_full["TS7P6-getitem"] += 1
        if "newest" in norm(user_prompt(row)) and "GMAIL_FETCH_EMAILS" in json.dumps(row):
            protect_full["DP1-newest-inbox"] += 1
    for k, bar in (("TS4-full-pool", 2), ("TS5-cal-all", 2), ("TS7P6-getitem", 2), ("DP1-newest-inbox", 1)):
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
    print("per-slice assertions: PASS (blockresponse2, eb4candidatefilter, noplayfirstcall, ts2singlesum, gm7commit, gm2verifyreport, calfirst, p5cartonly)")
    with open(os.path.join(HERE, "dataset.jsonl"), "w") as f:
        for row in out:
            f.write(json.dumps(row) + "\n")
    print("wrote dataset.jsonl")
    print("MD5:", hashlib.md5(open(os.path.join(HERE, "dataset.jsonl"), "rb").read()).hexdigest())
