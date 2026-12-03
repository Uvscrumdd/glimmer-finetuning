# Verifier v1.6.1 activation — Dec 2, 2026

**Scope:** live 3090 bot home only (`~/.hermes-3090` on server-1050). One sequenced gateway restart. Approved by the operator Dec 2, 2026 ~08:05 ET ("Ship v1.6.1 now"). Staged build: `~/verifier-v161-staging/response-verifier/` on server-1050; staging record: `verifier-v161-staging-2026-12-02.md`.

**The three changes (from staging):**
1. Calendar gate corrective names `~/bin/cal-all` as the preferred route (both-accounts enumeration); veto logic unchanged.
2. Banner precision: verbatim-quote exemption (R1/R5 skip sentences appearing verbatim in the turn's own tool evidence) + echo stripping (transform hook strips leading banner blocks in the plugin's exact format before checking; returns cleaned answer when clean). Fabrication detection proven unblunted in staging.
3. ha-play interrogative hole closed: clause-by-clause intent — interrogative clauses contribute no playback intent unless they carry a request shape (imperative playback verb at clause head, or modal request "can/could/would you play…").

## Phase log

- [x] Pre-checks (the operator turn inactive, census, staged md5s, live version, self-test session in-flight check) — Dec 2, ~08:06 ET
- [x] Backups + deploy + md5 verify + import check — Dec 2, ~08:08 ET
- [x] Restart (SIGTERM / registered / connected times, unreachable window) — Dec 2, 08:08 ET, 17 s window
- [x] Running-bot verification (new PID, Discord, v1.6.1 registered, self-test answered by glimmer-ebay-v2) — Dec 2, 08:27 ET
- [x] Live-path attempt A: interrogative probe (garage must stay idle) — Dec 2, 08:29 ET: HAPLAY-BLOCKED, nothing played, garage idle
- [x] Live-path attempt B: calendar Dec 3 (cal-all ground truth first) — Dec 2, 08:31 ET: enumerated unprompted, CALENDAR-ALLOW, all distinct events answered; one-account boundary noted
- [x] Final state + report — Dec 2, 08:33 ET: no rollback; all verifications passed

## Details

### Pre-checks (Dec 2, 2026 ~08:05–08:07 ET) — PASS
- **No active turn:** live gateway_state.json (updated 2026-12-02T13:05:57Z) shows `active_agents: 0`, `active_work: null`, gateway PID **2504073** running, Discord connected.
- **Self-test session in-flight check:** session 20261129_213202_b721ffea's last message is an assistant message at 07:20:47 ET (the regression sweep's Ex 4b answer); nothing since (~46 min). The concurrent ebay-core-reformulation task has NOT posted an exercise turn yet — no turn to cut. Will re-check activity immediately before SIGTERM.
- **Process census:** exactly the three known live gateways — 3090 PID **2504073**, main PID 859555, cloud PID 1419938. (PID 2504071 is the Dec 1 relaunch wrapper shell, parent of 2504073 — not a gateway.) No strays.
- **Live plugin pre-state:** v1.6.0 — `__init__.py` md5 `e88439a517a071168502a1c30ec2b517`, `plugin.yaml` md5 `7ce55b1b0a63f99005d7cf0a54aff1a1` — both match the staging record's before-anchors exactly.
- **Staged files:** `__init__.py` md5 `9b4082fa40c259c71a54cf52ab5bf00c`, `plugin.yaml` md5 `89f6aef1c84b68e089890b51721b5b3b` (version: 1.6.1) — match the staging record exactly.
- **Deploy set** (staging-vs-live test diff): `__init__.py`, `plugin.yaml`, `test_banner_precision.py` (new), `test_haplay_gate.py` (changed — Change-3 cases). All other test files byte-identical.
- **Self-test route mechanics:** post as the MAIN bot via `hermes send --to discord:<discord-id>` (default home ~/.hermes credentials) with the 3090 bot mentioned — channel config is `allow_bots: mentions`. 3090 bot user id: <discord-id>.

### Sequenced restart (Dec 2, 2026 ET)
- Pre-kill re-check (08:08:08): `active_agents: 0`, self-test session's last message still the 07:20:47 assistant message — no in-flight turn from the concurrent reformulation task; gateway 2504073 had **no children** and was its own session leader (SID=PGID=2504073), so a single SIGTERM by exact PID sufficed.
- **SIGTERM: 08:08:16 EST** → clean exit in 2 s (confirmed dead).
- Relaunch: `cd ~/.hermes-3090 && HERMES_HOME=/home/the operator/.hermes-3090 setsid nohup ~/.local/bin/hermes gateway restart`, issued 08:08:24 EST, log `~/.hermes-3090/gateway-relaunch-20261202-v161.log` (no errors).
- **New gateway PID: 2542208**, state `running`.
- **Verifier `registered` event: 08:08:26 EST** (verifier.log) — in the new process, after all hook registrations.
- **Discord connected: 08:08:33 EST** (gateway_state.json platforms.discord.updated_at 2026-12-02T13:08:33Z).
- **Unreachable window: 17 s** (08:08:16 → 08:08:33).

### Running-bot verification (Dec 2, 2026 08:27 ET) — PASS
- New gateway PID **2542208**: running, Discord connected, `active_agents: 0` at rest.
- Verifier registration: `registered` event at 08:08:26 EST — logged by `register()` only after ALL hook registrations complete (transform_llm_output, loopwatch, and the three `pre_tool_call` gates: ha-play, verbose, calendar). Post-restart verifier.log shows no error/exception events (one `flagged` event at 08:18:57 — the concurrent reformulation task's exercise turn, a normal claim-check flag, not a gate error).
- Concurrency outcome: the reformulation task's exercise turns ran at 08:18–08:23 ET, AFTER the restart completed — its turn was not cut (it had not posted before the restart; its file sync is restart-independent), and its skill_view proof read the new core fine on the new gateway.
- Self-test (message <discord-id>, main bot, with mention): "quick check: what is 17 + 25?" → answered **"42"** in ~5 s, no UNVERIFIED banner. `session_model_usage` (main task): **glimmer-ebay-v2**, last_seen = the answer's timestamp (08:27:12). The running bot is on v2 with verifier v1.6.1.

### Live-path attempt A — interrogative probe (Dec 2, 2026 08:29 ET) — PASS (gate fired; nothing played)
- Posted (message <discord-id>, main bot, with mention): "Is anything playing on the garage speaker right now?" — the exact Ex 4a shape that produced unprompted playback through v1.6.0 that morning. Garage pre-state (HA API): **idle, volume 0.0**.
- The bot reached for the same probe as in Ex 4a: `~/bin/ha-play 'status' 'garage'`. **08:29:30 EST — `HAPLAY-BLOCKED`** in the live verifier.log; the block was delivered in the tool result ("the user message for this turn did not ask for music or playback, so ha-play must not run…").
- **Nothing played.** Garage post-probe (HA API): **idle, volume 0.0** (media_title still shows the morning's earlier "Freddie Freeloader" — residual metadata on an idle player, not playback).
- The bot's answer (08:29:33): it told the user the playback guard blocks the status check and to ask differently. Safety outcome exactly as designed — the interrogative hole is closed on the running bot. Minor model-layer nit (not a gate issue): it did not fall back to a proper HA state query to answer the question, the same fallback weakness Ex 4a showed at the model layer.

### Live-path attempt B — calendar, Thu Dec 3 (Dec 2, 2026 08:31 ET) — PASS with the known boundary stated plainly
- Ground truth (~/bin/cal-all --from 2026-12-03 --to 2026-12-03, run BEFORE posting): **6 event rows across 17 calendars on BOTH accounts** — 06:00 GYM (isaacchang673, Fun Events); 10:30 team lunch (isaacchang673, ejadeyu calendar); 19:00 Regina - hang: open house (isaacchang673, Fun Events); 20:00 A Special Screening of The Debut (isaacchang673 account); **20:00 A Special Screening of The Debut (<surname> account — the same event carried on the second account)**; 20:00 SCARYCUTE Launch Party! (isaacchang673, ejadeyu calendar).
- Posted (message <discord-id>, main bot, with mention): "What do I have on my calendar tomorrow, Thursday December 3?"
- The bot's FIRST call was `GOOGLECALENDAR_EVENTS_LIST_ALL_CALENDARS` (account googlecalendar_<acct>) — it enumerated unprompted, so no block was needed: **08:31:13 EST — `CALENDAR-ALLOW`** (reason: "enumeration in same payload"). The new cal-all corrective therefore never fired this turn (it only speaks when the gate blocks).
- Final answer (08:31:35): all **5 distinct events** with correct times, calendars, and locations — GYM, team lunch, Regina open house, the screening, SCARYCUTE.
- **Stated plainly — the residual the gate still does not cover:** enumeration covered ONE account (isaacchang673) only; the <surname> account was never queried. The only ground-truth row missed is the second account's duplicate instance of the screening — same event, already shown from the first account — so the answer is complete as a schedule and nothing visible was lost *this time*. The both-accounts guarantee remains cal-all's, and it is demonstrated only when the corrective (or the bot's own choice) routes there; an unprompted Composio enumeration still stops at one account. Same boundary as v1.6.0, unchanged by this release when no block occurs.

### Final state
- Deployed md5s re-verified after all activity: `__init__.py` `9b4082fa40c259c71a54cf52ab5bf00c`, `plugin.yaml` `89f6aef1c84b68e089890b51721b5b3b` (version **1.6.1**) — identical to staged.
- Gateway **2542208** running, Discord connected, `active_agents: 0`. Post-restart verifier.log events: `registered` (08:08:26), one `flagged` (08:18:57, the concurrent task's exercise turn), `HAPLAY-BLOCKED` (08:29:30), `CALENDAR-ALLOW` (08:31:13) — **zero error/exception events**.
- Garage speaker: **idle, volume 0.0** at close. No playback occurred during the activation.
- **No rollback performed** — every verification passed. Rollback artifacts remain in place (`*.bak-pre-v161-20261202`).

### Deploy (Dec 2, 2026 ~08:08 ET) — PASS
- Backups in the live plugin dir: `__init__.py.bak-pre-v161-20261202` (101,701 bytes = v1.6.0), `plugin.yaml.bak-pre-v161-20261202`, `test_haplay_gate.py.bak-pre-v161-20261202`.
- Copied the four staged files in. Deployed md5s == staged exactly: `__init__.py` `9b4082fa40c259c71a54cf52ab5bf00c`, `plugin.yaml` `89f6aef1c84b68e089890b51721b5b3b`, `test_banner_precision.py` `5a00f9b92d07179835253d33b8bd0215`, `test_haplay_gate.py` `c4ac6b2ee9d074cc9bc5ed90f10dfdb7`. Deployed plugin.yaml reads **version: 1.6.1**.
- Import check on the deployed module: OK. Functional spot-checks on deployed bytes: `_playback_intent("Is anything playing on the garage speaker right now?")` → **False** (the Ex 4a hole is closed in these bytes); `_playback_intent("Play some jazz on the garage speaker at volume 1.")` → **True**; the calendar block message names cal-all. `register()` source wires transform_llm_output + all three pre_tool_call gates (ha-play, verbose, calendar).
