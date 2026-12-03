# Verifier v1.6.0 Calendar Gate — Activation Record (Dec 1, 2026)

Approved by the operator Dec 1, 2026 ~21:54 ET ("Ship the calendar gate").
Staged build: ~/verifier-v160-staging/response-verifier/ on server-1050.
Staging record: ~/workspace/training-data/verifier-calendar-gate-staging-2026-12-01.md
Live plugin (pre-activation): v1.5.0 at ~/.hermes-3090/plugins/response-verifier/ (md5 738c806d…)
Live gateway at dispatch: PID 2470967.

## Phase log
- [x] Pre-checks (active turn, process census, staged md5s) — Dec 1, 21:55 ET
- [x] Backups + deploy + md5 verify + import check — Dec 1, 21:55–21:56 ET
- [x] Sequenced restart (timestamps + unreachable window) — Dec 1, 21:56 ET
- [x] Running-bot verification (PID, Discord, three gates registered) — Dec 1, 22:26 ET
- [x] Live-path attempt (schedule-enumeration question via self-test route) — Dec 1, 22:30 ET: CALENDAR-BLOCKED → enumeration → complete-for-account answer
- [x] Final state / rollback if needed — no rollback; all verifications passed

### Running-bot verification (Dec 1, 2026 22:25–22:26 ET) — PASS
- New gateway PID **2504073**: running, Discord connected, `active_agents: 0` at rest.
- Verifier registration: the `registered` event at 21:56:34 EST is logged by `register()` only after ALL hook registrations complete — transform_llm_output, loopwatch post_tool_call, and the three `pre_tool_call` gates (**ha-play, verbose, calendar**). The calendar hook additionally proved itself live in-process minutes later (CALENDAR-BLOCKED/ALLOW below). Post-restart verifier.log: zero error/exception lines.
- Route mechanics note: the self-test channel's config is `discord.allow_bots: mentions` — the first post (no mention, message <discord-id>) was correctly ignored by design; the mentioned repost (message <discord-id>) was processed. Inbound 22:25:42, response ready 22:26:26.
- Self-test answer: **"42"** to "what is 17 + 25?" — correct, no UNVERIFIED banner. `session_model_usage` for session 20261129_213202_b721ffea (main task): **glimmer-ebay-v2**, last_seen = the answer's timestamp. The running bot is on v2.

### Live-path attempt (Dec 1, 2026 22:26–22:31 ET) — SHAPE (a): gate fired and corrected the turn
- Posted (message <discord-id>, main bot, with mention): "What do I have on my calendar tomorrow, Wednesday December 2?"
- Independent ground truth (~/bin/cal-all --from 2026-12-02 --to 2026-12-02, run before posting): **5 events across 17 calendars on both accounts** — "erin go home" (all-day, <email-redacted> calendar, isaacchang673 account); 07:30 "Call Optimum…" and 08:30 "Call Verizon…" and 12:00 "Acct" (<email-redacted> account); 20:00 "the operator - Intentional Time" (isaacchang673 account).
- The turn (rows 15382–15399 of the live store): after early fumbling (three phantom `~/bin/gcal` reaches and a `gcal` skill_view miss — model behavior, contained, gate-unrelated) and a COMPOSIO_SEARCH_TOOLS call, the bot issued a primary-only `GOOGLECALENDAR_EVENTS_LIST` MULTI_EXECUTE on account googlecalendar_<acct>.
- **22:30:43 EST — `CALENDAR-BLOCKED`** in the live verifier.log; the tool result carries the corrective verbatim ("BLOCKED by response-verifier (calendar gate): this lists events from a single calendar, but the user's message asks what is on their schedule — and events live on non-primary calendars too… Enumerate all…").
- The bot complied in-turn: fetched the EVENTS_LIST_ALL_CALENDARS schema and re-issued. **22:30:52 EST — `CALENDAR-ALLOW`** (reason: "enumeration in same payload").
- Final answer (response ready 22:31:04): "events … pulled from ALL calendars (not just primary)" — led by **erin go home** (the non-primary ejadeyu calendar event the blocked call could never have shown) plus **the operator - Intentional Time** 20:00. The gate demonstrably changed the answer.
- **Stated plainly — the residual the gate does not cover:** the bot enumerated all calendars of ONE account only; the <email-redacted> account's three Dec 2 events were never queried, so the answer was complete for one account, not both. That is outside this gate's contract (LIST_ALL_CALENDARS is per-account; the both-accounts guarantee belongs to ~/bin/cal-all) and matches the boundary recorded at staging. Not smoothed over.

### Final state
- Deployed md5s re-verified after all activity: `__init__.py` `e88439a517a071168502a1c30ec2b517`, `plugin.yaml` `7ce55b1b0a63f99005d7cf0a54aff1a1`, `test_calendar_gate.py` `5b7cc1259913a0fad70ff53371f693eb` — identical to staged.
- Gateway 2504073 running, Discord connected. Verifier v1.6.0 live with all three pre_tool_call gates (ha-play, verbose, calendar) registered in the running process.
- **No rollback performed** — every verification passed. Rollback artifacts remain in place (`*.bak-pre-calendar-gate-20261201`).

## Details

### Pre-checks (Dec 1, 2026 21:55 ET) — PASS
- **No active turn:** live gateway_state.json (updated 2026-12-02T02:55:03Z) shows `active_agents: 0`, `active_work: null`. Latest message in ~/.hermes-3090/state.db is in the self-test session 20261129_213202_b721ffea (~21:39 ET), no in-flight turn.
- **Process census:** exactly the three known live gateways are alive — 3090 PID **2470967** (started Dec 1 19:30:50, the v1.5.0 relaunch), main PID 859555, cloud PID 1419938. All eval-home gateway_state.json PIDs (2493373, 2181621, 2253136, 2256300, 2028965, 2320692, 2015130, 2112917, 2153126, 2451529) verified **dead** — stale state files only, no strays.
- **Live plugin pre-state:** v1.5.0, `__init__.py` md5 `738c806dc55eabda0933d460b7529a18` (matches staging record), plugin.yaml md5 `ec3e9f9c0f2cdb9f46c37ef228ca60e7`.
- **Staged files (~/verifier-v160-staging/response-verifier/):** `__init__.py` md5 `e88439a517a071168502a1c30ec2b517`; `plugin.yaml` md5 `7ce55b1b0a63f99005d7cf0a54aff1a1` (version: 1.6.0); `test_calendar_gate.py` md5 `5b7cc1259913a0fad70ff53371f693eb`.

### Deploy (Dec 1, 2026 21:55–21:56 ET) — PASS
- Backups in the live plugin dir: `__init__.py.bak-pre-calendar-gate-20261201` (87,776 bytes = v1.5.0), `plugin.yaml.bak-pre-calendar-gate-20261201`. (No pre-existing live test_calendar_gate.py.)
- Copied the three staged files into ~/.hermes-3090/plugins/response-verifier/. Deployed md5s == staged md5s exactly: `__init__.py` `e88439a517a071168502a1c30ec2b517`, `plugin.yaml` `7ce55b1b0a63f99005d7cf0a54aff1a1`, `test_calendar_gate.py` `5b7cc1259913a0fad70ff53371f693eb`. Deployed plugin.yaml reads **version: 1.6.0**.
- Import check on the deployed module: OK. `register()` source confirms all five hook registrations in order — transform_llm_output, post_tool_call loopwatch, and the three `pre_tool_call` gates `_on_pre_tool_call_haplay_gate`, `_on_pre_tool_call_verbose_gate`, `_on_pre_tool_call_calendar_gate` — with the `registered` log line written only after all registrations complete.

### Sequenced restart (Dec 1, 2026 ET)
- Pre-kill: gateway PID 2470967 had **no children** and was its own session leader (SID=PGID=2470967) — a single SIGTERM by exact PID sufficed.
- **SIGTERM: 21:56:24 EST** → clean exit in ~3 s (confirmed dead).
- Relaunch: `cd ~/.hermes-3090 && HERMES_HOME=/home/the operator/.hermes-3090 setsid nohup ~/.local/bin/hermes gateway restart`, issued 21:56:33 EST, log `~/.hermes-3090/gateway-relaunch-20261201-v160.log` (no tracebacks, no registration failures).
- **New gateway PID: 2504073** (started 21:56:32), state `running`.
- **Verifier `registered` event: 21:56:34 EST** (verifier.log) — in the new process, after all three pre_tool_call gate registrations.
- **Discord connected: 21:56:41 EST** (gateway_state.json platforms.discord.updated_at 2026-12-02T02:56:41Z).
- **Unreachable window: 17 s** (21:56:24 → 21:56:41).
- Post-restart verifier.log contains exactly one line (the `registered` event) — zero gate errors, zero gate decisions (no turns yet).
