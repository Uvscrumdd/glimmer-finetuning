#!/usr/bin/env python3
"""Phase 10 dataset: SFT70 (70 ex, tool name 'terminal') + 10 new list-continuation examples.
New: 4 empty-content variants of existing long lists (ex29/55/56/57, narration stripped),
P10-R-1 (Session R real trajectory, web-v5-dpo, weather genuinely blocked -> continue),
P10-T-1 (Session T real trajectory, web-v5-dpo, multi-hop + paren-error recovery + fault),
P10-CONT-1, P10-CONT-2, P10-BLOCKED-1, P10-BUDGET-1 (constructed ideals, live-verified values).
HARD CONSTRAINT: tool name 'terminal' throughout. Any 'exec' re-breaks the eBay path.
"""
import json, re
base = [json.loads(l) for l in open('/home/hatch/workspace/glimmer-phase9-sft70.jsonl')]
new = [json.loads(l) for l in open('/home/hatch/workspace/phase10_new.jsonl')]
rows = base + new
# VALIDATE
n_exec = 0
n_terminal = 0
for i, r in enumerate(rows):
    for m in r.get('messages', []):
        for tc in (m.get('tool_calls') or []):
            name = tc.get('function', {}).get('name', '')
            if name == 'terminal':
                n_terminal += 1
            elif name == 'exec':
                n_exec += 1
                print('EXEC FOUND ex', i)
            else:
                print('OTHER TOOL', name, 'ex', i)
        c = m.get('content') or ''
        if '<atem:function_calls><atem:invoke name="exec">' in c or '"exec"' in c and 'tool_calls' in str(m):
            pass
print('examples:', len(rows), '| terminal tool turns:', n_terminal, '| exec tool turns:', n_exec)
assert n_exec == 0, 'exec tool name present!'
# tool-turn distribution
from collections import Counter
cnt = Counter(sum(1 for m in r.get('messages',[]) if m.get('role')=='assistant' and m.get('tool_calls')) for r in rows)
print('tool turns per ex:', dict(sorted(cnt.items())))
with open('/home/hatch/workspace/glimmer-phase10-sft80.jsonl', 'w') as f:
    for r in rows:
        f.write(json.dumps(r) + '\n')
print('wrote glimmer-phase10-sft80.jsonl')
