# Recipe execution ledger — Dec 1, 2026

Program: rethought recipe (`recipe-rethink-2026-12-01.md`), approved in full by
the operator Dec 1 ~09:51 ET, parallel form with the RunPod 4090. Coordinator session
a1483fd1. Kill criteria in the proposal are BINDING.

## BUDGET GUARDRAIL (the operator, Dec 1 ~09:52 ET — binding on all pod work)

1. Verify the actual RunPod balance at restart; compute the real hour budget
   from it. ($6.90 is an UNVERIFIED Nov 30 figure.)
2. Pod queue sized to finish — artifacts home + checksum-verified — by ~80% of
   the verified balance. Last ~20% is untouchable reserve.
3. Pilot SFT is the pod's FIRST and priority job. Full SFT on the pod ONLY if
   the pilot finished early AND remaining balance covers full train +
   ship-home inside the 80% line; otherwise full train defaults to server-3090 and
   the pod stops.
4. No idle clock: env/scripts/data staged before restart; if the queue empties,
   stop the pod; restart later only when the next job is ready to fire.
5. Hard stop at the reserve floor regardless of program state (sole exception:
   a job within minutes of completion — finish, ship, stop).
6. Balance reported at every pod milestone.

Budget math (at $0.90/hr, to be recomputed on the verified balance):
if balance = $6.90 → 7.67 h total · 80% line = $5.52 ≈ 6.1 h of pod work ·
reserve $1.38 ≈ 1.5 h untouchable.

## POD STATUS — restart route

- Pod nice_silver_gopher / y6bwssqkzt2637 was STOPPED Nov 30 ~18:14 ET via the
  **RunPod console** (verified in console; $0.00/hr, volume preserved). The
  Nov 30 restart was likewise a console action. **There is no RunPod API key
  or runpodctl on this VM** — restart is console-only, i.e. a browser action
  for the parent (console → Pods → nice_silver_gopher → Start; read the
  balance off the console at that moment = the guardrail's verification step).
- SSH probe Dec 1 ~09:53 ET (root@213.173.109.89:10204): connection reset —
  pod confirmed down/unreachable, as expected for a stopped pod.
- Per guardrail §4, the restart is deliberately sequenced to when the pilot
  package is staged and ready to fire — the pod does NOT idle-wait for the
  corpus. Parent to be signalled at that point (or sooner if the parent
  prefers to verify balance early — balance can be read in the console
  without starting the pod).

## WORKSTREAMS

| Stream | Owner | Status |
|---|---|---|
| A. Pod (pilot SFT → maybe full SFT) | coordinator | **CANCELLED by census KILL** — pod never started, zero burn |
| B1. Lane 0 temperature sweep (v2 @ 1.0/0.7/0.4, frozen T7+holdout) | worker | **COMPLETE — NO WINNER** (78 sessions, all model-verified; v2 stays at temp 1.0; noise floor measured). Worker ended without a handoff message; report verified firsthand by coordinator |
| B2. Lane 1 tool closures (calendar composite, loop-breaker log-only, mail enumeration) | worker | **COMPLETE** — cal-all SHIPPED+PROVEN; mail-find SHIPPED+PROVEN; loop-breaker built into verifier v1.3.0 + proven offline, activation (gateway restart) directed by coordinator as a separate step |
| B3. Live-failure census (256 v2 sessions) | worker | **COMPLETE — VERDICT: KILL** (see milestone log) |
| C1. Lane 2 corpus harvest (verifier-clean v2 trajectories) | worker | **COMPLETE — 129 trajectories** (pool caps at 190 examinable turns; pilot target 150–200 unreachable from harvest alone). Dataset + manifest + variants plan preserved as staged assets; NOT executed further under the KILL |
| C2. Rejection sampling on server-3090 (after Lane 0 frees the GPU) | coordinator | **CANCELLED by census KILL** |
| C3. Lane 4 fresh holdout (after pilot mix freezes) | coordinator | **CANCELLED by census KILL** |
| C4. Lane 3 pilot SFT on pod → merge server-3090 → fresh-holdout gate | coordinator | **CANCELLED by census KILL** |

## MILESTONE LOG

- Dec 1 ~09:52 ET — Program start. Recipe + guardrail read. Pod restart route
  established (console-only; no API key on VM). SSH probe confirms pod down.
  Workers B1/B2/B3/C1 launched in parallel. Pod balance: NOT YET VERIFIED
  (last known $6.90, Nov 30 ~18:14 ET).
- Dec 1 ~09:57 ET — **CENSUS VERDICT: KILL.** Per recipe §5 step 3 / §6, the
  training lanes STOP: residual live failures are tool-shaped, rare, or
  one-offs. Key evidence (report: census-2026-12-01.md): the Lane 2 premise
  was factually wrong — the store holds 5,751 message rows / 2,529 tool-call
  messages / 347 user turns (not 15,244 / 6,339); only 32 sessions / 78 turns
  are live Discord, much of it coordinator self-test traffic. Loops: 0
  consecutive ≥5; narration-stop: 0 clean live instances; deferral: 0 turns.
  The one model-shaped cluster is a single Nov 13 pre-wrapper phantom
  session, contained since. Dominant live failure class is the harness
  itself (13 gateway-interrupted turns, 22 length truncations). §6 condition
  2 therefore fails, so the (1)–(3) conjunction for weight training cannot
  materialize. CONSEQUENCES: C2/C3/C4 cancelled; pod never started (zero
  burn, balance untouched); Lanes 0 and 1 continue — the recipe ships them
  regardless; C1 finishes as corroboration of the corpus counts only.
- Dec 1 ~09:58 ET — **Lane 2 harvest COMPLETE: 129 clean trajectories**
  (dataset.jsonl MD5 01b46a3e…, MANIFEST.md, variants-plan.md in
  lane2-corpus/). Corroborates the census independently: only 190
  examinable turns exist after filters (56 oneshot sessions unverifiable —
  the largest single loss; 19 verifier-flagged; 3 with the old override).
  66/129 examples exceed the old 2,040-token cap — output compression
  recovered the long multi-step material the old recipe discarded. The
  worker's two "parent decision" alternatives (admit oneshot under an
  outcome-only standard; admit honest-negative turns) are MOOT under the
  census KILL — not decisions the operator needs. Corpus + 48-prompt variants plan
  stay staged as assets if a future cycle ever reopens training on honest
  numbers.
- Dec 1 ~10:04 ET — **Lane 1 COMPLETE** (report: lane1-tools-2026-12-01.md).
  (1) `~/bin/cal-all` composite calendar tool SHIPPED on live v2 + proven:
  17 calendars across both accounts enumerated by construction; Dec 1 →
  GYM + Hunger Games both returned; Dec 13 → <surname> Gang Dinner 17:30 ET.
  composio-tools skill now routes calendar questions to cal-all first, old
  route kept as fallback. (2) `~/bin/mail-find` SHIPPED + proven: Bakeware
  query paged 87 messages to exhaustion and surfaced target msg
  1a22048fde16cb10; capped state reported loudly when capped. gmail skill
  prefers it for find-the-message. (3) Loop-breaker: verifier plugin v1.3.0
  with `_loop_observe` post_tool_call hook (≥5 consecutive exact OR ≥10
  near-identical in a rolling 50-call window → LOOP-DETECTED log line;
  log-only). Offline replay proof: v3's 212-call loop → 3 detections (the
  loop rotated URLs — max consecutive-identical run was 2, so the rolling
  near-identical rule is the load-bearing one); normal session → 0.
  NOT YET LIVE: the running gateway still executes v1.2.5 in memory;
  activation needs a gateway restart — coordinator directed it as a
  separate step with the full proof chain (see next entry). Discoveries:
  Composio MCP wraps long SSE payloads mid-string (helpers reassemble);
  Composio preview-truncates oversized responses (mail-find pages at 25
  and auto-halves on that shape).
- Dec 1 ~10:05–10:27 ET — **INCIDENT: live 3090 gateway DOWN (cross-lane
  token conflict).** The Lane 0 worker had started a Discord-connected
  gateway in its eval home (~/.hermes-3090-lane0eval, PID 2340912) at
  10:00 ET; it holds Hermes' machine-local Discord token lock for the 3090
  bot. The activation worker stopped the live gateway (1961849, clean
  SIGTERM, leases 0) and relaunched (2345799), which exited on startup:
  "Discord bot token already in use by the 'default' profile gateway (PID
  2340912)". NOT a plugin failure — verifier v1.3.0 registered cleanly at
  10:05:43 before the exit; no rollback indicated or performed. Live bot
  offline from ~10:05 ET. RESOLUTION DIRECTED by coordinator (interrupt to
  the Lane 0 worker): kill battery + eval gateway by exact PID now (one
  interrupted session = invalid, re-run later), verify the lock is free,
  relaunch the live gateway with the captured recipe, run the full proof
  chain (registration line, Discord connect, self-test turn), THEN resume
  the sweep using the local driver pattern — no Discord-connected eval
  gateway ever again; the live gateway holds token priority permanently.
  Parent notified immediately.
- Dec 1 ~10:28 ET — **Live gateway RESTORED**: Lane 0 worker (on the
  coordinator's directive) killed the eval gateway, relaunched the live
  gateway (PID 2351837), proof chain PASSED: verifier v1.3.0 registered
  10:28:08, Discord connected, self-test answered "4" in 33 s (model
  glimmer-ebay-v2, no LOOP-DETECTED attributable — the only 4 LOOP-DETECTED
  lines in the log are the 10:02 offline replay). Downtime ~23 min. Sweep
  resumed with DISCORD_* stripped from the eval home.
- Dec 1 ~14:37 ET — **Lane 0 COMPLETE** (report verified firsthand):
  verdict NO WINNER (see audit). Cart restored exactly to
  [168471287902] $409.99. Coordinator removed scratch tags
  glimmer-ebay-v2-t07/-t04 from server-3090; tag set = pre-sweep set exactly.
- Dec 1 ~14:45 ET — **PROGRAM CLOSED.** Audit written
  (hidden_files/recipe-execution-audit-2026-12-01.md); daily-log entry
  appended to ~/memory/2026-12-01.md; harvest appended to CANDIDATES.md
  (recipe-execution section) and next-window-queue.md (§7, supersedes §6
  sequencing). Final state: live bot on v2 @ temp 1.0, gateway 2351837,
  verifier v1.3.0 live (log-only); pod never started, $0 spent; training
  lanes stopped per the census KILL — reopening requires the operator + new
  evidence against the recipe's §6 tests.
