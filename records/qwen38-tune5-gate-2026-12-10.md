# Qwen3.8 Tune 5 — TERMINATED BEFORE SCREEN (no verdict)

**Closed:** Dec 11, 2026 ~00:37 ET, by the operator's decision (option 1 of three presented).
**Standing 3.8 champion: Tune 1** (unchanged). No deploy (no MoE champion exists; deploy belongs to the arms-race victor).

## What happened
- Corpus (redesigned method): 861 rows, MD5 97d726d83852bbc31af24cc826cd0f5f — 46 Tune 1 core + 815 mined (S1 497, S2 318) from the live .hermes-3090 home. Descent from Tune 1's adapter; 324 steps planned (3 epochs, LR 1e-4, seq 2048).
- Run 1 (Dec 10, 12:31 ET): pace crawl from ~step 254 (steps 254–259: 222/327/256/630/898/1,030 s vs ~50 s baseline); VRAM 24.0/24.5 GB. the operator ordered kill + relaunch Dec 10 19:07 ET; killed by exact PID, GPU verified drained and sustained-clear.
- Run 2 (Dec 10, 19:11 ET): healthy at the original pace through step 253, then the crawl RECURRED at the same threshold — s254 206 s/it, s255 457 s/it and worsening, VRAM back to 23,883 MiB. Loss healthy throughout (0.066–0.078); no error, no EXITCODE.
- Diagnosis: the recurrence at the identical step in both runs marks the crawl as deterministic for this corpus order/recipe (third-epoch region), not transient system load (server-3090 was verified clean firsthand during run 1's crawl). A reboot + relaunch was judged likely to hit the same wall; the remaining untested lever was a data-order change, which belongs to a future tune, not a rescue.
- the operator chose termination over (2) reboot+relaunch or (3) letting it crawl for hours. Rationale on record: the TUNE 6 PRE-MORTEM had already established Tune 5 could not realistically take Tune 1's crown; the run's value was measurement only.

## Scores
None. No adapter was saved (save_strategy="no"); pipeline, pooled screen, and gate never ran. Tune 5 is neither champion nor a graded failure — it is an unfinished training run, terminated.

## Disposition (per the Dec 10, 2026 park ruling)
- The Qwen3.8 tune line PARKS at Tune 1. No Tune 6 carry was created or fired; the Tune 6 spec is appended to next-window-queue.md as a record only, incorporating the TUNE 5 DIAGNOSIS rebalance rules and the PRE-MORTEM constraints, including the crawl lesson: change the data order/shuffle (and re-examine third-epoch memory growth) before any future 800+ row run.
- GPU window passed to MoE rung 18 (rung18-carry fired at closeout).
- The line reopens only on a genuinely new lever (verified stronger-teacher distillation, or DPO on the pair bank) or for arms-race prep once an MoE champion exists. the operator can override with one message.
