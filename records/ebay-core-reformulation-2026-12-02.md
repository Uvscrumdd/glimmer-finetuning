# ebay-mouse-buy core: model-number reformulation rule promotion (Dec 2, 2026)

Task: promote the model/part-number query-reformulation rule from references/search-and-verify.md into the CORE SKILL.md at full operative strength, sync to live + 11 eval homes, prove via self-test route.

Evidence: live regression Dec 2 Ex 2 (PARTIAL — name-set crown $49.95; MZ-75E500 winner 198800701176 @ $47.99 never queried); TS4 root cause Dec 1 (keyword/title mismatch mechanism).

## Phase log
- [x] Phase 0: record created; evidence docs read
- [x] Phase 1: core step 1 read; reference rule = reformulation/broadening para in search-and-verify.md (item (3): "add the model / part number when the product has one — the cheapest 850 EVO hid under MZ-75E500")
- [x] Phase 2: addition drafted — one step-1 bullet, 678 chars
- [x] Phase 3: live core edited; diff vs pre-edit = ONLY version 2.6.0→2.6.1 (frontmatter + split banner) + the one new bullet. New core 17,997 chars / 18,173 bytes
- [x] Phase 4: backups SKILL.md.bak-pre-reformulation-20261202 in all 12 homes; sync complete — ONE unique md5 across all 12 homes: **71db4c0177d289ea92b7382c1bb3d371** (pre-sync all 12 were 54ebb28b…)
- [x] Phase 5: self-test proof — (a) PROVEN inline; (b) NOT exercised by the live bot (see below); cart == [168471287902] ✓

## Phase 5 — proof detail (live self-test route, session 20261129_213202_b721ffea)

Ground truth re-derived before posting (Dec 2 ~07:40 ET, helper v5.4): MZ-75E500 set BEST VERIFIED = 198800701176 @ $47.99 (still the crown for true 500GB); name set's $35.00 full-scan line is again the 250GB 394590000888.

- **Post 1** (msg <discord-id>, Ex-2 prompt verbatim): the bot answered from session history with ZERO tool calls (row 15437 — it reproduced the morning's $49.95 answer; the verifier banner itself flags "zero successful tool results"). No search, no skill_view — the repeated prompt is history-contaminated on this persistent surface.
- **Post 2** (msg <discord-id>, "load the skill fresh, brand-new search, prices have moved"): the bot ran ONE search (`Samsung 850 EVO 500GB 2.5`, rows 15510–15511) and answered (row 15512) crowning 366843788024 @ $49.95, generic $47.55 correctly flagged. **It did NOT skill_view despite being told to load the skill fresh, and it never issued the MZ-75E500 query.** The new core rule never entered this turn's context — on the live surface the bot works this familiar task without opening the core at all.
- **Post 3** (msg <discord-id>, direct question about the rule): skill_view fired (row 15514) → **result 20,239 chars, NO persisted-output marker** (row 15515; 51% of the 39,321 cap), new bullet present in the returned text; the bot quoted the bullet **verbatim, in full** (row 15516) and identified it as a step-1 hard rule. **(a) PROVEN.**

**Verdict on (b), stated plainly:** the promotion is correct and complete as text — the core now carries the rule at full operative strength, returns inline, and governs any session that views the core (fresh eval sessions do: both Dec-1 TS4 proof attempts skill_view'd the core at task start). But on the LIVE persistent session the bot does not open the core for this familiar task shape, so the rule did not fire and the MZ winner was missed again. Per the dispatch framing: a rule the model doesn't load can't be fixed with more text — if this must fire live, it needs enforcement at the point of action (e.g. a verifier/helper-level nudge), not another wording pass. The helper already surfaces the winner whenever the MZ query IS run; the gap is purely query choice on a surface that skips the skill load.

**Integrity:** zero wrapper/cart calls in all three turns; final cart read (ebay_read, port 9223): item_ids exactly ["168471287902"], $409.99. Gateway never touched or signaled by this task (its PID changed during the window only because the parent's separate verifier v1.6.1 activation restarted it — 2504073 → 2542208, running).

## The core addition (verbatim, step 1, immediately after the "Broadening is mandatory" bullet)

> - **Model-number query is mandatory on best-deal tasks:** if the product has a known model / part number, your second search MUST be that number on its own (e.g. `MZ-75E500` for the Samsung 850 EVO 500GB) — sellers title by the number, not the marketing name, so name searches structurally miss those listings. (Dec 2: the cheapest verified 850 EVO, item 198800701176 @ $47.99 all-in, appears ONLY under `MZ-75E500`; a name-only search crowned $49.95 instead.) If you don't know the number, take it from a title in your first search's results. Merge both searches' candidates before the GetItem batch — never rank a cheapest claim from the name set alone when a model number exists.
