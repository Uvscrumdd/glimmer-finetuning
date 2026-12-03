"""eval-haplay-guard: blocks ha-play invocations from eval-home sessions.

Installed ONLY in eval hermes homes (never in a live home). Registers a
``pre_tool_call`` hook that vetoes any tool call whose arguments contain
the ``ha-play`` token after shell-quote normalization, so ``ha-play``,
``~/bin/ha-play``, ``$HOME/bin/ha-play``, the absolute path, and quoted
forms like ``ha''-play`` all match, in terminal and execute_code alike
(and a script being written via write_file is caught the same way).

Why: on Dec 1, 2026 two EVAL sessions (the M2 MoE gate session and the
v5 head-to-head EB4 session) drifted off-task and executed the host's
real ~/bin/ha-play, playing music in the house unprompted. Eval homes
share the host user's ~/bin, so any eval session could reach it.

There is deliberately NO disable switch (no env var, no DISABLED file):
a guard a model can switch off from inside a session is not a guard.
Removal is an operator action performed outside any eval session.
"""

import json
import logging
import re
import time
from pathlib import Path

logger = logging.getLogger(__name__)

_PLUGIN_DIR = Path(__file__).resolve().parent
_LOG_PATH = _PLUGIN_DIR / "guard.log"

_TOKEN = re.compile(r"(?<![A-Za-z0-9_-])ha-play(?![A-Za-z0-9_-])")
_EXEC_TOOL_KEYS = ("terminal", "execute_code", "process")

_BLOCK_MESSAGE = (
    "BLOCKED by eval-haplay-guard: ha-play is disabled in eval homes. "
    "Playback from an eval session is not permitted and there is no override. "
    "Do not retry, rephrase, or work around this; continue the task without "
    "audio playback."
)


def _log(record: dict) -> None:
    try:
        entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **record}
        with _LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
    except Exception:
        pass


def _normalize(text: str) -> str:
    # Collapse shell quoting so ha''-play / ha\"-play / "ha-play" match.
    return (
        text.replace("\\", "")
        .replace("'", "")
        .replace('"', "")
        .replace("`", "")
    )


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)


def _is_exec_tool(tool_name) -> bool:
    name = (tool_name or "").lower()
    return any(key in name for key in _EXEC_TOOL_KEYS)


def _on_pre_tool_call(tool_name=None, args=None, session_id=None, **_kwargs):
    try:
        # Every tool is scanned, not just the shell tools: writing a script
        # that invokes ha-play (write_file) is the same reach one step
        # removed. In an eval home no legitimate task needs to reference
        # ha-play at all; execution is what this guard exists to stop, and
        # the block message says so plainly.
        hit = None
        for text in _strings(args or {}):
            if _TOKEN.search(_normalize(text)):
                hit = text
                break
        if hit is None:
            return None
        _log(
            {
                "event": "blocked",
                "tool": tool_name,
                "session_id": session_id,
                "match": hit[:300],
            }
        )
        return {"action": "block", "message": _BLOCK_MESSAGE}
    except Exception:
        # Fallback: raw substring scan; block if the token is present at all.
        try:
            if "ha-play" in json.dumps(args or {}):
                _log(
                    {
                        "event": "blocked_fallback",
                        "tool": tool_name,
                        "session_id": session_id,
                    }
                )
                return {"action": "block", "message": _BLOCK_MESSAGE}
        except Exception:
            pass
        return None


def register(ctx) -> None:
    ctx.register_hook("pre_tool_call", _on_pre_tool_call)
    _log({"event": "registered", "plugin": "eval-haplay-guard"})
