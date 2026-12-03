#!/usr/bin/env python3
"""List sessions in a UTC window with their first user message snippet."""
import sqlite3, sys

DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"
db = sqlite3.connect(DB, uri=True)
db.row_factory = sqlite3.Row
lo, hi = float(sys.argv[1]), float(sys.argv[2])
rows = db.execute(
    "SELECT id, model, source, message_count, datetime(started_at,'unixepoch') ts FROM sessions "
    "WHERE started_at BETWEEN ? AND ? ORDER BY started_at", (lo, hi)).fetchall()
for r in rows:
    u = db.execute(
        "SELECT substr(content,1,110) c FROM messages WHERE session_id=? AND role='user' ORDER BY id LIMIT 1",
        (r['id'],)).fetchone()
    print(f"{r['ts']} {r['id'][:44]} model={r['model']} src={r['source']} n={r['message_count']}")
    print(f"    user: {(u['c'] if u else '')!r}")
