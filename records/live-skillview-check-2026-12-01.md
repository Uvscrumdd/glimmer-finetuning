# Live-home skill_view check — Dec 1, 2026 (read-only)

**Question:** does the LIVE 3090 bot's skill_view deliver full skill text, or truncate/spill the way the eval homes did (MoE format diagnostic side-finding: a 49,582-char skill_view result spilled to a file with only a ~1,500-char preview)?

**Short answer:** The live home behaves exactly like the eval homes. There is one generic spill mechanism, its effective per-result cap in the live home is **39,321 chars**, and **ebay-mouse-buy crossed it on Nov 29, 2026** — every live view since then (10 of 10) delivered a 1,500-char preview plus a spill-file path instead of the procedure. Today's SKILL.md is 47,098 chars (~49.1k as a result), so a view today spills, guaranteed. No other live skill is over the cap.

---

## 1. The mechanism (hermes 0.22.7, read from ~/.hermes/hermes-agent)

- The `skill_view` tool itself (`tools/skills_tool.py`) returns the **full** SKILL.md inside a JSON envelope. No cap in the tool. (`tools/skill_linter.py` even warns: "SKILL.md is loaded whole by skill_view.")
- The cap is generic and downstream: `agent/tool_executor.py::_commit_tool_result` runs every tool result through `maybe_persist_tool_result` (`tools/tool_result_storage.py`) with a `BudgetConfig` (`tools/budget_config.py`) scaled to the agent's context window via `budget_for_context_window(agent.context_compressor.context_length)`:
  - **Per-result threshold = 15% of window chars** (4 chars/token), floored at 8,000, capped at 100,000. Context 131,072 → 78,643; **context 65,536 → 39,321**.
  - Over threshold → the model receives a `<persisted-output>` block: size notice, the spill file path (`~/.hermes-3090/cache/spillover/call_<id>.txt`), recovery instructions, and a **preview of the first 1,500 chars** (`DEFAULT_PREVIEW_SIZE_CHARS = 1_500` — the exact number from the eval finding).
  - To read the rest, the model must `read_file` the spill path with offset/limit. `read_file` is **pinned to threshold = ∞** (never spills) — but it pages by lines, and the spill file for a skill_view is one giant JSON line (see §3 for what that did in practice).
  - **Layer 3** (`enforce_turn_budget`): if one turn's tool results total over the turn budget (30% of window = 78,643 chars at the 65,536 scale), the largest results spill first regardless of the per-result cap.
  - **Dedup** (`tools/skills_tool_dedup.py`): a repeat view of an unchanged skill in the same task returns a short stub instead of the content (2 such results in the live store).
  - **Compression pruning**: in long sessions the context compressor later replaces stored skill_view bodies with a 138-char stub — `[SKILL_PRUNED: content lost in compression; reload with skill_view(name=...)]`. Observed 5× in the live store (4× ebay-mouse-buy at 14,515 / 24,001 / 28,380 / 28,898 chars, 1× browsing-loop). Even a view that lands in full is not durable across a long session.

### Which budget does the live home actually run? (empirical)

The live store shows a clean cliff across all tools, Nov 17–29 (15,279 messages):

- Largest inline non-pinned tool result: **38,981 chars** (terminal).
- Smallest spilled original: **39,490 chars** (terminal, Nov 17).
- Every result in the 39,322–78,643 band is spilled — except `read_file` results (41,209 and 47,994 inline), which are pinned exempt.

That is the signature of the **39,321-char (65,536-context) per-result threshold in force in the live home all along** — not the 78,643 the 131,072 auto-detect figure would imply, and identical to the eval homes. Consequences:

- There is no live/eval difference to fix. The eval candidates and the live bot face the same cap.
- The staged `context_length: 65536` config fix will **not** change the skill_view threshold when it activates — the budget already runs at that scale.

## 2. Live-store census ( ~/.hermes-3090/state.db, read-only; 100 skill_view results)

| Skill | Views | Result sizes | Delivered |
|---|---|---|---|
| ebay-mouse-buy | 73 | 17,262 → 38,544 inline, then 40,209–49,131 spilled | **Full until Nov 29; preview-only since** |
| vm-browser | 4 | 18,860–19,196 | Full, inline |
| home-assistant | 5 | 5,703–9,013 | Full, inline |
| google-workspace | 2 | 16,029 | Full, inline |
| hermes-agent | 1 | 18,170 | Full, inline |
| browsing-loop | 2 | 7,901 | Full, inline (pruned once later by compression) |
| opentable | 1 | 6,679 | Full, inline |
| ebay-price-find | 2 | 3,650 | Full, inline |
| ebay-price-research | 4 | 2,343 | Full, inline |
| gmail-composio | 0 | (10,045 chars on disk) | Never viewed in any stored live session; would arrive in full |
| composio-tools | 0 | (5,677 chars on disk) | Never viewed in any stored live session; would arrive in full |

The last skill_view in the live store is Nov 29, 21:34 UTC — Nov 30–Dec 1 live traffic contains no skill views.

### The ebay-mouse-buy spill day (Nov 29, 2026)

The skill was edited repeatedly that day; its skill_view result grew 38,544 → 40,209 → 42,306 → 42,418 → 42,735 → 49,131 chars. The first 10 views at ≤38,544 arrived in full. **All 10 views at ≥40,209 spilled** (5 Discord sessions, 5 local sessions, all served by glimmer-ebay-v2). What the model did with the preview + path:

- **Recovered fully (1):** session `20261129_202932` (Discord) — read the SKILL.md directly and got **47,994 chars inline**, essentially the whole procedure, then worked the task.
- **Recovered after fumbling (1):** session `20261129_113155` (Discord) — `read_file` on the spill file returned only **2,226 chars** (line-paging over a one-line JSON); a retry hit the dedup "unchanged" stub; a `cat` failed on a wrong path (`skills/ebay-mouse-buy/` — the real path is `skills/web/ebay-mouse-buy/`); finally `read_file` on the real SKILL.md returned **41,209 chars**. Four extra calls to get what skill_view used to deliver in one.
- **Partial/other recoveries (6):** sessions with 1–4 follow-up calls referencing the spill file (mixed spill-file reads and direct SKILL.md reads).
- **Never recovered (2):** sessions `20261129_194229` (Discord) and `local-30307f…` made **zero** read-back calls. In `20261129_194229` the model went straight from the 1,500-char preview into search calls — and mid-task reached for the phantom `~/bin/e-bay` command. It worked the whole task without the procedure it had "loaded."

## 3. Verdicts

1. **Has the live bot ever read ebay-mouse-buy in full in a live session?** Yes — many times, inline, up to Nov 29 morning (largest full delivery 38,544 chars), and twice more on Nov 29 via read_file recovery (41,209 and 47,994 chars). **But not via skill_view since Nov 29, and not at all today:** the file is now 47,098 chars → ~49.1k result → spills to a 1,500-char preview on every view. Whether the bot ends up knowing its own core procedure on any given task now depends on an unreliable recovery dance that failed outright in 2 of 10 spilled sessions.
2. **Which live skills exceed the inline threshold?** Only **ebay-mouse-buy** (~49,131 vs the 39,321 cap). On disk, the next largest are claude-code (35,175) and humanizer (34,463) → results ~36–37k: under the cap but within ~3k of it (not on the bot's critical path; no action). vm-browser (~19.2k result) and everything else are comfortably clear.
3. **The eval-home finding generalizes.** The MoE candidates' 49,582-char spill was not an eval artifact — it is the standard behavior of this harness at this window size, live home included.

## 4. Recommendation

**Split ebay-mouse-buy — as a correctness fix, not a context-budget nicety.** The diagnosis proposed the split to save prompt space; the evidence says the bot's core buying procedure currently arrives as a 1,500-char preview unless the model recovers it by hand. Sizing, from the measured cap:

- Hard ceiling: the SKILL.md that `skill_view` returns must produce a result **≤ 39,321 chars** — file ≲ 37k chars absolute, and that leaves zero headroom (the file crossed the line through ordinary edits).
- Working target: **slim core of ~12–15k chars** (route map, invariants, wrapper contract, swat discipline — the part every task needs) with the long tail (edge cases, recovery playbooks, worked examples) moved to `references/*.md`, loaded on demand via `skill_view(name, file_path=...)`. Each reference file is itself subject to the same 39,321 cap — keep each well under it (≤ ~25k).
- The split also pays on the second axis: with the window pinned at 65,536 tokens and a 78,643-char per-turn tool budget, a 49k skill view (when recovered via read_file) plus one vm-browse dump (~39k) already blows the turn budget and triggers Layer-3 spills of other results. A 12–15k core leaves the turn room to work.
- Do not rely on the read_file recovery path as the design: it is line-paged over a one-line JSON spill (the 2,226-char fumble), costs extra calls, and 2 of 10 sessions never attempted it.
- No config change substitutes for the split: the spill threshold is already at its 65,536-scale value, and raising it (e.g., via `tool_budget` overrides) would just move the cost into the 65,536-token window the context fix just pinned.

*Method note: implementation read from the on-disk hermes 0.22.7 source on server-1050; thresholds computed from `tools/budget_config.py` (CHARS_PER_TOKEN = 4) and independently confirmed by the inline/spilled cliff in the live store; session evidence from `~/.hermes-3090/state.db` opened read-only. No files changed, no gateway contact, no test messages.*
