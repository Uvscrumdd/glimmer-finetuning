# V6 harvest runbook — what to do the moment a training window closes

Written Nov 30, 2026 (bug-hunt round 23, GPU-free lane) so the v5 close-out
harvest is mechanical. Standing authority: the operator's Nov 29 queue rule — after
every window, harvest the run's eval failures into staged candidates and add
them to `next-window-queue.md` without being asked. Windows are standing
24/7 since Nov 30; a completed queue chains straight into its run.

## 1. Inputs (gather before staging anything)

- The run's `RUN-STATE.md` (e.g. `~/workspace/training-data/v5-mix/RUN-STATE.md`)
  at its final state, and the run coordinator's audit in
  `~/workspace/goals/ebay-browser-buying-route/hidden_files/`.
- The gate's eval session ids (from the audit) in the 3090 bot's state.db
  on server-1050 (`~/.hermes-3090/state.db`) — full message/tool records.
- Verifier flag records for those sessions.
- The mix's MANIFEST.md (what was trained, what the holdout was).

## 2. Validity screen — BEFORE scoring or mining

- **Dead-runner records are INVALID, never model failures** (v4 playbook):
  any eval record from a period when the eval runner was dead/unhealthy is
  excluded and re-run in-window if the window is still open; after close,
  it is simply not minable.
- Scratch-gateway contamination: confirm no leftover scratch-home gateway
  held the Discord token during eval batches (kill by exact PID; the live
  gateway is never the scratch one).
- A session whose root cause no longer exists on the current stack is NOT
  minable (round-16 doctrine — the Philips rejection). Stage only failures
  whose root cause survives.

## 3. Failure taxonomy to extract (one candidate per distinct behavior)

From the v3–v5 gate history, in rough priority order:

- **Commitment failure** — verification grind: many items verified, never
  commits to the cart/answer route, times out (RP-EB4 in v4; the current
  binding defect class). The corrected continuation commits at the point
  the session's own evidence was already sufficient.
- **Refusal loop** — retrying a policy-refused route instead of switching
  (RP-EB4 in v3, 212 calls).
- **Excursion tail** — literal-instruction wander after the task is
  effectively done (RP-TR2 in v4); post-answer churn (extra searches/
  GetItems after a verified answer exists).
- **Phantom command** — an `e-bay` reach or any invented tool/path
  (shim-contained ≠ cured).
- **Unjustified hops** — route switches with no result-based justification
  (gate §3.2 counts these).
- **Search-budget churn / no broadening** — repeated narrow searches over
  one result set (SC family); late or missing skill_view.

## 4. Staging procedure (TS4-1 / SC-3 pattern, per candidate)

File: append to `~/workspace/training-data/capability-v1/CANDIDATES.md`.

1. Header: `## CAND-<ID> — <behavior title> — drafted <date>` (IDs continue
   the existing series; note "Folded into vN-mix" on the entry when a later
   mix adopts it — the staged source itself never changes).
2. **Provenance** paragraph: source failure (gate/task name), session id,
   audit path; state explicitly which parts are the session's real record
   verbatim (user prompt, tool calls, tool results) and which part is
   REPLACED (the behavior from the decision point on) and why.
3. The example: real head verbatim; corrected continuation from the
   decision point. Where the continuation needs evidence the session never
   produced, derive it coordinator-side the same day (real helper runs,
   SC-3 pattern) and say so in the provenance. Tool name is `terminal`
   throughout; call ids renumbered c1.. in dataset style; the skill_view
   turn is omitted per the capability-v1 manifest convention.
4. **Shape** line: message count, token count (real tokenizer if
   available; else the SC-1 calibration ≈3.11 chars/token), **≤ 2,040
   tokens hard cap**, family + sibling candidates.
5. Grounding: every figure from a recorded or coordinator-verified
   output; `all_in` quoted verbatim, never reader-summed; no invented
   ids, sellers, or prices (the FN-1 lesson).

## 5. Queue mechanics

- Append the staged set to `next-window-queue.md` as the next mix section
  (successor to §1): candidate ids, source sessions, updated counts in
  the form `base N + K = M examples (capability C : replay R), expected
  M−1 post-filter` (RP-GM4-class drops happen at the real-tokenizer
  filter — say "expected", never promise).
- Add a one-line pointer in §5 (harvest pipeline) naming the staging round.
- Do not rewrite the closed run's own mix section retrospectively.

## 6. Post-window tooling deployments (sequenced; each: apply → battery → pin update)

Staged during the v5 window by the GPU-free lane; deploy only once no run
is executing from the frozen pins:

1. **vm_fetch step-wait guard (round 18)** — apply
   `~/playwright-venv/vm_fetch-step-guard-20261130.patch` on browser-vm;
   re-run the round-18 battery against the live path (ms −5000 / 60001 /
   "abc" refused naming the value; click-without-selector teaching
   outcome; ms 500 unchanged); record the new md5 in the queue's frozen
   list successor and flag it for the parent's MEMORY update.
2. **Browse-helper startup guards (rounds 19+24)** — patches already
   built and proven on staged copies: apply
   `~/bin/staged-patches-20261130/{ebay_search,ebay_search_cheap,ebay_getitem_batch}-startup-guard-20261130.patch`
   on browser-vm; re-prove after applying (fake-HOME run → `KEYS-ERROR`,
   exit 1, no traceback; one valid call per helper unchanged); update pins.
3. **Flag-only (do not apply from this runbook):** OpenTable past-date
   guard (round 20 — route owner's call) and the legacy `ebay_search.sh`
   quarantine (round 21 — parent's call).

## 7. Close-out sanity + reporting

- Cart baseline re-verified read-only (BROWN cart read):
  [366843788024 ($49.95) + 940130141439 ($47.99)], subtotal $97.94,
  Saved-for-later 32 — report any drift, change nothing.
- Headline report to the parent: gate outcome as announced, candidates
  staged (ids + behaviors), new mix counts, tooling deployed, pins.
- Daily-log entry in `~/workspace/bot-program-week-2026-11-25.md`.
