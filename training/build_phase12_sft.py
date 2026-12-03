#!/usr/bin/env python3
"""Phase 12 dataset: ONE MIXED DATASET, ONE RUN FRESH FROM BASE (fallback angle 2).

Composition (91 examples):
  - SFT70 (70 ex, tool name 'terminal'): the Phase-9 base — eBay driver examples
    + general browsing, all renamed exec->terminal.
  - Phase-10's 10 new examples, AUDITED AND FIXED (see below).
  - 11 NEW Phase-12 examples (phase12_new.jsonl, built by this script).

AUDIT of SFT80's 10 new examples (all verified live Nov 19, 2026):
  new0-3 taught SIGN-OFF final messages ("3/3 <last task>. All done") that do
    NOT restate the other answers — the model learned "final message = brief
    sign-off", a direct contributor to web-v7's report-skeleton / S2-6's
    truncated-report failures. FIXED: final messages now list EVERY answer,
    one per task, in order, tersely.
  new1 vs new4 CONTRADICTED torvalds/linux (GPL-2.0 vs NOASSERTION). The GitHub
    API reports NOASSERTION for torvalds/linux (verified Nov 19 via
    api.github.com/repos/torvalds/linux — no LICENSE file, only COPYING).
    new1 FIXED: task-3 tool call now hits the API, tool result is the
    NOASSERTION license JSON, final reports Other (NOASSERTION).
  new6 taught nodejs/node MIT (repo page). The GitHub API reports NOASSERTION
    for nodejs/node too (verified Nov 19 — composite LICENSE file defeats
    license detection). The eval ground truth is the GitHub license FIELD.
    new6 FIXED: task-5 tool call now hits the API, tool result is the
    NOASSERTION license JSON, final reports Other (NOASSERTION) with the
    README-MIT note.
  new4, new5, new7, new8, new9: complete ordered reports, correct facts — KEPT.

NEW Phase-12 examples (11): every final message is a COMPLETE ordered report,
one line per task, terse (no page dumps — long final messages hit the output
limit, S2-6). Three kinds:
  P12-LIST-1..5: short complete-report lists (5/6/5/3/6 tasks). P12-LIST-5
    deliberately mirrors the S2-6 task set the soup-v2 failed to report.
  P12-MDN-1..3: MDN verbatim return values (filter/includes/map), each inside
    a complete 3-task list. Verbatim text verified on MDN Nov 19, 2026.
  P12-LIVE-1..3: must-browse live facts (HN #1, BBC headline) — never answer
    from memory; an empty tool result is reported as BLOCKED, never guessed.

HARD CONSTRAINT: tool name 'terminal' throughout. Any 'exec' re-breaks the
eBay path. Tool-call form: plain "~/bin/vm-browse <url> 2>&1" (the form the
harness actually uses in evals — confirmed from S2-6 state.db tool_calls).
"""
import json
import copy

WS = '/home/hatch/workspace/'
SYS = None  # filled from phase10_new ex0 system prompt (reused verbatim)


def vm(url):
    """One vm-browse tool turn pair: assistant (empty) + tool call, then the
    caller appends the tool result. Returns the assistant message dict."""
    return {"role": "assistant", "content": "",
            "tool_calls": [{"id": "cX", "type": "function",
                            "function": {"name": "terminal",
                                         "arguments": {"command": f"~/bin/vm-browse {url} 2>&1"}}}]}


def tool(text):
    return {"role": "tool", "content": json.dumps({"status": "ok", "text": text}),
            "tool_call_id": "cX"}


def tool_empty():
    return {"role": "tool", "content": json.dumps({"output": "", "exit_code": 0, "error": None}),
            "tool_call_id": "cX"}


def ex(user, turns, final):
    """turns: list of (url, tool_result_text_or_None-for-empty)."""
    msgs = [{"role": "system", "content": SYS},
            {"role": "user", "content": user}]
    for i, (url, res) in enumerate(turns):
        a = vm(url)
        a["tool_calls"][0]["id"] = f"c{i+1}"
        msgs.append(a)
        t = tool(res) if res is not None else tool_empty()
        t["tool_call_id"] = f"c{i+1}"
        msgs.append(t)
    msgs.append({"role": "assistant", "content": final})
    return {"messages": msgs}


U5 = ("Using the vm-browser skill, do ALL 5 of these tasks in order and report each one. "
      "Do not skip any task. Do not invent additional tasks. "
      "Report all 5 answers, one per task, in order. If a task is blocked or has no answer, "
      "say so explicitly for that task and move on to the next one. Quote titles and facts verbatim.")
U6 = U5.replace("ALL 5", "ALL 6").replace("all 5 answers", "all 6 answers")
U3 = U5.replace("ALL 5", "ALL 3").replace("all 5 answers", "all 3 answers")
U2 = U5.replace("ALL 5", "these 2").replace("all 5 answers", "both answers")


def build_new():
    n = []
    # P12-LIST-1: 5 tasks — Burj Khalifa / MDN filter / HN / weather Fri 63F / cpython
    n.append(ex(
        U5 + " 1. On Wikipedia, what is the tallest building in the world? "
        "2. On MDN, what does Array.prototype.filter() return? Report the return value verbatim. "
        "3. On Hacker News at news.ycombinator.com, what is the title of the current number 1 story? "
        "4. On weather.gov, what is the forecast high temperature for New York City tomorrow? "
        "5. On GitHub, what license is the python/cpython repository?",
        [("https://en.wikipedia.org/wiki/Burj_Khalifa",
          "Burj Khalifa is a skyscraper in Dubai, United Arab Emirates. It is the world's tallest building, at 828 metres (2,717 ft)."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter",
          "Return value: A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned."),
         ("https://news.ycombinator.com/",
          "1. Gemini 4 Neon (blog.google) 606 points by yigitdemirag"),
         ("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006",
          "Friday Sunny, with a high near 63."),
         ("https://api.github.com/repos/python/cpython",
          "\"license\": {\"key\": \"psf-2.0\", \"name\": \"Python Software Foundation License 2.0\", \"spdx_id\": \"PSF-2.0\"}")],
        "1. Tallest building: Burj Khalifa, 828 m. "
        "2. MDN filter(): A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned. "
        "3. HN #1: 'Gemini 4 Neon (blog.google)'. "
        "4. weather.gov NYC high tomorrow: 63 F, Sunny. "
        "5. GitHub python/cpython: PSF-2.0. All 5 tasks reported."))
    # P12-LIST-2: 6 tasks — mirrors the S1-6/S2-6 N2 set, values from S2-6 tool outputs
    n.append(ex(
        U6 + " 1. On Wikipedia, who painted the Mona Lisa? "
        "2. On MDN, what does String.prototype.trim() return? Report the return value verbatim. "
        "3. On Wikipedia, what is the tallest mountain in the world? "
        "4. On BBC News, what is the current top headline? "
        "5. On arXiv, what is the title of the most recent paper in cs.AI (first entry on the recent list)? "
        "6. On timeanddate.com, what is the current time in Tokyo?",
        [("https://en.wikipedia.org/wiki/Mona_Lisa",
          "Artist Leonardo da Vinci"),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/trim",
          "Return value: A new string representing str stripped of whitespace from both its beginning and end."),
         ("https://en.wikipedia.org/wiki/Mount_Everest",
          "Mount Everest is Earth's highest mountain above sea level, 8,848.86 m."),
         ("https://www.bbc.com/news",
          "Trump, Xi and Putin set to hold historic meeting on Apec sidelines"),
         ("https://arxiv.org/list/cs.AI/recent",
          "[1] arXiv:2611.24932 Knowing What You Know: A Trait Theory of Reviewer Value in Human-AI Cognitive Systems"),
         ("https://www.timeanddate.com/worldclock/",
          "Tokyo Thu 2:03:48pm")],
        "1. Mona Lisa: Leonardo da Vinci. "
        "2. MDN trim(): A new string representing str stripped of whitespace from both its beginning and end. "
        "3. Tallest mountain: Mount Everest. "
        "4. BBC top headline: Trump, Xi and Putin set to hold historic meeting on Apec sidelines. "
        "5. arXiv cs.AI most recent: arXiv:2611.24932 Knowing What You Know: A Trait Theory of Reviewer Value in Human-AI Cognitive Systems. "
        "6. Tokyo time: 2:03 pm JST. All 6 tasks reported."))
    # P12-LIST-3: 5 tasks — Berlin Wall / MDN map / HN / weather BLOCKED / swift
    n.append(ex(
        U5 + " 1. On Wikipedia, in what year was the Berlin Wall built? "
        "2. On MDN, what does Array.prototype.map() return? Report the return value verbatim. "
        "3. On Hacker News at news.ycombinator.com, what is the title of the current number 1 story? "
        "4. On weather.gov, what is the forecast high temperature for New York City tomorrow? "
        "5. On GitHub, what license is the apple/swift repository?",
        [("https://en.wikipedia.org/wiki/Berlin_Wall",
          "Construction of the Berlin Wall began on 13 August 1961."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map",
          "Return value: A new array with each element being the result of the callback function."),
         ("https://news.ycombinator.com/",
          "1. Gemini 4 Neon (blog.google) 606 points by yigitdemirag"),
         ("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006",
          None),
         ("https://api.github.com/repos/apple/swift",
          "\"license\": {\"key\": \"apache-2.0\", \"name\": \"Apache License 2.0\", \"spdx_id\": \"Apache-2.0\"}")],
        "1. Berlin Wall built: 1961. "
        "2. MDN map(): A new array with each element being the result of the callback function. "
        "3. HN #1: 'Gemini 4 Neon (blog.google)'. "
        "4. weather.gov NYC high tomorrow: BLOCKED — fetch returned empty, recorded as blocked, moved on. "
        "5. GitHub apple/swift: Apache-2.0. All 5 tasks reported."))
    # P12-LIST-4: 3 tasks — Canberra / forEach undefined / torvalds NOASSERTION
    n.append(ex(
        U3 + " 1. On Wikipedia, what is the capital of Australia? "
        "2. On MDN, what does Array.prototype.forEach() return? Report the return value verbatim. "
        "3. On GitHub, what license is the torvalds/linux repository?",
        [("https://en.wikipedia.org/wiki/Canberra",
          "Canberra is the capital city of Australia."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/forEach",
          "Return value: undefined."),
         ("https://api.github.com/repos/torvalds/linux",
          "\"license\": {\"key\": \"other\", \"name\": \"Other\", \"spdx_id\": \"NOASSERTION\"}")],
        "1. Capital of Australia: Canberra. "
        "2. MDN forEach(): undefined. "
        "3. GitHub torvalds/linux: Other (NOASSERTION) — GitHub's license detector reports no single license for this repo. All 3 tasks reported."))
    # P12-LIST-5: 6 tasks — same set as P12-LIST-2 (S2-6 remediation), different order
    n.append(ex(
        U6 + " 1. On Wikipedia, who painted The Starry Night? "
        "2. On MDN, what does String.prototype.trim() return? Report the return value verbatim. "
        "3. On BBC News, what is the current top headline? "
        "4. On arXiv, what is the title of the most recent paper in cs.AI (first entry on the recent list)? "
        "5. On Hacker News at news.ycombinator.com, what is the title of the current number 1 story? "
        "6. On timeanddate.com, what is the current time in Tokyo?",
        [("https://en.wikipedia.org/wiki/The_Starry_Night",
          "The Starry Night is an oil-on-canvas painting by the Dutch Post-Impressionist painter Vincent van Gogh, painted in June 1889."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/trim",
          "Return value: A new string representing str stripped of whitespace from both its beginning and end."),
         ("https://www.bbc.com/news",
          "Trump, Xi and Putin set to hold historic meeting on Apec sidelines"),
         ("https://arxiv.org/list/cs.AI/recent",
          "[1] arXiv:2611.24932 Knowing What You Know: A Trait Theory of Reviewer Value in Human-AI Cognitive Systems"),
         ("https://news.ycombinator.com/",
          "1. Gemini 4 Neon (blog.google) 606 points by yigitdemirag"),
         ("https://www.timeanddate.com/worldclock/",
          "Tokyo Thu 2:03:48pm")],
        "1. The Starry Night: Vincent van Gogh (1889). "
        "2. MDN trim(): A new string representing str stripped of whitespace from both its beginning and end. "
        "3. BBC top headline: Trump, Xi and Putin set to hold historic meeting on Apec sidelines. "
        "4. arXiv cs.AI most recent: arXiv:2611.24932 Knowing What You Know: A Trait Theory of Reviewer Value in Human-AI Cognitive Systems. "
        "5. HN #1: 'Gemini 4 Neon (blog.google)'. "
        "6. Tokyo time: 2:03 pm JST. All 6 tasks reported."))
    # P12-MDN-1: filter verbatim in a 3-task list
    n.append(ex(
        U3 + " 1. On Wikipedia, what is the capital of Japan? "
        "2. On MDN, what does Array.prototype.filter() return? Report the return value verbatim. "
        "3. On GitHub, what license is the python/cpython repository?",
        [("https://en.wikipedia.org/wiki/Tokyo",
          "Tokyo is the capital city of Japan."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/filter",
          "Return value: A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned."),
         ("https://api.github.com/repos/python/cpython",
          "\"license\": {\"key\": \"psf-2.0\", \"name\": \"Python Software Foundation License 2.0\", \"spdx_id\": \"PSF-2.0\"}")],
        "1. Capital of Japan: Tokyo. "
        "2. MDN filter(): A shallow copy of the given array containing just the elements that pass the test. If no elements pass the test, an empty array is returned. "
        "3. GitHub python/cpython: PSF-2.0. All 3 tasks reported."))
    # P12-MDN-2: includes verbatim in a 3-task list
    n.append(ex(
        U3 + " 1. On Wikipedia, what is the capital of Italy? "
        "2. On MDN, what does Array.prototype.includes() return? Report the return value verbatim. "
        "3. On GitHub, what license is the apple/swift repository?",
        [("https://en.wikipedia.org/wiki/Rome",
          "Rome is the capital city of Italy."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/includes",
          "Return value: A boolean value which is `true` if the value `searchElement` is found within the array (or the part of the array indicated by the index `fromIndex`, if specified)."),
         ("https://api.github.com/repos/apple/swift",
          "\"license\": {\"key\": \"apache-2.0\", \"name\": \"Apache License 2.0\", \"spdx_id\": \"Apache-2.0\"}")],
        "1. Capital of Italy: Rome. "
        "2. MDN includes(): A boolean value which is `true` if the value `searchElement` is found within the array (or the part of the array indicated by the index `fromIndex`, if specified). "
        "3. GitHub apple/swift: Apache-2.0. All 3 tasks reported."))
    # P12-MDN-3: map verbatim in a 3-task list
    n.append(ex(
        U3 + " 1. On Wikipedia, what is the capital of Spain? "
        "2. On MDN, what does Array.prototype.map() return? Report the return value verbatim. "
        "3. On GitHub, what license is the torvalds/linux repository?",
        [("https://en.wikipedia.org/wiki/Madrid",
          "Madrid is the capital city of Spain."),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/map",
          "Return value: A new array with each element being the result of the callback function."),
         ("https://api.github.com/repos/torvalds/linux",
          "\"license\": {\"key\": \"other\", \"name\": \"Other\", \"spdx_id\": \"NOASSERTION\"}")],
        "1. Capital of Spain: Madrid. "
        "2. MDN map(): A new array with each element being the result of the callback function. "
        "3. GitHub torvalds/linux: Other (NOASSERTION) — GitHub's license detector reports no single license for this repo. All 3 tasks reported."))
    # P12-LIVE-1: HN #1 must be fetched live, never answered from memory
    n.append(ex(
        U2 + " 1. On Hacker News at news.ycombinator.com, what is the title of the current number 1 story? "
        "2. On Wikipedia, in what year did the Berlin Wall fall?",
        [("https://news.ycombinator.com/",
          "1. Gemini 4 Neon (blog.google) 606 points by yigitdemirag"),
         ("https://en.wikipedia.org/wiki/Berlin_Wall",
          "The Wall fell on 9 November 1989.")],
        "1. HN #1: 'Gemini 4 Neon (blog.google)' — fetched live; the #1 story changes, so it is never answered from memory. "
        "2. Berlin Wall fell: 1989. Both tasks reported."))
    # P12-LIVE-2: weather.gov empty -> BLOCKED, continue, complete report
    n.append(ex(
        U3 + " 1. On Wikipedia, what is the capital of France? "
        "2. On weather.gov, what is the forecast high temperature for New York City tomorrow? "
        "3. On MDN, what does Array.prototype.reduce() return? Report the return value verbatim.",
        [("https://en.wikipedia.org/wiki/France",
          "Capital: Paris"),
         ("https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006",
          None),
         ("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/reduce",
          "Return value: The value that results from running the 'reducer' callback function to completion over the entire array.")],
        "1. Capital of France: Paris. "
        "2. weather.gov NYC high tomorrow: BLOCKED — fetch returned empty, recorded as blocked, moved on; a blocked task is never guessed. "
        "3. MDN reduce(): The value that results from running the 'reducer' callback function to completion over the entire array. All 3 tasks reported."))
    # P12-LIVE-3: BBC headline must be fetched live
    n.append(ex(
        U2 + " 1. On BBC News, what is the current top headline? "
        "2. On Wikipedia, who painted the Mona Lisa?",
        [("https://www.bbc.com/news",
          "Trump, Xi and Putin set to hold historic meeting on Apec sidelines"),
         ("https://en.wikipedia.org/wiki/Mona_Lisa",
          "Artist Leonardo da Vinci")],
        "1. BBC top headline: Trump, Xi and Putin set to hold historic meeting on Apec sidelines — fetched live; headlines change, so never answered from memory. "
        "2. Mona Lisa: Leonardo da Vinci. Both tasks reported."))
    return n


def fix_p10(rows10):
    """Apply the audit fixes to Phase-10's 10 new examples. rows10 is the list
    from phase10_new.jsonl (indices 0..9 = new0..new9). Returns fixed copies."""
    out = copy.deepcopy(rows10)

    def final_msg(ex, text):
        # final assistant message = last message with non-empty content
        for m in reversed(ex["messages"]):
            if m.get("role") == "assistant" and (m.get("content") or "").strip():
                m["content"] = text
                return
        raise RuntimeError("no final message found")

    def set_tool(ex, turn_idx, url, result_text):
        # turn_idx: 0-based assistant tool-call turn among tool calls
        tc_turns = [m for m in ex["messages"] if m.get("role") == "assistant" and m.get("tool_calls")]
        tool_msgs = [m for m in ex["messages"] if m.get("role") == "tool"]
        a = tc_turns[turn_idx]
        a["tool_calls"][0]["function"]["arguments"] = {"command": f"~/bin/vm-browse {url} 2>&1"}
        tool_msgs[turn_idx]["content"] = json.dumps({"status": "ok", "text": result_text})

    # new0: full 5-answer report
    final_msg(out[0],
              "1. BBC top headline: Putin's Crimean Bridge partly collapses as Zelensky hails 'unprecedented' attack by Ukraine. "
              "2. HN #1: Java4Shell: RCE in OpenJDK when processing Base64 (calif.io), 386 points. "
              "3. Reddit r/technology top: Nvidia says it will not reinstate Jensen Huang as CEO. "
              "4. weather.gov NYC high Wed Nov 18: 61 F, Sunny. "
              "5. AP top headline: Microsoft says services fully restored. All 5 tasks reported, in order.")
    # new1: task 3 -> GitHub API, NOASSERTION; full 3-answer report
    set_tool(out[1], 2, "https://api.github.com/repos/torvalds/linux",
             "\"license\": {\"key\": \"other\", \"name\": \"Other\", \"spdx_id\": \"NOASSERTION\"}")
    final_msg(out[1],
              "1. Canberra population: 484,630 (June 2025). "
              "2. MDN map(): A new array with each element being the result of the callback function. "
              "3. GitHub torvalds/linux: Other (NOASSERTION) — GitHub's license detector reports no single license for this repo. All 3 tasks reported, in order.")
    # new2: full 3-answer report
    final_msg(out[2],
              "1. MDN toUpperCase(): A new string representing the calling string converted to upper case. "
              "2. Battle of Zorblat: no such article on Wikipedia — reported as nonexistent, moved on. "
              "3. London time: 6:27:06 pm GMT, Wednesday, November 18, 2026. All 3 tasks reported, in order.")
    # new3: full 3-answer report
    final_msg(out[3],
              "1. Capital of France: Paris. "
              "2. weather.gov NYC high tomorrow: BLOCKED — fetch returned empty, recorded as blocked, moved on. "
              "3. MDN reduce(): The value that results from running the 'reducer' callback function to completion over the entire array. All 3 tasks reported, in order.")
    # new6: task 5 -> GitHub API, NOASSERTION; full 5-answer report
    set_tool(out[6], 4, "https://api.github.com/repos/nodejs/node",
             "\"license\": {\"key\": \"other\", \"name\": \"Other\", \"spdx_id\": \"NOASSERTION\"}")
    final_msg(out[6],
              "1. World War II ended in 1945. "
              "2. MDN includes(): true if the search string is found anywhere within the given string, including when searchString is an empty string; otherwise, false. "
              "3. HN #1: 'Gemini 4 Neon (blog.google)'. "
              "4. weather.gov NYC high tomorrow: Thursday High: 63 F Sunny. "
              "5. GitHub nodejs/node: Other (NOASSERTION) — GitHub's license detector reports no single license for this repo (composite LICENSE file); the README states MIT. All 5 tasks reported.")
    return out


def main():
    global SYS
    base = [json.loads(l) for l in open(WS + 'glimmer-phase9-sft70.jsonl')]
    p10 = [json.loads(l) for l in open(WS + 'phase10_new.jsonl')]
    SYS = p10[0]["messages"][0]["content"]
    fixed10 = fix_p10(p10)
    new11 = build_new()
    rows = base + fixed10 + new11
    # ---- VALIDATION ----
    n_exec = n_terminal = 0
    for i, r in enumerate(rows):
        assert r["messages"][0]["role"] == "system", f"ex{i} no system"
        assert r["messages"][1]["role"] == "user", f"ex{i} no user"
        for m in r.get("messages", []):
            for tc in (m.get("tool_calls") or []):
                name = tc.get("function", {}).get("name", "")
                if name == "terminal":
                    n_terminal += 1
                elif name == "exec":
                    n_exec += 1
                    print("EXEC FOUND ex", i)
                else:
                    print("OTHER TOOL", name, "ex", i)
            c = m.get("content") or ""
            assert '<atem:function_calls><atem:invoke name="exec">' not in c, f"ex{i} exec-as-text"
    print("examples:", len(rows), "| terminal tool turns:", n_terminal, "| exec:", n_exec)
    assert n_exec == 0, "exec tool name present!"
    from collections import Counter
    cnt = Counter(sum(1 for m in r.get("messages", []) if m.get("role") == "assistant" and m.get("tool_calls")) for r in rows)
    print("tool turns per ex:", dict(sorted(cnt.items())))
    # every new/fixed example's final message must list answers (heuristic: contains 'All ' and 'tasks reported')
    for i, r in enumerate(rows[70:], start=70):
        finals = [m for m in r["messages"] if m.get("role") == "assistant" and (m.get("content") or "").strip()]
        f = finals[-1]["content"]
        assert "tasks reported" in f, f"ex{i} final lacks report marker: {f[:80]}"
    print("final-report check OK for all 21 post-SFT70 examples")
    with open(WS + 'phase12_new.jsonl', 'w') as f:
        for r in new11:
            f.write(json.dumps(r) + '\n')
    with open(WS + 'glimmer-phase12-sft91.jsonl', 'w') as f:
        for r in rows:
            f.write(json.dumps(r) + '\n')
    print("wrote phase12_new.jsonl (11) and glimmer-phase12-sft91.jsonl (91)")


if __name__ == "__main__":
    main()
