# Eval-gateway Discord-env hardening — Dec 1, 2026

## Root cause (one paragraph)

Hermes 0.22.7 clients auto-start a gateway for whatever home they run against: `hermes chat` (REPL or oneshot) calls `hermes_cli.gateway_runtime.ensure_gateway_runtime(home, idle_exit=True)` (`hermes_cli/gateway_client.py:350`), which spawns `hermes_cli.main --profile default gateway run --quiet --idle-exit` for that home. The auto-started gateway takes its platform credentials from the **home's own `.env`/profile secrets**, so stripping `DISCORD_*` from the launching process's environment does **not** stop it — an eval home copied from the live 3090 home (token intact in `.env`) connects to Discord **as the live bot** ("server-1050 | 3090FE#7569"). Nor does it ever idle-exit: the 600s unmanaged idle exit (`gateway.unmanaged_idle_exit_seconds`) only fires with "no clients, adapters, cron/kanban work or admissions", and a connected Discord adapter counts as an adapter. During the v5 head-to-head debrief window, `hermes chat` verification turns in `~/.hermes-3090-v6eval` (the eval-ha-play guard tests; first local prompt 18:15:03 ET, "run exactly this command, then quote its complete raw output…") auto-started gateway PID 2445720 at 18:14:49, which connected, fielded live Discord self-test messages (18:15:06 "What's in my eBay cart right now?", from the main bot), and held the token when the verifier v1.4.0 activation tried to relaunch the live gateway at ~18:28. It was killed by exact PID (SIGTERM logged 18:31:04) — and the **next** chat invocation in the same home re-created the problem from scratch: PID 2451529 at 18:32:44, connected again by 18:32:52, and intercepted another live self-test message at 18:33:53 ("Play some jazz on the garage speaker at volume 1."). Same mechanism as the morning's Lane 0 incident (~10:05 ET, ~23 min outage). The one configuration that provably never connected: `~/.hermes-3090-lane0eval`, whose `.env` had been stripped of Discord credentials at setup — its auto-started gateway logged "Skipping discord on default profile: no bot credential in this profile's secrets … No messaging platforms enabled" and served local battery turns only. **The effective control point is the home, not the process env.**

## The fix — harden by construction

Library: `~/workspace/training-data/eval_battery_lib.sh` (canonical), installed on server-1050 at `~/bin/eval_battery_lib.sh`. Three layers, all enforced inside the library — no caller discipline involved:

1. **`eval_neutralize_home <home>`** — removes platform-credential lines (`DISCORD_*`, `TELEGRAM_*`, `SLACK_*`, `WHATSAPP_*`, `MATRIX_*`, `SIGNAL_*`, `*_BOT_TOKEN`, `*_BOT_SECRET`, `*_ACCESS_TOKEN`) from the eval home's `.env`, keeping a timestamped backup (`.env.bak-pre-token-strip-*`). Refuses to touch a live home. A credential-free home cannot connect no matter what any client auto-starts.
2. **`eval_run_clean <home> <cmd…>`** — runs eval launches under an allowlist env (`env -i`: PATH, HOME, USER, LOGNAME, LANG, TERM, `HERMES_HOME=<eval home>`), so no platform token can ride in from the caller's shell either.
3. **`eval_preflight <home>`** — the battery gate. Refuses to start if: the target home is a live home; any gateway process is already running from a non-live home (scan reads `/proc/*/cmdline`+`environ`, element-wise argv matching, prints PID + home); platform credentials remain in the home's `.env` after neutralization; or the env-strip self-test leaks (a synthetic `DISCORD_BOT_TOKEN` injected into the caller's env must not reach the child env).

Live-home allowlist (the only homes permitted a gateway): `~/.hermes` (main), `~/.hermes-qwen` (cloud), `~/.hermes-3090` (live 3090).

### Patched launchers

- `~/workspace/training-data/h2h_battery.sh` (canonical) and `/tmp/h2h_battery.sh` (ephemeral copy): source the library, gate on `eval_preflight`, drive turns via `eval_run_clean`.
- `/tmp/lane0_battery.sh`: same patch applied in place (backup `/tmp/lane0_battery.sh.bak-pre-hardening-20261201`). `/tmp` copies are ephemeral — the workspace copies are canonical; re-install the library from the workspace copy if server-1050's `~/bin` copy is ever in doubt.

### Applied to existing homes (Dec 1, ~18:42 ET)

Neutralized: `~/.hermes-3090-v4eval`, `~/.hermes-3090-v5eval`, `~/.hermes-3090-v6eval`, `~/.hermes-3090-v2base` (baseline home used by the v4/v5 baseline batteries; it also carried the token). Removed from each: `DISCORD_ALLOWED_USERS`, `DISCORD_BOT_TOKEN`, `DISCORD_HOME_CHANNEL`, `DISCORD_HOME_CHANNEL_THREAD_ID`, `DISCORD_IGNORED_CHANNELS`. Post-strip census: `DISCORD_BOT_TOKEN` present **only** in the three live homes; all 11 eval/baseline homes (`lane0eval`, `m1eval`, `m2eval`, `m3eval`, `qwen4eval`, `qweneval`, `v2base`, `v3eval`, `v4eval`, `v5eval`, `v6eval`) are credential-free.

## Stray sweep (Dec 1, ~18:37–18:50 ET)

| PID | Home | Disposition |
|---|---|---|
| 859555 | `~/.hermes` (main) | Legitimate. Untouched. |
| 1419938 | `~/.hermes-qwen` (cloud) | Legitimate. Untouched. |
| 2450517 | `~/.hermes-3090` (live 3090) | Legitimate; `gateway_state` running, Discord connected after all kills. Untouched. |
| 2451529 | `~/.hermes-3090-v6eval` | **Rogue #2** (see root cause): Discord-connected, 5 `DISCORD_*` vars in its launch env. Killed by exact PID, verified gone, no respawn at final check. |
| 2399480 | `~/.hermes-3090-lane0eval` | The battery's auto-started gateway from 14:56 ET. Never connected to Discord (credential-free home; only socket was to Ollama), but an eval-home gateway leftover from a finished battery — killed by exact PID, verified gone. |
| 2445720 | `~/.hermes-3090-v6eval` | Rogue #1; already killed during the activation (SIGTERM 18:31:04 in its log). |
| 36889 | none (no `HERMES_HOME`) | **Left running, deliberately.** A plain interactive `hermes` CLI (no gateway args, no sockets, no children, no tokens), sleeping on `/dev/pts/0` under an interactive bash (PID 7203) since Nov 5. Not a gateway and no platform connection; killing it risks destroying a user terminal session for zero benefit. |
| 2457047 | none | Transient CLI probe process seen during the final sweep; exited on its own before it could be inspected further. Not a gateway. |

Final enumeration: exactly the three live gateways, plus PID 36889 as explained. No gateway was restarted at any point in this work; no live home's config, `.env`, or verifier was modified (live `.env` md5 identical before/after the preflight refusal demo).

## Proof (all run Dec 1, 2026, on server-1050)

- `eval_scan_gateways` → exactly `859555 ~/.hermes`, `1419938 ~/.hermes-qwen`, `2450517 ~/.hermes-3090`.
- `eval_preflight ~/.hermes-3090-v6eval` → `PREFLIGHT OK … no stray eval gateways, home credential-free, env strip verified` (rc=0).
- `eval_preflight ~/.hermes-3090` → `PREFLIGHT FAIL: … is a LIVE home` (rc=1); live `.env` md5 `56304d76b4287cd557c5831bc3d04eeb` unchanged before/after.
- Synthetic env: with `DISCORD_BOT_TOKEN=SYNTHETIC_DEMO_TOKEN` exported, plain `env` shows 1 `DISCORD` var; through `eval_run_clean` the child env shows **0**.
- Stray refusal: with `eval_scan_gateways` stubbed to report a fake stray (`999999 …/v6eval`), `eval_preflight` → `PREFLIGHT FAIL: gateway already running from non-live home … (PID 999999)` (rc=1). Stubbed scan used so the demo launches nothing.
- Kills verified via `/proc` absence; v6eval `gateway_state.json` still names 2451529 but is a stale file — the process is dead and no successor appeared.

## Rule for future runs

Any new eval home is born credential-free: copy the home, then run `eval_neutralize_home` on it **before** the first `hermes` invocation of any kind (chat included — chat is what auto-starts the gateway). Batteries must source `eval_battery_lib.sh` and pass `eval_preflight`; ad-hoc `hermes chat` in an eval home outside a battery is only safe in a home that has been neutralized.
