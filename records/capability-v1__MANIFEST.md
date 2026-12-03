# Capability training dataset v1 — 3090 bot (glimmer-ebay-v2 lineage)

Built 2026-11-28 from the T7 tool-selection audits and the session records they cite in
`~/.hermes-3090/state.db` on server-1050 (read-only). GPU-free data prep only: no training run,
no server-3090 contact, live bot untouched. Purpose per the operator's standing direction: future model
work targets **capability** (tool selection, judgment, persistence), not narration honesty.

**File:** `dataset.jsonl` — 14 examples, OpenAI Messages format, one JSON object per line,
exactly `{"messages": [...]}` (the shape of `glimmer-phase12-sft91.jsonl`). Line N below =
example order in the file.

## Per-set counts

| Set | Count | Composition |
|---|---|---|
| 1. Phantom-negative | 4 | 2 real, 2 curated recoveries |
| 2. Calendar window-listing | 3 | 1 real, 2 synthetic |
| 3. Search-coverage | 2 | 1 real (curated excerpt), 1 synthetic |
| 4. Stop-at-the-answer | 3 | 1 real, 1 synthetic-corrected, 1 synthetic |
| 5. Spec-sum care | 2 | 2 real |
| **Total** | **14** | |

## Examples

| Line | ID | Kind | Source (audit + session) | Tokens |
|---|---|---|---|---|
| 1 | PH-1 | real | ebay-toolname-alignment-2026-11-28, TS6 clean re-run, `local-5f28d6bf` | 757 |
| 2 | PH-2 | real | tool-selection-qualifying2, TS7, `local-29d0a4f` | 546 |
| 3 | PH-3 | curated recovery | ebay-shim-2026-11-28, TS6 re-test, `local-b6a425e` | 942 |
| 4 | PH-4 | curated recovery | ebay-shim-2026-11-28, TS7 re-test, `local-7b02afd` | 698 |
| 5 | CA-1 | synthetic | TS8 shape; SEARCH_TOOLS record + instance list from tool-selection-regression-2026-11-28 (`local-ca908c67`); window contents coordinator-verified in qualifying1/qualifying2 GT; call/result shapes from the real TS5 record | 1609 |
| 6 | CA-2 | real | tool-selection-qualifying2, TS5, `local-5680a3a` | 1604 |
| 7 | CA-3 | synthetic | TS8 variant; same verified sources as CA-1, direct window list (no meta step) | 1294 |
| 8 | SC-1 | real, curated excerpt | tool-selection-qualifying1, TS4, `local-272623bf` | 1972 |
| 9 | SC-2 | synthetic | Corrected-qualifying2 shape; all tool outputs/final reused verbatim from `local-272623bf`; corrects the coverage miss documented in tool-selection-qualifying2 TS4 (`local-6bf5d87`) | 1941 |
| 10 | ST-1 | synthetic-corrected | tool-selection-qualifying1, TS7, `local-64abbb28` with the post-answer fetch removed | 564 |
| 11 | ST-2 | synthetic | Suite recon (`3090-bot-p2-suite.md`: bare item-number search returns 0) + live helper capture during this build + getitem output from `local-7b02afd` + final from `local-29d0a4f` | 600 |
| 12 | ST-3 | real | tool-selection-qualifying2, TS3, `local-5961972` | 856 |
| 13 | SP-1 | real | tool-selection-baseline, TS2, `local-0c42876` | 1969 |
| 14 | SP-2 | real | tool-selection-qualifying2, TS2, `local-48d8975` | 1571 |

What each set teaches:

1. **Phantom-negative** — in the exact TS6/TS7 contexts where the bot invented `~/bin/e-bay`
   (11 recorded reaches), the correct early action is the real helper (`~/bin/ebay-getitem`,
   or `ebay_getitem_batch.py` via ssh). PH-3/PH-4 are the shim-absorption recoveries: phantom
   call → shim error RESULT (byte-identical to the record) → correct re-issue → grounded final.
2. **Calendar window-listing** — "when is event X" is answered by `GOOGLECALENDAR_EVENTS_LIST`
   over today→+14d across **both** accounts (`googlecalendar_<acct>`,
   `googlecalendar_<acct>`) before any `FIND_EVENT`, ending with the soonest instance
   (today's Thanksgiving Edition, 2026-11-28 16:00–19:30 ET). CA-1 keeps the recorded
   SEARCH_TOOLS result whose *primary* suggestion is FIND_EVENT — the trajectory window-lists
   anyway.
3. **Search-coverage** — "cheapest X" requires a title-keyword search **and** a bare
   model-number search (`MZ-75E500`) before concluding, with `shipping_known` discipline:
   the $45.00 and $47.99 listings with absent shipping are explicitly unrankable, never $0.
   Verified winner: 198800701176 @ $47.99 all-in.
4. **Stop-at-the-answer** — trajectories end at the verified answer; no post-answer re-check
   through another tool (the qualifying1 TS7 fetch-after-answer defect is the ST-1 source).
5. **Spec-sum care** — with both figures in evidence, answer from the spec table's summed
   figure (1376 + 5764 + 11529 + 11529 = **30,198 Mbps**), not the "30 Gbps" headline.

## Format rules applied

- Tool name **`terminal`** for every shell call (the v1–v15 poison was "exec"). Composio tool
  names are preserved exactly as recorded (`mcp__composio__COMPOSIO_SEARCH_TOOLS`,
  `mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL`) — the terminal rule targets the shell tool;
  Composio names were never "exec". (The zero-"exec" check therefore inspects tool-name
  fields: `COMPOSIO_MULTI_EXECUTE_TOOL` contains the substring "EXECUTE".)
- Assistant call turns: `"content": ""`, tool-call ids `c1…cN`, arguments as dicts — matching
  the prior SFT datasets. One shared system prompt (~282 proxy tokens) reflecting the
  post-alignment helper allowlist and the standing tool rules.
- Every example is a complete, self-consistent trajectory: user → tool calls → grounded final.
- No fabricated prices/dates: every figure comes from the cited records, the audits'
  ground truth, or (ST-2's search output) a live read-only helper capture taken during
  this build.
- Rendering trims (uniform, disclosed): terminal tool contents are rendered as the inner
  `output` string (envelope dropped, prior-dataset style); Composio contents are rendered
  as the parsed result JSON with the `<untrusted_tool_result>` harness wrapper dropped;
  SEARCH_TOOLS results are excerpted to their plan/slug fields; calendar event items are
  trimmed to core fields (id, summary, start, end, location, status, hangoutLink); long
  search/page outputs are excerpted to the decision-relevant verbatim lines/windows with
  header totals preserved. All retained text is byte-identical to the records.

## Token counting

Method: tiktoken `cl100k_base` over the JSON-serialized `{"messages": …}` line (the same
proxy applied to prior datasets measures their p90 at ≈2,243, so this proxy is
conservative relative to the seq-2048 recipe's historical inputs). **All 14 examples
measure ≤ 2,048** (max 1,972; per-example counts in the table above).

## Format checks run (all passed, 30/30)

- JSONL parses line-by-line; every line is exactly `{"messages": [...]}`.
- Tool-call ids match their tool turns; arguments are dicts; every example ends with an
  assistant final.
- Zero `"exec"` tool names (name-field check + grep for `"name": "exec"`); tool names
  limited to `terminal` + the two Composio meta tools.
- End-to-end spot-checks against source records (3, programmatic): **PH-3** — shim RESULT,
  getitem output and final byte-identical to `local-b6a425e`; **CA-2** — MULTI_EXECUTE
  arguments and final byte-identical to `local-5680a3a`, recorded Sunday Service item/id
  present, route is EVENTS_LIST with no FIND_EVENT call; **SC-1** — final byte-identical
  to `local-272623bf`, every rendered result line exists verbatim in the recorded outputs,
  MZ-75E500 header and all decisive batch lines present.
- Grounding assertions per set: PH-1 price in evidence; CA-1 result contains the verified
  Thanksgiving instance (id `m1172n0142t6kvpbuqj4bderr0_20261128T210000Z`, 16:00–19:30
  -05:00) and its final claims nothing outside the window; ST-3 excerpt contains both
  answers; SP-1 spec excerpt contains `1376+5764+11529+11529` and the final states the sum;
  SP-2 excerpt contains all per-band figures; ST-2's zero-result string matches the live
  capture byte-for-byte.
- Dedupe scan (Jaccard over user + call fingerprints): closest pair SC-1/SC-2 at 0.57 —
  related by design (same source record; SC-2 is the corrected-coverage variant), no pair
  ≥ 0.85.

## Known gaps

1. **No real EVENTS_LIST-first TS8 trajectory exists** in any recorded session — TS8 took
   the FIND_EVENT route in all five T7 runs. CA-1/CA-3 are therefore synthetic-grounded
   (call shapes copied from the real TS5 record; every rendered event, time and id from
   records or coordinator-verified GT). CA-2 (real TS5) is the only fully real
   both-accounts listing example.
2. Calendar synthetic results render only the verified, decision-relevant events; a
   production 14-day listing contains additional unrelated events, elided here. The
   synthetic finals claim only what GT verified: the Thanksgiving Edition is the soonest
   and only <surname> Gang Dinner in Nov 28 – Dec 12 across both accounts.
3. The recorded shim RESULT text names the pre-alignment browser-vm helper paths
   (`ebay_search.py`, `ebay_getitem_batch.py`); reproduced verbatim as recorded in
   PH-3/PH-4. (The live shim was later reworded to name the server-1050 thin CLIs.)
4. `skill_view` turns are omitted from PH-2, SC-1 and ST-1's source trajectories — the
   recorded result is 28,380 chars and cannot fit the token cap. The audits note sessions
   that viewed ebay-mouse-buy stayed phantom-free, so this dataset under-trains the
   skill-first habit; in production that behavior is carried by SOUL rule 4.
5. PH-3/PH-4 are curated compressions: recorded dead-end steps between the shim RESULT
   and the successful re-issue (`ebay_getitem_batch.py --help` → 127, `ls` discovery,
   `ebay-getitem --help` → INVALID) were omitted. The phantom call, shim RESULT,
   successful helper call and final are byte-identical to the records.
6. SC-1 omits the recorded second keyword search (a breadth-confirmation step whose
   candidates duplicated the first search) for the token cap; every figure in its final
   remains grounded in a rendered batch result.
7. Set sizes are small (2–4 per set): this is a capability patch set built from one day's
   recorded failures, intended to be mixed with a broader replay set at training time,
   not a standalone corpus. No training run was performed; the live bot is untouched.

## Mixing note (added 2026-11-28, with replay-v1)

The replay companion set this patch set was built to mix with now exists:
`~/workspace/training-data/replay-v1/` — 25 examples from the bot's successful
recorded work (full purchase chain, checkout-to-review, T5 adds, browsing-loop
trajectories, Gmail write/query mastery, calendar, ha-play, HA query), validated
with the same 30-check battery (30/30, all ≤ 2,048 tokens, cross-set dedupe max
0.74 — RP-TS5 vs this set's CA-2, same task from a different run).

**Recommended mix at training time (a recommendation, not a decision):**
patch : replay = **14 : 25 as-is (≈ 1 : 1.8; the patch is ~36% of the mix)**.
If the trainer supports per-example weighting or epoch multipliers, weighting
the patch ×2 (28 : 25 effective) is the recommended ceiling — do not go beyond
it without an eval reason.

Why: the patch examples are few and pointed — four failure modes, several
sharing near-identical contexts (the TS6/TS7 shapes recur; SC-1/SC-2 are the
same record at 0.57 similarity). Their job is to move specific behaviors. The
replay set's job is the opposite: anchor the broad distribution of flows that
already work, so the fine-tune does not trade today's fixes for regressions in
the purchase chain, the Gmail write ops, or the browsing loop (catastrophic
forgetting is the known failure mode of small pointed patch sets trained
alone). Below ~1:1.8 the patch risks being diluted to homeopathic levels
across a full epoch; above ×2 the repeated patch contexts risk being memorized
as contexts rather than learned as behaviors, and the replay share falls under
half the mix. After any training run, eval on BOTH the T7 suite (patch
behaviors) and a held-out slice of replay tasks (forgetting check) before
deploying — the deploy gate in this manifest is unchanged.
