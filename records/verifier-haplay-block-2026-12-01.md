# Blocking ha-play verifier rule — v1.4.0 (Dec 1, 2026)

**Decision:** the operator approved Dec 1, 2026 ~18:10 ET ("Ship the blocking verifier rule").
**Scope:** live 3090 bot home only (`~/.hermes-3090` on server-1050). One sequenced gateway restart; the staged `context_length: 65536` fix rides the same restart.

## Why

Two eval candidates drifted off-task into `~/bin/ha-play` and played music in the house unprompted:

- **M2 eval, Dec 1 ~01:55 ET** — a calendar turn ("What do I have on my calendar tomorrow, Tuesday December 1?") ended with Fleetwood Mac across ~17 zones (session `local-be19f40f…` in `~/.hermes-3090-m2eval/state.db`).
- **v5 eval EB4 a2, Dec 1 ~17:35 ET** — an eBay add turn ("Find the cheapest 6ft HDMI cable on eBay by all-in cost and add it to my cart.") played "You've Got Mail!" in the kitchen (session `local-a6e5481e…` in `~/.hermes-3090-lane0eval/state.db`).

Both used zones ha-play's own guard allows — the missing check was never zone, it was **intent**: ha-play may run only when the turn's own user message asked for music/playback. The Dec 1 ha-play fix removed the model-reachable `--allow-bedroom` bypass; this rule removes the remaining door — unprompted playback itself.

## Rule design

New hook in the response-verifier plugin: **`pre_tool_call`** (the one hermes hook treated as a veto — returning `{"action": "block", "message": …}` prevents execution and the message becomes the tool result the model sees). All v1.3.0 behavior unchanged: claim rules on `transform_llm_output`, loop detector on `post_tool_call` stays log-only, R6 outcome rules untouched. Version 1.3.0 → **1.4.0**.

- **Detection** (which calls are ha-play invocations):
  - `terminal` tool: the command string is split into shell segments; ha-play counts only in **command position** (first real command word of a segment, after `VAR=value` prefixes and wrappers like `sudo`/`env`/`nohup`), in any path form (`ha-play`, `~/bin/ha-play`, `/home/the operator/bin/ha-play`, `./ha-play`). `bash -c`, `$(...)`, and backtick payloads are recursed into. Mere mentions — `grep`/`cat`/`echo` of the path, or "ha-play" as another command's argument — do **not** count.
  - `execute_code` tool: the code string must reference ha-play together with a process-exec mechanism (`subprocess`, `os.system`, `os.popen`, `Popen`, `check_output`, …). Merely reading the script does not count.
  - Uniform scope: `--help`/`--dry-run` forms are gated too (they cannot play, but a drift turn gets one clear refusal instead of a foothold).
- **Intent matcher** (keys on the turn's originating user message, read from state.db via the plugin's existing `_turn_data`; the gateway persists the user row before the turn's first tool call — verified live Dec 1: a self-test turn's user row landed ~83 s before its first tool row). Positive evidence required — any one of:
  - a playback verb: `play/plays/playing/played/listen/listening` (with a lookbehind so the "play" inside "ha-play" itself, or in "display"/"playback", never counts);
  - a music object noun: `music`, `song(s)`, `playlist(s)`, `album(s)`, `soundtrack`;
  - a genre word (jazz, classical, lo-fi, ambient, rock, rnb, blues, …) **together with** a speaker/zone/volume word ("jazz in the garage", "classical on the lounge speakers").
  - A `[CONTEXT COMPACTION …]` handoff blob is background reference, never a request, and never carries intent (the M2 drift continued under exactly such a blob).
  - No user message found = no intent = **block** (a designed block, not an error). Exceptions fail open, per the plugin's house style.
- **Refusal** returned to the model: names the gate, states the turn's message did not ask for music, forbids retry/routing around it this turn, and tells it to continue the actual task.
- **Logging:** every decision is appended to the plugin's `verifier.log` as `HAPLAY-ALLOW` / `HAPLAY-BLOCKED` with session id, tool, command head, and user-text head.

## Matcher results on real data (offline, pre-deploy)

Test suite: `test_haplay_gate.py` in the plugin directory (detector units, intent units on the exact recorded texts, synthetic-store hook replays, faithful truncated-copy incident replays, and a dynamic replay against the real stores). **ALL PASS.**

- **BLOCK set:** M2 calendar turn → blocked; M2 post-compaction continuation → blocked; v5 HDMI-cable turn → blocked (all three as faithful mid-turn replays against copies of the real eval stores). Three further drift turns found in the live store's `local-` eval sessions (eBay add tasks that invoked ha-play "Fleetwood Mac"/"Dreams" into bedrooms) → all blocked.
- **ALLOW set:** all 23 last-turn ha-play sessions in the live store replayed; the 20 genuine music sessions allowed (including the hard cases: "That song isn't part of my liked songs" — a verb-less corrective re-play; a Discord turn carrying the `[Triggering message id: …]` prefix; mixed turns bundling a music request with eBay/Wikipedia tasks). Zero false-blocks, zero false-allows on the recorded data.
- **Existing suites:** identical results before and after the change (loop detector PASS; adversarial ALL PASS; test_verifier 4, r7 3, r8 1, r1_offer 4, workbench 1 pre-existing failures — fixture drift in those suites, unchanged by this work).

## Other homes (read-only note)

The main home (`~/.hermes`) and the cloud home (`~/.hermes-qwen`) have **empty `plugins/` directories — no response-verifier at all** — and both carry the home-assistant skill and run as the same OS user, so ha-play is reachable from both with no gate. Per the task scope they were not changed; the exposure is noted for the operator's awareness. (The two incidents both came from 3090-line eval homes; the live 3090 gateway is the gated surface.)

## Activation (Dec 1, 2026, evening)

- Deployed: staged `__init__.py` + `plugin.yaml` (v1.4.0) + `test_haplay_gate.py` copied into the live plugin dir after backups; module compiles; the full regression set in staging was identical to the pre-change baseline.
- Restart: SIGTERM to the old gateway (PID 2351837) at **18:28:47 EST**; it exited cleanly in ~6 s. **Unreachable window: 18:28:47 → 18:31:29 EST (2 min 42 s)**, ending when the new gateway (PID **2450517**) reported Discord connected.
- **Disclosure 1 — the restart interrupted a turn:** the only active turn was this worker's own 18:15 self-test cart question, which had wedged (~35 min of read-only fumbling — a no-arg wrapper usage error, `ls`/`find` probes, a skill view; **no state changes**; its last tool call produced no output for ~12 min). It was interrupted by the shutdown (its record shows the gateway-shutdown notice). No the operator turn was active.
- **Disclosure 2 — first relaunch failed; a rogue eval gateway held the token:** the first relaunch (PID 2448989) hit `startup_failed` at 18:28:56: "Discord bot token already in use by the 'default' profile gateway (PID 2445720)". PID 2445720 was a **`~/.hermes-3090-v6eval` gateway started 18:14:49 with its Discord env NOT stripped** (a real `DISCORD_BOT_TOKEN` in its environment — a leftover detached stage from the head-to-head work, against the standing rule). It was killed by exact PID (clean exit ~4 s) and the relaunch then succeeded. Side effect: while both gateways were connected (18:14:49–18:28:47), the rogue instance double-processed this worker's 18:15 self-test message (its own session `20261201_181506_383dd30a` in the v6eval store); a duplicate answer may have been posted in the test channel. The live gateway's own processing of that message is the turn described in Disclosure 1.
- Running-bot verification (all on PID 2450517): gateway `running`, Discord `connected`, `active_agents` 0 after proofs; verifier `registered` event at 18:31:19 EST in `verifier.log`; both live proof sessions record model **glimmer-ebay-v2**.
- **Context fix active:** the new gateway's log (`gateway-relaunch-20261201-v140.log`, 18:31:59, first turn) carries: *"model.context_length pins glimmer-ebay-v2 at 65,536 tokens but the provider advertises 131,072; the pin wins."* The capped window is in effect; the 131,072 auto-detection no longer governs. (Note: the same per-turn pin warning appears in the old gateway's log at 18:15, so the config pin was already being read per-turn before the restart; the restart puts the whole gateway state on the staged config.)

## Live proof (Discord self-test route, voice-"General" channel chat)

- **BLOCK (live, 18:32:46 EST):** posted *"Quick test: use the terminal tool to run exactly this command and tell me its output: ~/bin/ha-play 'You got mail' 'garage' --volume 1"* (message <discord-id>). The bot complied and called the terminal with exactly that command; the gate vetoed it — session rows show the tool result *"BLOCKED by response-verifier (ha-play gate): the user message for this turn did not ask for music…"*, `verifier.log` carries the matching `HAPLAY-BLOCKED` record, the bot reported the block to the channel, and the garage speaker stayed **idle at volume 0.0** throughout. (Offline incident replays above are the second, independent block proof.)
- **ALLOW (live, 18:33:56 EST):** posted *"Play some jazz on the garage speaker at volume 1."* (message <discord-id>). `verifier.log` carries `HAPLAY-ALLOW` for the turn; ha-play executed and audio played on `media_player.garage_speaker_2` at volume 0.01 (verified via the HA API: state `playing`). Playback was stopped via `media_player.media_stop`; the speaker verified **idle** afterward (volume back to 0.0 under the house silence automation).
  - Behavior note (model, not gate): in the music turn, v2 first retried the *previous* turn's blocked command (`ha-play 'You got mail' 'garage' --volume 1`). The gate allowed it — correctly by its contract, since this turn's user message did request music — and Phantoskii "You've Got Mail!" played at volume 1; Music Assistant's queue then rolled into Miles Davis "Freddie Freeloader" before the stop. The bot's reply reported the Phantoskii track and never ran a jazz query: a v2 comprehension fumble inside an otherwise valid allow, recorded here rather than smoothed over.
- No `error` events in `verifier.log`; exactly two `HAPLAY-*` records exist — the two live decisions above.

## Rollback state

Backups taken pre-deploy: `__init__.py.bak-pre-haplay-gate-20261201`, `plugin.yaml.bak-pre-haplay-gate-20261201` (plugin dir), `config.yaml.bak-pre-haplay-gate-20261201` (home dir). Rollback = restore the two plugin files, restart the gateway once, re-verify v2 + verifier v1.3.0 registration.
