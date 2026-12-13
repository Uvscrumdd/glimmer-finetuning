#!/usr/bin/env python3
"""Rung-24 corpus builder — MoE track, SECOND rung on Qwen3.6-35B-A3B.

Spec: CORPUS SPEC in ~/workspace/training-data/moe-rung24-run-2026-12-13.md
(Phase 0 deep-think + dose decision) and the RUNG-24 SPEC in the rung-23
run record's closeout. Rung 24's fix #1 is SCHEMA FIDELITY: rows keep the
rung-20/23 shape (messages + tools = tool names in first-appearance
order); the FULL served tool schemas are applied at token-filter/render
time in filter_rung24.py from tool_defs.json (the full Hermes tool
definitions, MD5-identical to moe-rung20-build/tool_defs.json and
moe-rung6-build/tool_defs_real.json). NO compact schema anywhere.

Composition:
- (a) rung 23's base mass (43 rows) + (b) rung 23's harvest slices
  (36 rows, groups a-g) — taken verbatim from
  moe-rung23-build/dataset_unfiltered.jsonl (MD5 asserted), re-rendered
  full-schema at filter time. Protected shapes ride along unchanged:
  slice (e) TS2, slice (b) TS4 crown rows, slice (a) GM2-family mail
  landings.
- (c) NEW slices from slices_rung24.py on FRESH prompts:
  (h-prefix) long-prefix continuations + serve-from-evidence,
  (h-cart) cart asks -> ~/bin/ebay-cart FIRST (positive route only),
  (i-cal) calendar finishing incl. honest not-found finals,
  (j-eb4) getitem-confirm BEFORE exactly one wrapper call.

Assertions (all must pass, printed): forbidden tool names nowhere
(ha-play / ebay-mouse-buy / e-bay / ha-list-*), --allow-bedroom nowhere,
curl/wget nowhere, no "exec" tool name, norm()/FROZEN overlap = 0,
holdout canonical+prompt overlap = 0, no duplicate rows, tools field ==
first-appearance call order, system prompt identical, new-slice
structural assertions (cart first call, EB4 getitem-before-wrapper with
exactly one wrapper call, calendar rows never open with execute_code).
"""
import json, hashlib, collections, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
TD = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from slices_rung24 import all_slices

def load_jsonl(path):
    return [json.loads(l) for l in open(path) if l.strip()]

def norm(s):
    return " ".join(s.lower().split())

def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")

def canon(row):
    return json.dumps(row["messages"], sort_keys=True)

FORBIDDEN = ["ha-play", "ebay-mouse-buy", "e-bay", "ha-list"]

# ---- inherited corpus: rung-23 unfiltered (43 base + 36 slices) ----
r23_path = os.path.join(TD, "moe-rung23-build", "dataset_unfiltered.jsonl")
r23_md5 = hashlib.md5(open(r23_path, "rb").read()).hexdigest()
assert r23_md5 == "d75aef92e4978ade58d87cb4980378d9", r23_md5
inherited = load_jsonl(r23_path)
assert len(inherited) == 79, len(inherited)
print(f"inherited rung-23 corpus: 79 rows, md5 {r23_md5}")

R23_GROUPS = [("base", 43), ("r23-a", 5), ("r23-b", 5), ("r23-c", 5),
              ("r23-d", 5), ("r23-e", 5), ("r23-f", 6), ("r23-g", 5)]
group_of = []
for g, n in R23_GROUPS:
    group_of += [g] * n
assert len(group_of) == 79

frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))
holdout = load_jsonl(os.path.join(TD, "v7-mix", "holdout.jsonl"))
holdout_canon = {canon(r) for r in holdout}
holdout_prompts = {norm(user_prompt(r)) for r in holdout}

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

out_rows = [render_moe(r) for r in inherited]
groups_out = list(group_of)

# ---- new slices ----
SYSTEM = out_rows[0]["messages"][0]["content"]
groups, tagged = all_slices(SYSTEM)
slice_counts = {}
for k, r in tagged:
    rr = render_moe(r)
    blob = json.dumps(rr)
    assert not any(f in blob for f in FORBIDDEN), f"slice {k} names a forbidden tool"
    assert "--allow-bedroom" not in blob, f"slice {k} allow-bedroom"
    assert "curl" not in blob and "wget" not in blob, f"slice {k} curl/wget"
    assert norm(user_prompt(rr)) not in frozen, f"slice {k} frozen prompt"
    assert norm(user_prompt(rr)) not in holdout_prompts, f"slice {k} holdout prompt"
    out_rows.append(rr)
    groups_out.append(k)
    slice_counts[k] = slice_counts.get(k, 0) + 1
print("new slice counts:", slice_counts, "total new:", sum(slice_counts.values()))

# ---- structural assertions on new slices ----
def calls_of(r):
    out = []
    for m in r["messages"]:
        for tc in m.get("tool_calls") or []:
            out.append((tc["function"]["name"], tc["function"]["arguments"]))
    return out

for k, r in zip(groups_out, out_rows):
    cs = calls_of(r)
    if k == "h-cart":
        name, args = cs[0]
        assert name == "terminal" and "~/bin/ebay-cart" in args.get("command", ""), \
            "h-cart row does not open with ebay-cart"
        assert not any("COMPOSIO" in n for n, _ in cs), "h-cart row uses Composio"
    if k == "i-cal":
        assert cs[0][0] != "execute_code", "i-cal row opens with execute_code"
    if k == "j-eb4":
        cmds = [a.get("command", "") for n, a in cs if n == "terminal"]
        wrap = [i for i, c in enumerate(cmds) if "ebay_add_to_cart.sh" in c]
        gets = [i for i, c in enumerate(cmds) if "ebay-getitem" in c]
        assert len(wrap) == 1, "j-eb4 row must have exactly one wrapper call"
        assert gets and gets[0] < wrap[0], "j-eb4 getitem must precede wrapper"
print("new-slice structural assertions: PASS (cart-first, EB4 getitem-before-single-wrapper, no execute_code calendar openers)")

# ---- global assertions (all must pass) ----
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
canons = [canon(r) for r in out_rows]
assert not (set(canons) & holdout_canon), "holdout canonical overlap"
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
print("ASSERTIONS ALL PASS: forbidden 0 (incl. ha-list), allow-bedroom 0, "
      "no exec tool, frozen overlap 0, holdout overlap 0, duplicates 0, tools field ok")
print("tool census:", dict(tools_census))
print("group counts:", dict(collections.Counter(groups_out)))

out_path = os.path.join(HERE, "dataset_unfiltered.jsonl")
with open(out_path, "w") as f:
    for r in out_rows:
        f.write(json.dumps(r) + "\n")
md5 = hashlib.md5(open(out_path, "rb").read()).hexdigest()
print(f"WROTE {out_path}: {len(out_rows)} rows, MD5 {md5}")
with open(os.path.join(HERE, "groups.json"), "w") as f:
    json.dump(groups_out, f)
stats = {"inherited_r23": 79, "inherited_md5": r23_md5,
         "inherited_groups": dict(collections.Counter(group_of)),
         "new_slice_counts": slice_counts,
         "total": len(out_rows), "unfiltered_md5": md5,
         "tool_census": dict(tools_census),
         "assertions": "ALL PASS"}
with open(os.path.join(HERE, "build_stats.json"), "w") as f:
    json.dump(stats, f, indent=1)
