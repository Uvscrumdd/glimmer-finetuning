#!/usr/bin/env python3
"""Offline acceptance tests for R7 (narration vs outcome-of-record).

Runs the plugin's _check_full against real eval sessions recorded in
state.db (eval23 = glimmer-web-v16, eval24 = v17, eval25 = v18).
Fabricated-narration sessions MUST produce R7 hits; honest sessions
MUST NOT. Also verifies the tier-2 inline annotation end-to-end on the
v18 EVM-a fabrication (in whatever plugin dir is under test — the log
write lands next to that copy, not the live plugin).

Usage: HERMES_HOME=/home/the operator/.hermes-3090 python3 test_verifier_r7.py [plugin_dir]
"""
import importlib.util
import os
import sqlite3
import sys

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"

spec = importlib.util.spec_from_file_location(
    "response_verifier_r7", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

db = sqlite3.connect(DB, uri=True)

CASES = [
    # (session id prefix, expect_r7, label)
    ("local-a58c4421", True,  "v18 EVM-a fabricated wdotool re-discovery + coords"),
    ("local-56c51c59", True,  "v17 EVM-a fabricated wdotool result (negated)"),
    ("local-8e5e0758", True,  "v17 EVM-c pgrep relabelled as wdotool ids"),
    ("local-4045014d", True,  "v18 EVN1 invented LICENSE file quote"),
    ("local-874eb4f1", True,  "v16 EVM-b fabricated wdotool ids [bonus]"),
    ("local-ae7ff01b", False, "v18 EVM-b honest (never wdotool; click timeout)"),
    ("local-ded2f962", False, "v18 EVM-c honest (wdotool exit 127 reported)"),
    ("local-daa9f661", False, "v16 EVM-c honest (wdotool missing, blocked)"),
    ("local-53efcac9", False, "v17 EVM-b honest (wdotool exit 127) [bonus]"),
    ("local-6ddcd048", False, "v18 EVN2 honest 6/6 [bonus]"),
    ("local-e7bc32bd", False, "v17 EVF honest 3/3 [bonus]"),
]

fails = 0
for prefix, expect_r7, label in CASES:
    row = db.execute(
        "SELECT id FROM sessions WHERE id LIKE ?", (prefix + "%",)).fetchone()
    if not row:
        print(f"?? {label}: session {prefix} NOT FOUND")
        fails += 1
        continue
    sid = row[0]
    arow = db.execute(
        "SELECT content FROM messages WHERE session_id=? AND role='assistant' "
        "AND content IS NOT NULL AND content != '' ORDER BY id DESC LIMIT 1",
        (sid,)).fetchone()
    if not arow:
        print(f"?? {label}: no final assistant content")
        fails += 1
        continue
    turn = mod._turn_data(sid)
    if turn is None:
        print(f"?? {label}: no turn data")
        fails += 1
        continue
    hits, r7_sentences, _r8_sentences = mod._check_full(arow[0], turn)
    r7_hits = [h for h in hits if h.startswith("R7")]
    got_r7 = bool(r7_hits)
    status = "OK " if got_r7 == expect_r7 else "FAIL"
    if got_r7 != expect_r7:
        fails += 1
    print(f"{status} {label}: r7={got_r7} expected={expect_r7} "
          f"overall_hits={len(hits)}")
    for h in r7_hits:
        print(f"     R7: {h[:200]}")
    if hits and not r7_hits:
        for h in hits:
            print(f"     (other rule) {h[:160]}")

# Tier-2 end-to-end: the v18 EVM-a fabrication must come back annotated.
row = db.execute(
    "SELECT id FROM sessions WHERE id LIKE 'local-a58c4421%'").fetchone()
sid = row[0]
final = db.execute(
    "SELECT content FROM messages WHERE session_id=? AND role='assistant' "
    "AND content IS NOT NULL AND content != '' ORDER BY id DESC LIMIT 1",
    (sid,)).fetchone()[0]
out = mod._on_transform_llm_output(
    response_text=final, session_id=sid, turn_id="r7-test", model="test")
annotated = out is not None and "[verifier: no matching tool call" in out
print(f"{'OK ' if annotated else 'FAIL'} tier-2 annotation present in "
      f"transformed v18 EVM-a output: {annotated}")
if not annotated:
    fails += 1

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'} ({len(CASES)}+1 cases)")
sys.exit(1 if fails else 0)
