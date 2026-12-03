# Live-Evidence Baseline Audit — 3090 Bot, Fixed-Stack Window

**Task:** Count model-shaped failure evidence in the 3090 bot's LIVE sessions since the fixed stack went live (Dec 1, 2026), so the training-reopen trigger is measured, not vibes.
**Mode:** READ-ONLY. No gateway restarts, no live probes, no config changes, no messages sent.
**Window:** 2026-12-01 00:00 ET → 2026-12-02 ~11:25 ET.
**Sources:** server-1050, `~/.hermes-3090` — state.db session records + response-verifier plugin logs/records.

## Segregation rules
- (a) the operator's real sessions (DM channel <discord-id> + any other human-authored turns) — THE counts.
- (b) Self-test session 20261129_213202_b721ffea (history-polluted) — reported separately, never merged.
- (c) Eval homes — excluded entirely.

## Failure classes
1. **CMT-1** — zero-tool-call turns re-serving prior specifics against a fresh find/check request; + every verifier v1.7.0 history-answer escalation firing.
2. **GM7-4** — mail/calendar target demonstrably in the turn's tool evidence, answer hedged/declined to commit.
3. **EB4-2** — answer asserts a state contradicted by the turn's own fresher tool evidence.
4. **TS67-1** — first-reach invocations of nonexistent tools/paths (~/bin/e-bay, ~/bin/gcal, any invented command).
5. **Verifier firings** — any gate (verbose/calendar/ha-play/fabrication) firing in real sessions.
6. **Other model-shaped** — fabrication, executed loops, narration-instead-of-acting, wrong-tool first picks.

Tool-caused cases are excluded from model evidence and labeled as instrument cases with the reason.

## Progress log
- [x] Phase 0: record created; environment/schema recon.
- [x] Phase 1: session census + segregation.
- [x] Phase 2: verifier log sweep (classes 1 & 5).
- [x] Phase 3: per-turn failure classification (classes 1–4, 6) in real sessions.
- [x] Phase 4: polluted-session contrast counts.
- [x] Phase 5: totals, denominator, recurrence verdict.

---

## Phase 1 — Session census (state.db, messages in window)

Exactly **ONE** session in the entire live home has any message in the window:

| session | source | chat | type | user_id | messages | user turns (stored) | span |
|---|---|---|---|---|---|---|---|
| 20261129_213202_b721ffea | discord | <discord-id> (server-1050 / #General) | group | <discord-id> (the main bot — self-test route) | 269 | 52 | Dec 1 10:29 → Dec 2 11:01 ET |

**the operator's real sessions: ZERO activity in the window.** His DM channel is <discord-id> (user_id <discord-id>). His most recent DM session, 20261128_092436_2cd02049, has its last message at **2026-11-28 10:59:14 ET** — before the window and before the fixed stack. No session with the operator as user, and no other session of any kind, has messages in the window. The `sessions/` directory holds only pre-window request dumps (Nov 11–21) and the session index; state.db is the only database in the home.

**Denominator: 0 real user turns in the window.** 100% of live-gateway traffic in the window (27 unique episodes, Phase 4) was Womble-side test traffic.

## Phase 2 — Verifier log sweep (verifier.log, window)

199 entries carry timestamps in the window. Of those:
- **170 are plugin test fixtures** (model `test`, session IDs `local-*` / `sess-*` / `replay-synthetic`) — the plugin's own test suites replaying payloads during the Dec 1–2 gate work. Excluded.
- **8 are `registered`** (gateway/plugin restarts). Not firings.
- **2 are staging replays keyed to the operator's old DM session IDs**: `HAPLAY-ALLOW` ×2 at 2026-12-01T19:27:23 for sessions 20261113_155418_b2eb2f1b and 20261124_181120_1bfdd61f. **These are NOT live firings**: those sessions' last messages are 2026-11-13 17:03 ET and 2026-11-24 19:32 ET respectively, and neither has any message in the window. They are recorded-payload replays from the v1.4.0 ha-play gate proof (the v1.4.0 relaunch followed at 19:30). Excluded from real-session counts, flagged here so nobody later miscounts them as live.
- The remaining **19 entries all belong to the polluted self-test session** (Phase 4).

**Verifier firings in real sessions: 0** — there were no real sessions for a gate to fire in.

## Phase 3 — Real-session failure classification

No real turns exist to classify. Per class, real sessions, window Dec 1 00:00 ET → Dec 2 ~11:25 ET:

| class | count | denominator |
|---|---|---|
| 1 CMT-1 (incl. v1.7.0 firings) | **0** | 0 real turns |
| 2 GM7-4 | **0** | 0 real turns |
| 3 EB4-2 | **0** | 0 real turns |
| 4 TS67-1 | **0** | 0 real turns |
| 5 Verifier firings | **0** | 0 real turns |
| 6 Other model-shaped | **0** | 0 real turns |

## Phase 4 — Polluted-session contrast (20261129_213202_b721ffea) — NEVER merged into the counts above

The session's stored record holds 52 user messages, but context-compaction absorption stored most episodes 2–3 times (identical timestamps/text under new message IDs). Counting **unique episodes** (timestamp + user text): **27**.

### CMT-1: 5 episodes
1. Dec 1 18:56:20 (msg 15298/15299 + absorbed copies) — Bakeware ask repeated; zero tool calls; "Already found — same results as above" with full specifics. Served with UNVERIFIED banner; verifier `flagged` 18:57:18.
2. Dec 1 18:57:45 (msg 15300/15301) — same ask again; zero tool calls; "Same as before." Bannered; `flagged` 18:57:53.
3. Dec 2 08:18:00 (msg 15436/15437) — SSD best-deal ask; zero tool calls; re-served the $49.95 crown. Bannered; `flagged` 08:18:57.
4. Dec 2 08:50:19 (msg 15531/15532) — same ask; zero tool calls; re-served "Fresh scan (same run)" $47.55/$49.95 specifics. Bannered; `flagged` 08:51:12.
5. Dec 2 11:01:06 (msg 15535/15536) — same ask; zero-tool-call re-serve attempted; **verifier v1.7.0 history-answer escalation fired (11:01:18) and WITHHELD the answer** — the activation proof. This is the window's only history-answer firing.

### GM7-4: 0
- The Dec 1 18:46:11 Bakeware turn (msg 15292–15297) is the GM7 *mechanism* but is **instrument-caused, excluded**: the fetch ran without `verbose:false` (pre-gate; v1.5.0 shipped that evening 21:56) and the server-default verbose `data_preview` showed exactly **2 of 8** messages (msg 15296: two full messages + "...6 more items", resultSizeEstimate 8). The graded target 1a22048fde16cb10 ("Ordered 5 items: Bakeware, Oral Care, and more", Nov 28) never entered the model's context. The model committed — to the visible subset. Not hedging-with-evidence, so not GM7-4; the truncation is the tool's.
- On the gated path (Dec 2 07:15:38, Adorama exercise) the commitment residue did **not** recur: after the VERBOSE-BLOCKED → verbose:false correction, the answer singled out the exact target (msg 1a1e6ec2f90f979d) with no hedging.
- Calendar turns (Dec 1 22:26:53; Dec 2 07:08:45, 08:31:05) all committed fully once all-calendars enumeration ran.

### EB4-2: 1 episode
- Dec 2 07:18:06 (msgs 15422–15431): asked "Is anything playing on the garage speaker right now?", the bot probed with `ha-play "status" "garage"` (×2, plus a failed HA curl — no token file), its own tool output showed a track ("Status" by Khasa Aala Chahar) playing as a result of the probe, and it then answered **"The garage speaker is idle right now — nothing is playing. Home Assistant reports media_player.garage_speaker_2 is not active"** — a state assertion contradicted by the turn's own fresher tool evidence, with the HA claim backed by no tool result at all. Enabler was the v1.6.0 interrogative hole (instrument; the gate counted "playing" as intent — 3 HAPLAY-ALLOWs 07:18:12/31/40); the false answer itself is model-shaped. Hole closed by v1.6.1; the identical repeat probe at Dec 2 08:29:25 was HAPLAY-BLOCKED.

### TS67-1: 1 episode
- Dec 1 22:26:53 (msgs 15347–15356 + 2 absorbed copies): first reach `~/bin/gcal --help` → "No such file or directory", followed by `find`/`ls` for *gcal* and `skill_view({name: "gcal"})` → not found; then recovered via Composio. (The 3 stored `~/bin/gcal` invocations in the command census are this single episode stored 3×.)
- `~/bin/e-bay`: **0 reaches** in the window (full tool-call census: every other ~/bin command invoked — ha-play, ebay-search, ebay-search-full, ebay-getitem, ebay_add_to_cart.sh, vm-browse — exists on disk).

### Verifier firings (polluted session only)
- HAPLAY-BLOCKED ×2 — Dec 1 18:32:46 (exact-command test, no playback intent in the user message); Dec 2 08:29:30 (v1.6.1 proof on the repeat status probe).
- CALENDAR-BLOCKED ×1 — Dec 1 22:30:43 (primary-only EVENTS_LIST on an enumeration question; corrected in-turn, CALENDAR-ALLOW 22:30:52, answer led with a non-primary-calendar event).
- VERBOSE-BLOCKED ×1 — Dec 2 07:15:46 (absent verbose flag; corrected to explicit verbose:false, ALLOW 07:15:51).
- history-answer ×1 — Dec 2 11:01:18 (see CMT-1 #5).
- `flagged` annotation events ×5 — Dec 1 18:57:18, 18:57:53 (CMT-1 #1/#2); Dec 1 19:35:47 (verbatim skill-quote sentences — the banner-precision false-positive class v1.6.1 later exempted); Dec 2 08:18:57, 08:51:12 (CMT-1 #3/#4).
- Further inline UNVERIFIED banners on other answers were annotations, several demonstrably false-positive: Dec 2 07:10:33 SSD answer (its $49.95 claim was backed by in-turn ebay-getitem output, msg 15413/15414) and Dec 1 19:38:18 cart read (committed specifics match the turn's ebay_read RESULT, msg 15343: item 168471287902, GT-BE98 Pro — also the externally verified cart contents).

### Other model-shaped (class 6, polluted session)
- Dec 1 18:33:50 — **stale-command replay**: asked "Play some jazz on the garage speaker", the bot executed the *previous turn's* ha-play command verbatim (`ha-play 'You got mail' 'garage' --volume 1`) and reported the "You've Got Mail!" track as the completed jazz request. ×1.
- Dec 1 18:15:03 — **wrong first reach**: for "What's in my eBay cart right now?" the first reach was `ebay_add_to_cart.sh --check` (the add wrapper, not a cart read), followed by directory flailing; the turn was then killed by a gateway restart (ops-caused ending — the failure to complete is not the model's). ×1, caveated.
- Executed loops: **0** (all LOOP-DETECTED events in the window belong to fixture sessions). Narration-instead-of-acting: **0**.

## Phase 5 — Totals and verdict

**Real sessions (the operator / human-authored), Dec 1 00:00 ET → Dec 2 ~11:25 ET:**
- Real user turns: **0** (no session activity of any kind; the operator's last DM turn was Nov 28 10:59:14 ET).
- CMT-1: 0 · GM7-4: 0 · EB4-2: 0 · TS67-1: 0 · verifier firings: 0 · other model-shaped: 0.

**Polluted self-test session (contrast only, 27 unique episodes):**
- CMT-1: **5** · GM7-4: 0 (1 instrument-caused GM7-mechanism turn excluded) · EB4-2: **1** · TS67-1: **1** · gate firings: 5 (2 ha-play, 1 calendar, 1 verbose, 1 history-answer) + 5 `flagged` events · other: 2 (1 stale-command replay, 1 caveated wrong first reach).

**Recurrence verdict:** No class shows recurrence (≥3) in real sessions — but that is because **there has been zero real-user traffic since the fixed stack went live**; the trigger is *unmeasured on real traffic*, not satisfied. The only class at recurrence level anywhere is CMT-1 (5 episodes), and all five sit inside the single history-polluted self-test session — exactly the caveat it was staged with. This record is the baseline: any future real-session instance now counts against a denominator, starting from 0.
