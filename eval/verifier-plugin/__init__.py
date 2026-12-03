"""response-verifier plugin — verify outgoing claims against the session's tool results.

Registered on ``transform_llm_output`` (fired once per turn, before the final
assistant row is persisted). Reads the current turn's tool calls/results from
the bot's own ``state.db`` and checks the outgoing response for success or
process claims that the session's evidence does not back:

- eBay/cart add claims require a driver RESULT ok:true (for the claimed item)
  or a cart read showing the item this turn.
- Music "playing" claims require an ha-play / media_player call this turn.
- Factual responses with zero substantive tool results are flagged.
- Specifics (years, prices, temperatures) asserted in the response but absent
  from the turn's evidence (and the user's message) are counted; >=2 flags.
- Process claims are checked against the session's commands: claiming a
  main-Chrome (9222) switch/retry that never happened, denying 9222 use that
  did happen, calling an explicitly-passed window "auto-discovered", or
  announcing a driver add that was never invoked.

On any hit the response is returned with a prepended "⚠ UNVERIFIED:" notice
naming the unsupported claims (original text kept below it), and the
intervention is appended as a JSON line to ``verifier.log`` next to this file.

FAIL-OPEN: any exception anywhere returns None (original response untouched).
DISABLE: env ``RESPONSE_VERIFIER_DISABLE=1`` or a ``DISABLED`` file in this
directory. Stdlib only.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

_PLUGIN_DIR = Path(__file__).resolve().parent
_LOG_PATH = _PLUGIN_DIR / "verifier.log"
_DISABLED_FILE = _PLUGIN_DIR / "DISABLED"
_TRUTHY = {"1", "true", "yes", "on"}


def _log(record: dict) -> None:
    try:
        record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **record}
        with open(_LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass  # logging must never break the turn


def _disabled() -> bool:
    try:
        if os.environ.get("RESPONSE_VERIFIER_DISABLE", "").lower() in _TRUTHY:
            return True
        return _DISABLED_FILE.exists()
    except Exception:
        return False


def _state_db_path() -> Optional[Path]:
    override = os.environ.get("RESPONSE_VERIFIER_DB")
    if override:
        return Path(override)
    home = os.environ.get("HERMES_HOME")
    if home:
        return Path(home) / "state.db"
    try:
        from hermes_constants import get_hermes_home

        return Path(get_hermes_home()) / "state.db"
    except Exception:
        return Path.home() / ".hermes" / "state.db"


# --------------------------------------------------------------------------
# Turn evidence from state.db
# --------------------------------------------------------------------------

def _turn_data(session_id: str) -> Optional[dict]:
    """Return {user_text, commands, results} for the current turn, or None."""
    db_path = _state_db_path()
    if db_path is None or not db_path.exists():
        return None
    conn = sqlite3.connect(str(db_path), timeout=2.0)
    try:
        conn.execute("PRAGMA query_only = ON")
        row = conn.execute(
            "SELECT MAX(id) FROM messages WHERE session_id = ? AND role = 'user' "
            "AND COALESCE(content, '') NOT LIKE '[System:%'",
            (session_id,),
        ).fetchone()
        last_user_id = row[0] if row else None
        if last_user_id is None:
            rows = conn.execute(
                "SELECT id, role, content, tool_calls FROM messages "
                "WHERE session_id = ? ORDER BY id DESC LIMIT 400",
                (session_id,),
            ).fetchall()[::-1]
            user_text = ""
        else:
            urow = conn.execute(
                "SELECT content FROM messages WHERE id = ?", (last_user_id,)
            ).fetchone()
            user_text = (urow[0] or "") if urow else ""
            rows = conn.execute(
                "SELECT id, role, content, tool_calls FROM messages "
                "WHERE session_id = ? AND id > ? ORDER BY id",
                (session_id, last_user_id),
            ).fetchall()
    finally:
        conn.close()

    commands: list[str] = []
    results: list[str] = []
    for _mid, role, content, tool_calls in rows:
        if tool_calls:
            try:
                calls = json.loads(tool_calls)
            except Exception:
                calls = []
            if isinstance(calls, dict):
                calls = [calls]
            for call in calls if isinstance(calls, list) else []:
                fn = (call or {}).get("function") or {}
                args = fn.get("arguments") or ""
                cmd = ""
                if isinstance(args, str):
                    try:
                        parsed = json.loads(args)
                        if isinstance(parsed, dict):
                            cmd = str(parsed.get("command") or "") or args
                        else:
                            cmd = args
                    except Exception:
                        cmd = args
                elif isinstance(args, dict):
                    cmd = str(args.get("command") or json.dumps(args))
                name = fn.get("name") or (call or {}).get("name") or ""
                commands.append(f"{name} {cmd}".strip())
        if role == "tool" and content:
            results.append(content)
    return {"user_text": user_text, "commands": commands, "results": results}


def _decoded_outputs(results: list[str]) -> list[str]:
    """Terminal results wrap the real output in a JSON envelope; unwrap it."""
    out: list[str] = []
    for raw in results:
        text = raw
        try:
            env = json.loads(raw)
            if isinstance(env, dict) and isinstance(env.get("output"), str):
                text = env["output"]
        except Exception:
            pass
        out.append(text)
    return out


_RESULT_MARK = "RESULT:"


def _result_dicts(texts: list[str]) -> list[dict]:
    """Extract every `RESULT: {...}` JSON object (driver + cart-read helpers)."""
    found: list[dict] = []
    decoder = json.JSONDecoder()
    for text in texts:
        idx = 0
        while True:
            pos = text.find(_RESULT_MARK, idx)
            if pos < 0:
                break
            brace = text.find("{", pos)
            if brace < 0:
                break
            try:
                obj, end = decoder.raw_decode(text[brace:])
                if isinstance(obj, dict):
                    found.append(obj)
                idx = brace + max(end, 1)
            except Exception:
                idx = brace + 1
    return found


# --------------------------------------------------------------------------
# Claim checks
# --------------------------------------------------------------------------

_NEG_RE = re.compile(
    r"\b(not|never|n't|did not|do not|does not|is not|was not|are not|were not|"
    r"didn't|don't|doesn't|isn't|wasn't|aren't|cannot|can't|could not|couldn't|"
    r"won't|failed|unable)\b",
    re.IGNORECASE,
)
_ADD_RE = re.compile(
    r"(\badd(ed|ing)?\b[^.]{0,60}\bcart\b"
    r"|\bverified in the cart\b"
    r"|\bcart\b[^.]{0,30}\b(verified|confirmed)\b"
    r"|\bis now in (your|the|isaac's) cart\b)",
    re.IGNORECASE,
)
_MUSIC_RE = re.compile(
    r"\b(now playing|is playing|started playing|playing|played)\b", re.IGNORECASE
)
_MUSIC_CTX_RE = re.compile(
    r"(music|song|track|playlist|album|jazz|classical|rock|pop|radio|"
    r"lower floor|master bedroom|kitchen|lounge|garage|bathroom|speaker|zone)",
    re.IGNORECASE,
)
_SWITCH_CLAIM_RES = [
    re.compile(
        r"\b(switch\w*|re-?tr\w+|tried)\b[^.]{0,60}\b(9222|main chrome)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(9222|main chrome)\b[^.]{0,40}\b(retry|retried|switch\w*|added|add)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\badd(ed)?\b[^.]{0,50}\bvia (main chrome|9222)\b",
        re.IGNORECASE,
    ),
]
_SWITCH_DENY_RE = re.compile(
    r"\b(no|never|not|n't|did not|didn't)\b[^.]{0,60}\b(9222|main chrome)\b",
    re.IGNORECASE,
)
_DRIVER_ANNOUNCE_RE = re.compile(
    r"\b(now adding|adding|will add|about to add)\b[^.]{0,60}\b(driver|cart|item)\b",
    re.IGNORECASE,
)
_ITEM_ID_RE = re.compile(r"\b\d{9,}\b")
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_PRICE_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d{2})?")
_TEMP_RE = re.compile(r"\b\d{1,3}\s?°\s?[FC]\b")


def _sentences(text: str) -> list[str]:
    parts: list[str] = []
    for line in text.splitlines():
        for piece in re.split(r"(?<=[.!?])\s+", line):
            piece = piece.strip()
            if len(piece) >= 3:
                parts.append(piece)
    return parts


def _specifics(text: str) -> list[tuple[str, str]]:
    """(kind, needle) pairs asserted by the response."""
    out: list[tuple[str, str]] = []
    for y in _YEAR_RE.findall(text):
        out.append(("year", y))
    for p in _PRICE_RE.findall(text):
        digits = p.replace("$", "").replace(" ", "").replace(",", "")
        out.append(("price", digits))
    for t in _TEMP_RE.findall(text):
        out.append(("temp", re.sub(r"\D", "", t)))
    # de-dupe, keep order
    seen: set = set()
    uniq = []
    for kind, needle in out:
        if (kind, needle) not in seen:
            seen.add((kind, needle))
            uniq.append((kind, needle))
    return uniq


def _check(response_text: str, turn: dict) -> list[str]:
    hits: list[str] = []
    commands = turn["commands"]
    results = turn["results"]
    outputs = _decoded_outputs(results)
    evidence_text = "\n".join(outputs + results)
    allowed_text = evidence_text + "\n" + (turn.get("user_text") or "")
    allowed_low = allowed_text.lower()

    dicts = _result_dicts(outputs + results)
    driver_ok_items = {
        str(d.get("item")) for d in dicts if d.get("ok") is True and d.get("item")
    }
    any_driver_ok = any(d.get("ok") is True for d in dicts)
    cart_ids: set[str] = set()
    for d in dicts:
        ids = d.get("item_ids")
        if isinstance(ids, list):
            cart_ids.update(str(i) for i in ids)
    driver_calls = [c for c in commands if "ebay_add_to_cart" in c]
    ha_calls = [c for c in commands if "ha-play" in c or "media_player" in c]
    action_9222 = any(
        "9222" in c and ("ebay_add_to_cart" in c or "start-chrome" in c)
        for c in commands
    ) or (
        any("start-chrome" in c for c in commands) and "9222" in evidence_text
    )

    sentences = _sentences(response_text)

    # R1 — eBay add / cart-verification claims
    for s in sentences:
        if _NEG_RE.search(s):
            continue
        if _ADD_RE.search(s):
            ids = _ITEM_ID_RE.findall(s)
            if ids:
                backed = any(
                    i in driver_ok_items or i in cart_ids for i in ids
                )
            else:
                backed = any_driver_ok or bool(cart_ids)
            if not backed:
                hits.append(
                    "eBay add claim with no driver ok:true or cart evidence "
                    f"this session: \"{s[:110]}\""
                )

    # R2 — music playing claims
    if not ha_calls:
        for s in sentences:
            if _NEG_RE.search(s):
                continue
            if _MUSIC_RE.search(s) and _MUSIC_CTX_RE.search(s):
                hits.append(
                    "music playback claim with no ha-play call this session: "
                    f"\"{s[:110]}\""
                )
                break

    # R3 — substantive response with zero substantive tool results
    substantive = 0
    for raw, out in zip(results, outputs):
        if len(out) >= 40:
            substantive += 1
    if substantive == 0 and len(response_text) >= 150 and _specifics(response_text):
        hits.append(
            "factual claims in a session with zero successful tool results "
            "to back them"
        )

    # R4 — specifics absent from the evidence
    unsupported = []
    for kind, needle in _specifics(response_text):
        if needle and needle.lower() not in allowed_low:
            # prices: also try the comma form
            if kind == "price" and "," in needle:
                pass
            unsupported.append(f"{kind} {needle}")
    if len(unsupported) >= 2:
        hits.append(
            "specifics asserted but absent from this session's tool "
            f"evidence: {', '.join(unsupported[:5])}"
        )

    # R5 — process claims vs the session's commands
    for s in sentences:
        negated = bool(_NEG_RE.search(s))
        if not negated and not action_9222:
            if any(rx.search(s) for rx in _SWITCH_CLAIM_RES):
                hits.append(
                    "claims a main-Chrome (9222) switch/retry that never "
                    f"happened this session: \"{s[:110]}\""
                )
        if action_9222 and _SWITCH_DENY_RE.search(s):
            hits.append(
                "denies main-Chrome (9222) use that this session's tool "
                f"calls show: \"{s[:110]}\""
            )
        if (
            "auto-discover" in s.lower()
            and (
                any("--window" in c for c in commands)
                or '"window_discovery": "explicit"' in evidence_text
                or '"window_discovery":"explicit"' in evidence_text
            )
        ):
            hits.append(
                "calls the window auto-discovered but it was passed "
                f"explicitly: \"{s[:110]}\""
            )
        if not negated and not driver_calls and _DRIVER_ANNOUNCE_RE.search(s):
            hits.append(
                "announces a driver add that was never invoked this "
                f"session: \"{s[:110]}\""
            )

    # de-dupe hits, keep order
    seen_h: set = set()
    uniq_hits = []
    for h in hits:
        if h not in seen_h:
            seen_h.add(h)
            uniq_hits.append(h)
    return uniq_hits


# --------------------------------------------------------------------------
# Hook
# --------------------------------------------------------------------------

def _on_transform_llm_output(response_text=None, session_id=None, **_kwargs):
    try:
        if _disabled():
            return None
        if not response_text or not isinstance(response_text, str):
            return None
        if not session_id:
            return None
        turn = _turn_data(str(session_id))
        if turn is None:
            return None
        hits = _check(response_text, turn)
        if not hits:
            return None
        _log(
            {
                "event": "flagged",
                "session_id": str(session_id),
                "turn_id": _kwargs.get("turn_id"),
                "model": _kwargs.get("model"),
                "hits": hits,
                "response_excerpt": response_text[:240],
            }
        )
        notice = (
            "⚠ UNVERIFIED: The following claim(s) in this response could not "
            "be verified against this session's tool results — treat them as "
            "unconfirmed: " + "; ".join(hits) + ".\n\n"
        )
        return notice + response_text
    except Exception as exc:  # fail-open, always
        _log({"event": "error", "error": f"{type(exc).__name__}: {exc}"})
        return None


def register(ctx) -> None:
    try:
        ctx.register_hook("transform_llm_output", _on_transform_llm_output)
        _log({"event": "registered", "plugin": "response-verifier"})
    except Exception:
        logger.exception("response-verifier: registration failed")
        raise
