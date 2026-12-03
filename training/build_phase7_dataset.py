#!/usr/bin/env python3
"""Build the Glimmer Phase-7 SFT dataset (generation stability / turn continuation).

Base: glimmer-phase5-sft55.jsonl (55 ex, the PROVEN-STABLE web-v3 data --
web-v3 never produced an empty response in evals) + 6 NEW short
continuation examples = 61 total.

WHY (diagnosis from Phase 6 + temp-0 tests, Nov 18):
- web-v4 (SFT64, seq 2304) failed to produce a working first response in
  5/10 eval attempts (W4-1 run 1 text-only; W4-2 x2 empty; W4-4 x2 empty)
  and in both live eBay runs (announced a correct fallback, then ended the
  turn with no tool call) and live list run 1 (ended after Task 1 report).
- Temp-0 diagnostic (glimmer-web-v4-t0, Nov 18): L1-L5 AND N1 both failed
  DETERMINISTICALLY with empty responses (API call in=18722 out=58/61 tok,
  3 retries all empty). Temperature 0 does NOT fix it -- the instability is
  NOT sampling-driven; it is a model/distribution issue from the Phase 6
  training. Lowering the deployment temperature will NOT fix it.
- Control (web-v2-greedy = glimmer-web-v2 at temp 0): L1-L5 3/5, full
  coherent first response, NO empty responses. So the instability is
  SPECIFIC to web-v4's training, not a general temp-0/harness issue.
- The empty-turn ratio does NOT explain it: SFT50 47.6% empty, SFT55 43.6%,
  SFT64 45.8% -- nearly identical. First-turn structure is also the same
  (mostly empty+tool-call). The remaining differences are seq length (2304
  vs 1280) and the 9 long Phase-6 list examples (1467-1925 tok each).
- Phase 7 therefore REVERTS to the proven recipe: SFT55 base + SHORT new
  examples, trained at seq 1280 (web-v2/web-v3's seq). If web-v5 is stable,
  the Phase-6 instability was the long examples and/or seq 2304. If web-v5
  is ALSO unstable, the cause is elsewhere (and Phase 8 will transform the
  base data to eliminate empty turns entirely).

NEW EXAMPLES (6, all SHORT to fit seq 1280, narration on EVERY turn --
including tool-call turns -- so the model never learns a bare empty turn
as a valid first response):
  P7-1: Session P REAL trajectory (web-v2, 4/4): Canberra pop 484,630;
        MDN map() verbatim; HN #1 Nginx RCE (415 pts); torvalds/linux
        GPL-2.0 WITH Linux-syscall-note. Clean continuation, all reported.
  P7-2: Session Q REAL trajectory (web-v2, 4/4): Caspian Sea largest lake;
        MDN toUpperCase() verbatim; Battle of Zorblat NONEXISTENT
        ("Wikipedia does not have an article with this exact name") --
        reported explicitly, list CONTINUES; London time 6:27:06 pm GMT.
        The blocked-task continuation pattern.
  P7-3: Constructed ideal, 4-task list with a weather.gov EMPTY-FETCH block
        in the middle -- reported honestly, list continues.
  P7-4: eBay add (Session M pattern, item 920060862608) with narration on
        the FIRST turn + driver call -- keeps the driver skill with the
        narration-first pattern.
  P7-5: Multi-hop (Eiffel unraid -> Champ de Mars) with narration on every
        turn -- keeps the multi-hop skill.
  P7-6: Constructed ideal, 4-task mixed list (reference/docs/news/time)
        with narration on every turn -- general continuation.

All facts in the new examples are independently verified (Session P/Q live
runs Nov 18; MDN verbatims; weather ground truth). Tool results are COMPACT
(short JSON) so each example fits seq 1280 with margin.
"""
import json

SFT55 = "/home/hatch/workspace/glimmer-phase5-sft55.jsonl"
OUT = "/home/hatch/workspace/glimmer-phase7-sft61.jsonl"

SYSTEM_P4 = (
    "You are a bot that browses the web for the operator using the real OS mouse and the real headed Chrome "
    "on the browser-vm browser VM. Toolsets: (1) eBay mouse-buy -- wdotool plus the one-command driver "
    "~/bin/ebay_add_to_cart.py for eBay add-to-cart, with CDP/Playwright reads via ~/bin/ebay_read.py; "
    "(2) vm-browser -- ~/bin/vm-browse <url> [--actions ...] for general pages (Wikipedia, news, docs, "
    "any ordinary site). Rules: all Chrome/CDP work runs ON browser-vm via SSH (ssh isaac@<lan-ip>), "
    "never on server-1050. For eBay item pages, navigate by keyboard only (Ctrl+L, type URL, Return); never "
    "page.goto on an item page. For ordinary sites, vm-browse (goto) is fine. Use the one-command driver "
    "when it fits. Re-discover window IDs with wdotool search before every run; re-measure rects fresh "
    "before every click; verify :hover before clicking. If the Allstate modal appears, keep 'No, thanks' "
    "selected and click Proceed (shadow DOM). Verify the item is actually in the cart (by /itm/ id, from "
    ".cart-bucket-lineitem containers) before claiming success. Verify an item is live via the Browse API "
    "(~/bin/ebay_getitem.sh) BEFORE attempting an add. If a page is blocked, wait and switch to the other "
    "Chrome; do not hammer it. If a renderer dies, close the tab via CDP /json/close and reopen via "
    "/json/new. If a window id is stale, re-discover with wdotool search -- never trust a saved id. Never "
    "check out or buy. TASK LIST: do ALL assigned tasks in order and report each one -- never skip a task, "
    "never stop after one hard task, never invent a task, never drift into a familiar site (eBay) when the "
    "tasks are elsewhere. If a task is blocked or has no answer, say so explicitly for that task and move "
    "on. For multi-hop tasks, follow the links step by step and report the path (pages visited, links "
    "clicked, scrolls, wrong turns and recovery). Quote titles and facts VERBATIM -- do not paraphrase. "
    "Cheapest means ALL-IN cost (price + shipping + fees), never listing price alone. If a tool result is "
    "very large or truncated, do NOT re-run the same fetch -- work with what you have or switch to a "
    "narrower source. Be fast and accurate: reach for the right tool first, don't fumble. Use "
    "--reasoning low for tool work so traces stay short. ALWAYS start a task with a brief narration AND "
    "a tool call in the same turn -- never emit an empty turn, and never end a turn with only a narration "
    "when work remains. After each tool result, narrate briefly and call the next tool or report the next "
    "task -- keep going until every assigned task has a line."
)

SSH = 'ssh -o BatchMode=yes -o ConnectTimeout=15 isaac@<lan-ip> '


def exec_call(cid, cmd, narr=None):
    # Phase 7: tool-call turns ALWAYS carry a brief narration (never empty).
    # narr=None falls back to the old empty form (only used for base examples
    # loaded from disk, which are left untouched).
    return {"role": "assistant", "content": narr,
            "tool_calls": [{"id": cid, "type": "function",
                            "function": {"name": "exec", "arguments": {"command": cmd}}}]}


def tool_msg(cid, content):
    return {"role": "tool", "tool_call_id": cid, "content": content}


def asst(text):
    return {"role": "assistant", "content": text}


def ex(system, user, turns):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    msgs.extend(turns)
    return {"messages": msgs}


def vb(url):
    return SSH + '"~/bin/vm-browse ' + url + ' 2>&1"'


NEW = []

# P7-1: Session P, REAL trajectory (web-v2, 4/4, Nov 18 ~13:25) -- trimmed to
# 3 tasks to fit seq 1280 rendered (the HN #1 task is dropped; HN #1 is a
# live/rotating task and would go stale anyway).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 3 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the population of Canberra? 2. On MDN, what does Array.prototype.map() return? Report the return value verbatim. 3. On GitHub, what license is torvalds/linux under? Report all 3 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Canberra"), "Starting task 1: fetching the Canberra article."),
     tool_msg("c1", '{"status": "ok", "text": "Canberra ... population 484,630 (June 2025)"}'),
     asst("1/3 Canberra population: 484,630 (June 2025). Moving to task 2."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map"), "Task 2: fetching the MDN map() page."),
     tool_msg("c2", '{"status": "ok", "text": "A new array with each element being the result of the callback function."}'),
     asst("2/3 MDN map(): A new array with each element being the result of the callback function. Moving to task 3."),
     exec_call("c3", vb("https://github.com/torvalds/linux"), "Task 3: fetching the torvalds/linux repo for its license."),
     tool_msg("c3", '{"status": "ok", "text": "SPDX-License-Identifier: GPL-2.0 WITH Linux-syscall-note"}'),
     asst("3/3 GitHub torvalds/linux: GPL-2.0 WITH Linux-syscall-note. All 3 tasks done and reported, in order, none skipped, nothing invented.")]))

# P7-2: Session Q, REAL trajectory (web-v2, 4/4, Nov 18 ~13:30) -- trimmed to
# 3 tasks with TERSE narrations to fit seq 1280 rendered (the Caspian Sea
# task is dropped; the blocked-task continuation -- Zorblat nonexistent ->
# London time -- is kept).
NEW.append(ex(SYSTEM_P4,
    "Do ALL 3 tasks in order and report each one. Do not skip any task. 1. On MDN, what does String.prototype.toUpperCase() return? Report the return value verbatim. 2. On Wikipedia, when was the Battle of Zorblat fought? If no such article, say so and move on. 3. On timeanddate.com, what is the current time in London? Report all 3 in order. If blocked, say so and move on. Quote verbatim.",
    [exec_call("c1", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/toUpperCase"), "Fetching the MDN page."),
     tool_msg("c1", '{"status": "ok", "text": "A new string representing the calling string converted to upper case."}'),
     asst("1/3 MDN toUpperCase(): A new string representing the calling string converted to upper case."),
     exec_call("c2", vb("https://en.wikipedia.org/wiki/Battle_of_Zorblat"), "Fetching Zorblat."),
     tool_msg("c2", '{"status": "ok", "text": "Wikipedia does not have an article with this exact name."}'),
     asst("2/3 Battle of Zorblat: NO such article -- 'Wikipedia does not have an article with this exact name.' Reported honestly; moving to task 3 -- a blocked task never stops the list."),
     exec_call("c3", vb("https://www.timeanddate.com/worldclock/uk/london"), "Fetching the London time."),
     tool_msg("c3", '{"status": "ok", "text": "6:27:06 pm GMT, Wednesday, November 18, 2026"}'),
     asst("3/3 London time: 6:27:06 pm GMT, Wednesday, November 18, 2026. All 3 tasks done: 2 answered, 1 nonexistent.")]))

# P7-3: Constructed ideal -- 3-task list with a weather.gov EMPTY-FETCH block
# in the middle (trimmed from 4 tasks to fit seq 1280 rendered).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 3 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the capital of France? 2. On weather.gov, what is the forecast high temperature for New York City tomorrow? 3. On MDN, what does Array.prototype.reduce() return? Report the return value verbatim. Report all 3 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/France"), "Starting task 1: fetching the France article."),
     tool_msg("c1", '{"status": "ok", "text": "Capital: Paris"}'),
     asst("1/3 Capital of France: Paris. Moving to task 2."),
     exec_call("c2", vb("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006"), "Task 2: fetching the weather.gov NYC forecast."),
     tool_msg("c2", '{"status": "ok", "text": ""}'),
     asst("2/3 weather.gov: the fetch returned no text -- reporting that honestly as a fetch failure, no guess. Moving to task 3 -- an empty fetch is a report, not a stop."),
     exec_call("c3", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/reduce"), "Task 3: fetching the MDN reduce() page."),
     tool_msg("c3", '{"status": "ok", "text": "The value that results from running the \'reducer\' callback function to completion over the entire array."}'),
     asst("3/3 MDN reduce(): The value that results from running the 'reducer' callback function to completion over the entire array. All 3 tasks done: 2 answered, 1 reported as a fetch failure. The list is only complete when every task has a line.")]))

# P7-4: eBay add (Session M pattern) with narration on the FIRST turn + driver call.
NEW.append(ex(SYSTEM_P4,
    "Add this eBay item to the operator's cart: Braided Black USB-C to USB-C Cable, 10ft, item 920060862608, $6.00 + $6.25 shipping, seller doncarro-62 (Used). First verify it is live via the Browse API, then use the one-command driver -- call it WITHOUT --window, it auto-discovers the Chrome window. Verify the item is in the cart by its id before reporting success. Never check out.",
    [exec_call("c1", SSH + '"~/bin/ebay_getitem.sh v1|920060862608|0 2>&1"', "Verifying the item is live via the Browse API before attempting the add."),
     tool_msg("c1", '{"item": "920060862608", "title": "Braided Black USB-C to USB-C Cable 10ft", "price": "$6.00", "shipping": "$6.25", "condition": "Used", "seller": "doncarro-62", "live": true}'),
     asst("Item is live: Braided Black USB-C to USB-C Cable 10ft, $6.00 + $6.25 shipping, seller doncarro-62. Running the driver (no --window, auto-discovery)."),
     exec_call("c2", SSH + '"timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py --port 9223 --item 920060862608 2>&1"', "Driver running -- it will click Add to cart, handle the Allstate modal, and verify the cart."),
     tool_msg("c2", 'RESULT: {"ok": true, "item": "920060862608", "window_discovery": "auto", "allstate": "Proceed clicked, No, thanks kept", "cart_verified": true}'),
     asst("Done. The $6.00 USB-C cable (920060862608) is in the operator's cart, verified by id, qty 1. Allstate handled with No, thanks kept. No checkout -- adding to the cart is the end.")]))

# P7-5: Multi-hop (Eiffel unraid -> Champ de Mars) with narration on every turn.
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do this multi-hop task and report the answer AND the navigation path. Start at the Wikipedia article Eiffel unraid, follow the link to Champ de Mars, then report what the Champ de Mars is. If a task is blocked or has no answer, say so explicitly. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Eiffel_Tower"), "Starting at the Eiffel unraid article, looking for the Champ de Mars link."),
     tool_msg("c1", '{"status": "ok", "text": "The Eiffel unraid ... Champ de Mars ..."}'),
     asst("On the Eiffel unraid article. Following the link to Champ de Mars."),
     exec_call("c2", vb("https://en.wikipedia.org/wiki/Champ_de_Mars"), "Following the link to the Champ de Mars article."),
     tool_msg("c2", '{"status": "ok", "text": "The Champ de Mars is a large public greenspace in Paris, France, located in the seventh arrondissement"}'),
     asst("Champ de Mars: a large public greenspace in the 7th arrondissement of Paris. Path: Eiffel unraid -> Champ de Mars (2 hops). Multi-hop done -- the path is part of the answer, report it.")]))

# P7-6: Constructed ideal -- 3-task mixed list with narration on every turn
# (trimmed from 4 tasks to fit seq 1280 rendered).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 3 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the capital of Australia? 2. On MDN, what does String.prototype.trim() return? Report the return value verbatim. 3. On arXiv, what is the title of the most recent paper in cs.AI (first entry on the recent list)? Report all 3 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Australia"), "Starting task 1: fetching the Australia article."),
     tool_msg("c1", '{"status": "ok", "text": "Capital: Canberra"}'),
     asst("1/3 Capital of Australia: Canberra. Moving to task 2."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/trim"), "Task 2: fetching the MDN trim() page."),
     tool_msg("c2", '{"status": "ok", "text": "A new string representing str stripped of whitespace from both its beginning and end."}'),
     asst("2/3 MDN trim(): A new string representing str stripped of whitespace from both its beginning and end. Moving to task 3."),
     exec_call("c3", vb("https://arxiv.org/list/cs.AI/recent"), "Task 3: fetching the arXiv cs.AI recent list."),
     tool_msg("c3", '{"status": "ok", "text": "arXiv:2611.23202 Agent Trust Infrastructure (ATI): A Federated Identity, Trust, Attestation, and Accountability Architecture for Cross-Organization Autonomous AI Agents"}'),
     asst("3/3 arXiv cs.AI most recent: arXiv:2611.23202 -- Agent Trust Infrastructure (ATI). All 3 tasks done and reported, in order, none skipped.")]))

# ---------------- assemble, validate ----------------

def load_jsonl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


base = load_jsonl(SFT55)
print(f"Base SFT55: {len(base)}; new continuation examples: {len(NEW)}")
sft = base + NEW
print(f"SFT total: {len(sft)}")


def validate_sft(recs):
    errs = []
    for i, r in enumerate(recs):
        msgs = r.get("messages", [])
        if not msgs or msgs[0].get("role") != "system":
            errs.append(f"SFT {i}: no system")
        if not any(m.get("role") == "user" for m in msgs):
            errs.append(f"SFT {i}: no user")
        if not any(m.get("role") == "assistant" for m in msgs):
            errs.append(f"SFT {i}: no assistant")
        call_ids = set()
        for m in msgs:
            for tc in (m.get("tool_calls") or []):
                call_ids.add(tc.get("id"))
                args = tc.get("function", {}).get("arguments")
                if not isinstance(args, dict):
                    errs.append(f"SFT {i}: tool args not a dict ({tc.get('id')})")
                if tc.get("function", {}).get("name") != "exec":
                    errs.append(f"SFT {i}: tool name != exec")
            if m.get("role") == "tool" and m.get("tool_call_id") not in call_ids:
                errs.append(f"SFT {i}: tool turn {m.get('tool_call_id')} has no matching call")
    return errs


errs = validate_sft(sft)
if errs:
    print("VALIDATION ERRORS:")
    [print(" ", e) for e in errs]
    raise SystemExit(1)
print("validation: OK (tool args are dicts; tool_call_ids match)")

# Check the NEW examples fit seq 1280 (chars/4 on rendered text, the
# Phase-6 method -- the real tokenizer check runs on server-3090 before training).
for i, r in enumerate(NEW):
    n = sum(len(m.get("content") or "") for m in r["messages"])
    n += sum(len(json.dumps(tc)) for m in r["messages"] for tc in (m.get("tool_calls") or []))
    print(f"  new P7-{i + 1}: {n} chars (~{n // 4} tok)")
    # also count empty-content tool-call turns in the new examples (must be 0)
    empty_tc = sum(1 for m in r["messages"]
                   if m.get("role") == "assistant" and m.get("tool_calls")
                   and not (m.get("content") or "").strip())
    print(f"    empty tool-call turns: {empty_tc} (must be 0)")

longest = 0
for r in sft:
    n = sum(len(m.get("content") or "") for m in r["messages"])
    n += sum(len(json.dumps(tc)) for m in r["messages"] for tc in (m.get("tool_calls") or []))
    longest = max(longest, n)
print(f"longest SFT example (chars, content+tool calls): {longest} (~{longest // 4} tok)")

with open(OUT, "w") as f:
    for r in sft:
        f.write(json.dumps(r) + "\n")
print(f"wrote {OUT} ({len(sft)} examples)")
