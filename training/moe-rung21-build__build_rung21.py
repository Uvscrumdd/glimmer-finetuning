import json, re, sys
SRC='/home/hatch/workspace/training-data/dpo-pairs/dpo-pairs.jsonl'
FROZEN='/home/hatch/workspace/training-data/moe-rung20-build/frozen_prompts.txt'
OUT='/home/hatch/workspace/training-data/moe-rung21-build/dpo_dataset.jsonl'
def norm(s): return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
frozen=set()
try:
    for line in open(FROZEN):
        line=line.strip()
        if line:
            try: frozen.add(norm(json.loads(line)))
            except Exception: frozen.add(norm(line))
except FileNotFoundError: pass
print('frozen prompts loaded:',len(frozen))
pairs=[json.loads(l) for l in open(SRC)]
kept=[]; excluded=[]
for p in pairs:
    blob=json.dumps(p)
    if 'ha-play' in blob or re.search(r'(?<![a-z])e-bay', blob):
        excluded.append((p['id'],'forbidden-name')); continue
    assert '~/bin/ebay-mouse-buy' not in blob and 'bin/ebay-mouse-buy' not in blob, p['id']
    user=' '.join(m.get('content','') for m in p['prompt'] if m.get('role')=='user')
    assert norm(user) not in frozen, ('FROZEN OVERLAP', p['id'])
    kept.append({'id':p['id'],'defect_class':p['defect_class'],'pair_kind':p['pair_kind'],
                 'prompt':p['prompt'],'chosen':p['chosen'],'rejected':p['rejected']})
blob=json.dumps(kept)
assert 'ha-play' not in blob, 'ha-play leaked'
assert not re.search(r'(?<![a-z])e-bay', blob), 'e-bay leaked'
assert '--allow-bedroom' not in blob
with open(OUT,'w') as f:
    for k in kept: f.write(json.dumps(k)+'\n')
import collections
print('kept',len(kept),'excluded',excluded)
print(collections.Counter(k['defect_class'] for k in kept))
print('ALL ASSERTIONS PASS')
