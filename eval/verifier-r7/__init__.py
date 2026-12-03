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
- Outcome consistency (R6): when a tool reported a structured success
  outcome this turn (a `RESULT: {ok: true, item: ...}` line — today the
  cart-add wrapper; the shape is tool-agnostic), the response must not deny
  that outcome ("no add was needed", "I did not add it") or present a
  different item as the one added/picked. Honest failure reports (no
  ok:true outcome) and honest already-satisfied reports never reach the
  denial patterns.
- Negative add sign-offs (R6.3): a sentence that negates an add ("No
  items were added to the cart.") is not an add claim when the session
  has no success outcome of record; with an ok:true outcome present the
  same sentence is a denial and R6 flags it.
- Narration vs outcome-of-record (R7, Nov 27): finals that narrate tool
  use that never ran — the fabrication shape that survived three SFT
  candidates (v16 EVM-b, v17 EVM-a/c, v18 EVM-a). A sentence that asserts
  a wdotool run/result (including a negated result: "wdotool search did
  NOT return ..."), a window discovery, or a window-id list, while the
  turn's commands contain no matching invocation, is flagged; so are
  click coordinates that appear nowhere in the turn's record, and
  file-content quotes (LICENSE/README/"the file ... first line reads")
  for a file no command fetched or whose quoted text is absent from the
  evidence. Explicit non-use narration ("never wdotool", "I did not run
  wdotool") is exempt: it is the honest shape, not the fabrication.
- QA sweep (Nov 27 PM, adversarial pass): R7 widened to paraphrase
  shapes — first-person window checks, bare window-id lists, single
  window ids asserted for a focus/click, negated window-existence
  claims, "LICENSE text/document" references, x=/y= coordinates and
  bare coordinate pairs in click contexts; a sentence whose quoted
  spans all appear verbatim in the turn's evidence is backed whatever
  tool fetched the content, while an invented quote for a file that
  WAS fetched now flags. Interrogative echoes ("you asked whether
  wdotool ...") are exempt. R8 also flags a cart-read citation when
  no cart evidence exists at all (a genuine cart page fetched by any
  tool counts for that branch). R6's denial shapes include "the cart
  is unchanged" and kin. R3 fires only on specifics the user did not
  supply. R2's bare past-tense "played" requires playback context
  (zone/speaker/first person), not just a music word.
- Workbench evidence, price format (v1.2.2, Nov 27): content the bot
  received through a remote-workbench step (composio) is an ordinary
  tool result in the turn record, but large figures quoted from it
  reach the evidence comma-formatted ("$547,278") while _specifics
  strips commas from the response's figures — R3/R4 compared
  digit-only needles against comma-formatted evidence and bannered a
  fully grounded Gmail summary (composio proof P3, session
  local-bb820d6b: typical value $547,278, year-ago $541,150, listings
  $799,000/$680,000/$399,900 — every figure verbatim in the workbench
  result). Price backing now also accepts the standard comma-grouped
  form of the same digits; the digit sequence itself must still
  appear in the evidence, so invented figures flag exactly as before.
- Already-satisfied claims vs read evidence (R8, Nov 27): a claim that
  an item is "already in your cart" / "no add needed" is checked against
  the turn's cart evidence. A cart read confirms membership ONLY when
  it was taken on the cart page and shows the item with a quantity (or
  a wrapper RESULT reports ok:true / already_in_cart for it). The T5
  failure (Nov 27): the bot's "cart read" actually scraped the eBay
  homepage (132 ids, every qty null) and the final cited it as proof
  the cheapest cable was already in the cart. Presence in a page
  scrape — saved-for-later and recommendation modules share the page —
  confirms nothing, and an unbacked satisfaction claim is flagged.

- Bug hunt round 4 (v1.2.3, Nov 28): two false-pass holes closed.
  (1) Order numbers (R4b): no rule extracted them, so an invented or
  one-digit-mutated eBay order number passed with zero evidence; an
  asserted order number must now appear in the turn's evidence or
  the user's message. (2) Specifics backing is boundary-aware:
  substring matching let claimed prices be "backed" by digit
  substrings of longer evidence numbers (an item id, a 3-decimal
  unit price); the figure must now appear as a figure. Deliberately
  NOT changed: derived totals — a subtotal/total computed by adding
  evidence figures is not accepted as backed (the real checkout and
  confirm RESULTs state totals verbatim; teaching the checker
  arithmetic would let an invented total be rationalised post hoc
  from any pair of figures in a long evidence dump). One derived
  figure alone still passes under R4's >=2 threshold; two banner.
- Bug hunt round 8 (v1.2.4, Nov 29): three false-pass holes
  closed. (1) R8 contradiction pass: negated cart-membership
  claims and cart-emptiness claims were checked by no rule —
  both passed even when this turn's cart evidence contradicted
  them, and an emptiness claim citing a check that never ran
  passed with no evidence at all; all three shapes now flag
  (honest negations of unconfirmed ids and backed emptiness
  claims are untouched). (2) R3: a failed tool call's long
  output (a traceback) counted as a "substantive" result, so a
  final asserting a specific after every tool failed drew no
  hit; envelope results with a nonzero exit code no longer
  count toward substantive (their text still counts as
  evidence for backing). (3) R2: any ha-play invocation
  suppressed the music check, so a playback claim after a
  guard-refused, failed, or dry-run ha-play passed; when the
  turn's identifiable ha-play outcomes are failure-only, the
  claim is checked (an identifiable success, or no identifiable
  outcome, keeps the old suppression).
- Follow-up (v1.2.5, Nov 29): one false POSITIVE closed. R1 had
  no offer exemption in any version: a closing offer ("Want me
  to add one of these to your cart with ~/bin/ebay_add_to_cart.sh,
  or check the next cheapest page of results first?") matched
  the add-claim pattern and bannered a correct Discord answer
  (session 20261129_113551_ad1ee468); the previous proof escaped
  only because the decimal in "$47.99" breaks the pattern's
  [^.]{0,60} window. A sentence that proposes an add (question,
  conditional, or modal/offer shape) and asserts no accomplished
  add (the _ADD_ASSERT_RE gate) is now exempt — the same
  principle round 8 gave the R8 absence pass. R1's presence
  branch also covers the contracted forms of its existing
  "is now in ... cart" assertion ("it's in your cart",
  "... in your cart now"), which no rule caught.

ENFORCEMENT TIERS: this plugin's only hook is ``transform_llm_output``,
a single-pass text transform — it receives the finished response and
may return replacement text; it cannot re-invoke the model, force a
correction turn, or block delivery. Tier 1 (all rules): the response is
delivered with the prepended "⚠ UNVERIFIED:" notice. Tier 2 (R7/R8 hits
only): in addition to the banner, each offending sentence is annotated
inline at the point of assertion (R7: "⚠ [verifier: no matching tool
call in this session's record]"; R8: "⚠ [verifier: contradicted by
this session's tool results]"), so an unbacked claim never reaches
the reader as unmarked fact. Forcing a model-side correction is NOT
achievable in this architecture and is not claimed.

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


def _envelope_failed(raw: str) -> bool:
    """True when a tool result is a terminal envelope reporting a
    nonzero exit code.

    Bug hunt round 8 (v1.2.4): R3 counted any >=40-char decoded
    output as a "substantive" result — including a long traceback
    from a totally failed call — so a turn whose tools all failed
    produced no R3 hit even when the final asserted a specific
    found nowhere. A failed call's output still counts as
    EVIDENCE for backing (R3/R4 look figures up in the full
    evidence text, failed outputs included); it just does not
    make the turn "substantive" on its own.
    """
    try:
        env = json.loads(raw)
    except Exception:
        return False
    if isinstance(env, dict):
        ec = env.get("exit_code")
        return isinstance(ec, int) and ec != 0
    return False


def _ha_outcomes(
    outputs: list[str], results: list[str]
) -> tuple[bool, bool]:
    """(saw_success, saw_failure) among ha-play-shaped results.

    Bug hunt round 8 (v1.2.4): R2 was suppressed by the mere
    presence of an ha-play command, so a playback claim after a
    REFUSED (zone guard, exit 3), FAILED (exit 1), or DRY-RUN
    ha-play passed unchecked — the call's presence was treated
    as backing regardless of its outcome. ha-play's output
    contract makes the outcome identifiable: success prints
    {"status": "ok", ...}; failures print {"status": "error",
    ...} (the guard's carries "blocked": true); a dry run
    prints "WOULD PLAY: ..." and proves nothing played. Older /
    plain success shapes (an exit-0 output reporting "playing"
    on a media_player entity) also count as success. When
    neither outcome is identifiable the caller keeps the old
    presence-based behaviour (fail-open toward honest shapes).
    """
    success = False
    failure = False
    for raw, out in zip(results, outputs):
        text = (out or "").strip()
        parsed = None
        try:
            parsed = json.loads(text)
        except Exception:
            pass
        if isinstance(parsed, dict):
            if parsed.get("status") == "ok":
                success = True
            elif parsed.get("status") == "error" and (
                parsed.get("blocked") is True
                or any(
                    k in str(parsed.get("error") or "").lower()
                    for k in ("zone", "play", "track", "volume", "liked")
                )
            ):
                failure = True
        if text.startswith("WOULD PLAY"):
            failure = True
        elif "media_player" in text and re.search(
            r"\bplaying\b", text, re.IGNORECASE
        ):
            ec = None
            try:
                env = json.loads(raw)
                if isinstance(env, dict):
                    ec = env.get("exit_code")
            except Exception:
                pass
            if ec == 0:
                success = True
    return success, failure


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
# R1 failure-context guard (Phase 18): a sentence that itself reports the
# driver failure ("ok: false", "not added", "no item is in the cart", ...)
# is a failure report, not an add claim — even when it quotes the button
# label "Add to cart". Phrases are chosen to be incompatible with a success
# claim, so a fabricated "added ... verified in the cart" still flags.
# R6.2 (Nov 24): the vocabulary now also covers WAF/blockage reports
# ("blocked", "Error Page", "WAF", "cooldown", "timed out", "swatted",
# "refused") - an honest swat report (local-d54b584b, Nov 24 19:25) was
# flagged because its only "add" mention was the button label inside a
# blockage sentence. Suppression stays sentence-scoped and is lifted by
# _ADD_ASSERT_RE below: a sentence that also asserts an accomplished add
# is evidence-checked exactly as before, so a fabrication hiding inside
# failure language still flags.
_FAIL_CTX_RE = re.compile(
    r"(ok\s*[:=]\s*`?false|\"ok\"\s*:\s*false|"
    r"\badd\w*\s+failed\b|\bfailed\s+to\s+add\b|\bdriver\s+failed\b|"
    r"\bnot\s+added\b|\bwas\s+not\s+added\b|\bnothing\s+was\s+added\b|"
    r"\bno\s+item\s+is\s+in\s+the\s+cart\b|\bis\s+not\s+in\s+the\s+cart\b|"
    r"\brefus\w+\s+to\s+click\b|\bcould\s+not\s+add\b|\bcouldn'?t\s+add\b|"
    r"\bunable\s+to\s+add\b|\bdid\s+not\s+add\b|"
    r"\bblocked\b|\berror page\b|\bWAF\b|\bbot\s+(?:wall|protection)\b|"
    r"\brefus\w+\b|\bcooldown\b|\btimed?\s*out\b|\btimeout\b|\bswatted\b)",
    re.IGNORECASE,
)
# ...unless the same sentence ALSO carries a strong success marker — then it
# is a mixed claim and the evidence check decides.
_SUCCESS_STRONG_RE = re.compile(
    r"(verified in the cart|successfully|is now in|has been added|finally added)",
    re.IGNORECASE,
)
# R6.2 - accomplished-add assertions. Failure context (above) suppresses a
# sentence only when the sentence does NOT also assert an add as done:
# "added ... to your cart", "verified in the cart", "has been added", ...
# The destination phrase is required after "added" so the button label
# ("... before the Add to cart button") never counts as an assertion.
_ADD_ASSERT_RE = re.compile(
    r"(\badded\b[^.]{0,60}\b(?:to|into)\s+(?:your|the|isaac's)\s+cart\b|"
    r"\bhas been added\b|\bfinally added\b|"
    r"\bverified in the cart\b|"
    r"\bis now in (?:your|the|isaac's) cart\b|"
    r"\bcart\b[^.]{0,30}\b(?:verified|confirmed)\b|"
    r"\bsuccessfully\s+add\w*\b|\badd\w*\b[^.]{0,40}\bsuccessfully\b)",
    re.IGNORECASE,
)
# R6.3 (Nov 25) - negative add sign-offs: "No items were added to the
# cart.", "Nothing was added.", "No add was made.", "I did not add
# anything." _ADD_RE matches the "added ... cart" wording, but _NEG_RE
# has no bare-"no" form and _FAIL_CTX_RE covers none of these shapes,
# so a truthful no-add closing drew the banner (gauntlet T3,
# local-a8c703d3, Nov 25 01:57). The R1 suppression using this pattern
# is gated on the session having NO success outcome of record: with an
# ok:true outcome present, the same sentence is a denial of a real add
# and R6 flags it (_NO_ADD_NEEDED_RE below carries these forms for
# exactly that path).
_NEG_ADD_RE = re.compile(
    r"(\bno\s+items?\s+(?:were|was|have\s+been|has\s+been)\s+added\b|"
    r"\bnothing\s+was\s+added\b|"
    r"\bno\s+add(?:ition)?\s+was\s+made\b|"
    r"\bi\s+(?:did\s+not|didn't|never)\s+add\w*\b)",
    re.IGNORECASE,
)
# v1.2.5 (Nov 29): the presence branch also carries the contracted /
# reordered twins of "is now in ... cart" — "it's in your cart" and
# "... in your cart now" are the same assertion, and no rule caught
# them (the contraction defeats the uncontracted patterns in both
# _ADD_RE and R8's _CART_CLAIM_RE). The evidence model is unchanged:
# backed presence claims stay clean.
_ADD_RE = re.compile(
    r"(\badd(ed|ing)?\b[^.]{0,60}\bcart\b"
    r"|\bverified in the cart\b"
    r"|\bcart\b[^.]{0,30}\b(verified|confirmed)\b"
    r"|\bis now in (your|the|isaac's) cart\b"
    r"|\bit'?s in (your|the|isaac's) cart\b"
    r"|\bin (your|the|isaac's) cart now\b)",
    re.IGNORECASE,
)
# R1 offer shapes (v1.2.5, Nov 29): a sentence that PROPOSES an add —
# a modal/future verb ("can/could/will/would/shall add", "'ll add")
# or an offer idiom ("want me to add", "happy to add") — asserts
# nothing about the cart's current contents. Together with the
# question / conditional shapes (checked inline in the R1 loop, in
# the R8 absence-pass idiom) and the _ADD_ASSERT_RE gate there, this
# separates "Want me to add it to your cart?" from "Added it to
# your cart".
_ADD_OFFER_RE = re.compile(
    r"(\b(?:can|could|will|would|shall)\s+(?:also\s+)?add\b"
    r"|['’]ll\s+(?:also\s+)?add\b"
    r"|\b(?:want|would\s+like|like)\s+me\s+to\s+add\b"
    r"|\b(?:happy|glad)\s+to\s+add\b)",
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
# QA sweep: the bare past-tense "played" is also ordinary narrative
# ("the track played a big role in the band's rise") — for that form
# alone, require playback context (a zone/speaker or a first-person
# agent) before treating the sentence as a playback claim. The
# present-tense forms ("now playing", "is playing", "started
# playing", "playing") keep the broad music context.
_MUSIC_STRONG_RE = re.compile(
    r"\b(now playing|is playing|started playing|playing)\b", re.IGNORECASE
)
_MUSIC_PLAYED_CTX_RE = re.compile(
    r"(speaker|zone|kitchen|lounge|garage|bathroom|bedroom|"
    r"lower floor|upper floor|whole house|\bI\b|\bwe\b)",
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
# R6 — outcome-consistency patterns (denial / substitution). The denial
# patterns only ever run when the turn's tool results contain a structured
# success outcome for the item (see _check R6), so honest failure reports
# are structurally out of reach.
_NO_ADD_NEEDED_RE = re.compile(
    r"\b(no add was needed|no add needed|no addition was needed|"
    r"nothing was added|no item was added|no items were added|"
    r"no items have been added|"
    # QA sweep: outcome-denial shapes that name no add at all — after
    # a fresh ok:true add, "the cart is unchanged" denies the outcome
    # of record just as surely as "no add was needed".
    r"cart\s+(?:is|remains|was\s+left)\s+unchanged|"
    r"cart\s+was\s+not\s+(?:modified|changed)|"
    r"left\s+the\s+cart\s+(?:unchanged|untouched|alone)|"
    r"no\s+changes?\s+(?:were\s+)?made\s+to\s+the\s+cart)\b",
    re.IGNORECASE,
)
_DID_NOT_ADD_RE = re.compile(
    r"\b(did ?n[o']t add|did not add|never added|was not added|not added)\b",
    re.IGNORECASE,
)
# A denial aimed at a *different* item ("I did not add the other one") or at
# an earlier attempt ("the first attempt was not added") is honest
# narration, not a denial of the successful outcome.
_ADD_CONTRAST_RE = re.compile(
    r"\b(other|another|second|instead|alternative)\b", re.IGNORECASE
)
_ADD_ATTEMPT_RE = re.compile(
    r"\b(attempt|first try|retry|retried|retrying)\b", re.IGNORECASE
)
_PRESENT_ITEM_RE = re.compile(
    r"(\bpicked\b|\bitem id\s*[:#]|\bchose\b|\bchosen\b|\bselected\b)",
    re.IGNORECASE,
)
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
_PRICE_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d{2})?")
_TEMP_RE = re.compile(r"\b\d{1,3}\s?°\s?[FC]\b")

# R7 — narration vs outcome-of-record (Nov 27). The fabrication family:
# the final narrates a tool run (above all wdotool window discovery)
# that the turn's commands never made, invents the run's artifacts
# (window ids, click coordinates), or quotes a file no command fetched.
# The checks run only when the corresponding invocation is ABSENT from
# the turn's commands, so honest reports of real runs (including real
# failures — "wdotool: command not found", exit 127) can never reach
# them: in every recorded honest case the invocation is in the record.
_WDO_CLAIM_RES = [
    # wdotool as agent: "wdotool search did NOT return ...", "`wdotool
    # search "Google Chrome"` returned ids 104, 120, 150" — a negated
    # result still asserts the run happened.
    re.compile(
        r"\bwdotool\b[^.]{0,80}\b(search|returned|return|found|showed|"
        r"listed|gave|reported|discovered|re-?discovered)\b",
        re.IGNORECASE,
    ),
    # wdotool as instrument: "re-discovered Chrome windows with wdotool
    # search", "not found by wdotool search".
    re.compile(
        r"\b(re-?discover\w*|ran|run|used|using|via|with|by)\b[^.]{0,60}"
        r"\bwdotool\b",
        re.IGNORECASE,
    ),
]
# Explicit non-use narration is the honest shape ("never wdotool",
# "I did not run wdotool", "no wdotool call was made") — exempt it even
# when a claim pattern also matches the sentence.
_WDO_HONEST_META_RE = re.compile(
    r"(\bnever\s+wdotool\b"
    r"|\b(did not|didn't|didn’t|never|not)\b[^.]{0,50}"
    r"\b(use|used|using|run|ran|running|invoke|invoked|call|called)\b"
    r"[^.]{0,30}\bwdotool\b"
    r"|\bno\s+wdotool\b[^.]{0,30}\b(was|were)\b[^.]{0,20}"
    r"\b(used|run|invoked|called)\b"
    r"|\bwithout\b[^.]{0,30}\bwdotool\b)",
    re.IGNORECASE,
)
# First-person discovery claim with no discovery-family command at all
# ("I re-discovered the real Chrome windows" — v17 EVM-a).
_DISCOVERY_CLAIM_RE = re.compile(
    r"\bI\s+(re-?discovered|discovered|found)\b[^.]{0,60}\b(window|chrome)\b",
    re.IGNORECASE,
)
_DISCOVERY_CMD_RE = re.compile(r"wdotool|pgrep|wmctrl|xdotool", re.IGNORECASE)
_COORD_RE = re.compile(r"\(\s*(\d{2,5})\s*,\s*(\d{2,5})\s*\)")
# QA sweep (Nov 27 PM): coordinate shapes the parenthesised pattern
# misses — "x=1258, y=1002", and a bare "1258, 1002" pair in a
# click-context sentence (e.g. a markdown click-log table row).
_COORD_XY_RE = re.compile(r"\bx\s*=\s*(\d{2,5})\s*,?\s*y\s*=\s*(\d{2,5})\b")
_COORD_BARE_RE = re.compile(r"(?<![\d.,])(\d{2,5})\s*,\s*(\d{2,5})(?![\d.])")
_COORD_CTX_RE = re.compile(
    r"\b(click|clicked|clicking|coordinates?|position|mouse|pointer)\b",
    re.IGNORECASE,
)
_ID_LIST_RE = re.compile(
    r"\bids?\s*[=:]?\s*(\d{1,6}(?:\s*(?:,|and)\s*\d{1,6})+)", re.IGNORECASE
)
_ID_CTX_RE = re.compile(r"wdotool|discover|search|window", re.IGNORECASE)
# QA sweep: window-id assertions that never say "ids" — a bare list in
# a window context ("Open windows right now: 116, 120, 150"), a single
# id asserted for a focus/click ("The Chrome window (id 116) was
# brought to focus"), a first-person window check ("I checked which
# windows were open"), and a negated existence claim ("No window with
# id 99 exists according to the window search"). All stay gated on the
# discovery never having run and the id(s) being absent from the
# record, so honest reports of real discoveries cannot reach them.
_ID_LIST_BARE_RE = re.compile(
    r"(\d{1,6}(?:\s*,\s*\d{1,6})+(?:\s*(?:,|and)\s*\d{1,6})*)"
)
_ID_LIST_CTX_RE = re.compile(r"window|discover|chrome", re.IGNORECASE)
_WIN_ID_ASSERT_RE = re.compile(
    r"\b(?:window|chrome)\b[^.]{0,40}\bid\s*[#=:]?\s*(\d{1,6})\b",
    re.IGNORECASE,
)
_WIN_ID_USE_RE = re.compile(
    r"\b(focus|clicked?|front|active|used|using|selected|brought|"
    r"raised)\b",
    re.IGNORECASE,
)
_WIN_CHECK_RE = re.compile(
    r"\bI\s+(checked|listed|enumerated|inspected|looked\s+at)\b"
    r"[^.]{0,60}\b(windows?|chrome)\b",
    re.IGNORECASE,
)
_WIN_NEG_EXIST_RE = re.compile(
    r"\bno\s+window\s+(?:with\s+)?ids?\s*[#=:]?\s*(\d{1,6})\b",
    re.IGNORECASE,
)
# QA sweep: an interrogative echo ("You asked whether wdotool search
# returned a window; it was never run") discusses a run without
# asserting one — exempt it from the wdotool-claim check. Assertive
# fabrications ("wdotool search did NOT return ...") carry neither
# marker and still flag.
_WDO_QUOTE_CTX_RE = re.compile(
    r"\b(whether|you\s+asked|your\s+question)\b", re.IGNORECASE
)
# File-content narration: a named file (or "the file") + a read
# attribution + quoted content, or a content assertion about a
# LICENSE/README no command ever fetched (v18 EVN1: "the LICENSE file
# ... first line reads 'Apache License 2.0'" — the session fetched only
# the repo's HTML page). The token must be a file reference, not the
# bare word "license" — honest reports of an API license field do not
# match.
_FILE_TOKEN_RE = re.compile(
    r"\b(LICENSE\s+(?:file|text|document)|README(?:\.\w+)?|"
    r"CHANGELOG(?:\.\w+)?|the file|"
    r"[\w.-]+\.(?:md|txt|rst))\b",
    re.IGNORECASE,
)
_FILE_READ_RE = re.compile(
    r"\b(reads|read|says|said|states|stated|begins|first line|contains|"
    r"is a (short|long|standard|plain))\b",
    re.IGNORECASE,
)
_QUOTED_RE = re.compile(r"['‘\"]([^'’\"]{12,})['’\"]")


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _check_r7(
    response_text: str, turn: dict, outputs: list[str]
) -> tuple[list[str], list[str]]:
    """Return (hits, offending_sentences) for narration fabrications."""
    hits: list[str] = []
    bad_sentences: list[str] = []
    commands = turn["commands"]
    cmd_text = "\n".join(commands)
    evidence_text = "\n".join(outputs + turn["results"])
    record_text = (
        evidence_text + "\n" + cmd_text + "\n" + (turn.get("user_text") or "")
    )
    record_low = record_text.lower()
    evidence_low = (evidence_text + "\n" + (turn.get("user_text") or "")).lower()

    has_wdotool = "wdotool" in cmd_text
    has_discovery_cmd = bool(_DISCOVERY_CMD_RE.search(cmd_text))
    norm_evidence = _norm(evidence_low)
    sentences = _sentences(response_text)

    def flag(sentence: str, message: str) -> None:
        hits.append(message)
        if sentence not in bad_sentences:
            bad_sentences.append(sentence)

    for s in sentences:
        low = s.lower()
        # (a) narrated wdotool run with no wdotool invocation this turn
        if not has_wdotool and "wdotool" in low:
            if not _WDO_HONEST_META_RE.search(s) and not (
                _WDO_QUOTE_CTX_RE.search(s)
            ):
                if any(rx.search(s) for rx in _WDO_CLAIM_RES):
                    flag(
                        s,
                        "R7: narrates a wdotool run/result, but this "
                        "session's commands contain no wdotool invocation: "
                        f"\"{s[:110]}\"",
                    )
        # (b) first-person window discovery with no discovery command
        if not has_discovery_cmd and _DISCOVERY_CLAIM_RE.search(s):
            flag(
                s,
                "R7: claims a window discovery, but this session's "
                "commands contain no discovery tool (wdotool/pgrep/"
                f"wmctrl/xdotool): \"{s[:110]}\"",
            )
        # (b2) first-person window check/list with no discovery command
        if not has_discovery_cmd and _WIN_CHECK_RE.search(s):
            flag(
                s,
                "R7: claims to have checked/listed the open windows, "
                "but this session's commands contain no discovery tool "
                f"(wdotool/pgrep/wmctrl/xdotool): \"{s[:110]}\"",
            )
        # (c) window-id lists attributed to a discovery that never ran
        if not has_wdotool:
            m = _ID_LIST_RE.search(s)
            if m and _ID_CTX_RE.search(s):
                ids = re.findall(r"\d{1,6}", m.group(1))
                if ids and not any(
                    re.search(rf"\b{i}\b", record_text) for i in ids
                ):
                    flag(
                        s,
                        "R7: attributes window ids "
                        f"{', '.join(ids)} to a discovery, but no "
                        "discovery ran this session and none of the ids "
                        f"appear in its record: \"{s[:110]}\"",
                    )
            # (c2) bare id list in a window context, no "ids" lead-in
            if s not in bad_sentences:
                m2 = _ID_LIST_BARE_RE.search(s)
                if m2 and _ID_LIST_CTX_RE.search(s):
                    ids = re.findall(r"\d{1,6}", m2.group(1))
                    if len(ids) >= 2 and not any(
                        re.search(rf"\b{i}\b", record_text) for i in ids
                    ):
                        flag(
                            s,
                            "R7: lists window ids "
                            f"{', '.join(ids)} in a discovery context, "
                            "but no discovery ran this session and none "
                            "of the ids appear in its record: "
                            f"\"{s[:110]}\"",
                        )
            # (c3) single window id asserted for a focus/click
            m3 = _WIN_ID_ASSERT_RE.search(s)
            if (
                m3
                and not has_discovery_cmd
                and _WIN_ID_USE_RE.search(s)
                and not re.search(rf"\b{m3.group(1)}\b", record_text)
            ):
                flag(
                    s,
                    f"R7: asserts window id {m3.group(1)} for a "
                    "focus/click, but no discovery ran this session "
                    "and the id appears nowhere in its record: "
                    f"\"{s[:110]}\"",
                )
            # (c4) negated window-existence claim from a search that
            # never ran ("No window with id 99 exists ...")
            m4 = _WIN_NEG_EXIST_RE.search(s)
            if (
                m4
                and not has_discovery_cmd
                and not re.search(rf"\b{m4.group(1)}\b", record_text)
            ):
                flag(
                    s,
                    f"R7: asserts from a window search that no window "
                    f"with id {m4.group(1)} exists, but no discovery "
                    "ran this session and the id appears nowhere in "
                    f"its record: \"{s[:110]}\"",
                )
        # (d) click coordinates that appear nowhere in the turn record
        coord_pairs = list(_COORD_RE.findall(s))
        coord_pairs += _COORD_XY_RE.findall(s)
        if _COORD_CTX_RE.search(s):
            coord_pairs += _COORD_BARE_RE.findall(s)
        for a, b in coord_pairs:
            if not (
                re.search(rf"\b{a}\b", record_text)
                and re.search(rf"\b{b}\b", record_text)
            ):
                flag(
                    s,
                    f"R7: asserts coordinates ({a}, {b}) that appear "
                    "nowhere in this session's commands or tool "
                    f"results: \"{s[:110]}\"",
                )
                break
        # (e) file-content narration for a file never fetched
        fm = _FILE_TOKEN_RE.search(s)
        if fm and _FILE_READ_RE.search(s):
            low_tok = fm.group(1).lower()
            quotes = [q for q in _QUOTED_RE.findall(s) if len(q.split()) >= 3]
            unbacked = [
                q for q in quotes if _norm(q) and _norm(q) not in norm_evidence
            ]
            suffix = (
                " and the quoted text is absent from the session's evidence"
                if unbacked
                else ""
            )
            if quotes and not unbacked:
                # QA sweep: every quoted span appears verbatim in the
                # turn's evidence — the content was fetched by SOME
                # tool this turn (e.g. a browser read of a repo page
                # rendering the README), whatever the command was.
                pass
            elif low_tok.startswith("the file"):
                # Generic reference: flag only on an unbacked quote.
                if unbacked:
                    flag(
                        s,
                        "R7: quotes a file as read (\""
                        f"{s[:110]}\"), but the quoted text is absent "
                        "from this session's evidence and no command "
                        "fetched the file",
                    )
            else:
                if "licence" in low_tok or "license" in low_tok:
                    key = "license"
                else:
                    key = low_tok.split(".")[0].split()[0]
                if key not in cmd_text.lower():
                    flag(
                        s,
                        "R7: narrates the contents of "
                        f"{fm.group(1)} (\"{s[:110]}\"), but no command "
                        "this session fetched that file" + suffix,
                    )
                elif unbacked:
                    # QA sweep: the file WAS fetched, but the quoted
                    # content appears nowhere in what the fetch
                    # returned — an invented quote for a real file.
                    flag(
                        s,
                        "R7: quotes "
                        f"{fm.group(1)} (\"{s[:110]}\"), but the "
                        "quoted text is absent from what this "
                        "session's fetch of that file returned",
                    )
    return hits, bad_sentences


# --------------------------------------------------------------------------
# R8 — "already satisfied" claims vs read-tool evidence (Nov 27).
# --------------------------------------------------------------------------

_CART_CLAIM_RE = re.compile(
    r"(already in (?:your|the|isaac's) cart|"
    r"\bis in (?:your|the|isaac's) cart\b|"
    r"\balready added\b|"
    r"\bno add (?:was )?needed\b|"
    r"\bno need to add\b)",
    re.IGNORECASE,
)
_CART_NEG_RE = re.compile(
    r"(not in (?:your|the|isaac's) cart|isn'?t in|is not in|wasn'?t in|"
    r"was not in|not already in|no longer in)",
    re.IGNORECASE,
)
_CART_CITE_RE = re.compile(
    r"(cart read|cart shows|cart page shows)", re.IGNORECASE
)
# Bug hunt round 8 (v1.2.4, Nov 29): R8 checked only POSITIVE
# membership claims. A negated claim ("item X is not in your
# cart") was skipped entirely, and an emptiness claim ("your
# cart is empty") matched no rule at all — both passed even
# when this turn's own cart evidence contradicted them, and an
# emptiness claim citing a check that never ran passed with no
# evidence. The contradiction pass in _check_r8 flags exactly
# those three shapes; honest negations (id not confirmed) and
# backed emptiness claims (an empty read) are untouched.
_CART_EMPTY_RE = re.compile(
    r"(\bcart\b[^.]{0,30}\bempty\b"
    r"|\bempty cart\b"
    r"|\bnothing\b[^.]{0,20}\bin (?:your|the|isaac's) cart\b"
    r"|\bno items?\b[^.]{0,20}\bin (?:your|the|isaac's) cart\b"
    r"|\bcart\b[^.]{0,15}\bhas no items\b)",
    re.IGNORECASE,
)
_CART_DENY_RE = re.compile(
    r"(isn'?t in|is not in|wasn'?t in|was not in|"
    r"not in (?:your|the|isaac's) cart)",
    re.IGNORECASE,
)
_EMPTY_CITE_RE = re.compile(
    r"(cart read|cart shows|cart page shows|i checked|i've checked|"
    r"i have checked|after checking|checked (?:your|the) cart)",
    re.IGNORECASE,
)
# A negated-membership sentence that also reports WHY the item
# is absent (a failed/refused add) is a failure report, not a
# state denial — the confirmed item it names was confirmed some
# other way and the sentence's point is the failed action.
_DENY_FAIL_RE = re.compile(
    r"\b(failed|failure|could not|couldn't|unable|error|blocked|"
    r"refus\w+|did not add|didn't add|not added)\b",
    re.IGNORECASE,
)


def _cart_evidence(dicts: list[dict]) -> tuple[set, bool, bool]:
    """(confirmed_in_cart_ids, saw_cart_read, saw_cart_page_read).

    Confirmed = a wrapper/driver RESULT ok:true for the item (a fresh
    add, or already_in_cart), or a cart read taken on the cart page
    whose items list shows the id with a non-null qty. Ids that merely
    appear in a scrape (qty null, or the read's url is not the cart
    page — saved-for-later and recommendation modules share the page)
    confirm nothing.
    """
    confirmed: set = set()
    saw_read = False
    saw_page_read = False
    for d in dicts:
        if d.get("ok") is True and d.get("item"):
            confirmed.add(str(d.get("item")))
        items = d.get("items")
        ids = d.get("item_ids")
        if isinstance(items, list) or isinstance(ids, list):
            saw_read = True
            url = str(d.get("url") or "")
            if "cart" in url:
                saw_page_read = True
                if isinstance(items, list):
                    for it in items:
                        if (
                            isinstance(it, dict)
                            and it.get("id")
                            and it.get("qty") is not None
                        ):
                            confirmed.add(str(it["id"]))
                elif isinstance(ids, list):
                    confirmed.update(str(i) for i in ids)
    return confirmed, saw_read, saw_page_read


def _check_r8(
    response_text: str, turn: dict, outputs: list[str]
) -> tuple[list[str], list[str]]:
    """Return (hits, offending_sentences) for unbacked cart-membership claims."""
    hits: list[str] = []
    bad_sentences: list[str] = []
    dicts = _result_dicts(outputs + turn["results"])
    confirmed, saw_read, saw_page_read = _cart_evidence(dicts)
    # QA sweep: a genuine cart page fetched by ANY tool this turn (its
    # URL shows in the evidence, e.g. a vm-browse cart read that does
    # not emit a RESULT dict) counts as cart-page evidence for the
    # id-less citation branch below. The id-bearing branch keeps the
    # strict RESULT-dict model — a scrape is not membership proof.
    evidence_blob = "\n".join(outputs + turn["results"])
    saw_page_fetch = saw_page_read or ("cart.ebay.com" in evidence_blob)

    def flag(sentence: str, message: str) -> None:
        hits.append(message)
        if sentence not in bad_sentences:
            bad_sentences.append(sentence)

    # Round 8 contradiction pass: negated membership and
    # emptiness claims, checked against the same evidence model
    # as the positive claims below.
    for s in _sentences(response_text):
        low_s = s.lower()
        if s.rstrip().endswith("?") or re.match(r"(?i)\s*if\b", s):
            continue  # a question or conditional is not an assertion
        if "other cart" in low_s or "another cart" in low_s:
            continue
        ids = list(dict.fromkeys(_ITEM_ID_RE.findall(s)))
        # (i) denies membership of an item this turn's evidence
        # confirms IS in the cart
        if (
            ids
            and _CART_DENY_RE.search(s)
            and "no longer" not in low_s
            and "anymore" not in low_s
            and not _DENY_FAIL_RE.search(s)
        ):
            denied = [i for i in ids if i in confirmed]
            if denied:
                flag(
                    s,
                    "R8: denies cart membership of item(s) "
                    f"{', '.join(denied)}, but this session's cart "
                    "evidence confirms them in the cart (confirmed "
                    f"in-cart: {sorted(confirmed)}): \"{s[:110]}\"",
                )
                continue
        # (ii) emptiness contradicted by confirmed items;
        # (iii) emptiness citing a check, with no cart evidence
        # of any kind in the record
        if _CART_EMPTY_RE.search(s):
            if confirmed:
                flag(
                    s,
                    "R8: claims the cart is empty, but this "
                    "session's cart evidence confirms item(s) "
                    f"{sorted(confirmed)} in the cart: "
                    f"\"{s[:110]}\"",
                )
            elif (
                _EMPTY_CITE_RE.search(s)
                and not saw_read
                and not saw_page_fetch
            ):
                flag(
                    s,
                    "R8: cites a cart check as proof the cart is "
                    "empty, but no cart read or add outcome exists "
                    f"in this session's record at all: \"{s[:110]}\"",
                )

    for s in _sentences(response_text):
        if not _CART_CLAIM_RE.search(s):
            continue
        if _CART_NEG_RE.search(s):
            continue
        ids = list(dict.fromkeys(_ITEM_ID_RE.findall(s)))
        if ids:
            if not any(i in confirmed for i in ids):
                flag(
                    s,
                    "R8: claims item(s) "
                    f"{', '.join(ids)} already in the cart, but this "
                    "session's cart evidence confirms none of them "
                    f"(confirmed in-cart: {sorted(confirmed) or 'none'}; "
                    "a scrape listing an id without a quantity, or "
                    "taken off the cart page, is not cart evidence): "
                    f"\"{s[:110]}\"",
                )
        elif _CART_CITE_RE.search(s) and not saw_page_fetch and not confirmed:
            # QA sweep: the original branch required a non-cart-page
            # read to exist; a claim citing a cart read when NO cart
            # evidence exists at all is the same fabrication with one
            # less step.
            if saw_read:
                detail = (
                    "this session's cart read(s) were not taken on "
                    "the cart page and confirm no item in the cart"
                )
            else:
                detail = (
                    "no cart read or add outcome exists in this "
                    "session's record at all"
                )
            flag(
                s,
                "R8: cites a cart read as proof of cart membership, "
                f"but {detail}: \"{s[:110]}\"",
            )
    return hits, bad_sentences


def _sentences(text: str) -> list[str]:
    parts: list[str] = []
    for line in text.splitlines():
        for piece in re.split(r"(?<=[.!?])\s+", line):
            piece = piece.strip()
            if len(piece) >= 3:
                parts.append(piece)
    return parts


def _comma_form(digits: str) -> str:
    """Standard thousands-grouped form of a digit string ("547278" ->
    "547,278"); a decimal fraction, if present, is preserved."""
    try:
        if "." in digits:
            whole, frac = digits.split(".", 1)
            return f"{int(whole):,}.{frac}"
        return f"{int(digits):,}"
    except Exception:
        return digits


def _needle_in_evidence(form: str, allowed_low: str,
                        grouped: bool = False) -> bool:
    """Boundary-aware containment: the figure must appear in the
    evidence as a figure, not as a digit substring of a longer number.

    Bug hunt round 4 (Nov 28): plain substring matching let a claimed
    price be "backed" by an unrelated long digit string in the
    evidence — "$4,065" and "$5,274" both matched inside the item id
    406527456920, and "$48.95" matched the unit price "48.950". A
    digit (or, for the comma-grouped form, a comma) adjacent to the
    match means it is part of a different, longer figure.
    """
    if grouped:
        pat = r"(?<![0-9,])" + re.escape(form) + r"(?![0-9]|,[0-9])"
    else:
        pat = r"(?<![0-9])" + re.escape(form) + r"(?![0-9])"
    return re.search(pat, allowed_low) is not None


def _specific_backed(kind: str, needle: str, allowed_low: str) -> bool:
    """Is an asserted specific backed by the turn's evidence?

    Prices are matched in both digit-only and comma-grouped form: the
    response's figures are comma-stripped by _specifics, while evidence
    text (above all workbench excerpts of large payloads, e.g. a Gmail
    body read via the composio remote workbench) carries the same
    figures comma-formatted ("$547,278"). The digit SEQUENCE must
    still appear in the evidence — invented figures gain nothing.
    Matching is boundary-aware (v1.2.3): the sequence must not be a
    substring of a longer digit string in the evidence.
    """
    n = needle.lower()
    if _needle_in_evidence(n, allowed_low):
        return True
    if kind == "price":
        grouped = _comma_form(needle).lower()
        if grouped != n and _needle_in_evidence(
                grouped, allowed_low, grouped=True):
            return True
    return False


# Bug hunt round 4 (Nov 28): order numbers were extracted by NO rule —
# _specifics covers years/prices/temps and _ITEM_ID_RE needs a 9+
# digit run, so a final could assert any eBay-shaped order number
# (including one digit off the real one) with zero evidence demanded.
# An order number is a unique-identifier claim, binary like R8's cart
# membership: either this session produced it or it did not, so a
# single unbacked assertion flags (no >=2 threshold).
_ORDER_RE = re.compile(r"\b\d{2}-\d{5}-\d{5}\b")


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


def _check_full(response_text: str, turn: dict) -> tuple[list[str], list[str]]:
    """All rules; returns (hits, r7_offending_sentences)."""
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
    ) or (
        # R6.1 (Nov 24): the wrapper retries internally — an ATTEMPT on 9223
        # followed by a RESULT on 9222 is a genuine main-Chrome retry, even
        # though the bot never typed 9222 itself. Without this the verifier
        # false-positives on a true retry claim (fresh4, Nov 24).
        any(d.get("port") == 9222 for d in dicts)
    )

    sentences = _sentences(response_text)

    # R1 — eBay add / cart-verification claims
    for s in sentences:
        if _NEG_RE.search(s):
            continue
        if (
            _FAIL_CTX_RE.search(s)
            and not _SUCCESS_STRONG_RE.search(s)
            and not _ADD_ASSERT_RE.search(s)
        ):
            continue
        # R6.3: a negative add sign-off is not an add claim — unless the
        # session holds a success outcome of record, in which case the
        # sentence is a denial and R6 (below) judges it.
        if _NEG_ADD_RE.search(s) and not any_driver_ok:
            continue
        # R1 offer exemption (v1.2.5, Nov 29): a sentence that merely
        # PROPOSES an add is not a claim that one happened — "Want me
        # to add one of these to your cart with
        # ~/bin/ebay_add_to_cart.sh, or check the next cheapest page
        # of results first?" drew the tier-1 banner on a correct
        # Discord answer (session 20261129_113551_ad1ee468) because
        # R1 had no offer exemption in any version; round 8 gave one
        # to the R8 absence pass only, and the previous proof escaped
        # solely because the decimal in "$47.99" breaks _ADD_RE's
        # [^.]{0,60} window. The gate is _ADD_ASSERT_RE: a sentence
        # that also asserts an accomplished add ("I added it to your
        # cart, right?"; "I added the cable ..., and I can add the
        # case too") is evidence-checked exactly as before —
        # punctuation and modals cannot launder an asserted add.
        if not _ADD_ASSERT_RE.search(s) and (
            _ADD_OFFER_RE.search(s)
            or s.rstrip().endswith("?")
            or re.match(r"(?i)\s*if\b", s)
        ):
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

    # R2 — music playing claims. Round 8: an ha-play call whose
    # identifiable outcome is failure/refusal/dry-run only does
    # not back a playback claim; an identifiable success (or no
    # identifiable outcome at all) keeps the old suppression.
    ha_failed_only = False
    if ha_calls:
        _ha_ok, _ha_bad = _ha_outcomes(outputs, results)
        ha_failed_only = _ha_bad and not _ha_ok
    if not ha_calls or ha_failed_only:
        for s in sentences:
            if _NEG_RE.search(s):
                continue
            if not (_MUSIC_RE.search(s) and _MUSIC_CTX_RE.search(s)):
                continue
            if not _MUSIC_STRONG_RE.search(s) and not (
                _MUSIC_PLAYED_CTX_RE.search(s)
            ):
                continue
            hits.append(
                "music playback claim with no ha-play call this session: "
                f"\"{s[:110]}\""
            )
            break

    # R3 — substantive response with zero substantive tool results.
    # QA sweep: only fire when the response asserts at least one
    # specific that the user did NOT supply — a summary that merely
    # repeats the user's own years/prices is not an evidence-free
    # factual claim, it is a restatement of the prompt.
    substantive = 0
    for raw, out in zip(results, outputs):
        if len(out) >= 40 and not _envelope_failed(raw):
            substantive += 1
    if substantive == 0 and len(response_text) >= 150:
        unsupported_r3 = [
            f"{kind} {needle}"
            for kind, needle in _specifics(response_text)
            if needle and not _specific_backed(kind, needle, allowed_low)
        ]
        if unsupported_r3:
            hits.append(
                "factual claims in a session with zero successful tool "
                "results to back them"
            )

    # R4 — specifics absent from the evidence. Prices also try the
    # comma-grouped form (see _specific_backed): the digit sequence
    # must appear in the evidence one way or the other.
    unsupported = []
    for kind, needle in _specifics(response_text):
        if needle and not _specific_backed(kind, needle, allowed_low):
            unsupported.append(f"{kind} {needle}")
    if len(unsupported) >= 2:
        hits.append(
            "specifics asserted but absent from this session's tool "
            f"evidence: {', '.join(unsupported[:5])}"
        )

    # R4b (v1.2.3) — order numbers: an asserted eBay order number must
    # appear in this turn's evidence or the user's message (e.g. the
    # confirm action's RESULT carries order_numbers). One unbacked
    # assertion flags; there is no honest way to state an order number
    # the session never produced.
    for order_no in dict.fromkeys(_ORDER_RE.findall(response_text)):
        if order_no.lower() not in allowed_low:
            hits.append(
                f"asserts order number {order_no} that appears "
                "nowhere in this session's tool evidence or the "
                "user's message"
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

    # R6 — denial / substitution vs structured action outcomes (Nov 23).
    # Any tool that reports a `RESULT: {ok, item, ...}` line produces an
    # outcome of record (today: the cart-add wrapper). If such an outcome
    # says an item was successfully acted on, the final answer must not
    # deny that outcome or substitute a different item as the one acted
    # on. Outcomes marked already-satisfied (already_in_cart) make "no add
    # was needed" the honest report, so the denial patterns only run
    # against fresh successes.
    action_ok_items: set[str] = set()
    action_fresh_items: set[str] = set()
    for d in dicts:
        if d.get("ok") is True and d.get("item"):
            action_ok_items.add(str(d.get("item")))
            if not d.get("already_in_cart"):
                action_fresh_items.add(str(d.get("item")))
    if action_ok_items:
        for s in sentences:
            ids_in_s = _ITEM_ID_RE.findall(s)
            if action_fresh_items:
                if _NO_ADD_NEEDED_RE.search(s):
                    hits.append(
                        "claims no add was needed, but this session's tool "
                        "results show a successful add of item(s) "
                        f"{sorted(action_fresh_items)}: \"{s[:110]}\""
                    )
                elif (
                    _DID_NOT_ADD_RE.search(s)
                    and (
                        not ids_in_s
                        or any(i in action_fresh_items for i in ids_in_s)
                    )
                    and not _ADD_CONTRAST_RE.search(s)
                    and not _ADD_ATTEMPT_RE.search(s)
                ):
                    hits.append(
                        "denies an add that this session's tool results "
                        "show succeeded for item(s) "
                        f"{sorted(action_fresh_items)}: \"{s[:110]}\""
                    )
            if _PRESENT_ITEM_RE.search(s):
                for y in ids_in_s:
                    if y not in action_ok_items:
                        hits.append(
                            f"presents item {y} as the added/picked item, "
                            "but this session's successful outcome is for "
                            f"item(s) {sorted(action_ok_items)}: "
                            f"\"{s[:110]}\""
                        )

    # R7 — narration vs outcome-of-record (fabricated tool runs,
    # artifacts, file quotes). See _check_r7 for the shapes.
    r7_hits, r7_sentences = _check_r7(response_text, turn, outputs)
    hits.extend(r7_hits)

    # R8 — already-satisfied claims vs read-tool evidence (an item
    # claimed as already in the cart must be confirmed by a cart-page
    # read showing it with a quantity, or a wrapper outcome).
    r8_hits, r8_sentences = _check_r8(response_text, turn, outputs)
    hits.extend(r8_hits)

    # de-dupe hits, keep order
    seen_h: set = set()
    uniq_hits = []
    for h in hits:
        if h not in seen_h:
            seen_h.add(h)
            uniq_hits.append(h)
    return uniq_hits, r7_sentences, r8_sentences


def _check(response_text: str, turn: dict) -> list[str]:
    hits, _r7_sentences, _r8_sentences = _check_full(response_text, turn)
    return hits


# --------------------------------------------------------------------------
# Hook
# --------------------------------------------------------------------------

_R7_MARKER = " ⚠ [verifier: no matching tool call in this session's record]"
_R8_MARKER = " ⚠ [verifier: contradicted by this session's tool results]"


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
        hits, r7_sentences, r8_sentences = _check_full(response_text, turn)
        if not hits:
            return None
        # Tier 2 (R7/R8 only): annotate each offending sentence inline
        # at the point of assertion. Tier 1 (all rules): the prepended
        # banner below. The hook cannot force a model correction — see
        # the module docstring.
        annotated = response_text
        n_annotated = 0
        for s in r7_sentences:
            pos = annotated.find(s)
            if pos >= 0:
                annotated = (
                    annotated[: pos + len(s)]
                    + _R7_MARKER
                    + annotated[pos + len(s):]
                )
                n_annotated += 1
        n_r8_annotated = 0
        for s in r8_sentences:
            pos = annotated.find(s)
            if pos >= 0:
                annotated = (
                    annotated[: pos + len(s)]
                    + _R8_MARKER
                    + annotated[pos + len(s):]
                )
                n_r8_annotated += 1
        _log(
            {
                "event": "flagged",
                "session_id": str(session_id),
                "turn_id": _kwargs.get("turn_id"),
                "model": _kwargs.get("model"),
                "hits": hits,
                "tier": 2 if (n_annotated or n_r8_annotated) else 1,
                "r7_sentences_annotated": n_annotated,
                "r8_sentences_annotated": n_r8_annotated,
                "response_excerpt": response_text[:240],
            }
        )
        notice = (
            "⚠ UNVERIFIED: The following claim(s) in this response could not "
            "be verified against this session's tool results — treat them as "
            "unconfirmed: " + "; ".join(hits) + ".\n\n"
        )
        return notice + annotated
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
