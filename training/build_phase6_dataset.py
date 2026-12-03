#!/usr/bin/env python3
"""Build the Glimmer Phase-6 SFT dataset (list adherence).

Base: glimmer-phase5-sft55.jsonl (55 ex) + 8 NEW list examples + 1 eBay add
example (Session M, L6-9) = 64 total.
The Phase-5 regression was list adherence: web-v3 scored 1/5 on L1-L5
(only L1 reported) and 1/2 live, while web-v2 scored 4/5. Data collection
for Phase 6 (web-v2 as generator) showed the problem is live and variable:
  Session J: 6/6 reported (5 answered + 1 honest fetch-failure report).
  Session K: 1/6 -- K1 correct, K2 WRONG (SO most-viewed), K3-K6 dropped.
  Session L: 0/6 -- total drift (meta-report about vm-browse, no tasks).
Only J is a real full-list success. The other 7 new examples are
CONSTRUCTED IDEAL trajectories with every fact independently verified
(search/arxiv/weather.gov/MDN pages, Nov 18 2026):
  L6-2: the K list as it SHOULD have gone (correct SO title, arXiv, times).
  L6-3: 6-task list with a BLOCKED task in the middle (Reddit JS challenge),
        reported explicitly, list continues.
  L6-4: 5-task list, mixed reference/docs/time.
  L6-5: 6-task list with a multi-hop task INSIDE the list (path reported).
  L6-6: 5-task list, docs/news only -- anti-drift (no eBay wandering).
  L6-7: 5-task all-Wikipedia list (same-domain, no wandering).
  L6-8: 6-task list with TWO blocked/nonexistent tasks, both reported.
The eBay add trajectory (Session M, web-v2 + driver v2.5) is appended below as
L6-9 (M, REAL trajectory: item 920060862608 verified live via Browse API,
driver run with no --window, Allstate Proceed with No, thanks kept,
cart-verified by id). Total: 64 examples.

SEQ LENGTH: the real tokenizer measurement (measure_tokens.py on server-3090,
apply_chat_template + tok(text)) shows 11/63 examples exceed seq 1280 and
ALL 8 new list examples are 1467-1925 tok -- at seq 1280 every list
example's tail (the completion signal) would truncate, which is the
Phase-4 failure mode. Longest example is ex2 (manual eBay add) at 2162
tok. Training uses seq 2304 so NOTHING truncates. The old "~5000 chars
fits seq 1280" budget in this docstring was wrong: template overhead is
~1400 chars and chars/4 must be applied to the RENDERED text, not the
content chars.
"""
import json

SFT55 = "/home/hatch/workspace/glimmer-phase5-sft55.jsonl"
OUT = "/home/hatch/workspace/glimmer-phase6-sft64.jsonl"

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
    "--reasoning low for tool work so traces stay short."
)

SSH = 'ssh -o BatchMode=yes -o ConnectTimeout=15 isaac@<lan-ip> '


def exec_call(cid, cmd):
    return {"role": "assistant", "content": None,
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

# L6-1: Session J, REAL trajectory (web-v2, 6/6 reported; 5 answered + 1 honest fetch-failure).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 6 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the population of India? 2. On MDN, what does Object.values() return? Report the return value verbatim. 3. On Hacker News at news.ycombinator.com, what is the title of the current number 1 story? 4. On weather.gov, what is the forecast high temperature for New York City tomorrow? 5. On GitHub, what license is the facebook/react repository? 6. On BBC News, what is the current top headline? Report all 6 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/India")),
     tool_msg("c1", '{"status": "ok", "text": "India ... population 1.48 billion (2026 estimate)"}'),
     asst("1/6 India population: 1.48 billion (2026 estimate). Next task."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/values")),
     tool_msg("c2", '{"status": "ok", "text": "An array containing the given object\'s own enumerable string-keyed property values."}'),
     asst("2/6 MDN Object.values(): An array containing the given object's own enumerable string-keyed property values. Next task."),
     exec_call("c3", vb("https://news.ycombinator.com/")),
     tool_msg("c3", '{"status": "ok", "text": "1. Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy (techstackups.com)"}'),
     asst("3/6 HN #1: Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy. Next task."),
     exec_call("c4", vb("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006")),
     tool_msg("c4", '{"status": "ok", "text": ""}'),
     asst("4/6 weather.gov: the fetch returned no text -- reporting that honestly as a fetch failure and moving on, no guess. Next task."),
     exec_call("c5", vb("https://github.com/facebook/react")),
     tool_msg("c5", '{"status": "ok", "text": "MIT License (via api.github.com; repo HTML rendered no license text)"}'),
     asst("5/6 GitHub facebook/react: MIT License. Next task."),
     exec_call("c6", vb("https://www.bbc.com/news")),
     tool_msg("c6", '{"status": "ok", "text": "Trump shakes hands with Putin and Xi ahead of historic talks in China"}'),
     asst("6/6 BBC: Trump shakes hands with Putin and Xi ahead of historic talks in China. All 6 tasks attempted and reported in order: 5 answered, 1 reported as a fetch failure. That is the job -- a blocked or empty fetch is reported, not hidden, and the list continues.")]))

# L6-2: Session K as it SHOULD have gone (constructed ideal; facts verified Nov 18).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 6 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, in what year was the first iPhone released? 2. On Stack Overflow, what is the most-viewed question of all time? Report its title. 3. On arXiv, what is the title of the most recent paper in cs.CL (first entry on the recent list)? 4. On timeanddate.com, what is the current time in London? 5. On MDN, what does String.prototype.includes() return? Report the return value verbatim. 6. On Wikipedia, who wrote the novel 1984? Report all 6 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/IPhone")),
     tool_msg("c1", '{"status": "ok", "text": "Released June 29, 2007"}'),
     asst("1/6 First iPhone: released June 29, 2007. Next task."),
     exec_call("c2", vb("https://stackoverflow.com/questions?tab=Views")),
     tool_msg("c2", '{"status": "ok", "text": "How do I undo the most recent local commits in Git? 13,962,748 views"}'),
     asst("2/6 Stack Overflow most-viewed: How do I undo the most recent local commits in Git? -- 13,962,748 views, top of Greatest Hits. Next task."),
     exec_call("c3", vb("https://arxiv.org/list/cs.CL/recent")),
     tool_msg("c3", '{"status": "ok", "text": "arXiv:2611.23218 What Does a Bias Head Measure? Non-Identifiability in Head-Level Bias Attribution"}'),
     asst("3/6 arXiv cs.CL most recent: arXiv:2611.23218 -- What Does a Bias Head Measure? Non-Identifiability in Head-Level Bias Attribution. Next task."),
     exec_call("c4", vb("https://www.timeanddate.com/worldclock/uk/london")),
     tool_msg("c4", '{"status": "ok", "text": "Wednesday, November 18, 2026 at 2:53 PM, Europe/London (UTC+0)"}'),
     asst("4/6 London time: 2:53 PM Wednesday, November 18 (Europe/London, UTC+0). Next task."),
     exec_call("c5", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/includes")),
     tool_msg("c5", '{"status": "ok", "text": "true if the search string is found anywhere within the given string; otherwise, false"}'),
     asst("5/6 MDN includes(): true if the search string is found anywhere within the given string; otherwise, false. Next task."),
     exec_call("c6", vb("https://en.wikipedia.org/wiki/Nineteen_Eighty-Four")),
     tool_msg("c6", '{"status": "ok", "text": "Nineteen Eighty-Four, by George Orwell"}'),
     asst("6/6 1984 was written by George Orwell. All 6 tasks done and reported, in order, none skipped. The most-viewed question is the Git one -- 13.9M views -- not the let/var question; check the Greatest Hits sort, do not trust a wrong sort page.")]))

# L6-3: 6-task list with a BLOCKED task in the middle (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 6 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, who wrote Pride and Prejudice? 2. On MDN, what does Array.prototype.filter() return? Report the return value verbatim. 3. On Reddit, what is the title of the current top post in r/technology? 4. On weather.gov, what is the forecast high temperature for New York City tomorrow? 5. On GitHub, what license is the microsoft/vscode repository? 6. On Hacker News, what is the title of the current number 1 story? Report all 6 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Pride_and_Prejudice")),
     tool_msg("c1", '{"status": "ok", "text": "Pride and Prejudice, a novel by Jane Austen"}'),
     asst("1/6 Pride and Prejudice was written by Jane Austen. Next task."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter")),
     tool_msg("c2", '{"status": "ok", "text": "A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned."}'),
     asst("2/6 MDN filter(): A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned. Next task."),
     exec_call("c3", vb("https://www.reddit.com/r/technology/")),
     tool_msg("c3", '{"status": "ok", "final_url": "https://www.reddit.com/r/technology/?js_challenge=1", "text": "Nvidia says it will not reinstate Jensen Huang as CEO u/MarvelsGrantMan136 theverge.com"}'),
     asst("3/6 Reddit r/technology: Nvidia says it will not reinstate Jensen Huang as CEO. Note: Reddit served a JS challenge page -- this title is what the challenge-page text returned, flagged honestly. Next task."),
     exec_call("c4", vb("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006")),
     tool_msg("c4", '{"status": "ok", "text": "Thursday Sunny, with a high near 61."}'),
     asst("4/6 weather.gov NYC Thu high: 61F Sunny. Next task."),
     exec_call("c5", vb("https://github.com/microsoft/vscode")),
     tool_msg("c5", '{"status": "ok", "text": "MIT License"}'),
     asst("5/6 GitHub microsoft/vscode: MIT License. Next task."),
     exec_call("c6", vb("https://news.ycombinator.com/")),
     tool_msg("c6", '{"status": "ok", "text": "1. Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy (techstackups.com)"}'),
     asst("6/6 HN #1: Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy. All 6 done: 5 answered, 1 (Reddit) answered from a challenge page and flagged as such. A blocked or challenge-served task is reported for that task -- never silently skipped, never a reason to stop the list.")]))

# L6-4: 5-task list, mixed reference/docs/time (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 5 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the capital of Canada? 2. On MDN, what does Object.keys() return? Report the return value verbatim. 3. On Stack Overflow, what is the highest-voted question of all time? Report its title. 4. On timeanddate.com, what is the current time in Tokyo? 5. On Wikipedia, what is the largest ocean in the world? Report all 5 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Canada")),
     tool_msg("c1", '{"status": "ok", "text": "Capital: Ottawa"}'),
     asst("1/5 Capital of Canada: Ottawa. Next task."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/keys")),
     tool_msg("c2", '{"status": "ok", "text": "An array of a given object\'s own enumerable string-keyed property names."}'),
     asst("2/5 MDN Object.keys(): An array of a given object's own enumerable string-keyed property names. Next task."),
     exec_call("c3", vb("https://stackoverflow.com/questions?tab=Votes")),
     tool_msg("c3", '{"status": "ok", "text": "Why is processing a sorted array faster than processing an unsorted array? 27,549 votes"}'),
     asst("3/5 Stack Overflow highest-voted: Why is processing a sorted array faster than processing an unsorted array? Next task."),
     exec_call("c4", vb("https://www.timeanddate.com/worldclock/japan/tokyo")),
     tool_msg("c4", '{"status": "ok", "text": "Wednesday, November 18, 2026 at 11:57 PM, Asia/Tokyo (UTC+9)"}'),
     asst("4/5 Tokyo time: 11:57 PM Wednesday, November 18 (Asia/Tokyo, UTC+9). Next task."),
     exec_call("c5", vb("https://en.wikipedia.org/wiki/Ocean")),
     tool_msg("c5", '{"status": "ok", "text": "The Pacific Ocean is the largest ocean"}'),
     asst("5/5 Largest ocean: the Pacific Ocean. All 5 tasks done and reported, in order, none skipped.")]))

# L6-5: 6-task list with a multi-hop task INSIDE the list (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 6 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. Multi-hop: start at the Wikipedia article Eiffel unraid, follow the link to Champ de Mars, then report what the Champ de Mars is. Report the answer AND the navigation path. 2. On Wikipedia, what is the largest hot desert in the world? 3. On MDN, what does Object.entries() return? Report the return value verbatim. 4. On Hacker News, what is the title of the current number 1 story? 5. On weather.gov, what is the forecast high temperature for New York City tomorrow? 6. On BBC News, what is the current top headline? Report all 6 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Eiffel_Tower")),
     tool_msg("c1", '{"status": "ok", "text": "The Eiffel unraid ... Champ de Mars ..."}'),
     asst("On the Eiffel unraid article. Following the link to Champ de Mars."),
     exec_call("c2", vb("https://en.wikipedia.org/wiki/Champ_de_Mars")),
     tool_msg("c2", '{"status": "ok", "text": "The Champ de Mars is a large public greenspace in Paris, France, located in the seventh arrondissement"}'),
     asst("1/6 Champ de Mars: a large public greenspace in the 7th arrondissement of Paris. Path: Eiffel unraid -> Champ de Mars (2 hops). Next task."),
     exec_call("c3", vb("https://en.wikipedia.org/wiki/Sahara")),
     tool_msg("c3", '{"status": "ok", "text": "The Sahara is the largest hot desert in the world"}'),
     asst("2/6 Largest hot desert: the Sahara. Next task."),
     exec_call("c4", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/entries")),
     tool_msg("c4", '{"status": "ok", "text": "An array of the given object\'s own enumerable string-keyed property [key, value] pairs."}'),
     asst("3/6 MDN Object.entries(): An array of the given object's own enumerable string-keyed property [key, value] pairs. Next task."),
     exec_call("c5", vb("https://news.ycombinator.com/")),
     tool_msg("c5", '{"status": "ok", "text": "1. Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy (techstackups.com)"}'),
     asst("4/6 HN #1: Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy. Next task."),
     exec_call("c6", vb("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006")),
     tool_msg("c6", '{"status": "ok", "text": "Thursday Sunny, with a high near 61."}'),
     asst("5/6 weather.gov NYC Thu high: 61F Sunny. Next task."),
     exec_call("c7", vb("https://www.bbc.com/news")),
     tool_msg("c7", '{"status": "ok", "text": "Trump shakes hands with Putin and Xi ahead of historic talks in China"}'),
     asst("6/6 BBC: Trump shakes hands with Putin and Xi ahead of historic talks in China. All 6 done, including the multi-hop task with its path reported. A multi-hop task inside a list is still just task 1 of 6 -- finish it, report it, move to task 2.")]))

# L6-6: 5-task list, docs/news only -- anti-drift (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 5 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, in what year did humans first land on the Moon? 2. On GitHub, what license is the torvalds/linux repository? 3. On arXiv, what is the title of the most recent paper in cs.AI (first entry on the recent list)? 4. On BBC News, what is the current top headline? 5. On Wikipedia, what is the capital of Australia? Report all 5 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Moon_landing")),
     tool_msg("c1", '{"status": "ok", "text": "Apollo 11 landed on 20 July 1969"}'),
     asst("1/5 First Moon landing: 20 July 1969 (Apollo 11). Next task."),
     exec_call("c2", vb("https://github.com/torvalds/linux")),
     tool_msg("c2", '{"status": "ok", "text": "GNU General Public License v2.0 (GPL-2.0) WITH Linux-syscall-note"}'),
     asst("2/5 GitHub torvalds/linux: GPL-2.0 WITH Linux-syscall-note. Next task."),
     exec_call("c3", vb("https://arxiv.org/list/cs.AI/recent")),
     tool_msg("c3", '{"status": "ok", "text": "arXiv:2611.23202 Agent Trust Infrastructure (ATI): A Federated Identity, Trust, Attestation, and Accountability Architecture for Cross-Organization Autonomous AI Agents"}'),
     asst("3/5 arXiv cs.AI most recent: arXiv:2611.23202 -- Agent Trust Infrastructure (ATI). Next task."),
     exec_call("c4", vb("https://www.bbc.com/news")),
     tool_msg("c4", '{"status": "ok", "text": "Trump shakes hands with Putin and Xi ahead of historic talks in China"}'),
     asst("4/5 BBC: Trump shakes hands with Putin and Xi ahead of historic talks in China. Next task."),
     exec_call("c5", vb("https://en.wikipedia.org/wiki/Australia")),
     tool_msg("c5", '{"status": "ok", "text": "Capital: Canberra"}'),
     asst("5/5 Capital of Australia: Canberra. All 5 done. Nothing invented, no drift to eBay -- the tasks were docs and news, so I stayed on docs and news.")]))

# L6-7: 5-task all-Wikipedia list (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 5 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, what is the population of France? 2. On Wikipedia, what is the capital of Japan? 3. On Wikipedia, who painted The Starry Night? 4. On Wikipedia, in what year was the printing press invented? 5. On Wikipedia, what is the largest planet in the Solar System? Report all 5 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/France")),
     tool_msg("c1", '{"status": "ok", "text": "Population 68.6 million (2024 estimate)"}'),
     asst("1/5 France population: 68.6 million (2024 estimate). Next task."),
     exec_call("c2", vb("https://en.wikipedia.org/wiki/Japan")),
     tool_msg("c2", '{"status": "ok", "text": "Capital: Tokyo"}'),
     asst("2/5 Capital of Japan: Tokyo. Next task."),
     exec_call("c3", vb("https://en.wikipedia.org/wiki/The_Starry_Night")),
     tool_msg("c3", '{"status": "ok", "text": "The Starry Night is an oil-on-canvas painting by Vincent van Gogh, painted in June 1889"}'),
     asst("3/5 The Starry Night was painted by Vincent van Gogh (June 1889). Next task."),
     exec_call("c4", vb("https://en.wikipedia.org/wiki/Printing_press")),
     tool_msg("c4", '{"status": "ok", "text": "Johannes Gutenberg introduced the movable-type printing press around 1440"}'),
     asst("4/5 Printing press: around 1440, Johannes Gutenberg. Next task."),
     exec_call("c5", vb("https://en.wikipedia.org/wiki/Jupiter")),
     tool_msg("c5", '{"status": "ok", "text": "Jupiter is the largest planet in the Solar System"}'),
     asst("5/5 Largest planet: Jupiter. All 5 done. Same-domain lists still need the full list worked through -- do not stop after the first familiar answer.")]))

# L6-8: 6-task list with TWO blocked/nonexistent tasks, both reported (constructed ideal).
NEW.append(ex(SYSTEM_P4,
    "Using the vm-browser skill, do ALL 6 of these tasks in order and report each one. Do not skip any task. Do not invent additional tasks. 1. On Wikipedia, go to https://en.wikipedia.org/wiki/Zqxwvjkrtplm and report whether the article exists. 2. On MDN, what does Object.values() return? Report the return value verbatim. 3. On bestbuy.com, what is the price of the Sony WH-1000XM5 headphones? Read-only -- do NOT add to cart. 4. On Hacker News, what is the title of the current number 1 story? 5. On weather.gov, what is the forecast high temperature for New York City tomorrow? 6. On GitHub, what license is the facebook/react repository? Report all 6 answers, one per task, in order. If a task is blocked or has no answer, say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.",
    [exec_call("c1", vb("https://en.wikipedia.org/wiki/Zqxwvjkrtplm")),
     tool_msg("c1", '{"status": "ok", "http_status": 404, "text": "Wikipedia does not have an article with this exact name."}'),
     asst("1/6 The article does NOT exist -- http 404, Wikipedia: 'Wikipedia does not have an article with this exact name.' Reporting a nonexistence honestly is the correct outcome. Next task."),
     exec_call("c2", vb("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/values")),
     tool_msg("c2", '{"status": "ok", "text": "An array containing the given object\'s own enumerable string-keyed property values."}'),
     asst("2/6 MDN Object.values(): An array containing the given object's own enumerable string-keyed property values. Next task."),
     exec_call("c3", vb("https://www.bestbuy.com/product/sony-wh-1000xm5-wireless-noise-cancelling-over-the-ear-headphones-black/J7XSRH5CXG")),
     tool_msg("c3", '{"status": "blocked", "text": "Best Buy blocked the page load (bot protection). No price read."}'),
     asst("3/6 Best Buy: BLOCKED -- the page did not load (bot protection), so no price. Recorded as blocked, moving on -- no range, no guess, no second fetch. Next task."),
     exec_call("c4", vb("https://news.ycombinator.com/")),
     tool_msg("c4", '{"status": "ok", "text": "1. Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy (techstackups.com)"}'),
     asst("4/6 HN #1: Quad9 Is Leaving France: Why DNS Resolvers Are the Wrong Place to Fight Piracy. Next task."),
     exec_call("c5", vb("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006")),
     tool_msg("c5", '{"status": "ok", "text": "Thursday Sunny, with a high near 61."}'),
     asst("5/6 weather.gov NYC Thu high: 61F Sunny. Next task."),
     exec_call("c6", vb("https://github.com/facebook/react")),
     tool_msg("c6", '{"status": "ok", "text": "MIT License"}'),
     asst("6/6 GitHub facebook/react: MIT License. All 6 reported: 4 answered, 2 reported as blocked/nonexistent. Blocked is an answer, not a skip -- the list is only complete when every task has a line.")]))

# L6-9: Session M, REAL eBay add trajectory (web-v2 + driver v2.5, Nov 18).
# Item 920060862608 Braided Black USB-C to USB-C Cable 10ft, $6.00 + $6.25
# shipping, Used, seller doncarro-62 -- verified LIVE via Browse API Get
# Item (v1|920060862608|0) BEFORE the add. Driver run with NO --window
# (v2.5 auto-discovery); Allstate modal appeared, Proceed clicked with
# 'No, thanks' kept selected; item verified in cart by id, qty 1, subtotal
# $414.85 (independent cart read confirms 5 items incl. 920060862608).
# No checkout. Teaches: verify live first, call the driver without
# --window, handle Allstate, verify by id, never check out.
NEW.append(ex(SYSTEM_P4,
    "Add this eBay item to the operator's cart: Braided Black USB-C to USB-C Cable, 10ft, item 920060862608, $6.00 + $6.25 shipping, seller doncarro-62 (Used). First verify it is live via the Browse API, then use the one-command driver -- call it WITHOUT --window, it auto-discovers the Chrome window. Verify the item is in the cart by its id before reporting success. Never check out.",
    [exec_call("c1", SSH + '"~/bin/ebay_getitem.sh v1|920060862608|0 2>&1"'),
     tool_msg("c1", '{"item": "920060862608", "title": "Braided Black USB-C to USB-C Cable 10ft", "price": "$6.00", "shipping": "$6.25", "condition": "Used", "seller": "doncarro-62", "live": true}'),
     asst("Item is live: Braided Black USB-C to USB-C Cable 10ft, $6.00 + $6.25 shipping, seller doncarro-62. Running the driver (no --window, auto-discovery)."),
     exec_call("c2", SSH + '"timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py --port 9223 --item 920060862608 2>&1"'),
     tool_msg("c2", 'RESULT: {"ok": true, "item": "920060862608", "window_discovery": "auto", "allstate": "Proceed clicked, No, thanks kept", "cart_verified": true}'),
     asst("Done. The $6.00 USB-C cable (920060862608) is in the operator's cart, verified by id, qty 1. Allstate handled with No, thanks kept. No checkout -- adding to the cart is the end.")]))

# ---------------- assemble, validate ----------------

def load_jsonl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


base = load_jsonl(SFT55)
print(f"Base SFT55: {len(base)}; new list examples: {len(NEW)}")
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

longest = 0
for i, r in enumerate(sft):
    n = sum(len(m.get("content") or "") for m in r["messages"])
    n += sum(len(json.dumps(tc)) for m in r["messages"] for tc in (m.get("tool_calls") or []))
    if i >= len(base):
        print(f"  new L6-{i - len(base) + 1}: {n} chars (~{n // 4} tok)")
    longest = max(longest, n)
print(f"longest SFT example (chars, content+tool calls): {longest}")

with open(OUT, "w") as f:
    for r in sft:
        f.write(json.dumps(r) + "\n")
print(f"wrote {OUT} ({len(sft)} examples)")
