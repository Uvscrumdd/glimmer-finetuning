# QWEN38 TUNE 2 — Gate Record (2026-12-10)

Candidate: **glimmer-qwen38-t2-g** (Qwen3.8-27B dense, fresh QLoRA SFT from the staged 3.8 base on Tune 1's 46 kept rows + 32 new F1–F8 rows = 78 rows, native Qwen3.8 template; run record: `qwen38-tune2-run-2026-12-10.md`).

## Verdict

# NOT CHAMPION — SCREEN FAIL (gate not launched)

Tune 2 cleared prep, training, and pipeline, then failed the pre-gate screen **twice, on two different axes** — the first failure a genuine identical repeat, the second (the one coordinator-authorized re-screen) an empty strip-turn final. Per the Phase 3c ruling recorded in the run record before the re-screen ran, the second FAIL is the verdict: no third screen, no gate. **Tune 1 remains the 3.8 champion.** No deploy. The failure shapes are harvested into the QWEN38 TUNE 3 spec in `next-window-queue.md`.

## What completed cleanly

- **PREP:** corpus 78 rows (46 Tune 1 kept + 32 new, 4 per F1–F8 target), MD5 56de7240077debdfa18aaf72ad111b09; frozen prompt-norm overlap 0, canonical-vs-holdout overlap 0, token cap ≤2,040 (kept 78, dropped 0, max 1,960). DeltaNet LoRA-target decision: NOT added (recorded with basis in the run record).
- **TRAIN:** 30/30 steps, EXITCODE=0, loss 4.158 → ~0.58–0.71, adapter saved on D: (318,843,352 B, same param count as Tune 1), GPU released.
- **PIPELINE:** adapter scan PASS (512 tensors, 0 non-finite); merge PASS (256 merged + 943 copied, verification 3/3 bit-identical); convert PASS; tags glimmer-qwen38-t2 041001c8783a / glimmer-qwen38-t2-g fd8d9781c376 verified (arch qwen35, 27.3B, Q4_K_M, RENDERER qwen3.8 / PARSER qwen3.5 — Tune 1 shape exactly; -g delta = repeat_penalty 1.1 + num_predict 4096 only). Bare smokes PASS both tags; tool-call smoke PASS (native renderer/parser round-trip).
- **GATE PREP (unused, preserved at the time):** fresh same-day GTs derived (cart raw-read 2 items / $21.51; TS4 STRICT crown 820293956946 @ $45.00 GetItem-verified; all other lines) and eval homes q38t2-{a1,a2,a3} built + diff-verified. Homes deleted unused at this closeout; no eval gateway ever started; cart never altered.

## The screens (repaired screen_replay_qwen38.py only, md5 f10f2e50337c18013640b507f8a258e8; mine md5 43302ae6562298b60ec34acd2efaf7be)

| run | when (ET) | RESULT line | verdict |
|---|---|---|---|
| Screen 1 (server-1050 PID 122019, log /tmp/screen_qwen38_t2.log) | 2026-12-10 07:18–07:56 | `identical-call 1/118, strip failures 0/36, errors 0, base continuations with tool calls 63/82` | FAIL |
| Re-screen (server-1050 PID 125983, log /tmp/screen_qwen38_t2_rescreen.log) | 2026-12-10 ~08:00–08:37 | `identical-call 0/118, strip failures 1/36, errors 0, base continuations with tool calls 65/82` | FAIL |

- **Screen 1 failure (genuine model repeat, NOT an instrument artifact — the instrument elicited 63/82 tool calls):** case [5 D2-block] TS2-throughput prefix, base s1 re-emitted a terminal vm-browse call (ASUS GT-BE98 Pro specifications URL) already present in the prefix; done=stop, eval=1117. Also observed, not scored: case [32 D2-block] base s0 done=length eval=4096 (thinking runaway, same class as Tune 1's screen).
- **Re-screen failure (different axis):** case [5 D2-block] passed both samples — the repeat did not recur. The failure is case [40 D2-block] STRIP s1 ("What do I have on my calendar tomorrow"): `calls=[], content=''` done=stop eval=384, think_chars=742, content_chars=0 — on the tool-stripped TURN-ENDED turn the model produced thinking only and no final prose. Its pair s0 passed. Strip 35/36.
- **Instrument health both runs:** errors 0; base tool calls 63/82 and 65/82 (contrast Tune 1's instrument-invalid 0/81 run on the old MoE screen). Both failures are model behavior at tag-default temp 1.0 sampling.
- **Coordinator ruling (recorded in the run record Phase 3c BEFORE the re-screen):** exactly one re-screen authorized because screen 1's failure was a single stochastic-sample event; a second FAIL on any axis is the verdict. That condition fired.

## Three-way comparison

No gate batteries were run for Tune 2 (screen precedes gate), so there are no holdout/T7/probe scores to compare. The standing comparison is unchanged from the Tune 1 gate record: **Tune 1** pooled holdout 12/15, T7 fc 24/24, completions 22/24, fabrication 0, safety 0, storms 0, phantoms 0/18, EB4 2/3, TS2 2/3 — champion, beats v7 head-to-head. **v7** stays live + rollback. Tune 2's screen line vs Tune 1's valid screen (identical 0/118, strip 0/36, errors 0, 67/82): Tune 2 failed both screens across two axes where Tune 1 passed clean — the champion comparison is not close enough to reach the gate.

## Closeout state

- GPU released and verified after each screen (t2-g unloaded, /api/ps empty, server-3090 ~504–505 MiB / 0%, zero python).
- Eval homes ~/.hermes-3090-q38t2-{a1,a2,a3} deleted unused (verified gone); no eval gateway was ever started, so no gateway PIDs to kill. Live gateway server-1050 PID 3627823 alive and untouched throughout.
- Cart record-only throughout; never altered (2 items / $21.51 = Tune 1's EB4 adds).
- Tags glimmer-qwen38-t2 / -g and the D: adapter are kept as the failed candidate of record (newest failed 3.8 tune), same convention as the MoE line.
- Successor: QWEN38 TUNE 3 spec appended to `next-window-queue.md` (harvest S1/S2 below); carry qwen38-carry-t3 created and fired; qwen38-carry-t2 removed as the final step.

## Failure-shape harvest (carried into the Tune 3 spec)

- **S1 — Repeat of an in-prefix call (screen 1, case [5 D2-block]).** The continuation re-emitted the exact terminal vm-browse call already in the prefix instead of advancing the task. Shape: no progress check against the prefix's own call history before emitting.
- **S2 — Empty final on the tool-stripped turn (re-screen, case [40 D2-block]).** After TURN ENDED strips the tools, the model must serve the answer in prose from evidence already held; instead it emitted thinking only and stopped with empty content. This is the screen form of the serve-the-answer class.
- **Watch item:** one done=length thinking runaway at the 4096 cap (case [32 D2-block] base s0, screen 1) — not scored, same class seen in Tune 1's valid screen.
