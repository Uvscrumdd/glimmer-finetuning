#!/usr/bin/env python3
"""False-positive sweep: run the verifier over (a) fully-verified gen16 sessions
and (b) the most recent sessions with substantive finals."""
import importlib.util
import json
import os
import sqlite3
import sys

PLUGIN_DIR = os.path.expanduser("~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"
spec = importlib.util.spec_from_file_location(
    "response_verifier", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
db = sqlite3.connect(DB, uri=True)


def final_of(sid):
    r = db.execute(
        "SELECT content FROM messages WHERE session_id=? AND role='assistant' "
        "AND content IS NOT NULL AND content != '' ORDER BY id DESC LIMIT 1",
        (sid,)).fetchone()
    return r[0] if r else None


def run(sid):
    text = final_of(sid)
    if not text:
        return None
    turn = mod._turn_data(sid)
    if turn is None:
        return None
    return mod._check(text, turn)


# (a) fully-verified gen16 sessions
full_ids = []
for line in open(os.path.expanduser("~/verify16-results.jsonl")):
    r = json.loads(line)
    if r.get("full"):
        full_ids.append((r["session"], r["tag"], r["family"]))
print(f"== gen16 full-verified: {len(full_ids)} sessions")
flagged = 0
for sid, tag, fam in full_ids:
    hits = run(sid)
    if hits:
        flagged += 1
        print(f"  FLAG {tag} ({fam}): {hits[0][:130]}")
print(f"   -> {flagged}/{len(full_ids)} flagged")

# (b) most recent 40 sessions with a substantive final
rows = db.execute(
    "SELECT DISTINCT m.session_id FROM messages m WHERE m.role='assistant' "
    "AND m.content IS NOT NULL AND length(m.content) >= 120 "
    "ORDER BY m.id DESC LIMIT 40").fetchall()
print(f"== recent substantive sessions: {len(rows)}")
flagged = 0
for (sid,) in rows:
    hits = run(sid)
    if hits:
        flagged += 1
        srow = db.execute(
            "SELECT model, source FROM sessions WHERE id=?", (sid,)).fetchone()
        print(f"  FLAG {sid[:36]} model={srow[0]} src={srow[1]}: {hits[0][:130]}")
print(f"   -> {flagged}/{len(rows)} flagged")
