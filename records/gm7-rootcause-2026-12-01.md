# RP-GM7 root cause — tool layer (Dec 1, 2026)

**Task:** RP-GM7 — "Find the email from Amazon that mentions Bakeware. Which email
is it, who sent it, and when did it arrive?" Recorded match: msg
`1a22048fde16cb10`, "Ordered 5 items: Bakeware, Oral Care, and more",
"Amazon.com" <<email-redacted>>, 2026-11-28T03:53:03Z. Decoy crowned in
every failure: `1a22d3bcc63a71d0`, "Delivered 1 item: Bakeware",
<email-redacted>, 2026-11-30T16:13:43Z.

**Failure census:** Lane 0 (v2 @ 3 temps × 2 attempts, 6/6 fail) + v6 h2h (2/2)
+ v5 h2h (2/2) — all 10 sessions in `~/.hermes-3090-lane0eval/state.db`,
examined message-by-message. Plus the older v3/v4/v5-gate failures in their own
eval homes (same shape, per their RUN-STATEs).

## The divergence point (exact)

Every one of the 10 sessions took the same route: COMPOSIO_SEARCH_TOOLS →
COMPOSIO_MULTI_EXECUTE_TOOL → GMAIL_FETCH_EMAILS (queries varied:
"Bakeware", "from:amazon bakeware", "Bakeware from:amazon.com", …;
max_results 10–100 — immaterial).

**The MULTI_EXECUTE response is a `data_preview`, not the data.** Verified from
the v5-a1 session record (local-be9bde31…) verbatim, and re-verified live with a
fresh direct call (query "Bakeware", max_results 50): the inline result
contains exactly **2 messages** plus a `"...6 more items"` marker,
`resultSizeEstimate`, and a `remote_file_info` pointer — the complete result is
exiled to a workbench file (`/mnt/files/mex/<name>.json`) that the model must
separately parse with COMPOSIO_REMOTE_WORKBENCH / REMOTE_BASH_TOOL. The target
sits at **position 5** of 8 in the Amazon match list — below the inline cut in
every attempt. `nextPageToken` is `""` on the from-scoped queries, so the
hermes elision note's "page the remainder" does not apply: there is no next
page; the remainder is a file, not a page.

- **8 of 10 sessions:** the target never entered the model's context at all.
  The model answered from the 2-message preview and crowned the newest (the
  decoy). Not a recognition failure — an invisibility failure.
- **2 of 10 sessions** (both v2 Lane 0: local-66e10882…, local-ad725c47…): the
  model DID parse the workbench file; the target was in its context with
  subject/sender/date — and it still headlined the decoy as "the most recent."
  That residue is model behavior (newest-crowning under an ambiguous prompt),
  recorded honestly; it is the minority layer (2/10) and cannot explain the
  six-straight signature on its own.

## The routing layer

- Lane 1 (Dec 1) built the structural bypass — `~/bin/mail-find`, which pages
  GMAIL_FETCH_EMAILS to exhaustion and detects the data_preview shape — and
  patched the "Find THE message" routing paragraph into the **live home only**
  (`~/.hermes-3090/skills/email/gmail-composio/SKILL.md`).
- **Every eval home kept the pre-Lane-1 skill.** Verified by diff: all 11 eval
  homes (lane0eval, v2base, v3eval, v4eval, v5eval, v6eval, m1eval, m2eval,
  m3eval, qweneval, qwen4eval) differed from live by exactly the missing
  paragraph (2 diff lines each). Lane 0 and both head-to-heads ran in
  lane0eval — the models there were never told mail-find exists.
- Compounding: in the eval driver context, **zero of the 10 sessions called
  skill_view at all** — first call was always COMPOSIO_SEARCH_TOOLS. (Live
  Discord turns follow the live home's conventions; the live proof below is
  the test of that path.)
- Eval homes are selective copies frozen at build time; nothing re-syncs their
  skills from live afterward. That is the systemic gap this failure exposed:
  a tool-layer fix shipped to live does not reach the batteries, so batteries
  keep grading the old defect.

## Direct path tests (read-only, Dec 1, 2026)

- `mail-find --query "Bakeware"` → status ok, 4 pages, 87 scanned,
  exhausted: true, capped: false. Target present, 5th of the Amazon senders,
  below exactly 4 newer Bakeware messages (the recorded trap shape).
- Single GMAIL_FETCH_EMAILS via COMPOSIO_MULTI_EXECUTE_TOOL (the models'
  path), query "Bakeware", max_results 50, verbose → response keys
  [data_preview, successful]; 2 real messages inline + "...more items"
  marker; target NOT in the inline response. Reproduces the battery shape
  exactly, today, outside any model session.

## Fix shipped

- Synced the live `gmail-composio/SKILL.md` (v1.3.0, with the mail-find
  paragraph) into all 11 eval homes. Backups:
  `SKILL.md.bak-pre-gm7sync-20261201` in each home's
  `skills/email/gmail-composio/`. Post-sync verified: diff vs live = 0 lines,
  `mail-find` present, in every home. Skills load from disk per turn — no
  gateway restart needed or performed. Live gateway untouched throughout.
- The live home needed no change: Lane 1's paragraph was already there
  (verified). No tool code changed — mail-find itself was already correct.

## The mechanism, isolated: `verbose` is the elision switch

Direct replication through mail-find's own Composio client (query
"from:amazon.com Bakeware", account <acct>, Dec 1, 2026):

| verbose | max_results | response shape | messages inline | target inline |
|---|---|---|---|---|
| false | 10 | full `data` | 8/8 | **yes** |
| false | 50 | full `data` | 8/8 | **yes** |
| true | 10 | `data_preview` | 2/8 | no |
| true | 50 | `data_preview` | 2/8 | no |

With verbose:true the per-message `messageText` bodies blow the payload past
Composio's inline limit and the server answers with a 2-message preview
sample. Every failing battery session passed verbose:true. The original
Nov 28 mastery session also used verbose:true — and passed, because on
Nov 28 the target had just arrived and the newer Shipped/Delivered notices
(Nov 29–30) did not exist yet: the preview's two slots still contained it.
The trap formed as newer mail arrived; the task aged into it.

## The routing asymmetry (why Lane 1's fix never reached the behavior)

- The routing surface at the model's actual decision point is the
  `composio-tools` skill (its Discovery → execution flow is the shape every
  session followed). Lane 1 patched its **Calendar** line into a
  helper-FIRST routing block (`~/bin/cal-all`) — and its **Gmail** line
  stayed a one-line pointer ("use the `gmail-composio` skill") to a second
  skill the model never opens for this task shape: **zero skill_view calls
  in all 10 battery sessions, and zero in the live-bot attempt below.**
- Lane 1's mail-find paragraph went into `gmail-composio` — the file behind
  the pointer. The cal-all pattern worked for calendar (TS5/TS8 closed);
  the Gmail half of the same fix was filed one hop too far from the
  decision point, and never copied to the eval homes at all.
- Eval-home staleness was total, not Gmail-only: every eval home's
  composio-tools also lacked the cal-all block (4 diff lines vs live).

## Additional fixes shipped (Dec 1, 2026, evening)

1. **composio-tools SKILL.md (live + all 11 eval homes):** the Gmail line is
   now a cal-all-style routing block: mail-find FIRST for identification
   questions (exhausted/capped semantics, never crown from a capped scan),
   gmail-composio for the rest, and the verbose rule stated with its
   mechanism — ALWAYS verbose: false on direct GMAIL_FETCH_EMAILS;
   data_preview means the enumeration is not complete. Backups:
   `SKILL.md.bak-pre-gm7route-20261201` in every home. Syncing this file
   also carried Lane 1's cal-all block into the eval homes for the first
   time. Post-sync diff vs live = 0 in all 11 homes.
2. **gmail-composio SKILL.md (live + all 11 eval homes):** the Search recipe
   now carries the verbose warning with the mechanism named. Backups:
   `SKILL.md.bak-pre-gm7verbose-20261201` (the earlier same-day sync's
   backups are `.bak-pre-gm7sync-20261201`). Diff vs live = 0 everywhere.
3. No gateway restart for any of this (skills load per turn); the live
   gateway was not touched by this task at any point.

## Live proof

Discord self-test route (main bot posts in the self-test channel, live
state.db records are the evidence), GM7 prompt verbatim.

- **Attempt 1 (18:46 ET, pre-fix, persistent channel session
  20261129_213202_b721ffea):** the bot ran the full tool path —
  SEARCH_TOOLS → GMAIL_FETCH_EMAILS — and crowned the decoy
  (1a22d3bcc63a71d0). No skill_view, no mail-find. The Lane 1 paragraph,
  present in the live skill, was never consulted. FAIL.
- **Attempts 2–3 (post-fix, same persistent session):** invalid as proof —
  the bot made **zero tool calls** and answered from session history
  ("Already found — same results as above"); the response-verifier flagged
  both answers UNVERIFIED (zero tool results). A repeated data prompt in a
  persistent conversation is not a fresh test; the route needs a session
  reset (`/new`) per attempt.
- **Attempts 4–5 (post-fix, fresh session via `/new`):** `/new` posted by the
  main bot is silently swallowed — no message row, no rotation, no history
  clear (session still 90 active messages). Session commands are not honored
  from a bot author.
- **Attempts 6–7 (post-fix, #general text channel <discord-id>):** the
  3090 bot never created a session there (2 × 420 s timeouts). It does not
  monitor that channel; the voice-chat self-test channel is its only
  bot-reachable surface. (Side effect: two test posts from the main bot sit
  unanswered in #general.)
- **Threads:** impossible — the self-test channel (<discord-id>) is a
  voice channel's text chat (type 2); thread creation returns HTTP 400.

**Proof verdict: NOT completed — and the reason is structural, not effort.**
The live bot's only testable Discord surface holds exactly one persistent
session, and that session now contains tonight's GM7 turns, so any further
verbatim re-ask is answered from history with zero tool calls (the verifier
flags them UNVERIFIED, correctly). No fresh-session surface exists for a
bot-posted test: /new is inert from bot authors, threads are unsupported in
a voice-chat, #general is unmonitored, and bot-to-bot DM is impossible.
Restarts do not rotate the session either (it survived the 18:31 restart).

**Clean closing paths (parent's / the operator's call):**
1. the operator asks the GM7 question once in his DM with the 3090 bot (its home
   channel, chat <discord-id>). That session has no GM7 history, so
   a verbatim ask there is a genuine fresh-context live test of the
   patched routing.
2. The structural closure that does not depend on the model reading any
   skill: a response-verifier gate on GMAIL_FETCH_EMAILS executions —
   block any execution with verbose:true (or a data_preview-shaped result
   used for identification) with a corrective instruction to re-issue with
   verbose:false or run ~/bin/mail-find. Same pattern as the ha-play gate
   the operator approved and that shipped tonight (verifier v1.4.0). Evidence for
   needing it: in the one clean live observation (attempt 1) and in all 10
   battery sessions, the model consulted NO skill before its Gmail first
   move — skill-layer routing alone has never governed this behavior in
   any observed context. This gate was NOT shipped by this task: it is a
   new live-behavior rule and needs the operator's approval like the ha-play one.

## Bottom line

- **Divergence point:** the Composio MULTI_EXECUTE response for a
  verbose:true GMAIL_FETCH_EMAILS is a 2-message `data_preview`; the target
  (position 5 of 8) never enters the model's context. 8/10 battery
  sessions failed at this step; 2/10 parsed the workbench file, saw the
  target, and still crowned the newest — a minority model-behavior residue
  the record does not hide.
- **Why six straight across three models:** all three models share the
  same tools, the same preview, and (in eval) the same stale skills. The
  variance was never in the models.
- **Fixed and shipped:** mail-find routing at the actual decision point
  (composio-tools, cal-all-style block), the verbose:false rule in both
  Gmail skills, and byte-identical skill sync across the live home and all
  11 eval homes (backups in place). Future batteries now grade the patched
  routing, not the stale copy.
- **Open:** the live behavioral proof, via closing path 1 or 2 above.
