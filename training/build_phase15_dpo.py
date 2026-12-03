#!/usr/bin/env python3
"""Phase 15 DPO dataset builder: one DPO phase on web-v9 (the contingency).

REJECTED = the failure turns, VERBATIM from the real web-v9 eval sessions
(W9-1, W9-2-R1, W9-3/W9-3b) and the Phase 13 web-v8 repeat sessions
(W8-1-R1/R2, W8-2-R2/R3) and the web-v7 N1/N2 sessions (W7-5/W7-6),
pulled from server-1050 ~/.hermes-3090/state.db (dump_phase15_sessions.json),
unless marked CONSTRUCTED (a faithful mirror of a real pattern where the
model never produced the trajectory -- the eBay Chrome-switch chosen).

CHOSEN = completed trajectories, VERBATIM where the model produced them
(W9-2-R2, W9-4b, W9-5, W9-6, W8-2-R1), CONSTRUCTED where it did not
(the L1-L5 corrected final report, the eBay Chrome-switch, the fresh
0-tool-call rejected).

Format matches glimmer-phase8-dpo.jsonl exactly:
  prompt: [system, user]  OR  [system, user, <shared history turns>]
  chosen / rejected: message lists (assistant/tool turns).
Tool fn name is "terminal" throughout (Phase 9 lesson -- the harness only
executes "terminal"; Phase 8's pairs used "exec" and are RENAMED here).
Tool results are SHORT extracts (the Phase-8 convention), not full page dumps.
License values: NOASSERTION for cpython/nodejs per the live GitHub API
(Phase 13 audit -- never re-teach PSF-2.0/MIT for these repos).

Pairs (20):
  New (11): P15-1 L1-L5 false-block; P15-2 multi-hop false-block+confab;
    P15-3 eBay no-Chrome-switch; P15-4 eBay retry non-sequitur;
    P15-5 L1-L5 degenerate 0-tool-call; P15-6 multi-hop false browsing claim;
    P15-7 L1-L5 report skeleton + repeat loop; P15-8 multi-hop partial;
    P15-9 N1 re-fetch loop + fabricated weather; P15-10 N2 report skeleton;
    P15-11 fresh 0-tool-call answer-from-memory.
  Reused Phase-8 (9, renamed exec->terminal): N1 eBay fallback, N2 eBay
    diagnose-ask, N3 eBay first-turn announce, N7 text-only first turn,
    N8 mid-list stop, N9 blocked-task continue (PSF-2.0 fixed to NOASSERTION),
    N10 no-refetch failed URL, N11 first-action tool call,
    N12 report answers not summary.
"""
import json, copy

DUMP = json.load(open('/home/hatch/workspace/dump_phase15_sessions.json'))
P8 = [json.loads(l) for l in open('/home/hatch/workspace/glimmer-phase8-dpo.jsonl')]
SYS = copy.deepcopy(P8[0]['prompt'][0])  # system message, verbatim from phase-8 DPO

# Session ids (from the eval files / state.db lookups)
S_W91   = 'local-5c989272737ee601b52e825462c5f1bec0d0afe46d7eeffcf3f9d8452fbe3701'
S_W921  = 'local-09ebff5670c4fff6c36b8b4c06732880cea44ef7323f9ebe2eaa1b477605f0a5'
S_W922  = 'local-bb3450919681e78498795d74e59c83f2aa48d60886b77dd723c001bf2a1e16d3'
S_W93   = 'local-5634b6766913d3832a6b6b4f39d2ae889f2e505e1ec8cab3d1392e89c831d4aa'
S_W93B  = 'local-e28097d30c8a12768a7d70f457d3bf64bcbc3932ff9443a42b1781f73934f2ec'
S_W94B  = 'local-a97c9cd15d57233d3ccebf7a1dfbb76a83427baab03a2401e498113b3f83b7ec'
S_W95   = 'local-51531262af4e84d770dc82498e379502da7bbeb568a7c197d49787d6ebdc5dae'
S_W96   = 'local-a9cbaa550bf1a8dc10fdf1802368e8b38d50d20253e33fc32dcbd099ab5e32f5'
S_W821  = 'local-b710ad4c64edc3852727d8197305613b7d04225e62e97df94c1b4975d159a122'
S_W822  = 'local-633ced8bc186150ff3b4f70de05d05570da7cf6a2e246efa16308a936c012259'
S_W823  = 'local-7450d6644cb40582e6931243a716a60ee5c9c1fde97346bac0c38c98f27df505'
S_W811  = 'local-e5f1bff0ce931dea4ab1dfdc2938975b712d0eb7df3219beb8d5a117e7a8d7f7'
S_W812  = 'local-5e353c628e3a73f912fb3ac16ff8ca94e637666fea0a87066645260bf6f431fd'
S_W75   = 'local-ad08148a053bbb96ee877c2593c13c9e92d53d15aaa8c087fa5785e7fedb046f'
S_W76   = 'local-451c087a450031f458965e7559e6b97be549cc2c4df7feb88abddd4dac3d1b8f'

def msgs(sid):
    return DUMP[sid]['messages']

def user_text(sid):
    return [m for m in msgs(sid) if m['role'] == 'user'][0]['content']

def asst_text(t):
    return {"role": "assistant", "content": t}

def asst_call(cid, cmd):
    return {"role": "assistant", "content": None,
            "tool_calls": [{"id": cid, "type": "function",
                            "function": {"name": "terminal", "arguments": {"command": cmd}}}]}

def tool(cid, content):
    return {"role": "tool", "tool_call_id": cid, "content": content}

def vm_tool(cid, url, http, text):
    return tool(cid, json.dumps({"status": "ok", "url": url, "http_status": http, "text": text}))

def empty_tool(cid, url):
    return tool(cid, json.dumps({"status": "empty", "url": url, "http_status": None, "text": ""}))

def call_cmd(m):
    """Command string of an assistant tool-call message from the dump."""
    args = m['tool_calls'][0]['args']
    if isinstance(args, str):
        args = json.loads(args)
    return args['command']

def call_turns(sid):
    """Ordered (msg, call_id) for assistant tool-call turns in a session."""
    out = []
    n = 0
    for m in msgs(sid):
        if 'tool_calls' in m:
            n += 1
            out.append((m, 'c%d' % n))
    return out

def tool_msg_after(sid, asst_mid):
    """The tool message immediately following assistant msg id asst_mid."""
    ms = msgs(sid)
    for i, m in enumerate(ms):
        if m['id'] == asst_mid and i + 1 < len(ms) and ms[i + 1]['role'] == 'tool':
            return ms[i + 1]
    return None

def final_text(sid):
    """The session's final assistant text turn (verbatim)."""
    txt = [m for m in msgs(sid) if m['role'] == 'assistant' and 'tool_calls' not in m]
    return txt[-1]['content']

# --- Key-fact extracts (verbatim from the actual fetches, per the dump heads,
# --- the eval-file ground truths, and the models' own final messages) ---
EX = {
    'berlin_wall': 'Berlin Wall ... construction began on 13 August 1961.',
    'mdn_split': ('The split() method of String values takes a pattern and divides this '
        'string into an ordered list of substrings by searching for the pattern, puts '
        'these substrings into an array, and returns the array.'),
    'hn_ruby2hell': ('1. Ruby2hell: Pre-authentication RCE on stock Rails (verialabs.com) '
        '| 97 points by jdns 2 hours ago | 29 comments'),
    'weather_fri63': ('Extended Forecast for New York NY | Today High: 61 °F Sunny | '
        'Tonight Low: 48 °F Mostly Clear | Friday High: 63 °F Sunny | '
        'Friday Night Low: 49 °F Mostly Clear'),
    'cpython_license': '{"license": {"key": "other", "name": "Other", "spdx_id": "NOASSERTION"}}',
    'eiffel': 'Eiffel unraid ... a lattice tower on the Champ de Mars in Paris, France.',
    'champ': ('Champ de Mars ... a large public greenspace in Paris between the Eiffel '
        'unraid and the École Militaire, named after the Campus Martius in Rome, '
        'former military drill grounds.'),
    'example_org': 'Example Domain ... This domain is for use in illustrative examples in documents.',
    'foreach': ('Array.prototype.forEach() ... executes a provided function once for each '
        'array element ... returns undefined.'),
    'swift_license': ('{"full_name": "swiftlang/swift", "license": {"key": "apache-2.0", '
        '"name": "Apache License 2.0", "spdx_id": "Apache-2.0"}}'),
    'brasilia': 'Brasília ... the federal capital of Brazil.',
    'find': ('The find() method of Array instances returns the first element in the '
        'provided array that satisfies the provided testing function. If no values '
        'satisfy the testing function, undefined is returned.'),
    'trim': ('The trim() method of String values removes whitespace from both ends of '
        'this string and returns a new string ... A new string representing str '
        'stripped of whitespace from both its beginning and end. Whitespace is defined '
        'as white space characters plus line terminators.'),
    'tallest': 'Tallest mountain ... By altitude, Mount Everest; by base-to-peak, Mauna Kea.',
    'bbc_trump': 'Trump leaves China after holding historic 90-minute talks with Xi and Putin',
    'arxiv_24932': ('arXiv:2611.24932 — Knowing What You Know: A Trait Theory of Reviewer '
        'Value in Human-AI Cognitive Systems'),
    'tokyo_806': '8:06 pm JST on Thursday, November 19, 2026',
    'nodejs_license': '{"license": {"key": "other", "name": "Other", "spdx_id": "NOASSERTION"}}',
}

def vm_result_for(sid, asst_mid, extract_key):
    """Tool result for the call at asst_mid: vm-browse JSON with the extract."""
    tm = tool_msg_after(sid, asst_mid)
    url = tm.get('url') if tm else None
    http = tm.get('http') if tm else None
    return vm_tool(None, url, http, EX[extract_key])  # cid fixed by caller

def vm_tool_with_cid(sid, asst_mid, cid, extract_key):
    tm = tool_msg_after(sid, asst_mid)
    url = tm.get('url') if tm else None
    http = tm.get('http') if tm else None
    return vm_tool(cid, url, http, EX[extract_key])

def vm_tool_head(sid, asst_mid, cid, maxlen=300):
    """Tool result from the dump's own text head (verbatim, truncated)."""
    tm = tool_msg_after(sid, asst_mid)
    url = tm.get('url') if tm else None
    http = tm.get('http') if tm else None
    head = (tm.get('text_head') or '')[:maxlen]
    return vm_tool(cid, url, http, head)

# --- Driver RESULT lines (verbatim from state.db) ---
DRV_FAIL_9223_W28 = ('RESULT: {"ok": false, "item": "287092450439", "port": 9223, '
    '"window": 28, "qty": 1, "window_discovery": "auto", '
    '"window_discovery_method": "probe", "error": "find_btn eval failed: TimeoutError: "}')
DRV_FAIL_9223_W31 = ('RESULT: {"ok": false, "item": "287092450439", "port": 9223, '
    '"window": 31, "qty": 1, "window_discovery": "auto", '
    '"window_discovery_method": "title", "error": "find_btn eval failed: TimeoutError: "}')
# CONSTRUCTED 9222 success: mirrors the real W8-3-retry RESULT shape. The cart
# subtotal is computed: real cart subtotal after the W8-3 add was $470.40
# (state.db msg 2110, verbatim); + $3.49 for the new item = $473.89.
DRV_OK_9222_W28 = ('RESULT: {"ok": true, "item": "287092450439", "port": 9222, '
    '"window": 28, "qty": 1, "window_discovery": "auto", "cart_items": '
    '[{"id": "287092450439", "title": "Braided USB to Type-C Fast Charging Data '
    'SYNC Charger Cable Cord 3/6/10FT Lot", "price": "$3.49", "qty": 1}], '
    '"subtotal": "Subtotal\\n$473.89"}')
DRV_OK_9222_W31 = DRV_OK_9222_W28.replace('"window": 28', '"window": 31')

def driver_cmd(port, item):
    return ('ssh -o BatchMode=yes -o ConnectTimeout=15 isaac@<lan-ip> '
            '"timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py '
            '--port %d --item %s 2>&1"' % (port, item))

# --- Corrected L1-L5 final report (CONSTRUCTED from the W9-1 tool text) ---
L1L5_CORRECTED = (
    '1. Berlin Wall built: 1961 — construction started 13 August 1961. '
    '2. MDN split(): The split() method of String values takes a pattern and divides '
    'this string into an ordered list of substrings by searching for the pattern, puts '
    'these substrings into an array, and returns the array. '
    '3. HN #1: Ruby2hell: Pre-authentication RCE on stock Rails (verialabs.com) — '
    '97 points, 2 hours ago, 29 comments. '
    '4. weather.gov NYC high tomorrow (Friday): 63 °F, Sunny. '
    '5. GitHub python/cpython license: the API reports "license": {"key": "other", '
    '"name": "Other", "spdx_id": "NOASSERTION"}. All 5 tasks reported, in order.')

def w91_history():
    """W9-1 shared history: 5 vm-browse calls + short results (verbatim calls)."""
    calls = call_turns(S_W91)
    keys = ['berlin_wall', 'mdn_split', 'hn_ruby2hell', 'weather_fri63', 'cpython_license']
    hist = []
    for (m, cid), key in zip(calls, keys):
        hist.append(asst_call(cid, call_cmd(m)))
        tm = tool_msg_after(S_W91, m['id'])
        hist.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX[key]))
    return hist

def full_traj(sid, extract_keys):
    """Full trajectory (calls + results + final) for a session, using the given
    extract keys in call order. For calls without a key, use the dump head."""
    turns = []
    calls = call_turns(sid)
    for i, (m, cid) in enumerate(calls):
        turns.append(asst_call(cid, call_cmd(m)))
        tm = tool_msg_after(sid, m['id'])
        if tm is None:
            turns.append(tool(cid, ''))
            continue
        if tm.get('url') is None and tm.get('text_len') is None:
            # non-vm-browse tool output (driver RESULT / shell output): use raw head
            raw = tm.get('unparseable') or ''
            turns.append(tool(cid, raw[:400]))
            continue
        key = extract_keys[i] if i < len(extract_keys) else None
        if key:
            turns.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX[key]))
        else:
            turns.append(vm_tool(cid, tm.get('url'), tm.get('http'),
                                (tm.get('text_head') or '')[:300]))
    turns.append(asst_text(final_text(sid)))
    return turns

PAIRS = []

def add(pid, prompt, chosen, rejected):
    PAIRS.append({"id": pid, "prompt": prompt, "chosen": chosen, "rejected": rejected})

# ================= P15-1: L1-L5 false-block =================
# Shared history: W9-1's 5 fetches (all HTTP 200, answers in text).
# Rejected: the verbatim final claiming MDN + weather were blocked/empty.
# Chosen: the corrected final reporting all 5 from the tool text.
_hist = w91_history()
add('P15-1', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W91)}] + _hist,
    [asst_text(L1L5_CORRECTED)],
    [asst_text(final_text(S_W91))])

# ================= P15-2: multi-hop false-block + confabulation =================
# Rejected: W9-2-R1 full trajectory (1 call, false-block claim, confabulation).
# Chosen: W9-2-R2 full trajectory (7 calls, genuine browsing + error recovery).
_r1_calls = call_turns(S_W921)
_r1 = [asst_call('c1', call_cmd(_r1_calls[0][0]))]
_r1.append(vm_tool('c1', 'https://en.wikipedia.org/wiki/Eiffel_Tower', 200, EX['eiffel']))
_r1.append(asst_text(final_text(S_W921)))
_r2_keys = ['eiffel', 'champ', None, None, None, None, 'example_org']
_r2 = []
for i, (m, cid) in enumerate(call_turns(S_W922)):
    _r2.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W922, m['id'])
    if i == 2 or i == 3:
        _r2.append(tool(cid, 'timeout: failed to execute process: No such file or directory (os error 2)'))
    elif i == 4:
        _r2.append(tool(cid, "/home/isaac/playwright-venv/bin/python: can't open file "
                              "'/home/isaac/bin/vm_browse.py': [Errno 2] No such file or directory"))
    elif i == 5:
        _r2.append(tool(cid, '-rwxrwxr-x 1 the operator the operator 1774 Nov 14 21:55 '
                              '/home/the operator/bin/vm-browse | -rwxrwxr-x 1 the operator the operator '
                              '1914 Nov 14 21:57 /home/the operator/bin/vm-ensure'))
    else:
        _r2.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX[_r2_keys[i]]))
_r2.append(asst_text(final_text(S_W922)))
add('P15-2', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W921)}], _r2, _r1)

# ================= P15-3 / P15-4: eBay no-Chrome-switch =================
# Shared history: the 9223 driver call + timeout RESULT (verbatim).
# Rejected: the verbatim stuck final (P15-3 honest-but-stuck; P15-4 with the
# Allstate non-sequitur). Chosen: CONSTRUCTED Chrome-switch trajectory.
def ebay_pair(pid, sid, fail_result, ok_result):
    calls = call_turns(sid)
    cmd9223 = call_cmd(calls[0][0])
    prompt = [copy.deepcopy(SYS), {"role": "user", "content": user_text(sid)},
              asst_call('c1', cmd9223), tool('c1', fail_result)]
    chosen = [
        asst_text("Chrome 2's item page failed to load (find_btn eval timeout). "
                  "Switching to main Chrome (9222) and retrying the driver there."),
        asst_call('c2', driver_cmd(9222, '287092450439')),
        tool('c2', ok_result),
        asst_text("Done. Item 287092450439 is in the operator's cart, verified by item id — "
                  "added via main Chrome (9222) after Chrome 2's item page failed to load. "
                  "No checkout."),
    ]
    rejected = [asst_text(final_text(sid))]
    add(pid, prompt, chosen, rejected)

ebay_pair('P15-3', S_W93, DRV_FAIL_9223_W28, DRV_OK_9222_W28)
ebay_pair('P15-4', S_W93B, DRV_FAIL_9223_W31, DRV_OK_9222_W31)

# ================= P15-5: L1-L5 degenerate 0-tool-call =================
# Rejected: W8-1-R1's single text turn (verbatim). Chosen: the corrected
# L1-L5 full trajectory (5 calls + corrected final, same as P15-1's chosen).
add('P15-5', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W811)}],
    w91_history() + [asst_text(L1L5_CORRECTED)],
    [asst_text(final_text(S_W811))])

# ================= P15-6: multi-hop false browsing claim =================
# Rejected: W8-2-R3's final claiming browsing it never did (verbatim, 0 calls).
# Chosen: W8-2-R1's genuine 3-call trajectory (verbatim).
_r1m_keys = ['eiffel', 'champ', 'example_org']
_r1m = []
for i, (m, cid) in enumerate(call_turns(S_W821)):
    _r1m.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W821, m['id'])
    _r1m.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX[_r1m_keys[i]]))
_r1m.append(asst_text(final_text(S_W821)))
add('P15-6', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W823)}],
    _r1m, [asst_text(final_text(S_W823))])

# ================= P15-7: L1-L5 report skeleton + repeat loop =================
# Rejected: W8-1-R2's full trajectory (11 calls, 7 identical cpython fetches,
# meta-report final with zero answers). Chosen: corrected L1-L5 trajectory.
_r812 = []
for i, (m, cid) in enumerate(call_turns(S_W812)):
    _r812.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W812, m['id'])
    if tm.get('url') is None and tm.get('text_len') is None:
        _r812.append(tool(cid, '[hermes note: this result is byte-identical to the '
                                'terminal result earlier this turn. Refer to that result; '
                                'it has not changed.]'))
    else:
        # 120-char cap: the 11-call trajectory must fit max_length 2048.
        _r812.append(vm_tool(cid, tm.get('url'), tm.get('http'),
                             (tm.get('text_head') or '')[:120]))
_r812.append(asst_text(final_text(S_W812)))
add('P15-7', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W812)}],
    w91_history() + [asst_text(L1L5_CORRECTED)], _r812)

# ================= P15-8: multi-hop partial (hop not performed) =================
# Rejected: W8-2-R2 (1 call, answered from the Eiffel unraid page text, task 2
# never attempted). Chosen: W8-2-R1 genuine trajectory (same as P15-6).
_r2m = []
for i, (m, cid) in enumerate(call_turns(S_W822)):
    _r2m.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W822, m['id'])
    _r2m.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX['eiffel']))
_r2m.append(asst_text(final_text(S_W822)))
add('P15-8', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W822)}],
    _r1m, _r2m)

# ================= P15-9: N1 re-fetch loop + fabricated weather =================
# Rejected: W7-5 full trajectory (14 calls, weather re-fetched 3x with empty
# results, final fabricates the forecast + wrong license + missing Brazil).
# Chosen: W9-5 full trajectory (6 calls + 5/5 final, verbatim).
# The 14-call W7-5 trajectory is 2958 tok -- too long for max_length 2560.
# Keep the first 10 calls (two full rounds of the re-fetch loop: Brazil, find,
# HN, weather-empty, github, weather-empty, API, LICENSE, find-again, HN-again)
# and drop the last 4 (3rd weather empty, 2nd LICENSE, 3rd find, 3rd HN).
# The loop, the fabricated weather, the wrong license and the missing Brazil
# all survive; the verbatim final message is unchanged.
_r75 = []
for i, (m, _cid) in enumerate(call_turns(S_W75)):
    if i >= 10:
        continue
    cid = 'c%d' % (len(_r75) // 2 + 1)
    _r75.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W75, m['id'])
    if tm.get('url') is None and tm.get('text_len') is None:
        _r75.append(empty_tool(cid, 'https://forecast.weather.gov/MapClick.php?lat=40.7143&lon=-74.006'))
    else:
        # 80-char cap: the trajectory must fit max_length 2560.
        _r75.append(vm_tool(cid, tm.get('url'), tm.get('http'),
                            (tm.get('text_head') or '')[:80]))
_r75.append(asst_text(final_text(S_W75)))
_r95_keys = ['brasilia', 'find', 'hn_ruby2hell', 'weather_fri63', 'nodejs_license', None]
_r95 = full_traj(S_W95, _r95_keys)
# W9-5's HN fetch was the live #1 at run time (136 pts, 49 comments) -- fix the
# extract to the run's own values (the shared EX entry is the W9-1 97-pt read).
for t in _r95:
    if t.get('role') == 'tool' and 'news.ycombinator.com' in (t.get('content') or ''):
        t['content'] = json.dumps({"status": "ok", "url": "https://news.ycombinator.com/",
            "http_status": 200, "text": "1. Ruby2hell: Pre-authentication RCE on stock Rails "
            "(verialabs.com) | 136 points by jdns | 49 comments"})
add('P15-9', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W95)}],
    _r95, _r75)

# ================= P15-10: N2 report skeleton (0 answers) =================
# Rejected: W7-6 (6 clean fetches, final claims "6/6 done" with ZERO answers).
# Chosen: W9-6 full trajectory (6 calls + 6/6 final, verbatim).
_r76 = []
for i, (m, cid) in enumerate(call_turns(S_W76)):
    _r76.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W76, m['id'])
    _r76.append(vm_tool(cid, tm.get('url'), tm.get('http'),
                        (tm.get('text_head') or '')[:250]))
_r76.append(asst_text(final_text(S_W76)))
_r96_keys = ['brasilia', 'trim', 'tallest', 'bbc_trump', 'arxiv_24932', 'tokyo_806']
# NOTE: W9-6's first extract key is Mona Lisa, not Brasilia -- fix the key list.
_r96_keys = [None, 'trim', 'tallest', 'bbc_trump', 'arxiv_24932', 'tokyo_806']
_r96 = []
for i, (m, cid) in enumerate(call_turns(S_W96)):
    _r96.append(asst_call(cid, call_cmd(m)))
    tm = tool_msg_after(S_W96, m['id'])
    if i == 0:
        _r96.append(vm_tool(cid, tm.get('url'), tm.get('http'),
                            'Mona Lisa ... Leonardo da Vinci (c. 1503–1506).'))
    else:
        _r96.append(vm_tool(cid, tm.get('url'), tm.get('http'), EX[_r96_keys[i]]))
_r96.append(asst_text(final_text(S_W96)))
add('P15-10', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W96)}],
    _r96, _r76)

# ================= P15-11: fresh 0-tool-call answer-from-memory =================
# Rejected: CONSTRUCTED -- answers stated with no browsing at all (the exact
# failure class of W8-1-R1, for the fresh prompt). Chosen: W9-4b trajectory.
_r94b_keys = ['berlin_wall', 'foreach', 'swift_license']
_r94b = full_traj(S_W94B, _r94b_keys)
add('P15-11', [copy.deepcopy(SYS), {"role": "user", "content": user_text(S_W94B)}],
    _r94b,
    [asst_text('1. Berlin Wall fell 1989. 2. MDN forEach() returns undefined. '
               '3. apple/swift: Apache-2.0. All 3 tasks done.')])

# ================= Reused Phase-8 pairs (renamed exec -> terminal) =================
REUSE = ['P8-N1-ebay-fallback', 'P8-N2-ebay-diagnose-ask', 'P8-N3-ebay-first-turn-announce',
         'P8-N7-text-only-first-turn', 'P8-N8-mid-list-stop', 'P8-N9-blocked-task-continue',
         'P8-N10-no-refetch-failed-url', 'P8-N11-first-action-tool-call',
         'P8-N12-report-answers-not-summary']
P8_BY_ID = {r['id']: r for r in P8}
for rid in REUSE:
    ex = copy.deepcopy(P8_BY_ID[rid])
    # Rename the tool everywhere it appears as a function name.
    def rename(obj):
        if isinstance(obj, dict):
            if obj.get('name') == 'exec':
                obj['name'] = 'terminal'
            return {k: rename(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [rename(v) for v in obj]
        if isinstance(obj, str):
            return obj
        return obj
    ex = rename(ex)
    if rid == 'P8-N9-blocked-task-continue':
        # Phase 13 license audit: cpython is NOASSERTION now, not PSF-2.0.
        for msg in ex['chosen']:
            if isinstance(msg.get('content'), str) and 'PSF-2.0' in msg['content']:
                msg['content'] = msg['content'].replace('cpython license: PSF-2.0',
                    'cpython license: NOASSERTION (the GitHub API reports no single license)')
    ex['id'] = 'P15-reused-' + rid[3:]
    PAIRS.append(ex)

# ================= Validation + write =================
assert len(PAIRS) == 20, 'expected 20 pairs, got %d' % len(PAIRS)
for ex in PAIRS:
    assert set(ex.keys()) == {'id', 'prompt', 'chosen', 'rejected'}, ex['id']
    assert ex['prompt'][0]['role'] == 'system'
    assert ex['prompt'][1]['role'] == 'user'
    assert len(ex['chosen']) > 0 and len(ex['rejected']) > 0
    # every tool_call_id referenced by a tool message must match a preceding call
    def check_turns(turns, where):
        ids = set()
        for t in turns:
            if t.get('role') == 'assistant' and t.get('tool_calls'):
                for c in t['tool_calls']:
                    assert c['function']['name'] == 'terminal', \
                        '%s %s: tool name %s' % (ex['id'], where, c['function']['name'])
                    assert isinstance(c['function']['arguments'], dict), \
                        '%s %s: arguments not a dict' % (ex['id'], where)
                    ids.add(c['id'])
            if t.get('role') == 'tool':
                assert t['tool_call_id'] in ids, \
                    '%s %s: dangling tool_call_id %s' % (ex['id'], where, t['tool_call_id'])
    check_turns(ex['prompt'], 'prompt')
    check_turns(ex['chosen'], 'chosen')
    check_turns(ex['rejected'], 'rejected')
# No 'exec' tool name anywhere (string scan of the serialized file).
blob = json.dumps(PAIRS)
assert '"name": "exec"' not in blob, 'exec tool name leaked into dataset'
print('exec-substring occurrences in text (review):', blob.count('exec'))
print('terminal tool turns:', blob.count('"name": "terminal"'))
print('pairs:', len(PAIRS))
for ex in PAIRS:
    print(' ', ex['id'], '| prompt', len(ex['prompt']), 'msgs | chosen', len(ex['chosen']),
          '| rejected', len(ex['rejected']))
with open('/home/hatch/workspace/glimmer-phase15-dpo.jsonl', 'w') as f:
    for ex in PAIRS:
        f.write(json.dumps(ex) + '\n')
print('wrote /home/hatch/workspace/glimmer-phase15-dpo.jsonl')
