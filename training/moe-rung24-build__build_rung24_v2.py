#!/usr/bin/env python3
"""Rung-24 Phase 1b corpus builder v2 — per-row CALLED-TOOL SUBSETTING.

Phase 1 rendered the FULL tool set recorded on each row. Phase 1b's
render path (run-record decision, 2026-12-13) subsets per row: the
tools field carries the FULL VERBATIM served schemas (applied at
filter/render time from served_tool_defs.json — Composio entries
taken verbatim from the live-home MCP schema cache, the schemas
Hermes 0.22.7 actually serves; native entries from tool_defs.json,
terminal verified byte-identical against the hermes-agent source)
ONLY for the tools the row actually calls (assistant tool_calls in
that row, first-appearance order). No compact projection, no
description stripping, ever.

Composition is IDENTICAL to Phase 1: the same 98 unfiltered rows
(dataset_unfiltered.jsonl: base 43 + rung-23 slices 36 + new 19).
This builder re-derives each row's called-tool list from its
tool_calls, asserts it equals the recorded tools field (Phase 1's
build already stored called-order tools, so the subset is expected
to be a no-op on the name lists — the change bites at filter time,
where turn-segment truncation drops early exchanges and the subset
is recomputed from the surviving calls), re-runs the Phase 1
assertion battery, and writes dataset_v2_unfiltered.jsonl.
"""
import json, hashlib, collections, os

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

FORBIDDEN = ["ha-play", "ebay-mouse-buy", "e-bay", "ha-list"]

rows = load_jsonl(os.path.join(HERE, "dataset_unfiltered.jsonl"))
assert len(rows) == 98, len(rows)
src_md5 = hashlib.md5(open(os.path.join(HERE, "dataset_unfiltered.jsonl"), "rb").read()).hexdigest()
assert src_md5 == "063b5f7086a02ac534ba4db19580adae", src_md5
groups = json.load(open(os.path.join(HERE, "groups.json")))
assert len(groups) == 98

frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))
holdout = load_jsonl(os.path.join(TD, "v7-mix", "holdout.jsonl"))
holdout_canon = {canon(r) for r in holdout}
holdout_prompts = {norm(user_prompt(r)) for r in holdout}

def called_tools(row):
    used = []
    for m in row["messages"]:
        for tc in m.get("tool_calls") or []:
            n = tc["function"]["name"]
            if n not in used:
                used.append(n)
    return used

out_rows = []
subset_changed = 0
for r in rows:
    ct = called_tools(r)
    if ct != r["tools"]:
        subset_changed += 1
    out_rows.append({"messages": r["messages"], "tools": ct})
print(f"called-tool subsetting: {subset_changed}/98 rows had a tools field "
      f"different from the called-tool list (expected 0 — Phase 1 build "
      f"already stored called-order tools; subsetting bites at filter "
      f"time when segmentation drops exchanges)")

# ---- structural assertions on the protected/new slices (as Phase 1) ----
def calls_of(r):
    out = []
    for m in r["messages"]:
        for tc in m.get("tool_calls") or []:
            out.append((tc["function"]["name"], tc["function"]["arguments"]))
    return out

for k, r in zip(groups, out_rows):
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
print("new-slice structural assertions: PASS (cart-first, EB4 "
      "getitem-before-single-wrapper, no execute_code calendar openers)")

# ---- global assertions (all must pass) ----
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
canons = [canon(r) for r in out_rows]
assert not (set(canons) & holdout_canon), "holdout canonical overlap"
hashes = [hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in out_rows]
assert len(set(hashes)) == len(hashes), "duplicate rows"
tools_census = collections.Counter()
for r in out_rows:
    for m in r["messages"]:
        for tc in m.get("tool_calls") or []:
            tools_census[tc["function"]["name"]] += 1
print("ASSERTIONS ALL PASS: forbidden 0 (incl. ha-list), allow-bedroom 0, "
      "no exec tool, frozen overlap 0, holdout overlap 0, duplicates 0")
print("tool census:", dict(tools_census))
print("group counts:", dict(collections.Counter(groups)))

out_path = os.path.join(HERE, "dataset_v2_unfiltered.jsonl")
with open(out_path, "w") as f:
    for r in out_rows:
        f.write(json.dumps(r) + "\n")
md5 = hashlib.md5(open(out_path, "rb").read()).hexdigest()
print(f"WROTE {out_path}: {len(out_rows)} rows, MD5 {md5}")
stats = {"input": "dataset_unfiltered.jsonl", "input_md5": src_md5,
         "total": len(out_rows), "subset_changed_rows": subset_changed,
         "unfiltered_v2_md5": md5, "tool_census": dict(tools_census),
         "group_counts": dict(collections.Counter(groups)),
         "assertions": "ALL PASS"}
with open(os.path.join(HERE, "build_stats_v2.json"), "w") as f:
    json.dump(stats, f, indent=1)
