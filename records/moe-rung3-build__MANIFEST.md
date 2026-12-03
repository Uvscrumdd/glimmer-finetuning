# Rung-3 corpus — MoE persistence track (built Dec 2, 2026)

**File:** `dataset.jsonl` — **234 examples** (pre-filter), 1,263,899 bytes,
MD5 `b0cdc313437fbd421a944b44d77568f3`. Builder: `build_rung3.py` (rerunnable).
Format: `{"messages": [...]}` OpenAI Messages, canonical v5/lane2 system prompt on
every row, `terminal` tool naming throughout (zero `exec` tool names; census:
terminal 532, COMPOSIO_MULTI_EXECUTE 114, COMPOSIO_SEARCH_TOOLS 57, skill_view 21,
execute_code 13, skills_list 12, others ≤10).

**Scale vs rung 2:** rung 2 trained on 83 post-filter examples (154 pre-filter).
This pool is 234 pre-filter; 186/234 sit at or under the 2040-token cap by a
chars/3.4 proxy (the real Qwen3-tokenizer filter runs at training time, Phase C),
projecting roughly 180–195 trained examples — ≈2.2× rung 2's trained set.

## Composition
| Slice | n | Source |
|---|---|---|
| bank_lane2 | 99 | lane2-corpus (live v2 successes) after hygiene drops |
| bank_v8 | 36 | v8-mix dataset |
| bank_v3 | 30 | v3-mix unique rows |
| bank_v7 | 14 | v7-mix unique rows (48 trained + filter-drops, deduped) |
| bank_ext | 11 | rung-2 extensions EXT-01…11 |
| bank_v4/v5/v6/cap1 | 5 | older mixes' unique rows (most deduped away) |
| hb_loopbreak | 21 | NEW hand-built: 2 identical results → visible strategy change |
| hb_commit | 10 | NEW hand-built: commitment / anti-denial positives |
| hb_namedisc | 8 | NEW hand-built: verbatim tool-name discipline |

**Extra mining yielded 0:** the 50 live-store turns lane2 did not keep were all
re-tested against lane2's own quality filters (single-turn rendering); every one
failed (no clean final 13, no tool calls 17, failure admission 10, decontamination 4,
ungrounded 1, RP prompt 5). The bar was not lowered to manufacture scale.

## Hygiene rules (all enforced in the builder, asserted at write time)
- **Decontamination:** any banked/mined row containing the dead helper name
  `ebay_getitem_batch` anywhere was dropped — 80 rows across sources (lane2 30,
  v3 9, v4 10, v5 10, v6 10, cap1 6, v7 5). The v8 audit found this name steering
  models from inside banked trajectories and tool-output text; rung 3 does not
  carry it. The string survives in exactly **1** pool row — the designed
  ND-RECOVER-2, where it appears only inside the model's failed call and its 127
  result, as the correction's teaching point (never in a successful call or answer).
  Banked/mined rows were additionally asserted free of the hyphenated deformation
  `ebay-add-to-cart.sh` in any tool call.
- **RP holdout overlap: ZERO** (asserted). 9 banked rows with RP-verbatim prompts
  were dropped (v7 1, v5 3, v6 5).
- **T7 prompts:** 61 final-pool rows carry T7-verbatim user prompts, all inherited
  from genuine live-session trajectories via the banked mixes — the standing house
  rule (lane2 MANIFEST: holdout-prompt exclusion was the only prompt filter ever
  applied; eval-battery sessions were never harvested), identical to rung 2's
  disclosed position. **Hand-built rows use NO frozen prompt verbatim** (RP or T7;
  asserted — one initial CD row reproduced RP-DP1's text from memory and was
  reworded before the build passed).
- No `--allow-bedroom` anywhere (asserted). Every row ends in a non-empty
  assistant answer; every row's system message is the canonical prompt.

## Hand-built slices (the rung-3 point)
- **Loop-break (21)** — five shapes, each showing call → identical result → SAME
  call → identical result → an assistant note naming the repetition → a DIFFERENT
  call → completion: find-loops (×5: wrong root, narrow pattern, name-vs-content,
  fs-wide noise, keys file), skills_list category cycling (×4: → cal-all, ha-play,
  mail-find ×2), execute_code monoliths (×3: tilde-expansion ×2, KeyError — broken
  into discrete terminal steps), page refetch (×4: answer-from-hand, searx pivot,
  extract-from-fetched-copy, cart-wall → ebay-cart), Gmail arg-thrash (×3: →
  mail-find ×2, primary-only calendar → cal-all).
- **Commitment/anti-denial (10)** — dated-set enumeration committing to the newest
  WITH its timestamp (UPS, Chase, PSEG incl. amount), the asked-for-older-match
  case (Amazon order confirmation vs the newer delivery decoy), proceed-don't-deny
  after SEARCH_TOOLS (calendar, speaker state, manager email, cart), and the two
  canonical recoveries (verbose block → verbose:false; account error → named
  account) ending in committed answers.
- **Name discipline (8)** — verbatim first reaches (ebay-getitem on a pasted /itm/
  URL, ebay-cart, ha-state, mail-find), two 127-recoveries (hyphenated wrapper;
  invented batch helper → `ls` → canonical name), two stops (DEAD item reported
  with no sibling invention; complete first output answered with no `-full` reach).
- **Protect:** TS3/TS6-pattern strengths ride in the banked mass (lane2/v7/v8 rows);
  no separate protect slice was needed.

Hand-built tool outputs are rendered in the exact recorded shapes of the live
helpers (search-full scan lines, getitem one-liners, wrapper RESULT, ebay-cart /
mail-find / cal-all / ha-state JSON envelopes captured in the banked mixes); values
on the new surfaces are constructed — the same disclosure convention as the rung-2
EXT rows.

## Status
Phase B deliverable for the MoE persistence track. Training (Phase C) is gated on
the guarded re-gate (Phase A) per the track brief — see
`~/workspace/training-data/moe-persistence-2026-12-02.md`.
