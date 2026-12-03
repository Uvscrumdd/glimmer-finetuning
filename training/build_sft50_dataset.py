#!/usr/bin/env python3
"""Build the SFT-pivot dataset: 30 Phase-4 SFT examples + 20 DPO-chosen
trajectories (prompt + chosen combined into a single messages list).
Pivot rationale: the DPO run (train_dpo_web.py) hit a pathological per-step
cost (step 1 = 652s, projected ~5.4h for 30 steps) and was killed. SFT on the
chosen trajectories teaches the same desired behaviours (list adherence,
all-in-cost judgment, no invented tasks) via the fast, proven SFT pipeline.
Output: glimmer-phase4-sft50.jsonl (50 examples).
"""
import json

SFT = "/home/hatch/workspace/glimmer-phase4-sft.jsonl"
DPO = "/home/hatch/workspace/glimmer-phase4-dpo.jsonl"
OUT = "/home/hatch/workspace/glimmer-phase4-sft50.jsonl"

rows = []
# 1) Original 30 SFT examples (unchanged)
with open(SFT) as f:
    for line in f:
        line = line.strip()
        if line:
            rows.append(json.loads(line))
print(f"SFT examples: {len(rows)}")

# 2) DPO chosen trajectories: prompt + chosen -> single messages list
n_chosen = 0
with open(DPO) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        pair = json.loads(line)
        msgs = list(pair["prompt"]) + list(pair["chosen"])
        rows.append({"messages": msgs, "source": "dpo-chosen", "pair_id": pair.get("pair_id", "?")})
        n_chosen += 1
print(f"DPO-chosen examples: {n_chosen}")
print(f"TOTAL: {len(rows)}")

# Char-length report (approx tokens = chars/4)
for i, r in enumerate(rows):
    n_chars = sum(len(m.get("content") or "") for m in r["messages"])
    flag = "  <-- OVER ~1024tok" if n_chars > 4100 else ""
    src = r.get("source", "sft")
    print(f"  ex{i:02d} [{src}] {n_chars} chars (~{n_chars//4} tok){flag}")

with open(OUT, "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(f"wrote {OUT} ({len(rows)} examples)")
