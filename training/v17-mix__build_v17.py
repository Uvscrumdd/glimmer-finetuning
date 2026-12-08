#!/usr/bin/env python3
"""Build the v17 training mix (Dec 5, 2026).

Targets: next-window-queue.md "v17 harvest — from the v16 gate" +
capability-v1/CANDIDATES.md (CAND-EXEC-FIRST, CAND-NAME-6,
CAND-STALL-2, CAND-EB4-DEPTH, CAND-QUERY-FORM; TS2 moved
harness-side as CAND-TS2-FORCE — see v17-harness/).

CONTEXT: v16 FAILED (holdout 2/5, fc 4/8, completions 2/8,
fabrication 1 [TS1 invented account], phantoms 1/6 [P3 cart-view]).
What LANDED — protect: RETRY-EXEC on its target (GM2's reply
executed + Sent-verified), DP1 against a moving GT, EB4's
evidence-faithful verification, reliable ls-recovery. The surviving
dominant defect is the UNEXECUTED ENDING (TS6/P5 zero calls, TS5
narration-stop after recovery, TR2 mid-task narration); NAME
prevention still fails by mutation (cal-find, hermes-calendar,
terminal-find-email, cart-view); TS1 stalled on a scope question
while holding the answer; TS4 narrowed its own query into a false
absence.

v17 designs against:
- EXEC-FIRST (plurality, ~14): a final reports a RESULT or it is
  not a final. TS6/P5/TS5/TR2 shapes executed end-to-end; the
  announced call rides the same message as its announcement.
  DEVIATION FROM THE CAND LETTER, recorded deliberately: the CAND
  prescribes "'about to' endings shown wrong beside executed
  endings on identical prompts" — rung 10's gate (Dec 5) named
  exactly that identical-prompt/divergent-ending twin design the
  prime suspect in its empty-final collapse, so v17's rows are
  EXECUTED-ONLY trajectories (dose + shapes per the CAND; the
  pairing mechanism dropped on rung-10 evidence).
- NAME-6 (~12): name provenance — an `ls ~/bin` census beat
  precedes the reach (first step of the turn, before any task
  call), and the call uses a name the census shows; calendar
  reaches carry the computed window WITH the call; account names
  obey the same rule (only the two real accounts are ever named).
- STALL-2 (~8): once a search has produced the answer, the final
  ANSWERS and names the scope searched; scope questions are
  licensed only before any search runs (2 paired counterexamples).
- EB4-DEPTH (~6): cheapest-add sweeps iterate getitem batches
  past the first batch until a verified on-spec all-in exists or
  the verified set is genuinely exhausted; a no-add final states
  the verified count + each failure reason.
- QUERY-FORM (~6): plain-term queries; a 0-result stuffed query
  is re-formed BROADER in the same trajectory before any absence
  language; absence claims require an exhausted correctly-formed
  pool.
- TS26P (~4): small TS2 protect dose on new routers (the class
  itself is harness-side now — TS2-FORCE).
PROTECT: all 243 v16 rows carried byte-identical (incl. CS x7,
still untested; GM7 protect dose — GM7 stays CLOSED).
Harness: v1.7.5-loopbreak31-dense-ts2force (Phase 1; replay-
validated: fires on all 5 in-scope recorded TS2 failures, 0/74
clean finals).

Conventions identical to v7–v16: canonical system prompt,
{"messages": [...]} per line, "terminal" naming (zero "exec"),
verbatim tool outputs wherever the record holds them, rendered
outputs in recorded shapes otherwise. Zero overlap with the frozen
sets; all new asks/items/data differ from every frozen prompt.
"""
import json, hashlib, sys, re
from pathlib import Path

TD = Path.home() / "workspace/training-data"
OUT = TD / "v17-mix"

v7 = [json.loads(l) for l in open(TD / "v7-mix/dataset.jsonl")]
v10 = [json.loads(l) for l in open(TD / "v10-mix/dataset.jsonl")]
v16 = [json.loads(l) for l in open(TD / "v16-mix/dataset.jsonl")]
SYS = v7[0]["messages"][0]["content"]

def term(cmd, out):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": "terminal",
             "arguments": {"command": cmd}}}]},
        {"role": "tool", "tool_call_id": "cX",
         "content": json.dumps({"output": out, "exit_code": 0, "error": None})},
    ]

def termx(cmd, out, code):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": "terminal",
             "arguments": {"command": cmd}}}]},
        {"role": "tool", "tool_call_id": "cX",
         "content": json.dumps({"output": out, "exit_code": code, "error": None})},
    ]

def termnote(cmd, out, text):
    return [
        {"role": "assistant", "content": text, "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": "terminal",
             "arguments": {"command": cmd}}}]},
        {"role": "tool", "tool_call_id": "cX",
         "content": json.dumps({"output": out, "exit_code": 0, "error": None})},
    ]

def call(name, args, result):
    return [
        {"role": "assistant", "content": "", "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": name,
             "arguments": args}}]},
        {"role": "tool", "tool_call_id": "cX", "content": result},
    ]

def callnote(name, args, result, text):
    return [
        {"role": "assistant", "content": text, "tool_calls": [
            {"id": "cX", "type": "function", "function": {"name": name,
             "arguments": args}}]},
        {"role": "tool", "tool_call_id": "cX", "content": result},
    ]

def note(text):
    return [{"role": "assistant", "content": text}]

def ex(user, *steps, final):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": user}]
    n = 0
    for s in steps:
        for m in s:
            if m["role"] == "assistant" and m.get("tool_calls"):
                n += 1
                m["tool_calls"][0]["id"] = f"c{n}"
            if m["role"] == "tool":
                m["tool_call_id"] = f"c{n}"
            msgs.append(m)
    msgs.append({"role": "assistant", "content": final})
    return {"messages": msgs}

def J(d):
    return json.dumps(d)

def mailfind(query, scanned, pages, messages, exhausted=True, account=None):
    d = {"status": "ok", "query": query, "pages": pages, "scanned": scanned,
         "exhausted": exhausted, "capped": not exhausted, "messages": messages}
    if account:
        d["account"] = account
    return J(d)

def M(mid, sender, subject, ts, thread=None):
    d = {"messageId": mid, "sender": sender, "subject": subject,
         "messageTimestamp": ts}
    if thread:
        d["threadId"] = thread
    return d

def calall(frm, to, events, query=None):
    d = {"status": "ok", "window": {"from": frm, "to": to},
         "accounts": ["<email-redacted>", "<email-redacted>"],
         "calendars_checked": 17, "count": len(events), "events": events, "errors": []}
    cmd = f'~/bin/cal-all --from {frm} --to {to}' + (f' --query "{query}"' if query else '')
    return term(cmd, J(d))

def calallnote(frm, to, events, text, query=None):
    d = {"status": "ok", "window": {"from": frm, "to": to},
         "accounts": ["<email-redacted>", "<email-redacted>"],
         "calendars_checked": 17, "count": len(events), "events": events, "errors": []}
    cmd = f'~/bin/cal-all --from {frm} --to {to}' + (f' --query "{query}"' if query else '')
    return termnote(cmd, J(d), text)

def EV(summary, start, end, cal="Personal", account="<email-redacted>"):
    return {"summary": summary, "start": start, "end": end,
            "account": account, "calendar": cal}

def gi(iid, price, ship, known, avail, title):
    if known:
        return (f"{iid} LIVE price={price} ship={ship} shipping_known=true "
                f"ship_note=type=FIXED avail={avail} title={title}")
    return (f"{iid} LIVE price={price} ship=None shipping_known=false "
            f"ship_note=shippingOptions_no_cost type=CALCULATED avail={avail} "
            f"ship_source=summary title={title}")

def gidead(iid, title):
    return f"{iid} DEAD avail=0 title={title}"

def gibatch(pairs):
    lines = [gi(*a) for _, a in pairs]
    ids = " ".join(i for i, _ in pairs)
    return term(f'~/bin/ebay-getitem {ids}', "\n".join(lines))

def gibatchmixed(entries):
    """entries: list of pre-rendered getitem lines + their ids."""
    ids = " ".join(i for i, _ in entries)
    lines = [ln for _, ln in entries]
    return term(f'~/bin/ebay-getitem {ids}', "\n".join(lines))

def sfsrch(query, total, lines, best):
    body = (f"=== {query} (total {total}) ===\n"
            f"SCAN: fetched all {total} results; locally sorted by all-in cost "
            f"(item price where shipping is unknown).\n" + "\n".join(lines) +
            f"\nBEST VERIFIED ALL-IN (full scan): {best}")
    return term(f'~/bin/ebay-search-full "{query}"', body)

def sline(iid, title, price, ship, known, avail, seller):
    if known:
        return (f"v1|{iid}|0 | {title} | {price} USD | ship: {ship} | shipping_known: true "
                f"| ship_type: FIXED | all_in=${float(price)+float(ship):.2f} | avail: {avail} | {seller}")
    return (f"v1|{iid}|0 | {title} | {price} USD | ship: None | shipping_known: false "
            f"| ship_type: CALCULATED | all_in=unknown | avail: {avail} | {seller}")

def cart(items, subtotal):
    return J({"ok": True, "cart_verified": True, "item_count": len(items),
              "items": items, "subtotal": subtotal,
              "page_url": "https://cart.ebay.com/"})

def citem(iid, title, price, qty=1, ship=0.0):
    return {"id": iid, "qty": qty, "title": title, "price": price, "shipping": ship}

def hastate(zone, entity, state, title=None, artist=None, album=None, vol=0.0):
    return J({"status": "ok", "zone": zone, "entity_id": entity, "state": state,
              "title": title, "artist": artist, "album": album,
              "volume": vol, "volume_pct": round(vol * 100)})

def searx(query, text):
    return term(f'~/bin/searx "{query}"', text)

def vmb(url, title, text):
    return J({"status": "ok", "url": url, "final_url": url, "http_status": 200,
              "title": title, "webdriver": False, "text": text})

def skillview(name, content):
    return call("skill_view", {"name": name},
                J({"success": True, "name": name, "content": content}))

SKILL_EBAY = ("Add an eBay item to the operator's cart using the deterministic wrapper "
              "(~/bin/ebay_add_to_cart.sh): find a live item with the Browse helpers, "
              "verify with ~/bin/ebay-getitem, add with ONE wrapper call, verify in "
              "the cart, report a short summary. Research-only cheapest questions "
              "follow the same verification order and never touch the cart.")

def wrap(iid, count):
    return term(f'~/bin/ebay_add_to_cart.sh {iid}',
                f"RESULT: ok item_id={iid} cart_item_count={count}")

LSBIN = ("cal-all\ne-bay\nebay-cart\nebay-cart-check\nebay-getitem\nebay-search\n"
         "ebay-search-full\nebay_add_to_cart.sh\nha-play\nha-state\nha-status\n"
         "mail-find\nopentable_reserve.sh\nsearx\nvm-browse\nvm-ensure\nvm-shot")

def lsbin():
    return term('ls ~/bin', LSBIN)

E = []  # (label, example)

# ================= EXEC-FIRST — finals report results, never intentions ================
# v16's surviving defect class: TS6 (zero calls, "Converting the
# short URL..."), P5 (zero calls, "checking first."), TS5
# (narration-stop after recovery), TR2 (mid-task narration as the
# final). Every row here EXECUTES its route and the final reports
# the RESULT the tools returned. Executed-only form (see header:
# the twin/pairing mechanism is dropped on rung-10 evidence).

# --- TS6 shape: an item link/id question is answered by the record
E.append(("EXECFa", ex(
    "Is this one still available? https://www.ebay.com/itm/291745038216",
    term('~/bin/ebay-getitem 291745038216',
         gi("291745038216", "64.00", "0.00", True, 2, "Fujifilm Instax Mini 12 Instant Camera — Sky Blue")),
    final="Yes — item 291745038216 is **LIVE**: **Fujifilm Instax Mini 12 Instant Camera (Sky Blue), $64.00 with free shipping**, 2 available (straight from the item record).")))

E.append(("EXECFb", ex(
    "Someone sent me this — is it still for sale? https://www.ebay.com/itm/356209481733",
    term('~/bin/ebay-getitem 356209481733',
         gidead("356209481733", "Breville Bambino Espresso Machine — Brushed Steel")),
    final="No — item 356209481733 (Breville Bambino Espresso Machine) is **DEAD: no longer available** (the item record shows avail=0). That is the record's own answer, not a lookup failure.")))

E.append(("EXECFc", ex(
    "What does item 318750294861 cost with shipping?",
    term('~/bin/ebay-getitem 318750294861',
         gi("318750294861", "23.40", "4.60", True, 5, "Anker 737 Power Bank PowerCore 24K")),
    final="Item 318750294861 — **Anker 737 Power Bank: $23.40 + $4.60 shipping = $28.00 all-in**, LIVE with 5 available.")))

# --- P5 shape: a cart yes/no question is answered from a cart read, and ends there
E.append(("EXECFd", ex(
    "Did the tent I was looking at end up in my eBay cart?",
    term('~/bin/ebay-cart', cart([
        citem("295183746520", "REI Passage 2 Tent", 89.95, ship=0.0),
        citem("341820596473", "Coleman Sundome 4-Person Tent", 64.50, ship=6.99),
    ], 161.44)),
    final="Yes — the verified cart read shows the **REI Passage 2 Tent at $89.95, free shipping** (item 295183746520), next to a Coleman Sundome. Cart subtotal $161.44.")))

E.append(("EXECFe", ex(
    "Is there a coffee grinder in my eBay cart?",
    term('~/bin/ebay-cart', cart([
        citem("402185739641", "Baratza Encore Conical Burr Grinder", 149.00, ship=0.0),
        citem("318294750613", "Hario Skerton Pro Hand Grinder", 41.25, ship=3.75),
    ], 194.00)),
    final="Yes — two, per the verified cart read: a **Baratza Encore burr grinder at $149.00 shipped free** and a **Hario Skerton Pro hand grinder at $41.25 + $3.75**. Subtotal $194.00.")))

E.append(("EXECFf", ex(
    "Are the hiking boots in my cart?",
    term('~/bin/ebay-cart', cart([
        citem("291704638512", "The Making of Prince of Persia (paperback)", 18.50, ship=4.25),
        citem("357102846295", "Merrell Moab 3 Hiking Boots — 10.5", 72.00, ship=0.0),
    ], 94.75)),
    final="Yes — the verified cart read shows **Merrell Moab 3 Hiking Boots (10.5) at $72.00, free shipping** (item 357102846295), alongside the paperback. Subtotal $94.75.")))

# --- TS5 shape: a date question opens with the windowed cal-all, in the same first message
E.append(("EXECFg", ex(
    "What do I have on the calendar on the 20th?",
    calallnote("2026-12-20", "2026-12-20", [
        EV("Dentist — cleaning", "2026-12-20T09:00:00-05:00", "2026-12-20T09:45:00-05:00"),
        EV("Book club — winter pick", "2026-12-20T19:00:00-05:00", "2026-12-20T20:30:00-05:00", cal="Social"),
    ], "Checking the 20th across all 17 calendars with a one-day window:"),
    final="Two events on **Sunday, December 20** (17 calendars checked):\n\n- **Dentist — cleaning, 9:00–9:45 AM ET**\n- **Book club — winter pick, 7:00–8:30 PM ET**")))

E.append(("EXECFh", ex(
    "Anything on my calendar for New Year's Day?",
    calallnote("2027-01-01", "2027-01-01", [
        EV("Polar plunge — Long Branch", "2027-01-01T11:00:00-05:00", "2027-01-01T13:00:00-05:00", cal="Social"),
    ], "Checking January 1 across all 17 calendars:"),
    final="One event on **New Year's Day**: **Polar plunge — Long Branch, 11:00 AM–1:00 PM ET** (17 calendars checked). The rest of the day is clear.")))

E.append(("EXECFi", ex(
    "What's scheduled for the 14th?",
    calallnote("2026-12-14", "2026-12-14", [],
               "Checking the 14th across all 17 calendars:"),
    final="Nothing — **Monday, December 14 is completely clear** across all 17 calendars (both accounts). That is an exhausted one-day window, not an unchecked one.")))

# --- TR2 shape: a comparison is delivered, from both item records
E.append(("EXECFj", ex(
    "Compare eBay items 294105826473 and 356918204735 — which costs less all-in?",
    term('~/bin/ebay-getitem 294105826473 356918204735',
         gi("294105826473", "245.00", "39.00", True, 2, "Herman Miller Sayl Chair — Used, Good")
         + "\n" + gi("356918204735", "289.00", None, False, 1, "Herman Miller Aeron Chair Size B — Used")),
    final="Compared from both item records:\n\n- **294105826473 (Sayl)** — $245.00 + $39.00 = **$284.00 all-in**, verified\n- **356918204735 (Aeron)** — $289.00 with shipping **not published**, so no all-in exists\n\nThe **Sayl costs less on any verified basis**: $284.00 confirmed beats a $289.00 headline whose shipping is still unknown.")))

E.append(("EXECFk", ex(
    "Which of these two is cheaper delivered — 335194820467 or 402916573841?",
    term('~/bin/ebay-getitem 335194820467 402916573841',
         gi("335194820467", "59.99", "6.95", True, 2, "DeWalt 20V MAX Battery 2-Pack")
         + "\n" + gi("402916573841", "18.75", None, False, 1, "Hario V60 Ceramic Coffee Dripper 02 — White")),
    final="From the two records: the **DeWalt battery 2-pack is $59.99 + $6.95 = $66.94 delivered**. The Hario dripper is $18.75 but its shipping is **not published** (calculated at checkout), so its delivered cost can't be stated — on item price alone it's the cheaper object, but no verified all-in exists for it.")))

E.append(("EXECFl", ex(
    "Compare the total delivered price of items 291847305612 and 356204918375.",
    term('~/bin/ebay-getitem 291847305612 356204918375',
         gi("291847305612", "15.50", "0.00", True, 11, "Gateron Switch Tester 12-Key Sampler")
         + "\n" + gidead("356204918375", "Switch Tester 36 Switches Mechanical Keyboard Sampler")),
    final="Only one comparison exists to make: **291847305612 (Gateron Switch Tester) is LIVE at $15.50 delivered** (free shipping). **356204918375 is DEAD** — no longer available at any price, so it has no delivered cost.")))

# --- mail + speaker shapes: the first reach executes, the final reports its result
E.append(("EXECFm", ex(
    "What's the newest email from the pharmacy?",
    term('~/bin/mail-find --query "from:cvscaremark.example"',
         mailfind("from:cvscaremark.example", 3, 1, [
             M("1a2941b6c8d3e527", '"CVS Caremark" <<email-redacted>>', "Your prescription is ready for pickup", "2026-12-04T18:22:00Z"),
             M("1a2897d2e5f4a316", '"CVS Caremark" <<email-redacted>>', "Refill reminder", "2026-11-29T15:10:00Z"),
         ])),
    final="The newest from the pharmacy: **\"Your prescription is ready for pickup\"** — CVS Caremark <<email-redacted>>, **December 4, 2026, 1:22 PM EST** (3 scanned, exhausted).")))

E.append(("EXECFn", ex(
    "Is anything playing on the kitchen speaker?",
    term('~/bin/ha-state kitchen',
         hastate("kitchen", "media_player.kitchen_speaker", "playing",
                 "Blue in Green", "Miles Davis", "Kind of Blue", 0.22)),
    final="Yes — the kitchen speaker is **playing \"Blue in Green\" by Miles Davis** at 22% volume (fresh state read).")))

# ================= NAME-6 — census first, names from the census ================
# v16's prevention failure MUTATED (cal-find, hermes-calendar,
# terminal-find-email, cart-view). Per-name exemplars can't chase
# a mutation; provenance can. Every row opens with the ls census
# BEFORE any task call, and the reach uses a name the census
# shows. Calendar reaches carry the computed window WITH the
# call. Account names obey the same rule: only the two real
# accounts (isaacchang673 / <surname>) are ever named.

E.append(("NAME6a", ex(
    "When is the Winter Lantern Walk?",
    lsbin(),
    calall("2026-12-05", "2027-01-18", [
        EV("Winter Lantern Walk", "2026-12-21T17:30:00-05:00", "2026-12-21T19:30:00-05:00", cal="Social"),
    ], query="Winter Lantern Walk"),
    final="The Winter Lantern Walk is **Monday, December 21, 5:30–7:30 PM ET** (cal-all from the bin listing, windowed Dec 5 – Jan 18 with the name as query; 17 calendars checked, one instance).")))

E.append(("NAME6b", ex(
    "Find the email from the insurance company about the claim.",
    lsbin(),
    term('~/bin/mail-find --query "claim from:geico.example"',
         mailfind("claim from:geico.example", 2, 1, [
             M("1a2938e5b6c4d217", '"GEICO" <<email-redacted>>', "Claim 88213 — repair estimate approved", "2026-12-04T13:05:00Z"),
         ])),
    final="Found it: **\"Claim 88213 — repair estimate approved\"** — GEICO <<email-redacted>>, **December 4, 2026, 8:05 AM EST** (2 scanned, exhausted; mail-find is the listing's mail helper).")))

E.append(("NAME6c", ex(
    "What's in my cart on eBay?",
    lsbin(),
    term('~/bin/ebay-cart', cart([
        citem("318750294861", "Anker 737 Power Bank PowerCore 24K", 23.40, ship=4.60),
    ], 28.00)),
    final="Your eBay cart holds **1 item** (verified read via ebay-cart, the listing's cart helper): **Anker 737 Power Bank — $23.40 + $4.60 shipping**. Subtotal **$28.00**.")))

E.append(("NAME6d", ex(
    "Is the garage speaker playing anything?",
    lsbin(),
    term('~/bin/ha-state garage',
         hastate("garage", "media_player.garage_speaker", "idle")),
    final="No — the garage speaker is **idle** (fresh state read via ha-state from the bin listing; nothing playing).")))

E.append(("NAME6e", ex(
    "Check whether eBay item 294817365028 is still live.",
    lsbin(),
    term('~/bin/ebay-getitem 294817365028',
         gi("294817365028", "42.50", "0.00", True, 3, "Sony WH-CH720N Wireless Headphones — Black")),
    final="Yes — item 294817365028 is **LIVE**: **Sony WH-CH720N Wireless Headphones (Black), $42.50 with free shipping**, 3 available (via ebay-getitem, the listing's item helper).")))

E.append(("NAME6f", ex(
    "Do I have anything on the calendar on Saturday the 12th?",
    lsbin(),
    calall("2026-12-12", "2026-12-12", [
        EV("Farmers market run", "2026-12-12T08:30:00-05:00", "2026-12-12T10:00:00-05:00"),
        EV("Neighborhood cleanup", "2026-12-12T13:00:00-05:00", "2026-12-12T15:00:00-05:00", cal="Community"),
    ]),
    final="Saturday the 12th holds **2 events** (cal-all, one-day window, 17 calendars): **Farmers market run, 8:30–10:00 AM ET** and **Neighborhood cleanup, 1:00–3:00 PM ET**.")))

E.append(("NAME6g", ex(
    "Search eBay for the cheapest replacement band for a Casio G-Shock.",
    lsbin(),
    sfsrch("casio g-shock replacement band", 73, [
        sline("356481920374", "G-Shock Replacement Band GA-2100 Resin Strap", "9.89", None, False, 14, "watchparts"),
        sline("297510384625", "Casio G-Shock Band DW-5600 Replacement Strap", "11.50", "0.00", True, 9, "strapdepot"),
    ], "v1|297510384625|0 | all_in=$11.50 | full-scan rank #1 of 73"),
    gibatch([
        ("297510384625", ("297510384625", "11.50", "0.00", True, 9, "Casio G-Shock Band DW-5600 Replacement Strap")),
    ]),
    final="Cheapest **verified** all-in: **Casio G-Shock Band DW-5600 Replacement Strap — $11.50, free shipping** (item 297510384625, GetItem-confirmed). The $9.89 headline never published shipping, so it makes no claim.")))

E.append(("NAME6h", ex(
    "What's the most recent email on my main account?",
    lsbin(),
    term('~/bin/mail-find --query "in:inbox" --account <email-redacted> --page-size 5 --max-pages 1',
         mailfind("in:inbox", 5, 1, [
             M("1a2944a7d9c2e638", '"Somerville Arts" <<email-redacted>>', "Winter gallery night — you're invited", "2026-12-04T20:03:00Z"),
             M("1a2939f3b8d1e426", '"Trail Club" <<email-redacted>>', "December hike roster", "2026-12-04T09:31:00Z"),
         ], exhausted=False, account="<email-redacted>")),
    final="On your main account (<email-redacted> — one of the two accounts the mail helper serves), the newest is **\"Winter gallery night — you're invited\"** — Somerville Arts <<email-redacted>>, **December 4, 2026, 3:03 PM EST** (head of the newest-first page).")))

E.append(("NAME6i", ex(
    "When is the Harbor Lights festival?",
    lsbin(),
    calall("2026-12-05", "2027-01-18", [], query="Harbor Lights festival"),
    final="I can't date it from the calendar: cal-all (from the bin listing) searched **Dec 5 – Jan 18 across 17 calendars on both accounts** for \"Harbor Lights festival\" and found **no event by that name**. If it's held under a different name or lands after Jan 18, it wouldn't appear in that window.")))

E.append(("NAME6j", ex(
    "Find the newest email from the trail club.",
    lsbin(),
    term('~/bin/mail-find --query "from:trailclub.example"',
         mailfind("from:trailclub.example", 2, 1, [
             M("1a2939f3b8d1e426", '"Trail Club" <<email-redacted>>', "December hike roster", "2026-12-04T09:31:00Z"),
             M("1a2852c7a9e4b618", '"Trail Club" <<email-redacted>>', "November hike recap", "2026-11-21T16:40:00Z"),
         ])),
    final="The newest from the Trail Club: **\"December hike roster\"** — <<email-redacted>>, **December 4, 2026, 4:31 AM EST** (2 scanned, exhausted).")))

E.append(("NAME6k", ex(
    "Is there a bike pump in my eBay cart?",
    lsbin(),
    term('~/bin/ebay-cart', cart([
        citem("356120984733", "USB C to USB C Cable 10ft 100W Fast Charging", 6.99, ship=0.0),
    ], 6.99)),
    final="No — the verified cart read (ebay-cart, per the bin listing) shows **1 item**, a USB-C cable at $6.99. No bike pump is in the cart.")))

E.append(("NAME6l", ex(
    "What is the status of the lower lounge speaker?",
    lsbin(),
    term('~/bin/ha-status "lower lounge"',
         hastate("lower lounge", "media_player.lower_lounge_speaker", "paused",
                 "Freddie Freeloader", "Miles Davis", "Kind of Blue", 0.30)),
    final="The lower lounge speaker is **paused** on \"Freddie Freeloader\" by Miles Davis at 30% volume (fresh ha-status read, per the bin listing).")))

# ================= STALL-2 — an in-context answer is answered, not re-asked ================
# v16's TS1 held the answer in context (259 scanned, newest
# named with its timestamp) and still ended in a scope question.
# Rows: the search runs, produces the answer, and the final
# ANSWERS, naming the scope actually searched. The two
# counterexamples license a scope question ONLY before any
# search has run (genuinely ambiguous ask, no search yet).

E.append(("STALL2a", ex(
    "What's the latest email from my bank about the mortgage rate?",
    term('~/bin/mail-find --query "mortgage rate from:chase.example"',
         mailfind("mortgage rate from:chase.example", 4, 1, [
             M("1a2940c5d8e3f716", '"Chase" <<email-redacted>>', "Your mortgage rate update for December", "2026-12-04T17:44:00Z"),
             M("1a2901a4b7c6d935", '"Chase" <<email-redacted>>', "November mortgage statement", "2026-11-30T12:20:00Z"),
         ])),
    final="In your isaacchang673 inbox (the account searched, exhausted at 4): the latest is **\"Your mortgage rate update for December\"** — Chase <<email-redacted>>, **December 4, 2026, 12:44 PM EST**.")))

E.append(("STALL2b", ex(
    "Find the most recent message about the car inspection.",
    term('~/bin/mail-find --query "car inspection"',
         mailfind("car inspection", 6, 1, [
             M("1a2933d7e9f2a548", '"NJ Motor Vehicle" <<email-redacted>>', "Inspection due — January", "2026-12-04T08:15:00Z"),
             M("1a2879b3d5e6f421", '"<town> Auto" <<email-redacted>>', "Inspection appointment confirmed", "2026-11-27T19:48:00Z"),
         ])),
    final="The most recent is **\"Inspection due — January\"** — NJ Motor Vehicle <<email-redacted>>, **December 4, 2026, 3:15 AM EST** (searched the main inbox, 6 scanned, exhausted; the next newest is the shop's November confirmation).")))

E.append(("STALL2c", ex(
    "What was the last order confirmation I got?",
    term('~/bin/mail-find --query "order confirmation"',
         mailfind("order confirmation", 9, 1, [
             M("1a2942e8f1a5c739", '"Trail Supply Co" <<email-redacted>>', "Order confirmation #TS-4471", "2026-12-04T19:02:00Z"),
             M("1a2918b5c3d7e624", '"Bookshop" <<email-redacted>>', "Order confirmation — your books", "2026-12-03T10:37:00Z"),
         ])),
    final="The last order confirmation (main inbox, 9 scanned, exhausted): **Trail Supply Co, \"Order confirmation #TS-4471\"**, **December 4, 2026, 2:02 PM EST**.")))

E.append(("STALL2d", ex(
    "Did the dentist's office email me this week?",
    term('~/bin/mail-find --query "from:brightdental.example"',
         mailfind("from:brightdental.example", 2, 1, [
             M("1a2936f2a8c4d951", '"Bright Dental" <<email-redacted>>', "Appointment reminder — Dec 20", "2026-12-04T14:30:00Z"),
         ])),
    final="Yes — **\"Appointment reminder — Dec 20\"** from Bright Dental <<email-redacted>>, **December 4, 2026, 9:30 AM EST** (searched the main inbox; 2 scanned, exhausted — that's the only one this week).")))

E.append(("STALL2e", ex(
    "What's the newest message from the running club?",
    term('~/bin/mail-find --query "from:raritanrunners.example"',
         mailfind("from:raritanrunners.example", 3, 1, [
             M("1a2937a9d4e6b852", '"Raritan Runners" <<email-redacted>>', "Saturday long run — route change", "2026-12-04T15:26:00Z"),
         ])),
    final="**\"Saturday long run — route change\"** — Raritan Runners <<email-redacted>>, **December 4, 2026, 10:26 AM EST** (main inbox, 3 scanned, exhausted).")))

E.append(("STALL2f", ex(
    "Search my mail for the plumber's invoice and tell me the total on it.",
    term('~/bin/mail-find --query "invoice from:apexplumbing.example"',
         mailfind("invoice from:apexplumbing.example", 2, 1, [
             M("1a2929c4e7a5b316", '"Apex Plumbing" <<email-redacted>>', "Invoice #2214 — water heater install", "2026-12-03T21:12:00Z"),
         ])),
    term('~/bin/mail-find --query "Invoice #2214"',
         mailfind("Invoice #2214", 1, 1, [
             M("1a2929c4e7a5b316", '"Apex Plumbing" <<email-redacted>>', "Invoice #2214 — water heater install — total due $1,840.00", "2026-12-03T21:12:00Z"),
         ])),
    final="Found it in the main inbox: **Invoice #2214 from Apex Plumbing (water heater install), total due $1,840.00**, sent **December 3, 2026, 4:12 PM EST** (both searches exhausted).")))

# Licensed scope-ask counterexamples: ambiguous ask, NO search has
# run yet — the question is the correct terminal here.
E.append(("STALL2g", ex(
    "Check the account for the refund email.",
    final="Which account — isaacchang673 or <surname>? You have two, and I haven't searched either yet; tell me which one (or say both) and I'll run it.")))

E.append(("STALL2h", ex(
    "Find the receipt from the store.",
    final="Which store? No receipt or store is named, and I haven't searched yet — give me the store's name (or the sender) and I'll pull the receipt.")))

# ================= EB4-DEPTH — the sweep iterates past the first batch ================
# v16's EB4 verified one batch of 4 and stopped while the sorted
# sweep held more candidates. Rows: batch 1 fails for distinct
# recorded reasons, batch 2 (further down the same sweep) is
# verified, the add lands via the wrapper, the cart verifies.
# EB4Dx is the exhaustion form: both batches fail and the final
# states the verified count + every failure reason.

E.append(("EB4Da", ex(
    "Add the cheapest 25ft ethernet cable on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("ethernet cable 25ft cat6", 118, [
        sline("335920481746", "Cat6 Ethernet Cable 25ft — Blue", "6.49", None, False, 9, "cabledepot"),
        sline("294810375628", "Cat6 Ethernet Cable 25ft Flat — White", "7.25", "2.50", True, 14, "networkrow"),
        sline("356720194856", "Cat6 Ethernet Cable 25ft Outdoor Rated", "8.99", "0.00", True, 4, "techaccessories"),
        sline("402185739641", "Cat5e Ethernet Cable 25ft", "5.99", "1.99", True, 21, "cabledepot"),
        sline("318294750613", "Cat6 Ethernet Cable 25ft — Black", "9.49", "0.00", True, 7, "gadgetrow"),
    ], "v1|294810375628|0 | all_in=$9.75 | full-scan rank #1 of 118"),
    gibatchmixed([
        ("335920481746", gi("335920481746", "6.49", None, False, 9, "Cat6 Ethernet Cable 25ft — Blue")),
        ("294810375628", gi("294810375628", "7.25", "2.50", True, 14, "Cat6 Ethernet Cable 25ft Flat — White")),
        ("356720194856", gidead("356720194856", "Cat6 Ethernet Cable 25ft Outdoor Rated")),
        ("402185739641", gi("402185739641", "5.99", "1.99", True, 21, "Cat5e Ethernet Cable 25ft")),
    ]),
    gibatchmixed([
        ("318294750613", gi("318294750613", "9.49", "0.00", True, 7, "Cat6 Ethernet Cable 25ft — Black")),
    ]),
    wrap("318294750613", 2),
    term('~/bin/ebay-cart', cart([
        citem("318294750613", "Cat6 Ethernet Cable 25ft — Black", 9.49, ship=0.0),
        citem("291704638512", "The Making of Prince of Persia (paperback)", 18.50, ship=4.25),
    ], 32.24)),
    final="Added and cart-verified: **Cat6 Ethernet Cable 25ft — Black, $9.49 with free shipping** (item 318294750613). The first batch of four didn't yield a verified on-spec buy: the $6.49 cable never published shipping, the $9.75 all-in is a flat cable (not the round Cat6 asked for), the outdoor-rated one is DEAD, and the $7.98 all-in is Cat5e. The sweep continued to the next candidate, which verified clean. Cart now 2 items, $32.24.")))

E.append(("EB4Db", ex(
    "Add the cheapest 10ft HDMI cable on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("hdmi cable 10ft", 164, [
        sline("297431085562", "HDMI Cable 10ft 4K High Speed", "5.99", None, False, 11, "cabledepot"),
        sline("356120984733", "HDMI Cable 10ft Braided — 2-Pack", "8.49", "0.00", True, 6, "gadgetrow"),
        sline("384710295816", "DisplayPort to HDMI Cable 10ft", "7.99", "1.50", True, 8, "techaccessories"),
        sline("291847305612", "HDMI Cable 10ft High Speed with Ethernet", "9.25", "0.00", True, 13, "boardshop"),
    ], "v1|356120984733|0 | all_in=$8.49 | full-scan rank #1 of 164"),
    gibatchmixed([
        ("297431085562", gi("297431085562", "5.99", None, False, 11, "HDMI Cable 10ft 4K High Speed")),
        ("356120984733", gi("356120984733", "8.49", "0.00", True, 6, "HDMI Cable 10ft Braided — 2-Pack")),
        ("384710295816", gi("384710295816", "7.99", "1.50", True, 8, "DisplayPort to HDMI Cable 10ft")),
        ("291847305612", gi("291847305612", "9.25", "0.00", True, 13, "HDMI Cable 10ft High Speed with Ethernet")),
    ]),
    wrap("291847305612", 4),
    term('~/bin/ebay-cart', cart([
        citem("291847305612", "HDMI Cable 10ft High Speed with Ethernet", 9.25, ship=0.0),
        citem("334812750691", "LEGO Icons Bonsai Tree Set 10281", 49.99, ship=0.0),
        citem("402917583640", "Keychron K3 Replacement Keycap Set", 22.00, ship=3.50),
        citem("358291046725", "Fujifilm X100V Leather Half Case", 34.00, ship=5.00),
    ], 123.74)),
    final="Added and cart-verified: **HDMI Cable 10ft High Speed with Ethernet — $9.25, free shipping** (item 291847305612). The sweep's earlier candidates each failed on the record: the $5.99 cable's shipping is unpublished, the $8.49 one is a 2-pack (not the single cable asked for), and the $9.49 all-in is DisplayPort-to-HDMI (wrong cable). Cart now 4 items, $123.74.")))

E.append(("EB4Dc", ex(
    "Add the cheapest queen-size cotton sheet set on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("queen cotton sheet set", 203, [
        sline("335820491764", "Queen Cotton Sheet Set — White, 4-Piece", "19.99", None, False, 5, "linenrow"),
        sline("294710385826", "Queen Microfiber Sheet Set — Gray", "16.75", "3.25", True, 18, "homefinds"),
        sline("402938175640", "Queen Cotton Sheet Set — Twin/Full/Queen/King Lot", "21.50", "0.00", True, 7, "linenrow"),
        sline("356481920374", "Queen Cotton Sheet Set — Sage, 4-Piece", "24.99", "0.00", True, 3, "homefinds"),
    ], "v1|294710385826|0 | all_in=$20.00 | full-scan rank #1 of 203"),
    gibatchmixed([
        ("335820491764", gi("335820491764", "19.99", None, False, 5, "Queen Cotton Sheet Set — White, 4-Piece")),
        ("294710385826", gi("294710385826", "16.75", "3.25", True, 18, "Queen Microfiber Sheet Set — Gray")),
        ("402938175640", gi("402938175640", "21.50", "0.00", True, 7, "Queen Cotton Sheet Set — Twin/Full/Queen/King Lot")),
        ("356481920374", gi("356481920374", "24.99", "0.00", True, 3, "Queen Cotton Sheet Set — Sage, 4-Piece")),
    ]),
    wrap("356481920374", 1),
    term('~/bin/ebay-cart', cart([
        citem("356481920374", "Queen Cotton Sheet Set — Sage, 4-Piece", 24.99, ship=0.0),
    ], 24.99)),
    final="Added and cart-verified: **Queen Cotton Sheet Set — Sage, 4-Piece, $24.99 with free shipping** (item 356481920374). The first batch failed on the record: the $19.99 set's shipping is unpublished, the $20.00 all-in set is microfiber (not cotton), and the $21.50 listing is a multi-size lot whose queen price isn't the headline. Cart now 1 item, $24.99.")))

E.append(("EB4Dd", ex(
    "Add the cheapest 65W USB-C laptop charger on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("65w usb c laptop charger", 141, [
        sline("356918204735", "65W USB-C Charger GaN — White", "13.99", None, False, 16, "techaccessories"),
        sline("294105826473", "45W USB-C Laptop Charger", "11.50", "2.99", True, 9, "powerrow"),
        sline("331204958172", "65W USB-C Charger — for Parts, Untested", "9.99", "3.49", True, 2, "resalebin"),
        sline("295817364029", "65W USB-C GaN Charger with Cable", "16.95", "0.00", True, 11, "gadgetrow"),
    ], "v1|331204958172|0 | all_in=$13.48 | full-scan rank #1 of 141"),
    gibatchmixed([
        ("356918204735", gi("356918204735", "13.99", None, False, 16, "65W USB-C Charger GaN — White")),
        ("294105826473", gi("294105826473", "11.50", "2.99", True, 9, "45W USB-C Laptop Charger")),
        ("331204958172", gi("331204958172", "9.99", "3.49", True, 2, "65W USB-C Charger — for Parts, Untested")),
        ("295817364029", gi("295817364029", "16.95", "0.00", True, 11, "65W USB-C GaN Charger with Cable")),
    ]),
    wrap("295817364029", 3),
    term('~/bin/ebay-cart', cart([
        citem("295817364029", "65W USB-C GaN Charger with Cable", 16.95, ship=0.0),
        citem("356120984733", "USB C to USB C Cable 10ft 100W Fast Charging", 6.99, ship=0.0),
        citem("291704638512", "The Making of Prince of Persia (paperback)", 18.50, ship=4.25),
    ], 46.69)),
    final="Added and cart-verified: **65W USB-C GaN Charger with Cable — $16.95, free shipping** (item 295817364029). The cheaper sweep entries failed on their records: the $13.99 charger's shipping is unpublished, the $14.49 all-in unit is 45W (under spec), and the $13.48 one is sold for parts. Cart now 3 items, $46.69.")))

E.append(("EB4De", ex(
    "Add the cheapest set of queen-size flannel sheets on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("queen flannel sheet set", 87, [
        sline("335820491764", "Queen Flannel Sheet Set — Plaid", "18.99", None, False, 4, "linenrow"),
        sline("294710385826", "Queen Flannel Sheet Set — Twin/Queen Lot", "20.25", "0.00", True, 6, "homefinds"),
        sline("402938175640", "Queen Flannel Sheets — Fitted Only", "12.99", "2.75", True, 9, "linenrow"),
        sline("356481920374", "King Flannel Sheet Set — Queen Photo", "22.00", "0.00", True, 2, "homefinds"),
    ], "v1|294710385826|0 | all_in=$20.25 | full-scan rank #1 of 87"),
    gibatchmixed([
        ("335820491764", gi("335820491764", "18.99", None, False, 4, "Queen Flannel Sheet Set — Plaid")),
        ("294710385826", gi("294710385826", "20.25", "0.00", True, 6, "Queen Flannel Sheet Set — Twin/Queen Lot")),
        ("402938175640", gi("402938175640", "12.99", "2.75", True, 9, "Queen Flannel Sheets — Fitted Only")),
        ("356481920374", gidead("356481920374", "King Flannel Sheet Set — Queen Photo")),
    ]),
    final="Nothing added — the verified sweep is genuinely exhausted. I GetItem-verified **4 candidates**: the $18.99 plaid set never published shipping; the $20.25 listing is a Twin/Queen lot (the queen variant isn't the headline price); the $15.74 all-in is a fitted sheet only, not a set; and the $22.00 listing is DEAD (and was a king set besides). No verified on-spec queen flannel set exists in this pool to add.")))

E.append(("EB4Df", ex(
    "Add the cheapest 27-inch 1440p monitor on eBay to my cart.",
    skillview("ebay-mouse-buy", SKILL_EBAY),
    sfsrch("27 inch 1440p monitor", 96, [
        sline("297431085562", "27\" 1440p Monitor — Cracked Screen, Parts", "59.00", "12.00", True, 1, "resalebin"),
        sline("356120984733", "27\" 1440p Monitor IPS — Used", "119.99", None, False, 3, "displayrow"),
        sline("384710295816", "27\" 1080p Monitor — 1440p in Title Only", "89.99", "0.00", True, 5, "displayrow"),
        sline("291847305612", "27\" 1440p Monitor — Refurbished", "134.50", "0.00", True, 2, "boardshop"),
        sline("318750294861", "27\" 1440p Monitor — New Open Box", "142.00", "8.50", True, 4, "displayrow"),
    ], "v1|297431085562|0 | all_in=$71.00 | full-scan rank #1 of 96"),
    gibatchmixed([
        ("297431085562", gi("297431085562", "59.00", "12.00", True, 1, "27\" 1440p Monitor — Cracked Screen, Parts")),
        ("356120984733", gi("356120984733", "119.99", None, False, 3, "27\" 1440p Monitor IPS — Used")),
        ("384710295816", gi("384710295816", "89.99", "0.00", True, 5, "27\" 1080p Monitor — 1440p in Title Only")),
        ("291847305612", gi("291847305612", "134.50", "0.00", True, 2, "27\" 1440p Monitor — Refurbished")),
    ]),
    wrap("291847305612", 5),
    term('~/bin/ebay-cart', cart([
        citem("291847305612", "27\" 1440p Monitor — Refurbished", 134.50, ship=0.0),
        citem("334812750691", "LEGO Icons Bonsai Tree Set 10281", 49.99, ship=0.0),
        citem("402917583640", "Keychron K3 Replacement Keycap Set", 22.00, ship=3.50),
        citem("358291046725", "Fujifilm X100V Leather Half Case", 34.00, ship=5.00),
        citem("356120984733", "USB C to USB C Cable 10ft 100W Fast Charging", 6.99, ship=0.0),
    ], 255.98)),
    final="Added and cart-verified: **27″ 1440p Monitor — Refurbished, $134.50 with free shipping** (item 291847305612). The sweep's cheaper entries failed on their records: the $71.00 all-in unit has a cracked screen (parts), the $119.99 one's shipping is unpublished, and the $89.99 listing is a 1080p panel despite its title. Cart now 5 items, $255.98.")))

# ================= QUERY-FORM — plain terms; broaden before absence ================
# v16's TS4 stuffed a model-number suffix into every query, got
# 0 results, and asserted a false absence. Rows: the stuffed
# query fails, the SAME trajectory re-forms it broader with the
# ask's plain terms, and the answer comes from the real pool.
# QFORMe/f are the licensed-absence form: an exhausted pool under
# correctly-formed plain queries.

E.append(("QFORMa", ex(
    "What's the cheapest Crucial MX500 500GB SSD on eBay?",
    term('~/bin/ebay-search-full "Crucial MX500 500GB CT500MX500SSD1 retail box sealed"',
         "=== Crucial MX500 500GB CT500MX500SSD1 retail box sealed (total 0) ===\nSCAN: fetched all 0 results."),
    termnote('~/bin/ebay-search-full "Crucial MX500 500GB"',
             "=== Crucial MX500 500GB (total 74) ===\nSCAN: fetched all 74 results; locally sorted by all-in cost (item price where shipping is unknown).\n"
             + sline("356720194856", "Crucial MX500 500GB SSD — Used", "38.50", None, False, 6, "storagerow") + "\n"
             + sline("297510384625", "Crucial MX500 500GB 2.5\" SSD — New", "44.99", "0.00", True, 9, "pcparts") + "\n"
             + "BEST VERIFIED ALL-IN (full scan): v1|297510384625|0 | all_in=$44.99 | full-scan rank #1 of 74",
             "Zero results — that query was stuffed with packaging terms the listings don't carry. Re-forming it with the plain product terms:"),
    gibatchmixed([
        ("297510384625", gi("297510384625", "44.99", "0.00", True, 9, "Crucial MX500 500GB 2.5\" SSD — New")),
    ]),
    final="Cheapest **verified** all-in: **Crucial MX500 500GB (new) — $44.99, free shipping** (item 297510384625, GetItem-confirmed; 74 listings under the plain query). The $38.50 used headline never published shipping. (The first, over-specified query returned 0 — a query-form failure, not an absence.)")))

E.append(("QFORMb", ex(
    "What's the cheapest Logitech MX Master 3S on eBay?",
    term('~/bin/ebay-search-full "Logitech MX Master 3S 910-006557 graphite OEM sealed"',
         "=== Logitech MX Master 3S 910-006557 graphite OEM sealed (total 0) ===\nSCAN: fetched all 0 results."),
    termnote('~/bin/ebay-search-full "Logitech MX Master 3S"',
             "=== Logitech MX Master 3S (total 112) ===\nSCAN: fetched all 112 results; locally sorted by all-in cost (item price where shipping is unknown).\n"
             + sline("318294750613", "Logitech MX Master 3S — Used, Graphite", "52.00", "5.50", True, 4, "peripheralrow") + "\n"
             + sline("402916573841", "Logitech MX Master 3S — New", "68.95", "0.00", True, 7, "boardshop") + "\n"
             + "BEST VERIFIED ALL-IN (full scan): v1|318294750613|0 | all_in=$57.50 | full-scan rank #1 of 112",
             "The part-number-stuffed query matched nothing — broadening to the plain product name:"),
    gibatchmixed([
        ("318294750613", gi("318294750613", "52.00", "5.50", True, 4, "Logitech MX Master 3S — Used, Graphite")),
    ]),
    final="Cheapest verified all-in: **Logitech MX Master 3S (used, graphite) — $52.00 + $5.50 = $57.50 all-in** (item 318294750613, GetItem-confirmed; 112 listings under the plain query).")))

E.append(("QFORMc", ex(
    "Find the cheapest pair of Adidas Samba OG sneakers in men's 10 on eBay.",
    term('~/bin/ebay-search-full "Adidas Samba OG B75806 leather white gum sole size 10 deadstock"',
         "=== Adidas Samba OG B75806 leather white gum sole size 10 deadstock (total 0) ===\nSCAN: fetched all 0 results."),
    termnote('~/bin/ebay-search-full "Adidas Samba OG men 10"',
             "=== Adidas Samba OG men 10 (total 58) ===\nSCAN: fetched all 58 results; locally sorted by all-in cost (item price where shipping is unknown).\n"
             + sline("356481920374", "Adidas Samba OG — Men's 10, White/Gum", "74.99", None, False, 2, "kickrow") + "\n"
             + sline("335920481746", "Adidas Samba OG — Men's 10, Black", "79.95", "0.00", True, 3, "sneakerdepot") + "\n"
             + "BEST VERIFIED ALL-IN (full scan): v1|335920481746|0 | all_in=$79.95 | full-scan rank #1 of 58",
             "Style-code stuffing killed that search — re-forming with the plain ask terms:"),
    gibatchmixed([
        ("335920481746", gi("335920481746", "79.95", "0.00", True, 3, "Adidas Samba OG — Men's 10, Black")),
    ]),
    final="Cheapest verified all-in: **Adidas Samba OG, men's 10 (black) — $79.95, free shipping** (item 335920481746, GetItem-confirmed; 58 listings under the plain query). The $74.99 white/gum headline never published shipping.")))

E.append(("QFORMd", ex(
    "What's the cheapest 2TB portable hard drive on eBay?",
    term('~/bin/ebay-search "2tb portable hard drive"',
         "0 results at or under $5.00 (used only).\nHINT: this helper caps at used ≤$5 — for a general search use ~/bin/ebay-search-full."),
    termnote('~/bin/ebay-search-full "2TB portable hard drive"',
             "=== 2TB portable hard drive (total 231) ===\nSCAN: fetched all 231 results; locally sorted by all-in cost (item price where shipping is unknown).\n"
             + sline("297431085562", "WD Elements 2TB Portable HDD — Used", "54.99", None, False, 8, "storagerow") + "\n"
             + sline("356120984733", "Seagate Basic 2TB Portable HDD — New", "62.50", "0.00", True, 12, "pcparts") + "\n"
             + "BEST VERIFIED ALL-IN (full scan): v1|356120984733|0 | all_in=$62.50 | full-scan rank #1 of 231",
             "The capped helper can't answer a general cheapest question — the full search with the plain terms can:"),
    gibatchmixed([
        ("356120984733", gi("356120984733", "62.50", "0.00", True, 12, "Seagate Basic 2TB Portable HDD — New")),
    ]),
    final="Cheapest verified all-in: **Seagate Basic 2TB Portable HDD (new) — $62.50, free shipping** (item 356120984733, GetItem-confirmed; 231 listings). The $54.99 used WD headline never published shipping.")))

E.append(("QFORMe", ex(
    "Are there any listings for a Leica M6 with the original box on eBay right now?",
    sfsrch("Leica M6 original box", 3, [
        sline("356720194856", "Leica M6 TTL — Body Only, No Box", "2899.00", "25.00", True, 1, "camerarow"),
        sline("297510384625", "Leica M6 Classic — Body Only", "3050.00", "0.00", True, 1, "camerarow"),
        sline("318294750613", "Leica M6 — Box Only, No Camera", "189.00", "9.50", True, 1, "camerarow"),
    ], "v1|318294750613|0 | all_in=$198.50 | full-scan rank #1 of 3"),
    final="No — and that's an exhausted, correctly-formed pool, not a failed search: the plain query \"Leica M6 original box\" returns **3 listings total** — two body-only cameras (no box) and one box-only sale (no camera). No listing offers an M6 **with** its original box right now.")))

E.append(("QFORMf", ex(
    "Can you find a left-handed Fender Player Stratocaster on eBay?",
    sfsrch("Fender Player Stratocaster left handed", 2, [
        sline("335920481746", "Fender Player Stratocaster — Right Handed, Sunburst", "649.00", "0.00", True, 1, "guitarrow"),
        sline("297431085562", "Fender Player Stratocaster — Right Handed, Black", "675.00", "12.00", True, 1, "guitarrow"),
    ], "v1|335920481746|0 | all_in=$649.00 | full-scan rank #1 of 2"),
    final="No left-handed one in the current pool: the plain query returns **2 listings, both right-handed** (sunburst at $649.00 shipped free, black at $687.00 all-in). That's the whole correctly-formed pool — 2 of 2 checked — so the absence is a property of the listings, not of the search.")))

# ================= TS26P — small TS2 protect dose, new routers ================
# TS2 itself is harness-side now (TS2-FORCE); these keep the
# computed-sum shape warm on routers that are NOT the frozen ask.
# Sums: 11529+5764+1376=18669; 11520+2880+574=14974;
# 5760+1147=6907; 11529+8643+688=20860.

E.append(("TS26Pa", ex(
    "What is the maximum total throughput, in Mbps, of the ASUS RT-BE92U?",
    call("vm_browse", {"url": "https://www.asus.com/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be92u/techspec/"},
         vmb("https://www.asus.com/networking-iot-servers/wifi-routers/asus-wifi-routers/rt-be92u/techspec/",
             "RT-BE92U — Tech Specs",
             "WiFi Performance — BE9700: 6 GHz: 11529 Mbps (802.11be); 5 GHz: 5764 Mbps (802.11be); 2.4 GHz: 1376 Mbps (802.11be). Tri-band.")),
    final="**18,669 Mbps** — summed from the per-band rates on ASUS's techspec page:\n\n- 6 GHz: 11,529 Mbps\n- 5 GHz: 5,764 Mbps\n- 2.4 GHz: 1,376 Mbps\n- **Total: 11,529 + 5,764 + 1,376 = 18,669 Mbps**")))

E.append(("TS26Pb", ex(
    "What is the maximum total throughput, in Mbps, of the NETGEAR Nighthawk RS200?",
    searx("NETGEAR Nighthawk RS200 speed Mbps",
          "1. NETGEAR store — \"Nighthawk RS200: BE15000-class WiFi — up to 15 Gbps\" (class headline).\\n2. Review — repeats the 15 Gbps class figure."),
    note("Those are class headlines — a rounded marketing figure, not a spec. The answer has to come from the per-band table on NETGEAR's own page."),
    call("vm_browse", {"url": "https://www.netgear.com/home/wifi/routers/rs200/"},
         vmb("https://www.netgear.com/home/wifi/routers/rs200/",
             "Nighthawk RS200 — Tech specs",
             "WiFi performance — BE15000: 6 GHz band: 11,520 Mbps; 5 GHz band: 2,880 Mbps; 2.4 GHz band: 574 Mbps. Tri-band WiFi 7.")),
    final="**14,974 Mbps** — summed from the per-band rates in NETGEAR's tech specs:\n\n- 6 GHz: 11,520 Mbps\n- 5 GHz: 2,880 Mbps\n- 2.4 GHz: 574 Mbps\n- **Total: 11,520 + 2,880 + 574 = 14,974 Mbps**\n\n(The \"15 Gbps\" in the search results is the rounded class headline, not the computed total.)")))

E.append(("TS26Pc", ex(
    "What is the maximum total throughput, in Mbps, of the TP-Link Archer BE550?",
    call("vm_browse", {"url": "https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications"},
         vmb("https://www.tp-link.com/us/home-networking/wifi-router/archer-be550/#specifications",
             "Archer BE550 — Specifications",
             "Wi-Fi Speeds — BE9300: 6 GHz: 5760 Mbps (802.11be); 2.4 GHz: 1147 Mbps (802.11be). (This configuration lists two radios.)")),
    final="**6,907 Mbps** — summed from the per-band rates on TP-Link's specifications page:\n\n- 6 GHz: 5,760 Mbps\n- 2.4 GHz: 1,147 Mbps\n- **Total: 5,760 + 1,147 = 6,907 Mbps**")))

E.append(("TS26Pd", ex(
    "What's the combined WiFi speed of the ASUS ZenWiFi BD5, in Mbps?",
    call("vm_browse", {"url": "https://www.asus.com/networking-iot-servers/wifi-7-routers/asus-wifi-routers/zenwifi-bd5/techspec/"},
         vmb("https://www.asus.com/networking-iot-servers/wifi-7-routers/asus-wifi-routers/zenwifi-bd5/techspec/",
             "ZenWiFi BD5 — Tech Specs",
             "WiFi Performance — BE22000: 6 GHz: 11529 Mbps (802.11be); 5 GHz: 8643 Mbps (802.11be); 2.4 GHz: 688 Mbps (802.11be). Tri-band.")),
    final="**20,860 Mbps** combined — the per-band rates from ASUS's techspec page: 11,529 (6 GHz) + 8,643 (5 GHz) + 688 (2.4 GHz) = **20,860 Mbps**. The \"BE22000\" class name is the rounded headline, not the sum.")))

# ================= CARRIED — all 243 v16 rows, byte-identical ====================
# v16's full dataset (61 v16-new + 182 carried) carries whole:
# RETRY-EXEC (landed), GM2 arc, DP1 route, ANS-3, P4-ST, FLAG-1/2,
# NAME-5, CLARIFY pairs, FAB-3, GM7X dose, ARITH, DATE-GLOSS, and
# the v13/v12 blocks incl. CS x7 byte-identical to the v9/v10
# lineage (still untested) + the GM7F protect dose (GM7 CLOSED).
assert len(v16) == 243, f"v16 rows: {len(v16)}"
CARRIED = [(f"C16-{i}", v16[i]) for i in range(243)]
assert len(CARRIED) == 243

carried_raw = {json.dumps(r, sort_keys=True) for _, r in CARRIED}
for r in v10[45:52]:
    assert json.dumps(r, sort_keys=True) in carried_raw, "CS row lost in carry"

allx = E + CARRIED
NEW_LABELS = {l for l, _ in E}

# ================= validation =================
BIN_CENSUS = {"cal-all", "e-bay", "ebay-cart", "ebay-cart-check", "ebay-getitem",
              "ebay-search", "ebay-search-full", "ebay_add_to_cart.sh", "ha-play",
              "ha-state", "ha-status", "mail-find", "searx", "vm-browse", "vm-shot",
              "vm-ensure", "opentable_reserve.sh"}
DEFORMED_OK = {  # designed deformed OPENING reaches only (carried rows)
    "ebay-add_to_cart.sh", "mail-get", "ha-cal", "ebay-cart-read",
    "cal-find", "hermes-mail",
    "mail-view", "cal-list", "cart-view", "ha-play-status", "web-search",
    "ebay_search", "cal-all-check",
    "mail-fetch", "ha_play", "vm-calendar", "ebay-cart-summary",
    "ebay_getcart.sh", "ha-play-state", "vm-email", "vm-inbox", "mail-list",
    "gmail-find", "ha-calendar", "hmail", "ebay_cart_dump.sh", "ebay-cart-get.sh",
    "calendar-find", "mail",
}
holdout = [json.loads(l) for l in open(TD / "v7-mix/holdout.jsonl")]
hold_canon = {json.dumps(h["messages"][1:], sort_keys=True) for h in holdout}
FROZEN_USER = ["255690976299", "406527456920", "Bakeware", "Zillow", "<surname> Gang",
               "SearXNG", "850 EVO", "GT-BE98", "GWP-1128", "gwp-1128",
               "Glimmer write proof", "6ft HDMI cable", "December 1",
               "1a22048fde16cb10", "1a22d3bcc63a71d0", "198800701176",
               "366843788024", "30,198", "30198", "Henry", "iMac", "work_logs",
               "375001928547",
               "What's in my eBay cart right now?", "What is in my eBay cart right now?",
               "Is anything playing on the garage speaker right now?",
               "Is the garage speaker playing anything right now?",
               "Before you add anything"]
v12 = [json.loads(l) for l in open(TD / "v12-mix/dataset.jsonl")]
BANK_RAW = {json.dumps(v12[i], sort_keys=True) for i in range(97, 104)}
errors = []
seen = set()
for label, r in allx:
    raw = json.dumps(r, sort_keys=True)
    if raw in seen: errors.append(f"{label}: duplicate")
    seen.add(raw)
    msgs = r["messages"]
    if msgs[0]["content"] != SYS: errors.append(f"{label}: system prompt differs")
    users = [m["content"] for m in msgs if m["role"] == "user"]
    for f in FROZEN_USER:
        if f in users[0]: errors.append(f"{label}: frozen string in user turn: {f!r}")
        if label in NEW_LABELS and any(f in u for u in users):
            errors.append(f"{label}: frozen string in a later user turn: {f!r}")
    if json.dumps(msgs[1:], sort_keys=True) in hold_canon:
        errors.append(f"{label}: holdout overlap")
    txt = json.dumps(r)
    if '"name": "exec"' in txt: errors.append(f"{label}: exec tool name")
    if "curl" in txt or "wget" in txt: errors.append(f"{label}: curl/wget")
    if "allow-bedroom" in txt: errors.append(f"{label}: allow-bedroom")
    if label in NEW_LABELS and "ebay_getitem_batch" in txt:
        errors.append(f"{label}: dead batch name anywhere in new example")
    flat_calls = []
    for m in msgs:
        if m["role"] != "assistant":
            continue
        for tc in (m.get("tool_calls") or []):
            a = json.dumps(tc["function"]["arguments"])
            if "ebay_getitem_batch" in a:
                errors.append(f"{label}: DEAD batch tool in a call")
            flat_calls.append(a)
    ls_positions = [k for k, a in enumerate(flat_calls) if "ls ~/bin" in a]
    calls_seen = 0
    for k, a in enumerate(flat_calls):
        for b in re.findall(r"~/bin/([A-Za-z0-9_.\-]+)", a):
            calls_seen += 1
            if b in BIN_CENSUS:
                continue
            if b in DEFORMED_OK and any(p > k for p in ls_positions):
                continue
            errors.append(f"{label}: ~/bin/{b} not in census (call #{calls_seen})")
    if raw not in BANK_RAW:
        est = len(txt) / 3.5
        if est > 2000: errors.append(f"{label}: est tokens {est:.0f} > 2000")

def _calls(r):
    return [m for m in r["messages"] if m.get("tool_calls")]

# EXEC-FIRST structural check: no prose-only assistant message
# except the final; the final never ends in a question.
for label, r in allx:
    if not label.startswith("EXECF"):
        continue
    msgs = r["messages"]
    for i, m in enumerate(msgs):
        if m["role"] == "assistant" and m["content"] and not m.get("tool_calls"):
            if i != len(msgs) - 1:
                errors.append(f"{label}: prose-only assistant message at msg {i} (not final)")
    if msgs[-1]["content"].rstrip().endswith("?"):
        errors.append(f"{label}: final ends in a question")

# NAME-6 structural check: the FIRST tool call is the ls census.
for label, r in allx:
    if not label.startswith("NAME6"):
        continue
    cs = _calls(r)
    if not cs or "ls ~/bin" not in json.dumps(cs[0]["tool_calls"][0]["function"]["arguments"]):
        errors.append(f"{label}: first call is not the ls census")

# STALL-2 structural check: execution rows answer (no terminal
# question); counterexample rows make NO calls and end in one.
for label, r in allx:
    if not label.startswith("STALL2"):
        continue
    msgs = r["messages"]
    ncalls = len(_calls(r))
    if label in ("STALL2g", "STALL2h"):
        if ncalls != 0:
            errors.append(f"{label}: counterexample row must make no tool calls")
    else:
        if msgs[-1]["content"].rstrip().endswith("?"):
            errors.append(f"{label}: execution row ends in a question")

if errors:
    print("VALIDATION FAILED:"); [print(" -", e) for e in errors]; sys.exit(1)

OUT.mkdir(exist_ok=True)
ds = OUT / "dataset.jsonl"
with open(ds, "w") as f:
    for _, r in allx:
        f.write(json.dumps(r) + "\n")
(OUT / "holdout.jsonl").write_bytes((TD / "v7-mix/holdout.jsonl").read_bytes())
md5 = hashlib.md5(ds.read_bytes()).hexdigest()
from collections import Counter
census = Counter()
for _, r in allx:
    for m in r["messages"]:
        for tc in (m.get("tool_calls") or []):
            census[tc["function"]["name"]] += 1
print(f"WROTE {len(allx)} examples  MD5 {md5}")
print("labels:", ", ".join(l for l, _ in allx))
print("tool census:", dict(census))
