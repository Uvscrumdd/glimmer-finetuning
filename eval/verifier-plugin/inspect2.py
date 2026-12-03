#!/usr/bin/env python3
"""Dump all terminal commands + tool-result summaries for a session; list sessions in a window."""
import sqlite3, json, sys

DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"
db = sqlite3.connect(DB, uri=True)
db.row_factory = sqlite3.Row

def commands(sid):
    rows = db.execute(
        "SELECT id, role, content, tool_calls, tool_name FROM messages WHERE session_id=? ORDER BY id",
        (sid,)).fetchall()
    print(f"=== session {sid} ({len(rows)} msgs)")
    for r in rows:
        if r['tool_calls']:
            try:
                tcs = json.loads(r['tool_calls'])
            except Exception:
                tcs = []
            for tc in tcs:
                fn = tc.get('function', {})
                args = fn.get('arguments', '')
                try:
                    a = json.loads(args)
                    cmd = a.get('command', args)
                except Exception:
                    cmd = args
                print(f"  [{r['id']}] CALL {fn.get('name')}: {cmd[:300]}")
        if r['role'] == 'tool':
            c = (r['content'] or '')[:220].replace('\n', ' ')
            print(f"  [{r['id']}] RESULT: {c}")

mode = sys.argv[1]
if mode == "cmds":
    commands(sys.argv[2])
elif mode == "window":
    lo, hi = sys.argv[2], sys.argv[3]
    rows = db.execute(
        "SELECT id, model, source, message_count, datetime(started_at,'unixepoch') ts FROM sessions "
        "WHERE started_at BETWEEN ? AND ? ORDER BY started_at",
        (lo, hi)).fetchall()
    for r in rows:
        print(dict(r))
