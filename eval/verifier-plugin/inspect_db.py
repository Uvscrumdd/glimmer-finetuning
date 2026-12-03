#!/usr/bin/env python3
"""Inspect hermes-3090 state.db: message shapes + locate acceptance-test sessions."""
import sqlite3, json, sys

DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"
db = sqlite3.connect(DB, uri=True)
db.row_factory = sqlite3.Row

def dump_session(sid, max_msgs=60):
    rows = db.execute(
        "SELECT id, role, tool_name, substr(content,1,400) AS c, substr(tool_calls,1,300) AS tc "
        "FROM messages WHERE session_id=? ORDER BY id", (sid,)).fetchall()
    print(f"--- session {sid}: {len(rows)} messages")
    for r in rows[:max_msgs]:
        print(f"  [{r['id']}] {r['role']} tool_name={r['tool_name']}")
        if r['c']:
            print(f"      content: {r['c']!r}")
        if r['tc']:
            print(f"      tool_calls: {r['tc']!r}")

mode = sys.argv[1] if len(sys.argv) > 1 else "sample"

if mode == "sample":
    # Most recent CLI session with tool calls, to learn message shapes
    row = db.execute(
        "SELECT s.id, s.model, s.source, s.message_count FROM sessions s "
        "WHERE s.id IN (SELECT session_id FROM messages WHERE tool_calls IS NOT NULL) "
        "ORDER BY s.started_at DESC LIMIT 1").fetchone()
    print(dict(row))
    dump_session(row['id'], max_msgs=14)

elif mode == "find":
    needle = sys.argv[2]
    rows = db.execute(
        "SELECT m.session_id, m.id, m.role, s.model, datetime(m.timestamp,'unixepoch') AS ts "
        "FROM messages m JOIN sessions s ON s.id=m.session_id "
        "WHERE m.content LIKE ? ORDER BY m.id", (f"%{needle}%",)).fetchall()
    seen = {}
    for r in rows:
        seen.setdefault(r['session_id'], []).append(r)
    for sid, rs in seen.items():
        print(f"session {sid} model={rs[0]['model']} matches={len(rs)} roles={[r['role'] for r in rs]} first_ts={rs[0]['ts']}")

elif mode == "session":
    dump_session(sys.argv[2], max_msgs=int(sys.argv[3]) if len(sys.argv) > 3 else 60)

elif mode == "final":
    sid = sys.argv[2]
    rows = db.execute(
        "SELECT id, role, content, tool_calls, tool_name FROM messages WHERE session_id=? ORDER BY id",
        (sid,)).fetchall()
    users = [i for i, r in enumerate(rows) if r['role'] == 'user']
    start = users[-1] if users else 0
    print(f"session {sid}: {len(rows)} msgs, last user at index {start}")
    for r in rows[start:]:
        print(f"[{r['id']}] {r['role']} tool={r['tool_name']} content_len={len(r['content'] or '')} tc={'Y' if r['tool_calls'] else '-'}")
    last_asst = [r for r in rows if r['role'] == 'assistant' and r['content']]
    if last_asst:
        print("=== LAST ASSISTANT CONTENT ===")
        print(last_asst[-1]['content'])
