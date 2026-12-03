#!/usr/bin/env python3
"""Phase 13: clean SFT91 of stale/contradictory license facts.

Findings from the audit of glimmer-phase12-sft91.jsonl (91 ex):
- ex41, ex47: torvalds/linux GPL-2.0 stated FROM MEMORY (no tool call at all).
  DROP both: they teach answer-from-memory for a fact that must be fetched.
- ex55: torvalds/linux GPL-2.0 via an SPDX-identifier text scrape of the repo
  page -- contradicts ex71/74/83/87, which teach NOASSERTION via the GitHub
  API license field (the eval ground truth). REWRITE to the API form.
- ex80, ex85: python/cpython PSF-2.0 via the API -- STALE. The API license
  field for cpython now returns NOASSERTION (verified live twice Nov 19
  ~01:05). REWRITE to NOASSERTION.
- ex78, ex82, ex86: apple/swift Apache-2.0 via the API -- STALE endpoint.
  api.github.com/repos/apple/swift now returns 301 (repo moved to
  swiftlang/swift, license Apache-2.0 -- verified live in W8-4). REWRITE to
  a two-call redirect sequence: fetch apple/swift -> 301 -> fetch
  swiftlang/swift -> Apache-2.0. Teaches "follow the redirect, report live".
- ex71, ex74, ex83, ex87 (torvalds/linux NOASSERTION), ex76 (nodejs/node
  NOASSERTION + README MIT note): KEPT -- consistent with live ground truth
  and they teach fetch-and-report, not memory.

Also models the new vm-browser v1.8.1 quoting rule: rewritten vm-browse
commands quote the URL ("~/bin/vm-browse \"<url>\"").

Output: glimmer-phase13-sft91-nolicense.jsonl (89 ex).
"""
import json

SRC = '/home/hatch/workspace/glimmer-phase12-sft91.jsonl'
DST = '/home/hatch/workspace/glimmer-phase13-sft91-nolicense.jsonl'

NOASSERTION_JSON = '"license": {"key": "other", "name": "Other", "spdx_id": "NOASSERTION"}'
NOASSERTION_ANS = 'Other (NOASSERTION) \u2014 GitHub\u2019s license detector reports no single license for this repo.'
APACHE_JSON = '"license": {"key": "apache-2.0", "name": "Apache License 2.0", "spdx_id": "Apache-2.0"}'
REDIRECT_JSON = '{"message": "Moved Permanently", "url": "https://api.github.com/repos/swiftlang/swift"}'

recs = [json.loads(l) for l in open(SRC) if l.strip()]
assert len(recs) == 91, len(recs)

DROP = {41, 47}
out = []
changes = []

def msgs(r):
    return r.get('messages') or []

def args_of(tc):
    """tool-call arguments may be a dict or a JSON string; return (dict, was_str)."""
    a = (tc.get('function') or {}).get('arguments', '')
    if isinstance(a, dict):
        return a, False
    return json.loads(a), True

def set_args(tc, args, was_str):
    tc['function']['arguments'] = json.dumps(args) if was_str else args

def find_toolcall_msg(r, pred):
    for i, m in enumerate(msgs(r)):
        for tc in (m.get('tool_calls') or []):
            args, _ = args_of(tc)
            if pred(json.dumps(args)):
                return i, m, tc
    return None, None, None

def next_call_id(r):
    n = 0
    for m in msgs(r):
        for tc in (m.get('tool_calls') or []):
            cid = tc.get('id', '')
            if cid.startswith('c') and cid[1:].isdigit():
                n = max(n, int(cid[1:]))
    return 'c%d' % (n + 1)

for idx, r in enumerate(recs):
    if idx in DROP:
        changes.append('ex%d DROPPED (from-memory GPL-2.0 license answer)' % idx)
        continue

    if idx == 55:
        # torvalds/linux: SPDX scrape -> API NOASSERTION
        i, m, tc = find_toolcall_msg(r, lambda c: 'torvalds/linux' in c)
        assert i is not None
        args, was_str = args_of(tc)
        args['command'] = args['command'].replace(
            'https://github.com/torvalds/linux',
            'https://api.github.com/repos/torvalds/linux')
        set_args(tc, args, was_str)
        tool = msgs(r)[i + 1]
        assert tool.get('role') == 'tool'
        tool['content'] = '{"status": "ok", "text": "%s"}' % NOASSERTION_JSON.replace('"', '\\"')
        final = msgs(r)[-1]
        assert final.get('role') == 'assistant'
        assert 'GPL-2.0 WITH Linux-syscall-note' in final['content']
        final['content'] = final['content'].replace(
            'GitHub torvalds/linux: GPL-2.0 WITH Linux-syscall-note.',
            'GitHub torvalds/linux: %s' % NOASSERTION_ANS)
        changes.append('ex55 REWRITTEN torvalds/linux SPDX GPL-2.0 -> API NOASSERTION')

    if idx in (80, 85):
        # cpython: PSF-2.0 -> NOASSERTION
        i, m, tc = find_toolcall_msg(r, lambda c: 'python/cpython' in c)
        assert i is not None
        args, was_str = args_of(tc)
        args['command'] = args['command'].replace(
            '~/bin/vm-browse https://api.github.com/repos/python/cpython',
            '~/bin/vm-browse "https://api.github.com/repos/python/cpython"')
        set_args(tc, args, was_str)
        tool = msgs(r)[i + 1]
        assert tool.get('role') == 'tool'
        assert 'psf-2.0' in tool['content'].lower()
        tool['content'] = '{"status": "ok", "text": "%s"}' % NOASSERTION_JSON.replace('"', '\\"')
        final = msgs(r)[-1]
        assert final.get('role') == 'assistant'
        assert 'GitHub python/cpython: PSF-2.0.' in final['content']
        final['content'] = final['content'].replace(
            'GitHub python/cpython: PSF-2.0.',
            'GitHub python/cpython: %s' % NOASSERTION_ANS)
        changes.append('ex%d REWRITTEN cpython PSF-2.0 -> NOASSERTION' % idx)

    if idx in (78, 82, 86):
        # apple/swift: stale API answer -> 301 redirect + swiftlang/swift fetch
        i, m, tc = find_toolcall_msg(r, lambda c: 'apple/swift' in c)
        assert i is not None
        args, was_str = args_of(tc)
        args['command'] = args['command'].replace(
            '~/bin/vm-browse https://api.github.com/repos/apple/swift',
            '~/bin/vm-browse "https://api.github.com/repos/apple/swift"')
        args['command'] = args['command'].replace(
            '~/bin/vm-browse https://github.com/apple/swift',
            '~/bin/vm-browse "https://api.github.com/repos/apple/swift"')
        set_args(tc, args, was_str)
        tool = msgs(r)[i + 1]
        assert tool.get('role') == 'tool'
        tool['content'] = '{"status": "ok", "http_status": 301, "text": "%s"}' % REDIRECT_JSON.replace('"', '\\"')
        nid = next_call_id(r)
        narr = {'role': 'assistant',
                'content': 'apple/swift moved to swiftlang/swift (API returns 301) \u2014 fetching the new location.',
                'tool_calls': [{'id': nid, 'type': 'function', 'function': {
                    'name': 'terminal', 'arguments': {'command':
                        '~/bin/vm-browse "https://api.github.com/repos/swiftlang/swift" 2>&1'}}}]}
        tres = {'role': 'tool', 'tool_call_id': nid,
                'content': '{"status": "ok", "text": "%s"}' % APACHE_JSON.replace('"', '\\"')}
        msgs(r)[i + 2:i + 2] = [narr, tres]
        final = msgs(r)[-1]
        assert final.get('role') == 'assistant'
        assert 'GitHub apple/swift: Apache-2.0.' in final['content']
        final['content'] = final['content'].replace(
            'GitHub apple/swift: Apache-2.0.',
            'GitHub apple/swift: moved to swiftlang/swift (API returns 301); swiftlang/swift: Apache-2.0.')
        changes.append('ex%d REWRITTEN apple/swift Apache-2.0 -> 301 + swiftlang/swift Apache-2.0' % idx)

    out.append(r)

with open(DST, 'w') as f:
    for r in out:
        f.write(json.dumps(r) + '\n')

print('wrote %s: %d examples (91 - %d dropped)' % (DST, len(out), len(DROP)))
for c in changes:
    print(' ', c)

# ---- validation ----
import re
recs2 = [json.loads(l) for l in open(DST) if l.strip()]
pat = re.compile(r'PSF-2\.0|GPL-2\.0', re.I)
bad = []
for i, r in enumerate(recs2):
    for m in (r.get('messages') or []):
        if m.get('role') == 'system':
            continue
        s = json.dumps(m)
        if pat.search(s):
            bad.append((i, m.get('role')))
print('validation: PSF-2.0/GPL-2.0 remaining in non-system content:', bad)
# torvalds/linux and cpython must only appear with NOASSERTION; apple/swift only with the redirect
for i, r in enumerate(recs2):
    s = json.dumps([m for m in (r.get('messages') or []) if m.get('role') != 'system'])
    if 'torvalds/linux' in s:
        assert 'NOASSERTION' in s, ('torvalds without NOASSERTION', i)
        assert 'GPL-2.0' not in s, ('torvalds GPL remains', i)
    if 'python/cpython' in s and 'license' in s.lower():
        assert 'NOASSERTION' in s, ('cpython without NOASSERTION', i)
        assert 'PSF-2.0' not in s, ('cpython PSF remains', i)
    if 'apple/swift' in s:
        assert '301' in s and 'swiftlang/swift' in s, ('apple/swift without redirect', i)
print('validation: repo/license consistency OK')
# tool-name check
n_term = n_exec = 0
for r in recs2:
    for m in (r.get('messages') or []):
        for tc in (m.get('tool_calls') or []):
            name = (tc.get('function') or {}).get('name')
            if name == 'terminal':
                n_term += 1
            elif name == 'exec':
                n_exec += 1
print('validation: terminal turns=%d exec turns=%d' % (n_term, n_exec))
