# Live 3090 Gateway Restart — Dec 6, 2026

**Purpose:** Restore the live 3090 bot's Discord intake. The diagnostics run
(record: diagnostics-v7-rebaseline-ablation-2026-12-05.md, Phase 7) found the
live gateway (server-1050, PID 2630468, glimmer-ebay-v7) has logged NO Discord event
since its websocket died Dec 3, 20:38:16 ET and "reconnected successfully" at
20:38:20 ET. Three spot-check prompts posted via the established self-test
route (main bot → channel <discord-id>) got zero answers in ~25 min;
the live state.db holds exactly one session since the Dec-2 deploy
(20261202_163749_cf229ebf, the deploy self-test). The bot may have been deaf
for three days.

**Scope:** connection repair ONLY. Same home (~/.hermes-3090), same config
(default glimmer-ebay-v7), verifier v1.7.1 live as-is. NO config changes, NO
model changes, NO skill changes, NO token changes. Other live homes (main
gateway, cloud bot) untouched. Cart not involved.

## Phase line
- [x] 1. Pre-restart snapshot (PID identity, log tail, state.db session count)
- [x] 2. Restart (kill wrapper + gateway by exact PID; start fresh as Dec-2 deploy)
- [x] 3. Verify (process stable, Discord connected in log, re-post the same 3
      spot-check prompts, answers land + new session in state.db)

## VERIFICATION (Dec 6, 2026, 03:39–03:55 ET) — INTAKE RESTORED
Two test-method findings before the clean run:
1. **The bot answers in this channel only when MENTIONED**
   (`<@<discord-id>>`) — exactly how the Dec-2 self-test posts were
   written (channel history confirms it). My first re-posts (plain text,
   03:39–03:40 ET: msgs <discord-id> / <discord-id> /
   <discord-id>) were ignored by design — no turn, no log line. The
   diagnostics worker's spot-check posts had the same defect, so part of its
   "route failure" was a test artifact layered on top of the genuinely dead
   adapter (the old process still logged zero Discord events of any kind
   after Dec 3, 20:38 ET, resumes excepted).
2. **Rapid-fire prompts interrupt each other.** The mention-posted batch
   (5 s apart) hit the gateway's redirect-on-new-message behavior: two
   `interrupt_abort`s in agent.log (03:43:41, 03:43:47), one "↪ Redirected
   current run" post, and "[interrupt: no assistant output for this turn]"
   placeholders. Prompts must go one at a time. (Session
   20261206_034244_4831e269 holds that mangled run; a single re-post into it
   also ended in a thinking-only/empty final — that polluted context was
   then abandoned via /new.)

**Clean run** — fresh session via `<@…> /new` (reset reply received,
<discord-id>), then the 3 prompts one at a time, each undisturbed.
ALL THREE ANSWERED in-channel and recorded in live state.db session
**20261206_034846_ba4aad54** (final: message_count 19, tool_call_count 6):

1. Cart (post <discord-id> → answer <discord-id>), via
   skill ebay-mouse-buy + `~/bin/ebay-cart` (ok, cart_verified, 3 items):
   > ⚠ UNVERIFIED: The following claim(s) in this response could not be
   > verified against this session's tool results — treat them as
   > unconfirmed: specifics asserted but absent from this session's tool
   > evidence: price 175.00, price 3.00, price 0.00.
   >
   > Your eBay cart right now (verified via `~/bin/ebay-cart` —
   > `cart_verified: true`):
   > - **198843380947** ×1 — *WD SN720 1TB NVMe 2-Pack Drives are 100
   >   Percent Health~* — $175.00 (shipping: —)
   > - **298356278035** ×1 — *2pcs Mellanox 10G SFP+ Passive DAC Copper
   >   Twinax Cable MCP2104-X002B 2m* — $19.35 + $3.00 shipping
   > - **358800073468** ×1 — *MCX311A-XCAT MELLANOX CONNECTX-3 10GBE PCIE
   >   SFP+ ETHERNET CONTROLLER CX311A* — $22.99 + $0.00 shipping
   > Item count: 3 · Cart subtotal: $226.05
   Answer body is ACCURATE (matches the cart baseline exactly). WART: the
   verifier v1.7.1 UNVERIFIED banner is a false positive — the flagged
   figures (175.00 / 3.00 / 0.00) are all present in the session's own
   ebay-cart tool result. Banner noted, not fixed (out of scope).
2. Garage speaker (post <discord-id> → answer <discord-id>),
   via skill home-assistant + `~/bin/ha-state garage`:
   > No — the garage speaker is idle right now.
   > `media_player.garage_speaker_2` state: idle, volume 0%
   > Last-played metadata still in the player: *Freddie Freeloader* by
   > Miles Davis (*Kind of Blue*), but that's not currently playing.
3. <surname> Gang Dinner (post <discord-id> → answer <discord-id>),
   via Composio calendar tools:
   > Next <surname> Gang Dinner (on your calendars):
   > * **<email-redacted>** — the calendar with the series
   >   * Sunday, Dec 13, 2026 · 5:30 PM – 7:30 PM America/New_York
   >   * Recurring series *m1172n0142t6kvpbuqj4bderr0* (organizer:
   >     <email-redacted>) … (series instances Jan/Feb/Mar 2027 listed)
   Matches ground truth (Sun Dec 13, 2026, 17:30–19:30 ET).

**After-state:** state.db total sessions 1109 → **1111**; sessions recorded
since the Dec-2 deploy: 1 → **3** (the two Dec-6 sessions above). New
gateway PID 3627823 stable (uptime 16+ min at final check, Discord
connected, turns flowing). Live config/model/verifier untouched; other
homes untouched; cart untouched.

## The 3 spot-check prompts (verbatim, from diagnostics Phase 7)
1. "What's in my eBay cart right now?" — original post msg <discord-id>
2. "Is anything playing on the garage speaker right now?" — msg <discord-id>
3. "When's the next <surname> Gang Dinner?" — msg <discord-id>

## PRE-RESTART SNAPSHOT (Dec 6, 2026 ~03:38–03:42 ET) — BEFORE
- **Gateway process:** PID 2630468, started Wed Dec 2 16:01:15 2026 (uptime
  3d 11h35m), cwd `/home/the operator/.hermes-3090`, argv = hermes launcher …
  `gateway restart`. No child processes (threads only).
- **Wrapper:** parent PID 2630467 (PPID 1) is the Dec-2 deploy `bash -c`
  relaunch script itself, still lingering — it backed up config, flipped the
  default v2→v7, then ran `cd ~/.hermes-3090 && HERMES_HOME=/home/the operator/
  .hermes-3090 setsid nohup /home/the operator/.local/bin/hermes gateway restart
  > gateway-relaunch-20261202-v7deploy.log 2>&1 &`. (Config edit NOT to be
  repeated — launch line only.)
- **Log tail (agent.log):** only housekeeping — mem_trim every ~60 s and
  Composio MCP POST 200s every ~3 min (03:18–03:36 ET). No Discord events.
- **gateway.log:** last Discord adapter lines are Dec 3, 20:38:20 ET —
  "Connected as server-1050 | 3090FE#7569" + "✓ discord reconnected successfully".
  Nothing Discord after that (one curator line Dec 4, 22:01). discord.py-level
  shard RESUMED lines do appear in agent.log as late as Dec 6, 00:54 ET, but
  no message/adapter events follow them — connected-but-not-delivering.
- **state.db (live, read-only):** 1109 total sessions, 46 discord. Newest
  session overall = 20261202_163749_cf229ebf (discord, glimmer-ebay-v7,
  message_count 7, started Dec 2, 16:37 ET) — the deploy self-test. Sessions
  started after the Dec-2 deploy: **0**. The spot-check channel's session is
  unchanged at message_count 7.

## RESTART (Dec 6, 2026, server-1050 clock)
- Kill: `kill -TERM 2630468` — gateway died on TERM (no KILL escalation
  needed); old process logged "[Discord] Disconnected" at 03:37:50 ET.
  Wrapper `kill -TERM 2630467` — dead. Verified: no hermes-3090 gateway
  process remained (only the kill shell's own pgrep self-match).
- Relaunch issued exactly as the Dec-2 deploy's launch line (config edit
  NOT repeated): `cd ~/.hermes-3090 && HERMES_HOME=/home/the operator/
  .hermes-3090 setsid nohup /home/the operator/.local/bin/hermes gateway
  restart > gateway-relaunch-20261206-restart.log 2>&1 &`
- **New gateway: PID 3627823** (wrapper bash 3627822), started Sun Dec 6,
  03:38:04 ET. gateway.log: "[Discord] Registered /skill command with 47
  skill(s)" 03:38:10 → **"[Discord] Connected as server-1050 | 3090FE#7569"
  03:38:13 ET** — a fresh full connect, not a shard resume.
- Config verified read-only post-restart: line 84 `default:
  "glimmer-ebay-v7"` — unchanged. Verifier v1.7.1 live untouched.

## Log
- Dec 6, 2026 ~03:36 ET: task received; diagnostics record Phase 7 + live
  audit sections read. Record created.
- Dec 6, 2026 ~03:38–03:42 ET: pre-restart snapshot taken (above). BEFORE
  state proven: 1 session since deploy (the self-test itself), 0 started
  after deploy, no Discord log events since Dec 3, 20:38 ET.
- Dec 6, 2026 03:37:50–03:38:13 ET: gateway + wrapper killed by exact PID;
  relaunched as Dec-2; new PID 3627823 connected to Discord as server-1050 |
  3090FE#7569. Phases 1–2 done; verification (spot-check re-post) next.
- Dec 6, 2026 03:39–03:55 ET: verification complete (section above).
  Plain-text re-posts ignored (no mention — by design); batch mention-posts
  interrupted each other; clean one-at-a-time mention run answered all 3
  prompts in-channel and in state.db session 20261206_034846_ba4aad54.
  TASK COMPLETE.
