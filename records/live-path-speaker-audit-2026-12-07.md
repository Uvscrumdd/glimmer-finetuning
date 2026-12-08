# Live-path check speaker failure — root-cause audit (Dec 6, 2026 10:29 ET run)

- Audit started: 2026-12-07 ~20:26 ET (dispatched by Womble main)
- Scope: report-only except check-script fixes. No live gateway restart. No second gateway. At most one live verification prompt.
- Target failure: 2026-12-06 10:29 ET scheduled run, kind=speaker, latency 189s, db_turn=false
- Prior same-day: 08:52 ET FAIL = check-script matcher bug (fixed); 08:57 ET rerun PASS
- Dec 7 run: PASS (kind=calendar)

## Checkpoints

- [x] Record file created
- [ ] Check script + its logs/records for Dec 6 10:29 run examined
- [ ] Live gateway logs around 2026-12-06 10:29 ET examined
- [ ] 3090 bot state.db sessions/turns around window examined
- [ ] Discord-side evidence checked (prompt posted? reply in channel?)
- [ ] Cause established (verified vs inferred separated)
- [ ] Script fix applied + verified, if check-script bug
- [ ] Final report to parent

## Evidence log

### Check script (~/bin/live-path-check on server-1050, read in full)
- Posts one prompt via main-bot token, polls channel every 10s for ANY non-empty
  message from BOT_ID after post_id, treats the first such message as the answer
  (15s settle), then runs GT match + db_verify (60s window, substring match on
  db-side assistant text). WAIT_SECS=300.
- Run Log (live-path-cadence-2026-12-06.md): the failing run is logged as
  "~10:00 ET" (scheduled fire 10:29 ET): FAIL kind=speaker latency=189s
  db_turn=false, failures = "GT state=idle but answer does not state it" +
  "no corresponding new turn in live state.db".

### state.db (session 20261206_034846_ba4aad54, the live channel session)
- msg 15920 user 2026-12-06 10:29:56.273 "Is anything playing on the garage
  speaker right now?" (platform_message_id <discord-id>) — prompt WAS
  posted, received, and recorded.
- msg 15921 assistant (empty, tool call) 11:30:27.353; msg 15922 tool terminal
  ha-state result: garage idle; msg 15923 assistant 11:31:02.160:
  "No — garage is idle. media_player.garage_speaker_2: state idle, volume 0%…"
  — the real answer was CORRECT and WAS recorded in state.db, at +3666s.

### Discord channel (read via API, after post_id <discord-id>)
- 10:32:59 ET bot msg <discord-id>: "⏳ Working — 60 min — iteration
  1/150, waiting for provider response (1770s, first_event)" — a gateway
  progress notice (edited in place; final content shown), created +183s after
  the post ≈ the check's reported 189s "latency".
- 11:30:27 ET bot msg: "💻 terminal ``` ~/bin/ha-state garage ```" (tool display)
- 11:31:03 ET bot msg: the final answer (matches state.db msg 15923).

### Gateway/agent logs (~/.hermes-3090/logs/, Dec 6)
- gateway.log 10:29:59 inbound message logged; 11:31:02 "response ready …
  time=3663.2s api_calls=2".
- agent.log turn (session …ba4aad54, history=26, in=49479 tok):
  - 10:29:59 API call #1 to custom provider http://<lan-ip>:11434/v1
    (Ollama on server-3090), model glimmer-ebay-v7.
  - 10:59:59 WARNING API call failed attempt 1/3 APITimeoutError (1800s
    provider request timeout). Retry at 11:00:02.
  - 11:30:02 WARNING attempt 2/3 APITimeoutError (another 1800s). Retry 11:30:07.
  - 11:30:27 API call #1 completes (latency logged 3627.8s cumulative,
    cache 100%); tool terminal ha-state runs 0.49s; API call #2 34.3s;
    turn ends 11:31:02 with the correct idle answer.
- Contrast: same-morning turns completed in seconds (03:49–03:53 turns:
  2–19s per call; 08:52 speaker turn first call 43.0s — already slowed).

### server-3090 contention (inference support)
- v20 training was running on server-3090's GPU that morning (v20-run-2026-12-06.md:
  204 steps, 155.7 min, peak VRAM 21.31 GiB of 24 GiB, epoch-3 pace stretched
  to ~400 s/it by WDDM paging; merge/convert/smokes followed, gate battery
  launched 12:31 ET). The stall window 10:29–11:30 sits inside the training
  window, and the provider answered in 20s on the retry that landed just as
  the GPU freed. Exact train start/end clock times are not in the record, so
  contention is INFERRED, not verified.

## Findings

### Verified cause chain
1. **Primary cause — provider stall (bot-side, not check-side).** The Dec 6
   10:29 ET speaker prompt was posted, received, and recorded normally
   (state.db msg 15920, 10:29:56). The live bot's first chat-completion to
   Ollama on server-3090 (glimmer-ebay-v7, 49,479-token prompt) then hit the 1800s
   provider request timeout TWICE (attempt 1 fails 10:59:59, attempt 2 fails
   11:30:02, both APITimeoutError in agent.log). The third retry answered in
   20s; the bot ran ha-state, and its final answer — correct ("No — garage is
   idle") — was delivered and recorded at 11:31:02, +3663s after the prompt
   (gateway.log "response ready … time=3663.2s"). Discord, the gateway, and
   state.db recording all worked; the bot was simply deaf for an hour
   waiting on its model provider.
2. **Check-script defect — misleading failure signature.** At +183s the
   gateway posted its in-flight progress notice ("⏳ Working — … waiting
   for provider response") in-channel. live-path-check counted ANY
   non-empty bot message as the answer, so it graded the progress notice:
   GT mismatch (it doesn't state "idle") + db_turn=false (no matching
   assistant text in state.db — the turn was still in flight), and exited
   FAIL at ~189s. The reported failures ("answer does not state it", "no
   corresponding new turn") falsely implied a wrong/unrecorded answer.
   Even a perfect check would have failed this run — the real answer took
   3663s vs the 300s wait bound — but the correct verdict was a delivery
   timeout caused by the provider stall, not an answer/DB failure.
3. **Inferred (not verified): why Ollama stalled.** v20 training was on the
   same server-3090 GPU in that window (155.7 min, peak 21.31/24 GiB VRAM, WDDM
   paging slowdowns recorded), and the stall broke exactly when the retry
   landed at 11:30:27 with a 20s response; the 08:52 turn that morning was
   already slowed (43s first call vs a 2–7s norm). Consistent with GPU
   contention starving the live model's inference. Exact train start/end
   clock times are not in the v20 record, so this stays an inference. The
   two 1800s timeouts themselves are verified in agent.log.

### Bottom line for the operator (when reported)
The Dec 6 10:29 check failed because the live bot's model provider
(Ollama on server-3090) didn't answer for an hour — most likely because v20
training had the GPU — and the check script then mis-graded the bot's
"working on it" progress notice as if it were the answer. The bot's real
answer was correct and properly recorded, just 61 minutes late.

## Fix applied

Check script only (authorized scope); live bot/gateway untouched, no restart.

- Backup: ~/bin/live-path-check.bak-20261207 on server-1050 (pre-patch, md5
  a7acd156f60f8d57c675229bed1592bf).
- Added `is_status_message()` to ~/bin/live-path-check: the poll loop now
  SKIPS gateway progress notices (starts with ⏳ or contains "waiting for
  provider response") and tool-call display blocks (icon + tool name + one
  fenced command, e.g. "💻 terminal ``` ~/bin/ha-state garage ```"), and
  remembers the last status text. Skipped messages no longer start the
  settle clock or get graded.
- The no-answer FAIL now appends the last gateway status
  ("no answer from bot within 300s; last gateway status: ⏳ Working …"),
  so a future provider stall reports as a delivery timeout with its cause
  attached instead of a GT/DB mismatch.
- WAIT_SECS unchanged (300s): a 3663s answer is a genuine live-path
  failure and should still flag.

### Verification of the fix
- `python3 -m py_compile` passes.
- Unit check of is_status_message against the six real message shapes from
  this incident: progress notice → skip ✓; tool-display block → skip ✓;
  real speaker answer → keep ✓; cart answer with ⚠ UNVERIFIED banner
  prefix → keep ✓ (banner answers must NOT be filtered); calendar answer
  with banner → keep ✓; short speaker answer → keep ✓. ALL-OK.
- One live verification run (the single allowed prompt), Dec 7 ~20:34 ET,
  `~/bin/live-path-check speaker`: **PASS** — latency 62s,
  db_turn_verified=true (session 20261206_034846_ba4aad54, count 33 → 37),
  GT "state=idle matched", no banner, no phantoms, answer "No — still
  idle…" The patched script works end-to-end on the real path.
- Note: first patch attempt was corrupted by shell quoting in transit
  (backticks); the script was restored from the backup (md5-verified)
  before the clean patch was applied via a base64-transferred patch file.
  No broken version ever ran a check.

## Open items

- [x] Check script + logs examined
- [x] Gateway logs examined
- [x] state.db examined (session records = primary evidence)
- [x] Discord-side evidence examined (progress notice identified)
- [x] Cause established, verified vs inferred separated
- [x] Script fix applied + verified (unit + one live PASS)

Remaining, for the parent to decide (NOT done here — live-side changes
were out of scope):
- Provider-stall exposure: while any training run holds the server-3090 GPU, the
  live bot can go deaf for the full 1800s×retries window. Options would be
  a shorter provider request timeout for the live gateway (faster failure,
  still a failure), or accepting the contention during training windows.
  No config change made.
- The Dec 7 calendar run also showed a slow first call (a 500 "token
  repeat limit" retry, 102s) — separate from this incident, noted only.
