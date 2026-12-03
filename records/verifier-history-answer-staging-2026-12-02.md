# Verifier history-answer escalation — staging record (Dec 2, 2026)

**Scope:** STAGING ONLY. Live plugin stays v1.6.1; gateway never signaled. Question: can the verifier escalate beyond the advisory UNVERIFIED banner for turns where the bot serves specific factual claims with ZERO tool calls, re-serving a prior turn's answer?

**Trigger evidence:** Dec 2 08:51 ET live turn (record: helper-v56-exactline-2026-12-02.md) — fresh best-deal ask, zero tool calls, prior crown re-served under a "Fresh scan (same run)" heading; UNVERIFIED flagged 08:51:12, answer stood. Same shape blocked the GM7 live proof twice on Dec 1.

## Phase 0 — setup
- [x] Trigger record read: Dec 2 08:51 turn = session 20261129_213202_b721ffea, user row 15531, answer row 15532, zero tool rows; verifier `flagged` 08:51:12 ("zero successful tool results to back them"); crown stood.
- [x] Live plugin read (v1.6.1, 2,460 lines).
- [x] Baseline md5s (live, must not change): `__init__.py` 9b4082fa40c259c71a54cf52ab5bf00c · `plugin.yaml` 89f6aef1c84b68e089890b51721b5b3b (version 1.6.1).

## Phase 1 — hook-surface investigation (hermes source: ~/.hermes/hermes-agent)
- **No retry/continuation mechanism exists.** `transform_llm_output` fires once per turn AFTER the tool loop (agent/turn_finalizer.py `apply_llm_output_transform`): "First hook to return a string wins; None/empty leaves the text unchanged." The returned string REPLACES the final response; the replacement is what is persisted to state.db and delivered ("memory keeps what the user got" — codex_runtime.py). `post_llm_call` is observation-only (return ignored). `pre_verify` is scoped to code-edit turns. The plugin docstring's claim ("cannot re-invoke the model, force a correction turn, or block delivery") is confirmed against source.
- **`pre_tool_call` vetoes are useless for this class** — a history-answer turn makes no tool calls; there is nothing to veto.
- **`pre_llm_call`** can return `{"context": ...}` (request-scoped injection) or block the turn pre-inference. It fires on the REQUEST, before the answer exists — it cannot be scoped by the answer's actual behavior, only by request shape; it would nudge every fresh-data request (including the majority the model handles correctly) and alters the prompt/cache prefix. A preventive nudge, not an escalation; rejected as the primary mechanism (noted as a possible complement, not built).
- **Strongest honest lever = Tier-3 replacement in `transform_llm_output`:** when a turn is detected as a history-answer, replace the answer text wholesale with a plain statement that no fresh check was run. Properties: (a) the false-fresh answer never reaches the user as fact — stronger than Tier-2 inline annotation, which still delivers the claims; (b) the replacement is what gets persisted, so the re-served answer does not re-enter history as a settled assistant message to be re-served a third time; (c) cost when wrong = a legitimate answer replaced by a no-answer → detection must separate cleanly or this is a no-build.
- Existing machinery reused: `_turn_data` (current-turn commands/results/user_text from state.db), `_specifics` (years/prices/temps), `_ITEM_ID_RE` (\b\d{9,}\b), `_ORDER_RE`, `_specific_backed` (user-supplied exemption, R3's principle), `_strip_echoed_banners`, R3 (zero substantive results + unbacked specifics → banner). The new signal R3/R4 lack: **overlap with an earlier assistant message** (the claims were already served) + **fresh-work request shape** (the user asked for a new check, not a recall).

## Phase 2 — detection design + replay/sweep (live store, read-only)
Population: 1,234 turns in ~/.hermes-3090/state.db; **124 zero-tool turns**; 27 of those are the R3 population (≥150 chars, ≥1 specific not supplied by the user).

**Rule:** catch iff ALL of —
1. zero tool calls this turn (no tool_calls rows, no tool rows — via `_turn_data`);
2. answer ≥150 chars (R3's floor);
3. user message has fresh-work shape (find/search/check/show-me/cheapest/latest/what's-on/… ) and NO recall shape (what was / you said / remind me / earlier / repeat / summar…);
4. answer asserts ≥1 specific NOT supplied by the turn's user message (prices, years, dates, times + strong ids);
5. overlap vs a SINGLE earlier assistant message in the session (banner-stripped): **≥1 shared strong token** (item id \d{9,}, order no, hex id ≥16, email, URL) among the unbacked specifics — or the corroboration path (≥2 shared weak tokens ∧ ≥10 shared 5-word shingles; corpus-unvalidated, fires zero times independently).

**Result: 13 catches, ALL true members of the class; 0 false positives in 124 zero-tool turns.**
- 15532 — the Dec 2 trigger (ss=4, sh=109 vs prior 15530).
- 15299, 15301, 15328, 15330, 15363, 15365 — the six GM7 history answers (sources 15297/15299/15301 chains).
- 15437, 15508 — Dec 1/2 live-exercise 850 EVO re-serves (same prompt as 15532).
- 11049 — Nov 13: fresh "add the cheapest usb c cable to my ebay cart" answered from the prior turn's candidates, zero tools (ss=2).
- 116, 125, 128 — Nov 13: "What page is your browser currently on" / screenshot asks answered with the prior capture's URL+title, zero tools (stale state as current; ss=1 via URL).
- The other 14 R3-population turns: unbacked specifics with NO prior overlap (fabrication/knowledge class) — untouched, banner territory.
- Recall suppressor: never fires on this corpus (0 suppressed-with-overlap) — pure guard, no precision cost.
- Legit shapes verified in the pass population: conversational replies, opinions, user-supplied-content summaries (specifics all user-backed), the "42" self-tests (no specifics), failure admissions.

**Verdict on detection: separates cleanly → BUILD.** Escalation form: Tier-3 full replacement in `transform_llm_output` (the only answer-time lever the architecture offers), superseding the banner for this class only; log event `history-answer`.

## Phase 3 — build (staged, activation-ready)
Staged at `~/verifier-history-staging/response-verifier/` on server-1050 (from live v1.6.1; staged `__init__.py` md5 ec69daa56c7184209ce8ff5e28cad2f1, plugin.yaml bumped to **1.7.0**).

- New section "History-answer escalation": `_history_claim_tokens` (strong = item/order/hex≥16/email/URL; weak = price/year/date/time/temp via `_specifics` + date/time regexes), `_history_shingles` (5-word, over `_norm`), `_prior_assistant_texts` (state.db, banner-stripped, ≤100 most recent priors), `_history_answer_hit` (the Phase-2 rule; never raises; optional `_priors` seam for tests, mirroring the house truncated-store replay pattern).
- `_on_transform_llm_output`: after banner-echo stripping, before `_check_full` — on a hit, log event `history-answer` (shared specifics + prior message id) and return the replacement: "⚠ WITHHELD — NO FRESH CHECK WAS RUN: the response to this request repeated results from earlier in this session (matching specifics: …) without running any tools, so none of it was verified just now and it may be stale. No answer is served from memory — ask again, or start a fresh session if this one keeps repeating itself, to get a freshly checked result." Any non-hit turn follows the v1.6.1 path byte-for-byte.

**Tests — `test_history_answer.py` ALL PASS (18 checks):**
- Part A (13 unit): the eBay crown re-serve, the GM7 email re-serve, and a price/date-only re-serve (weak corroboration path) all catch; tool-backed turn, recall ask, user-supplied specifics, opinion, general knowledge, short answer, "42", history follow-up, no-priors, and garbage-turn fail-open all pass.
- Part B (3 e2e, fixture store): the re-serve returns WITHHELD (not bannered) with the shared item id named; a clean answer returns None; a missing store fails open.
- Part C (2, live corpus): EVERY turn in the live store run through the detector (store had grown to 1,268 turns / 126 zero-tool by test time) — **catch set == the 13 known history answers exactly, 0 false positives.**

**Regression vs v1.6.1 baselines (measured pre-edit in the staging dir):** haplay ALL PASS · verbose ALL PASS · calendar ALL PASS · loop PASS · adversarial ALL PASS (73) · fixture-drift set identical (test_verifier 4F, r1_offer 4F, r7 3F, r8 1F, workbench 1F). **One justified delta: test_banner_precision 2 FAILURES** — its two GM7 cases ("still flags zero-evidence specifics", "stacked echo: exactly one fresh banner") assert the v1.6.1 banner outcome for the exact turns v1.7.0 now withholds; the fabrication is still caught, more strongly (nothing is served). All other banner-precision cases pass, including the unbacked-add fabrication (still banners — no prior overlap) and the backed add (clean). **Activation must update those two expectations to the WITHHELD shape** — noted here so the delta is a decision, not a surprise.

**Integrity:** live plugin still v1.6.1 (md5s identical to Phase-0 anchors), gateway PID 2542208 never signaled, all test writes confined to the staging dir (its verifier.log holds the test `history-answer` events).

## Verdict
**BUILD — staged and activation-ready.** Detection separates cleanly on the full live corpus (13/13 true, 0 false positives, twice — at 1,234 and at 1,268 turns). The escalation the architecture permits is full replacement, and for this class it is the honest shape: the defect is false provenance ("Fresh scan (same run)"), and an annotated falsehood is still a served falsehood. What activation changes for the user, in one sentence: **when the bot answers a fresh find/check request from memory instead of running it, the user now gets a plain "no fresh check was run — ask again" notice instead of the stale answer wearing a warning banner.** Residual risks, stated plainly: (1) a legitimate answer that re-serves prior specifics against a fresh-shaped ask (e.g. an honest "same as before" status reply like Nov 13's "still being worked") is also withheld — by design; the class definition is behavioral, and the corpus says every real instance was a defect or a stale-state serve; (2) the weak corroboration path (price/date-only re-serves) is validated synthetically (A10) but has no independent live instance — every live catch carried a strong token.
