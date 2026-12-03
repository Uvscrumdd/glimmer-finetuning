# ebay-mouse-buy split — Dec 1, 2026 (executed ~19:23–19:40 ET)

**Why:** per `live-skillview-check-2026-12-01.md`, any tool result over 39,321 chars spills to a file with only a 1,500-char preview. ebay-mouse-buy's SKILL.md had grown to 47,098 chars, so every `skill_view` since Nov 29, 2026 spilled — the live bot was working from a preview plus an unreliable read-back dance (2 of 10 spilled sessions never recovered the text at all).

**What:** the skill is now a slim core + on-demand references, reorganized, not rewritten. Every section of the original is accounted for below; no rule was dropped. The core carries the route map, the invariants at operative strength, the wrapper contract, and steps 1–5 (steps 3–5 and the wrapper/checkout-rule paragraphs are byte-verbatim from the original — verified programmatically, 10/10 blocks identical). References carry the full original wording of everything the core summarizes.

## Files (live home + all 11 eval homes, byte-identical)

| File | Chars | md5 |
|---|---|---|
| SKILL.md (core) | 17,314 | 54ebb28bb02cdb6b958f6124a0356871 |
| references/search-and-verify.md | 13,464 (file bytes) | fe9139f338a0c2a1dd29e6d2e28cad63 |
| references/amendments.md | 10,341 | 30c87ebf1d5fad57d9dfcc552233c3d2 |
| references/checkout.md | 9,789 | 733b75b79ccce1e8d3b5ebd3f33cd93e |
| references/hard-rules.md | 7,916 | 53070a1f49ffed6c6d07932fb5fc2891 |
| references/selection-and-cart.md | 2,740 | 7128184eb53a26111eddd0a9055ef037 |
| references/pay-ebay-block.md | 1,085 (pre-existing, unchanged) | 731af3cb71888163e2b66b5806653096 |

Sync: live home (`~/.hermes-3090`) + lane0eval, m1eval, m2eval, m3eval, qwen4eval, qweneval, v2base, v3eval, v4eval, v5eval, v6eval — per-file md5 census shows exactly 1 unique hash per file across all 12 homes. Each home first backed up its own pre-split SKILL.md in place as `SKILL.md.bak-pre-split-20261201`. Full pre-split copy of the live skill dir: `~/workspace/training-data/ebay-mouse-buy-pre-split-20261201/` (SKILL.md md5 05fb66931f720cb601d942298905a7c8, 47,098 chars). Build tree kept at `~/workspace/training-data/ebay-mouse-buy-split-build/`.

**Core size disclosure:** the core landed at 17,314 chars — above the 12–15k target band, far under the 30k ceiling. The floor is set by content that could not be summarized without weakening it: the frontmatter contract (1,226), steps 3–5 + wrapper paragraphs verbatim (~4,100), and the step-1 budget / verification-order rules plus the 21 hard-rule short forms at full operative strength (every clause kept — e.g. the refusal bullet keeps the ban on reading guard/log files to argue with a refusal, the failure mode v5's EB4 session exhibited). The delivered skill_view result is 19,555 chars = 49.7% of the 39,321 spill cap; the largest reference result is 13,577 chars. Core + largest reference + a capped 16k vm-browse dump ≈ 51k, well inside the 78,643-char per-turn budget. The amendment *headlines* section was the one planned core element cut to make room: every amendment's operative rule is carried in the core's rules (checked amendment by amendment), and the full ledger is `references/amendments.md`, pointed to from the core's layout block.

**Frontmatter:** name and description byte-identical; the only change is `version: 2.5.12 → 2.6.0`, following the skill's own amendment convention. Invocation contract unchanged (`skill_view(name="ebay-mouse-buy")`; references via `file_path="references/<file>"`).

## Section accounting (original line numbers → destination)

| Original section | Destination |
|---|---|
| Frontmatter (1–13) | Core, verbatim except version bump |
| Title (14) | Core, verbatim |
| Amendment ledger (16–182) | references/amendments.md, verbatim; operative rules carried in core |
| Wrapper intro + command + defaults (184–189) | Core, verbatim |
| Step 1 header + helper commands (192–196) | Core, verbatim |
| Price-cap rule (198) | Core summary + full text in search-and-verify.md |
| Search budget (200) | Core summary (all clauses) + full text in search-and-verify.md |
| Verify-everything (202) | Core summary + full text in search-and-verify.md |
| Verification order (204–207) | Core summary (all clauses) + full text in search-and-verify.md |
| Reformulation rules (209) | search-and-verify.md (with fold-in (f), below) |
| Title-variant broadening (211) | search-and-verify.md; core carries the mandatory-broadening pointer |
| Stale results / bare-numeric ids (213) | Core summary + full text in search-and-verify.md |
| Only-helpers / no `e-bay` (215) | Core summary + full text in search-and-verify.md |
| Pitfalls (217–223) | search-and-verify.md, verbatim; core carries the before-the-wrapper summary |
| Step 2 cheapest definition (227) | Core, verbatim |
| No-exact-match off-ramp (229) | Core summary + full text in selection-and-cart.md |
| Accessory-ambiguous near-matches (231) | Core pointer + full text in selection-and-cart.md |
| Step 3 cart check (233–240) | Core, verbatim |
| Step 3 ebay_read fallback (242) | Core pointer + full text in selection-and-cart.md |
| Step 4 add (244–248) | Core, verbatim |
| Step 5 verify/report, two outcomes (250–258) | Core, verbatim |
| Checkout section (260–275) | Core: the rule verbatim + gate summary + mandatory-load pointer; full text verbatim in checkout.md |
| Hard rules incl. Research-only (277–299) | Core: 21-bullet short form, every rule present; full text verbatim in hard-rules.md |
| references/pay-ebay-block.md (pre-existing) | Unchanged; pointed to from core + checkout.md |
| scripts/ebay_read.py.stale-v1-20261117 | Untouched (not skill content) |

**Dropped: nothing.**

## Eval-only fold-ins (found during the pre-sync census — would have been lost by a live-only split)

The eval homes had drifted from live and carried four rules the live file lacked. All four are folded into the split and are now in every home:

1. **Search output truncation** paragraph (lane0eval + m1/m2/m3/v5/v6eval) → search-and-verify.md, after the price-cap rule.
2. Reformulation rule **(f) "free shipping"** (lane0eval only) → merged into the reformulation paragraph in search-and-verify.md.
3. Hard-rule bullet **"eBay search results pages are blocked by eBay WAF even via vm-browse"** (lane0eval only) → appended to hard-rules.md (noted in that file's header).
4. Pitfall **"Verify the product type matches the request before ranking"** (v2base only) → pitfalls list in search-and-verify.md.

The qweneval/qwen4eval/v3eval variant was simply v2.5.10 (older, superseded wording) — no unique rules. Process note, echoing the GM7 lesson: the eval homes' drift is exactly why the split was built from a census, not from the live file alone.

## Live proof (Discord self-test route, session 20261129_213202_b721ffea, live state.db)

All three turns posted by the main bot into the voice-General chat (<discord-id>), answered by the live gateway (model glimmer-ebay-v2).

1. **Core view in full.** Post <discord-id> asked for the add command + the two turn endings from the loaded core. Session rows: skill_view result **19,555 chars, no `<persisted-output>` marker**, containing the end of the file ("Slow and gentle" hard-rule line present; envelope tail intact) — rows 15304 (in-flight) and 15333 (post-replay restoral; same size). Answer (row 15334) quoted the wrapper command and outcomes (A)/(B) correctly from the core.
2. **Reference load.** Post <discord-id> instructed a load of `references/search-and-verify.md`. Row 15336: `skill_view` called with `file_path="references/search-and-verify.md"`; row 15337: result **13,577 chars, no spill marker**, containing the discipline-guard and rotation pitfalls verbatim. Answer (row 15338) stated both correctly: guard refuses item switches in-turn with a `waf cooldown` / `do not switch items` refusal; rotation = cheapest verified candidate NOT attempted in the last 3 hours, checked via `tail -20 ~/training/wrapper-runs.log`.
3. **Read-only cart exercise.** Post <discord-id> instructed step 3 exactly, read-only. Rows 15340–15343: the bot ran `~/bin/vm-browse "https://cart.ebay.com"` then `ebay_read.py --port 9223 --action cart` — the step-3 procedure as written in the slim core. Answer (row 15344): active cart = **168471287902, ASUS ROG Rapture GT-BE98 Pro, $409.99, qty 1**, Saved-for-later (34) correctly separated with examples from the page render. Independent ground truth (my own ebay_read run minutes later): identical — item_ids [168471287902], subtotal $409.99, cart_verified true. **Cart untouched: no adds, no removals.**

**Gateway:** no restart performed or needed (skills load per view). PID was 2450517 at task start and 2470967 from the pre-proof check onward, unchanged through sync and all proofs — the one change in between was a concurrent deploy outside this task (the evening's verifier work), not this split.

**Verifier observation (not a split defect):** the response-verifier prepended an UNVERIFIED banner to all three proof answers, flagging claims that are in fact backed by the turns' own tool results (a verbatim skill quote read as an "add claim"; a cart answer read as having "no tool output" despite the vm-browse + ebay_read results in the same turn). All three answers verified correct against independent ground truth. The flagger's evidence model appears not to credit skill_view/terminal results on knowledge and read turns in this persistent session — worth a look under the verifier-precision heading.
