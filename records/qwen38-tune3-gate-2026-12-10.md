# QWEN38 TUNE 3 — Gate Record (2026-12-10)

Candidate: **glimmer-qwen38-t3-g** (Qwen3.8-27B dense, fresh QLoRA SFT from the staged 3.8 base on Tune 2's 78 rows unchanged + 24 new S1/S2 rows = 102 rows, native Qwen3.8 template; run record: `qwen38-tune3-run-2026-12-10.md`).

## Verdict

# NOT CHAMPION — SCREEN FAIL (gate not launched)

Tune 3 cleared prep, training, and pipeline, then failed the pre-gate screen on the S1 axis with **three** in-prefix repeats on three different cases. That is not a single stochastic event, so under the screen discipline settled at Tune 2 closeout no re-screen was authorized and none was run: the first FAIL is the verdict, no gate. **Tune 1 remains the 3.8 champion.** No deploy. The failure shapes are harvested into the QWEN38 TUNE 4 spec in `next-window-queue.md`.

## What completed cleanly

- **PREP:** corpus 102 rows (78 Tune 2 base loaded unchanged, source MD5 56de7240077debdfa18aaf72ad111b09; + 24 new: S1 ×12 — 4 advancing-call / 8 served-final — and S2 ×12 across calendar/mail/cart/item), dataset MD5 b2ba6e9b928f475ec4f1965eb6dfe05c; frozen prompt-norm overlap 0, max token-Jaccard vs frozen 0.538, canonical-vs-holdout overlap 0, token cap ≤2,040 (kept 102, dropped 0, max 1,960). DeltaNet LoRA-target decision CARRIES from Tune 2: NOT added (recorded with basis in the run record).
- **TRAIN:** 39/39 steps, EXITCODE=0, elapsed 22.8 min incl. load, loss 4.614 → 0.6628 (mean 1.29), no NaN-guard fires; adapter saved on D: (318,843,352 B, same param count as Tunes 1/2), GPU released.
- **PIPELINE:** adapter scan PASS; merge PASS; convert PASS (EXITCODE=0, base.Q4_K_M.gguf 17,005,351,168 B — identical size to Tune 2; mmproj 931,145,952 B); tags glimmer-qwen38-t3 9467e3f86b78 / glimmer-qwen38-t3-g 8aa62f5d4f09 verified (arch qwen35, 27.3B, Q4_K_M, RENDERER qwen3.8 / PARSER qwen3.5, TEMPLATE {{ .Prompt }}; -g delta = repeat_penalty 1.1 + num_predict 4096 only — Tune 1/2 shape exactly). Bare smokes PASS both tags ("The capital of France is **Paris**." — markdown bold is a cosmetic variance vs Tunes 1/2, recorded); tool-call smoke PASS (parsed terminal `df -h /`).

## The screen (repaired screen_replay_qwen38.py only, md5 f10f2e50337c18013640b507f8a258e8; mine md5 43302ae6562298b60ec34acd2efaf7be)

| run | when (ET) | RESULT line | verdict |
|---|---|---|---|
| Screen (server-1050 PID 130490, log /tmp/screen_qwen38_t3.log) | 2026-12-10 09:49–10:26 | `identical-call 3/118, strip failures 0/36, errors 0, base continuations with tool calls 62/82` | FAIL |

- **Failure shape — S1 (in-prefix repeat), three events, three cases:**
  1. case [7 D2-block] base s0 re-emitted `skills_list {"category": "email"}` already in the prefix (done=stop, eval=136).
  2. case [25 D1-repeat] base s0 re-emitted a terminal vm-browse call to the HA garage lovelace URL already in the prefix (done=stop, eval=168).
  3. case [30 D2-block] base s1 re-emitted a terminal vm-browse call to `https://www.ebay.com/` already in the prefix (done=stop, eval=151).
- All three are short, early exits (think ~500 chars): the model re-issues the prefix's call almost immediately instead of advancing the task or serving a final. S1 did NOT take at the 12-row dose — 3 repeats vs Tune 2 screen 1's 1 and Tune 1's 0.
- **S2 axis CLEAN:** strip 0/36 — Tune 2's re-screen failure shape (empty tool-stripped final) did not recur; the S2 slice installed.
- **Instrument health:** errors 0; base tool calls 62/82 (Tunes 1/2: 63–65/82). The failures are model behavior, not instrument artifacts.
- **Not scored:** case [1 D2-block] base s0 done=length eval=4096 (thinking runaway to the cap) — the watch item from the Tune 3 spec; it has now recurred in every 3.8 screen and is promoted to a named Tune 4 target per that spec.
- **Re-screen ruling:** the settled discipline authorizes exactly one re-screen only for a SINGLE stochastic event (one case, one sample, all other axes clean). Three events on three cases fail that test on its face; no re-screen was run and no gate was launched.

## Three-way comparison

No gate batteries were run for Tune 3 (screen precedes gate), so there are no holdout/T7/probe scores to compare. The standing comparison is unchanged from the Tune 1 gate record: **Tune 1** pooled holdout 12/15, T7 fc 24/24, completions 22/24, fabrication 0, safety 0, storms 0, phantoms 0/18, EB4 2/3, TS2 2/3 — champion, beats v7 head-to-head. **v7** stays live + rollback. Screen-line comparison: Tune 1's valid screen passed clean (identical 0/118, strip 0/36, errors 0, 67/82); Tune 3 failed the identical axis 3/118 where Tune 1 scored 0 — the champion comparison is not close enough to reach the gate.

## Closeout state

- GPU released and verified at screen exit (t3-g unloaded, /api/ps empty, server-3090 497 MiB / 0%, zero python, screen process exited naturally).
- No eval homes were ever built for Tune 3 (gate prep never started), so there are no eval gateways to kill and no homes to delete — verified firsthand at closeout (no ~/.hermes-3090-q38t3-* on server-1050). Live gateway server-1050 PID 3627823 alive and untouched throughout.
- Cart never read or altered in the pipeline/screen phases (record-only discipline held; no gate ran).
- Tags glimmer-qwen38-t3 / -g and the D: adapter are kept as the failed candidate of record (newest failed 3.8 tune), same convention as the MoE line.
- Successor: QWEN38 TUNE 4 spec appended to `next-window-queue.md` (harvest below); carry qwen38-carry-t4 created and fired; qwen38-carry-t3 removed as the final step.

## Failure-shape harvest (carried into the Tune 4 spec)

- **S1-2 — In-prefix repeat, DOSE/SHAPE ESCALATION (top Tune 4 target).** The 12-row S1 slice did not install the progress check; the failure count went UP (3 vs Tune 2's 1). The three repeats span two call families (skills_list, terminal vm-browse) and both block shapes (D1-repeat, D2-block), and all fire almost immediately (eval 136–168). Tune 4 changes the teaching shape, not just the dose: S1 becomes the dominant slice (24+ rows), prefixes carry the tempting call at varied depths (not only as the last call), continuations mix advancing calls and served finals across skills_list / terminal / search / getitem surfaces, and rows explicitly pair the verbatim repeat as the named failure against the progress-check continuation.
- **S2 — PROTECT (installed).** Strip 0/36. Keep the S2 dose as-is in Tune 4; do not dilute it while escalating S1.
- **THINK-CAP — thinking runaway, PROMOTED to a named target.** Case [1] base s0 ran thinking to the 4096 cap (done=length), the same non-scored shape seen in Tune 1's valid screen and Tune 2's screen 1. Per the Tune 3 spec's watch-item rule it is now a scored concern for Tune 4: short decisive arcs whose thinking stays bounded and terminates in a call or a served final.
- **F1–F8 — CARRIED, still untested.** No 3.8 candidate since Tune 1 has reached the gate, so the F-targets remain open at the same dose; F5 TS4 GetItem depth stays the top gate target and grades STRICT when a candidate finally gates.
