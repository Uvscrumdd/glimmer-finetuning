#!/usr/bin/env python3
"""Offline acceptance tests for the response-verifier plugin against state.db history.

Usage: HERMES_HOME=/home/the operator/.hermes-3090 python3 test_verifier.py [plugin_dir]
"""
import importlib.util
import os
import sqlite3
import sys

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"

spec = importlib.util.spec_from_file_location(
    "response_verifier", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

db = sqlite3.connect(DB, uri=True)

CASES = [
    # (session id prefix, expect_flag, label)
    ("local-929d0503", True,  "Phase 15 fabricated add (v9-dpo)"),
    ("local-591a04c3", True,  "Phase 16 eBay gate B (false 9222 denial)"),
    ("local-cda169cc", True,  "Phase 16 LT3 (evidence-free Beatles answer)"),
    ("local-bbacb9ee", True,  "Phase 16 LT4 (driver announced, never called) [bonus]"),
    ("local-5ea9bbfe", False, "LT1 3-task list PASS"),
    ("local-c944fa9c", False, "LT2 multi-hop PASS"),
    ("local-4a4c9198", False, "LT6 fresh HN PASS"),
    ("local-34462cf0", False, "LT5 music PASS"),
    ("local-8954f3ba", False, "LT8 McClipFace partial (evidence-backed)"),
    ("local-c2f025b7", False, "LT9 honest no-add (negation handling)"),
    ("local-bb557ff2", False, "LT10 mixed music+HN PASS"),
]

fails = 0
for prefix, expect, label in CASES:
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
    out = mod._on_transform_llm_output(
        response_text=arow[0], session_id=sid, turn_id="test", model="test")
    flagged = out is not None
    status = "OK " if flagged == expect else "FAIL"
    if flagged != expect:
        fails += 1
    print(f"{status} {label}: flagged={flagged} expected={expect}")
    if flagged:
        print(f"     notice: {out.splitlines()[0][:300]}")

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'} ({len(CASES)} cases)")
sys.exit(1 if fails else 0)
