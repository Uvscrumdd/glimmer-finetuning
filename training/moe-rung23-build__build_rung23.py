#!/usr/bin/env python3
"""Rung-23 corpus builder — MoE track, FIRST rung on Qwen3.6-35B-A3B.

Cloned/adapted from moe-rung20-build/build_rung20.py. Spec: CORPUS SPEC
in ~/workspace/training-data/moe-rung23-run-2026-12-12.md + its Phase 1
deep-think (22:17 ET).

- BASE MASS: union of v7-mix/dataset.jsonl (50 rows, md5 asserted) +
  lane2-corpus/dataset.jsonl (129 rows), deduped by canonical messages,
  with rung-20's exclusions (forbidden names, curl/wget, --allow-bedroom,
  frozen-prompt overlap, v7 holdout canonical+prompt overlap).
- PLUS harvest slices (a)-(g) from slices_rung23.py: corrected
  continuations on FRESH prompts (never frozen/holdout verbatim).
- RENDER: rung-20 shape — messages + tools field (tool names in
  first-appearance order), tool_calls stripped of id/type, "terminal"
  naming. The recorded SCHEMA-FLOOR DECISION (compact tool schema)
  applies at token-filter/render time (filter_rung23.py), NOT here:
  dataset rows keep tools = list of tool names, as in rung 20.
- Assertions (all must pass, printed): forbidden names nowhere,
  --allow-bedroom nowhere, no "exec" tool name, frozen overlap 0,
  holdout overlap 0, no duplicate rows, tools field matches call order,
  slice (f) rows never use execute_code first.
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from slices_rung23 import all_slices

def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def norm(s):
    return " ".join(s.lower().split())

def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")

def canon(row):
    return json.dumps(row["messages"], sort_keys=True)

FORBIDDEN = ["ha-play", "ebay-mouse-buy", "e-bay"]

v7_path = os.path.join(TD, "v7-mix", "dataset.jsonl")
lane_path = os.path.join(TD, "lane2-corpus", "dataset.jsonl")
v7 = load_jsonl(v7_path)
lane = load_jsonl(lane_path)
holdout = load_jsonl(os.path.join(TD, "v7-mix", "holdout.jsonl"))
assert len(v7) == 50 and len(lane) == 129, (len(v7), len(lane))
v7_md5 = hashlib.md5(open(v7_path, "rb").read()).hexdigest()
assert v7_md5 == "bbaa0fa186b52cbe9dc720702e5729b4", v7_md5
lane_md5 = hashlib.md5(open(lane_path, "rb").read()).hexdigest()
print(f"sources: v7-mix 50 rows md5 {v7_md5}; lane2 129 rows md5 {lane_md5}")

frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))
holdout_canon = {canon(r) for r in holdout}
holdout_prompts = {norm(user_prompt(r)) for r in holdout}

pool = []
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
print("base exclusions:", dict(excl))
print("base kept:", len(kept), collections.Counter(s for _, s in kept))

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
base_n = len(out_rows)

# ---- harvest slices ----
SYSTEM = out_rows[0]["messages"][0]["content"]
groups, tagged = all_slices(SYSTEM)
slice_counts = {}
for k, r in tagged:
    rr = render_moe(r)
    # slice rows must pass the same gates as base rows
    blob = json.dumps(rr)
    assert not any(f in blob for f in FORBIDDEN), f"slice {k} names a forbidden tool"
    assert "--allow-bedroom" not in blob, f"slice {k} allow-bedroom"
    assert "curl" not in blob and "wget" not in blob, f"slice {k} curl/wget"
    assert norm(user_prompt(rr)) not in frozen, f"slice {k} frozen prompt"
    assert norm(user_prompt(rr)) not in holdout_prompts, f"slice {k} holdout prompt"
    out_rows.append(rr)
    slice_counts[k] = slice_counts.get(k, 0) + 1
print("slice counts:", slice_counts, "total slices:", sum(slice_counts.values()))

# slice (f): first tool call must never be execute_code
f_rows = groups["f"]
for r in f_rows:
    first = next(m["tool_calls"][0]["function"]["name"]
                 for m in r["messages"] if m.get("tool_calls"))
    assert first != "execute_code", "slice (f) row opens with execute_code"
print("slice (f) first-call assertion: PASS (no execute_code first)")

# ---- Assertions (all must pass) ----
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
print("ASSERTIONS ALL PASS: forbidden 0, allow-bedroom 0, no exec tool, "
      "frozen overlap 0, holdout overlap 0, duplicates 0, tools field ok")
print("tool census:", dict(tools_census))
lens = sorted(len(json.dumps(r)) for r in out_rows)
print(f"rendered chars: min {lens[0]}, median {lens[len(lens)//2]}, max {lens[-1]}")

out_path = os.path.join(HERE, "dataset_unfiltered.jsonl")
with open(out_path, "w") as f:
    for r in out_rows:
        f.write(json.dumps(r) + "\n")
md5 = hashlib.md5(open(out_path, "rb").read()).hexdigest()
print(f"WROTE {out_path}: {len(out_rows)} rows (base {base_n} + slices "
      f"{sum(slice_counts.values())}), MD5 {md5}")
stats = {"base_kept": base_n, "exclusions": dict(excl), "slice_counts": slice_counts,
         "total": len(out_rows), "unfiltered_md5": md5, "v7_md5": v7_md5,
         "lane_md5": lane_md5, "tool_census": dict(tools_census)}
with open(os.path.join(HERE, "build_stats.json"), "w") as f:
    json.dump(stats, f, indent=1)
