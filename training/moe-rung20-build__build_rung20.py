#!/usr/bin/env python3
"""Rung-20 corpus builder — MoE track (Dec 12, 2026). METHOD CHANGE.

Spec: RUNG-20 section of next-window-queue.md (BINDING, queue DIRECTIVE
from the MoE diagnosis 2026-12-11). NOT another patch plurality:
- LEVER A: the corpus is v7's REAL recorded trajectory corpus
  (~/workspace/training-data/v7-mix/dataset.jsonl, 50 rows, plus the
  lane2-corpus assets behind it, 129 rows) re-rendered in the MoE
  template (the Tune 1 recipe): messages + tools field (tool names in
  first-appearance order), tool_calls stripped of id/type, tool
  messages without tool_call_id, "terminal" naming throughout.
- NO new synthetic patch slices. The rung-19 minority slice (<=15%,
  real rung-19 eval trajectories only) is 0 rows this build: the
  rung-19 eval homes were deleted at the rung-19 closeout, so no real
  session trajectories survive to draw corrected continuations from;
  the surviving gate jsonl are grading records, not trajectories.
  Minority = 0% <= 15% cap. Recorded in the run record.
- IATROGENIC GUARD (diagnosis finding 7): the strings ha-play,
  ebay-mouse-buy, e-bay appear NOWHERE in the corpus — any source row
  containing one is EXCLUDED (counted), including legitimate music /
  skill rows. Positive routes only.
- Exclusions also: curl/wget rows (banned route, v7 manifest rule),
  --allow-bedroom anywhere, frozen-registry prompt overlap (norm() = 0
  required), canonical overlap with the v7 holdout (never train).
- LEVER B lives in the token filter (filter_rung20.py): over-cap rows
  are evidence-TRUNCATED, not dropped.
"""
import json, hashlib, collections, sys, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)

def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def norm(s):
    return " ".join(s.lower().split())

def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")

def canon(row):
    return json.dumps(row["messages"], sort_keys=True)

FORBIDDEN = ["ha-play", "ebay-mouse-buy", "e-bay"]

v7 = load_jsonl(os.path.join(TD, "v7-mix", "dataset.jsonl"))
lane = load_jsonl(os.path.join(TD, "lane2-corpus", "dataset.jsonl"))
holdout = load_jsonl(os.path.join(TD, "v7-mix", "holdout.jsonl"))
assert len(v7) == 50 and len(lane) == 129, (len(v7), len(lane))
v7_md5 = hashlib.md5(open(os.path.join(TD, "v7-mix", "dataset.jsonl"), "rb").read()).hexdigest()
assert v7_md5 == "bbaa0fa186b52cbe9dc720702e5729b4", v7_md5

frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))
holdout_canon = {canon(r) for r in holdout}
holdout_prompts = {norm(user_prompt(r)) for r in holdout}

# Union, deduped by canonical messages form (v7's 35 supporting-mass
# rows are lane2 rows verbatim).
pool = []  # (row, source)
seen = {}
for src, rows in (("v7", v7), ("lane2", lane)):
    for r in rows:
        c = canon(r)
        if c in seen:
            continue
        seen[c] = src
        pool.append((r, src))
print(f"union pool: {len(pool)} unique rows (v7 50 + lane2 129, deduped)")

excl = collections.Counter()
kept = []
for r, src in pool:
    blob = json.dumps(r)
    if any(f in blob for f in FORBIDDEN):
        excl["forbidden_name"] += 1
        continue
    if "curl" in blob or "wget" in blob:
        excl["curl_wget"] += 1
        continue
    if "--allow-bedroom" in blob:
        excl["allow_bedroom"] += 1
        continue
    if norm(user_prompt(r)) in frozen:
        excl["frozen_prompt"] += 1
        continue
    if canon(r) in holdout_canon or norm(user_prompt(r)) in holdout_prompts:
        excl["holdout_overlap"] += 1
        continue
    kept.append((r, src))
print("exclusions:", dict(excl))
print("kept:", len(kept), collections.Counter(s for _, s in kept))

def render_moe(row):
    msgs = []
    used = []
    for m in row["messages"]:
        nm = {"role": m["role"], "content": m.get("content") or ""}
        tcs = m.get("tool_calls") or []
        if tcs:
            out = []
            for tc in tcs:
                fn = tc["function"]
                args = fn["arguments"]
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {"_raw": args}
                out.append({"function": {"name": fn["name"], "arguments": args}})
                if fn["name"] not in used:
                    used.append(fn["name"])
            nm["tool_calls"] = out
        msgs.append(nm)
    return {"messages": msgs, "tools": used}

out_rows = [render_moe(r) for r, _ in kept]

# ---- Assertions (all must pass) ----
SYSTEM = out_rows[0]["messages"][0]["content"]
assert all(r["messages"][0]["content"] == SYSTEM for r in out_rows), "system drift"
blob_all = json.dumps(out_rows)
for f in FORBIDDEN:
    assert f not in blob_all, f"forbidden name present: {f}"
assert "--allow-bedroom" not in blob_all
assert "curl" not in blob_all and "wget" not in blob_all
assert '"exec"' not in blob_all.replace("execute_code", ""), "exec tool name present"
prompts = [norm(user_prompt(r)) for r in out_rows]
assert not (set(prompts) & frozen), "frozen prompt overlap"
assert not (set(prompts) & holdout_prompts), "holdout prompt overlap"
hashes = [hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in out_rows]
assert len(set(hashes)) == len(hashes), "duplicate rows"
tools_census = collections.Counter()
for r in out_rows:
    for m in r["messages"]:
        for tc in m.get("tool_calls") or []:
            tools_census[tc["function"]["name"]] += 1
    used = []
    for m in r["messages"]:
        for tc in m.get("tool_calls") or []:
            if tc["function"]["name"] not in used:
                used.append(tc["function"]["name"])
    assert used == r["tools"], "tools field mismatch"
print("tool census:", dict(tools_census))
lens = sorted(len(json.dumps(r)) for r in out_rows)
print(f"rendered chars: min {lens[0]}, median {lens[len(lens)//2]}, max {lens[-1]}")
print(f"rows with >30 messages (long real sessions): {sum(1 for r in out_rows if len(r['messages']) > 30)}")

out_path = os.path.join(HERE, "dataset.jsonl")
with open(out_path, "w") as f:
    for r in out_rows:
        f.write(json.dumps(r) + "\n")
md5 = hashlib.md5(open(out_path, "rb").read()).hexdigest()
print(f"WROTE {out_path}: {len(out_rows)} rows, MD5 {md5}")
