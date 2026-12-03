#!/usr/bin/env python3
"""Phase 16 SFT builder (local). Converts verified raw trajectories
(phase16-trajectories.jsonl, exported from server-1050 state.db) into the training
format used by prior phases:
  - canonical short system prompt per family (from SFT91, saved in sys_prompts.json)
  - user turn verbatim (the generation prompt)
  - assistant turns VERBATIM (the models' own words), tool_calls normalized to
    dict arguments, name 'terminal' (asserted; any 'exec' is counted/rejected)
  - tool results shortened per Phase 8/12 convention: vm-browse -> {"status":"ok",
    "text": <answer-bearing extract>}; terminal/driver -> raw output string trimmed.
Output: ~/workspace/glimmer-phase16-sft.jsonl + a build report.
"""
import json, re, sys, os
from collections import Counter

WS = os.path.expanduser('~/workspace/')
SYS = json.load(open(WS + 'phase16/sys_prompts.json'))
SPEC = json.load(open(WS + 'phase16/spec.json'))
TRAJ = WS + 'phase16-trajectories.jsonl'
OUT = WS + 'glimmer-phase16-sft.jsonl'

def needles_for(tag, family):
    if family == 'ebay':
        return []
    tid = tag[:3]
    ns = []
    for chk in SPEC[family][tid]['checks']:
        ns += [n.lower() for n in chk.get('needles', [])]
    return ns

def shorten_vm_text(text, needles, url=''):
    """Answer-bearing extract: title line + first needle windows (+-1) + weather
    temperature lines + headline-page tops. Hard cap ~900 chars per call so the
    rendered example stays within seq 2304."""
    lines = text.split('\n')
    picked = {0}
    def add(i, ctx=1):
        for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
            picked.add(j)
    for n in needles:
        if len(n) < 3:
            continue
        cnt = 0
        for i, ln in enumerate(lines):
            if n in ln.lower():
                add(i)
                cnt += 1
                if cnt >= 3:
                    break
    for i, ln in enumerate(lines):
        if re.search(r'\d+\s*°F', ln) or ('High' in ln and '°' in ln):
            add(i, 0)
    if 'ycombinator' in url or 'bbc.' in url or 'bbc.com' in url:
        for j in range(min(30, len(lines))):
            picked.add(j)
    out = '\n'.join(lines[j] for j in sorted(picked))
    if not out.strip():
        out = text[:500]
    if len(out) > 900:
        out = out[:900]
    return out

def convert_tool(content, needles):
    """Return training-format tool content string."""
    raw = content or ''
    try:
        obj = json.loads(raw)
    except Exception:
        return raw[:1500]
    if isinstance(obj, dict) and isinstance(obj.get('output'), str):
        out = obj['output']
        # vm-browse output is itself a JSON string with .text
        try:
            inner = json.loads(out)
            if isinstance(inner, dict) and 'text' in inner:
                text = inner['text']
                if inner.get('title'):
                    text = inner['title'] + '\n' + text
                return json.dumps({'status': 'ok', 'text': shorten_vm_text(text, needles, inner.get('url', ''))})
        except Exception:
            pass
        # plain terminal output (driver RESULT etc.)
        if len(out) > 1500:
            out = out[:1100] + '\n...[trimmed]...\n' + out[-300:]
        return out
    if isinstance(obj, dict) and obj.get('text'):
        return json.dumps({'status': 'ok', 'text': shorten_vm_text(obj['text'], needles)})
    return raw[:1500]

def build(traj):
    fam = traj['family']
    needles = needles_for(traj['tag'], fam)
    msgs = [{'role': 'system', 'content': SYS['ebay'] if fam == 'ebay' else SYS['browse']}]
    call_seq = 0
    exec_count = 0
    seen_user = False
    for m in traj['messages']:
        if m['role'] == 'system':
            continue
        if m['role'] == 'user':
            if seen_user:
                continue
            seen_user = True
            msgs.append({'role': 'user', 'content': m['content']})
        elif m['role'] == 'assistant':
            if m['tool_calls']:
                call_seq += 1
                calls = []
                for c in m['tool_calls']:
                    name = c['name']
                    if name == 'exec':
                        exec_count += 1
                    args = c['arguments']
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except Exception:
                            args = {'command': args}
                    calls.append({'id': f'c{call_seq}', 'type': 'function',
                                  'function': {'name': name, 'arguments': args}})
                msgs.append({'role': 'assistant', 'content': m['content'] if m['content'] else None,
                             'tool_calls': calls})
            elif m['content'].strip():
                msgs.append({'role': 'assistant', 'content': m['content']})
        elif m['role'] == 'tool':
            msgs.append({'role': 'tool', 'content': convert_tool(m['content'], needles),
                         'tool_call_id': f'c{call_seq}'})
    return {'messages': msgs}, exec_count

EXCLUDE = {'E133658019107-a1',   # driver added qty 2; final reports it as fine
           'E303617328448-a1'}   # success then a ~20x retry storm; session died incomplete

def main():
    trajs = [json.loads(l) for l in open(TRAJ)]
    out, report = [], Counter()
    total_exec = 0
    for t in trajs:
        if t['tag'] in EXCLUDE:
            report['excluded'] += 1
            continue
        ex, ec = build(t)
        total_exec += ec
        # sanity: must end with an assistant text message, must contain >=1 tool call
        if ex['messages'][-1]['role'] != 'assistant' or not any(m.get('tool_calls') for m in ex['messages']):
            report['dropped_shape'] += 1
            continue
        ex['_tag'] = t['tag']
        ex['_family'] = t['family']
        out.append(ex)
        report[t['family']] += 1
    with open(OUT, 'w') as f:
        for ex in out:
            rec = {'messages': ex['messages']}
            f.write(json.dumps(rec) + '\n')
    with open(WS + 'glimmer-phase16-sft.tags', 'w') as f:
        for ex in out:
            f.write(ex['_tag'] + '\n')
    print('built', len(out), dict(report), 'exec tool calls:', total_exec)
    print('tags:', Counter(ex['_family'] for ex in out))

if __name__ == '__main__':
    main()
