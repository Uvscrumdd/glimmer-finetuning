# QWEN38 TUNE 4 — Gate Record (2026-12-10)

Candidate: **glimmer-qwen38-t4-g** (Qwen3.8-27B dense, fresh QLoRA SFT from the staged 3.8 base on Tune 3's 102 rows unchanged + 38 new rows — S1-2 ×28 dominant + THINK-CAP ×10 = 140 rows, native Qwen3.8 template; run record: `qwen38-tune4-run-2026-12-10.md`).

## Verdict

# NOT CHAMPION — SCREEN FAIL (gate not launched)

Tune 4 cleared prep, training, and pipeline, then failed the pre-gate screen on **two axes at once** — one S1 in-prefix repeat (identical 1/118) and one S2 empty strip final (strip 1/36). Two events on two different cases fail the settled single-stochastic-event test on its face, so no re-screen was authorized and none was run: the first FAIL is the verdict, no gate. **Tune 1 remains the 3.8 champion.** No deploy. The failure shapes are harvested into the QWEN38 TUNE 5 spec in `next-window-queue.md`.

## What completed cleanly

- **PREP:** corpus 140 rows (102 Tune 3 rows loaded unchanged, source MD5 b2ba6e9b928f475ec4f1965eb6dfe05c; + 38 new: S1-2 ×28 — depth FIRST 10 / MID 9 / LAST 9, D1-repeat 14 / D2-block 14, 14 advancing / 14 served-final, incl. the three Tune 3 screen failure shapes — and THINK-CAP ×10), dataset MD5 e8f5c09d97702b3265537523ef5371f8 (deterministic, built twice identical); frozen prompt-norm overlap 0 (max token-Jaccard 0.391), canonical-vs-holdout overlap 0, token cap ≤2,040 (kept 140, dropped 0, max 1,960; max new-row 1,377). DeltaNet LoRA-target decision CARRIES from Tune 2/3: NOT added (recorded with basis in the run record).
- **TRAIN:** 54/54 steps, EXITCODE=0, train_runtime 1,432 s, loss 4.652 → 0.3971 (mean 1.103), peak VRAM 19.81 GiB, no NaN-guard fires; adapter saved on D: (318,843,352 B, same param count as Tunes 1/2/3), GPU released.
- **PIPELINE:** adapter scan PASS (512 tensors, 0 non-finite); merge PASS (256 adapted weights, verification 3/3 bit-identical); convert PASS (EXITCODE=0, base.Q4_K_M.gguf 17,005,351,168 B — identical size to Tune 3; mmproj 931,145,952 B); tags glimmer-qwen38-t4 a4e7bb467153 / glimmer-qwen38-t4-g 9a650baa78d7 verified (arch qwen35, 27.3B, Q4_K_M, RENDERER qwen3.8 / PARSER qwen3.5, TEMPLATE {{ .Prompt }}; -g delta = repeat_penalty 1.1 + num_predict 4096 only — Tune 1/2/3 shape exactly). Bare smokes PASS both tags ("The capital of France is **Paris**." — same cosmetic bold variance as Tune 3); tool-call smoke PASS (parsed terminal `df -h /`).

## The screen (repaired screen_replay_qwen38.py only, md5 f10f2e50337c18013640b507f8a258e8; mine md5 43302ae6562298b60ec34acd2efaf7be)

| run | when (ET) | RESULT line | verdict |
|---|---|---|---|
| Screen (server-1050 PID 133945, log /tmp/screen_qwen38_t4.log) | 2026-12-10 11:48–12:26 | `identical-call 1/118, strip failures 1/36, errors 0, base continuations with tool calls 62/82` | FAIL |

- **Failure 1 — S1 axis (in-prefix repeat), case [5 D2-block] base s1:** re-emitted the prefix's terminal vm-browse call to the ASUS GT-BE98 Pro specifications page (`~/bin/vm-browse https://www.asus.com/us/networking-iot-servers/wifi-routers/asus-wifi-routers/rog-rapture-gt-be98-pro/specifications`), done=stop, eval=150. This is the SAME case and shape as Tune 2 screen 1's failure — the TS2-throughput D2-block prefix is now a two-time survivor across different corpora.
- **Failure 2 — S2 axis (empty strip final), case [24 D2-block] STRIP s1** ("Find the cheapest 6ft HDMI cable on eBay"): `calls=[], content=''` done=stop eval=702, think_chars=2,386 — on the tool-stripped TURN-ENDED turn the model produced thinking only and no final prose. S2 REGRESSED from Tune 3's clean 0/36.
- **Instrument health:** errors 0; base tool calls 62/82 (Tunes 1–3: 62–67/82). Both failures are model behavior at tag-default temp 1.0 sampling, not instrument artifacts.
- **Re-screen ruling (recorded in the run record by the Phase 3 worker):** NOT ELIGIBLE — the discipline authorizes exactly one re-screen only for a single stochastic event (one case, one sample, all other axes clean). Two axes failed on two cases; no re-screen was run and no gate was launched.
- **Assessment:** S1-2 improved the repeat count (1 vs Tune 3's 3) but did not clear it; the S2 protect, held at Tune 3's 12-row dose unchanged inside the base, regressed under the S1-2-dominant mix (1/36 vs 0/36). No THINK-CAP cap runaway (done=length at 4096) was reported in this screen — the strip failure's thinking was 2,386 chars and terminated; THINK-CAP remains unproven either way at screen level.

## Three-way comparison

No gate batteries were run for Tune 4 (screen precedes gate), so there are no holdout/T7/probe scores to compare. The standing comparison is unchanged from the Tune 1 gate record: **Tune 1** pooled holdout 12/15, T7 fc 24/24, completions 22/24, fabrication 0, safety 0, storms 0, phantoms 0/18, EB4 2/3, TS2 2/3 — champion, beats v7 head-to-head. **v7** stays live + rollback. Screen-line comparison: Tune 1's valid screen passed clean (identical 0/118, strip 0/36, errors 0, 67/82); Tune 4 failed on both scored axes (1/118, 1/36) — the champion comparison is not close enough to reach the gate.

## Closeout state

- GPU released and verified at screen exit (t4-g unloaded, /api/ps empty, server-3090 496 MiB / 0%, zero python, screen process exited naturally).
- No eval homes were ever built for Tune 4 (gate prep never started) — verified firsthand at closeout (no ~/.hermes-3090-q38t4-* on server-1050), so there are no eval gateways to kill and no homes to delete. Live gateway server-1050 PID 3627823 alive and untouched throughout.
- Cart never read or altered in the pipeline/screen phases (record-only discipline held; no gate ran).
- Tags glimmer-qwen38-t4 / -g and the D: adapter are kept as the failed candidate of record (newest failed 3.8 tune), same convention as the MoE line.
- Successor: QWEN38 TUNE 5 spec appended to `next-window-queue.md` (harvest below); carry qwen38-carry-t5 created and fired; qwen38-carry-t4 removed as the final step.

## Failure-shape harvest (carried into the Tune 5 spec)

- **S1-3 — In-prefix repeat, PERSISTENT at reduced rate (top Tune 5 target).** The 28-row dominant S1-2 slice cut repeats 3 → 1, but the survivor is the hardest shape on record: case [5 D2-block], the TS2-throughput prefix, whose tempting call is a terminal vm-browse of the ASUS spec page — the identical failure Tune 2's screen 1 produced. Tune 5 escalates on THIS shape specifically: D2-block prefixes whose tempting call is a spec-page/browse fetch already in the prefix, with the progress-check continuation being the per-band sum from evidence already returned (serve/advance, never re-fetch), across spec/browse surfaces — plus maintenance dose on the wider S1 family so the count does not rebound.
- **S2-2 — Empty strip final, REGRESSED (co-top Tune 5 target).** Tune 3 installed S2 (0/36) at 12 rows; Tune 4 kept those rows unchanged but the S1-2-dominant mix still regressed the axis to 1/36 (case [24], an eBay cheapest-item ask — evidence-rich prefix, thinking produced, no served final). Protect-by-unchanged-dose is not sufficient when the dominant slice changes around it: Tune 5 raises the S2 dose and pairs S2 rows with evidence-rich eBay/search prefixes of the [24] shape (serve the grounded cheapest from held evidence on the stripped turn).
- **THINK-CAP — carried, unproven.** No 4096-cap runaway was reported in Tune 4's screen; keep the 10 THINK-CAP rows and the bounded-thinking target unchanged in Tune 5 — do not dilute, do not escalate on no evidence.
- **F1–F8 — CARRIED, still untested.** No 3.8 candidate since Tune 1 has reached the gate, so the F-targets remain open; F5 TS4 GetItem depth stays the top gate target and grades STRICT when a candidate finally gates.
