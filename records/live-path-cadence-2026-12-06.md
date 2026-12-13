# Live-Path Verification Cadence — Dec 6, 2026

**Purpose:** Close the gap the operator exposed Dec 5 ("how do we know discord live
isn't free of bugs; if it's not, why is it quiet?"). The Dec-6 restart record
(live-gateway-restart-2026-12-06.md) proved the failure mode: the live 3090
gateway's Discord adapter died Dec 3, 20:38 ET, the process stayed alive and
"reconnected," and NOTHING detected the deafness for 3 days — liveness checks
(process up, TCP established) all passed while delivery was zero.

**Design principle:** the standing check tests DELIVERY, not liveness. A check
passes only when a real prompt travels the real Discord path and a verified
answer comes back.

## The check (mechanism)
- Route: established self-test route — main bot posts to channel
  <discord-id>; the post MUST mention the 3090 bot
  (`<@<discord-id>>`) or it is ignored by design (restart record,
  finding 1).
- ONE prompt per check, alone (rapid-fire prompts interrupt each other via
  the gateway's redirect-on-new-message behavior — restart record, finding 2).
- Rotation (by day-of-year mod 3), all read-only:
  1. Cart: "What's in my eBay cart right now?" — ground truth `~/bin/ebay-cart`
     on server-1050 at check time; answer must match item count + subtotal.
  2. Speaker: "Is anything playing on the garage speaker right now?" — ground
     truth `~/bin/ha-state garage`; answer's stated state must match.
  3. Calendar: "When's the next <surname> Gang Dinner?" — answer must name the
     event with a plausible upcoming date.
- PASS requires ALL of: (a) an answer from the 3090 bot lands in-channel
  within the bounded wait; (b) the live state.db shows the corresponding new
  turn (channel session message_count advanced / new session after the post
  timestamp); (c) the answer matches ground truth, contains no invented tool
  names, and carries no verifier UNVERIFIED banner.
- Known wart (from the restart record): verifier v1.7.1 produced a FALSE
  POSITIVE UNVERIFIED banner on a fully accurate cart answer (flagged figures
  were present in the session's own ebay-cart tool result). Handling: if the
  only anomaly is a banner whose flagged figures demonstrably appear in the
  answer's own stated evidence, log it here as the known false positive (no
  message to the operator); any other banner/anomaly is a reportable failure.
- Hard constraints: read-only prompts only — no purchases, no cart changes,
  no music playback. Never restart/reconfigure any gateway as part of a
  check. Never start a second Discord-connected gateway (Dec-1 token-lock
  lesson).

## Schedule
- Cron in the Muse VM (this VM), agent-run, daily ~10:00 America/New_York
  (outside the midnight–6am ET quiet hours). **Job id `live-path-check-daily`**
  ("Daily live-path check — 3090 Discord bot"), created Dec 6, 2026; saved
  fire time 10:29 ET daily. The job body carries the full run instructions:
  run the check, append the result to this file's Run Log, message the operator
  only on failure/anomaly in the fixed two-line format.
- Check script: `~/bin/live-path-check` on server-1050 (python3, chmod 700). Reads
  the main bot token at runtime from ~/.hermes/.env (never printed), posts
  via Discord REST, verifies against ~/bin/ebay-cart / ~/bin/ha-state /
  calendar math and the live ~/.hermes-3090/state.db (read-only). Prints one
  JSON verdict line; exit 0 PASS / 1 FAIL / 2 mechanism ERROR.
- Each run appends a dated result line to this file's Run Log.
- the operator is messaged ONLY on failure/anomaly, in the exact format:
  one headline line + what failed. Silence on success.

## Proof runs (Dec 6, 2026, by the building worker)
1. ~08:52 ET, speaker (the day's rotation): answer landed in-channel in 52s,
   ground truth matched (idle), no banner, no phantoms — but the script's
   state.db check FAILED it: the matcher used the channel text's first 40
   chars as probe, and the channel rendering prepends a tool-call display
   block that state.db doesn't store. Script bug, not a bot fault. Fixed:
   substring matching on db-side assistant text.
2. ~08:57 ET, cart (explicit, to exercise the cart branch): **PASS** —
   answer in 10s, state.db turn verified (session 20261206_034846_ba4aad54,
   message_count 23 → 27), ground truth matched (3 items, subtotal 226.05),
   no phantoms. banner_unverified=true — the known v1.7.1 false positive
   (flagged 175.00 / 3.00 / 0.00, all present in the session's own ebay-cart
   result); handled by the false-positive rule in the cron body.

## Run Log
(appended by each check run, newest last)
- 2026-12-06 08:52 ET — FAIL (script matcher bug, fixed same morning), kind=speaker, latency=52s, db_turn=false (false negative — delivery and answer were correct)
- 2026-12-06 08:57 ET — PASS, kind=cart, latency=10s, db_turn=true, 3 items, subtotal 226.05 matched; banner = known v1.7.1 false positive
- 2026-12-06 ~10:00 ET — FAIL, kind=speaker, latency=189s, db_turn=false, failures: ground truth mismatch: GT state=idle but answer does not state it; no corresponding new turn in live state.db
- 2026-12-07 ~10:00 ET — PASS (banner = known v1.7.1 false positive), kind=calendar, latency=113s, db_turn=true, next dinner date 2026-12-13 (Sunday); flagged years 2026, 2027 both present in answer text
- 2026-12-08 ~10:00 ET — PASS, kind=cart, latency=73s, db_turn=true, 1 items, subtotal 22.35 matched
- 2026-12-09 ~10:00 ET — PASS, kind=speaker, latency=52s, db_turn=true, state=idle matched
- 2026-12-10 ~10:00 ET — PASS (banner = known v1.7.1 false positive), kind=calendar, latency=62s, db_turn=true, next dinner date 2026-12-13 (Sunday)
- 2026-12-11 ~10:00 ET — PASS (banner = known v1.7.1 false positive), kind=cart, latency=124s, db_turn=true, 2 items, subtotal 21.39 matched; flagged 5.00, 0.00 both present in ebay-cart evidence
- 2026-12-12 ~10:00 ET — PASS, kind=speaker, latency=124s, db_turn=true, state=idle matched
- 2026-12-13 ~10:00 ET — FAIL, kind=calendar, latency=310s, db_turn=false, failures: no answer from bot within 300s; last gateway status: ⏳ Working — 3 min — iteration 1/150, waiting for provider response (150s, first_event)
