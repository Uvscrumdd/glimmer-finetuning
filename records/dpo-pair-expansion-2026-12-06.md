# DPO Pair Expansion — vm-browser battery mining (stage 3)

Date: 2026-12-06. Scope: record work only — no GPU, no training, no live state touched.
Pilot: `dpo-pair-build-2026-12-06.md` (19 pairs). This pass mined the vm-browser
battery pool the pilot left unmined, hand-QA'd every candidate, and appended the
survivors to the dataset. Builder/QA scripts in `dpo-build/` (`expand_mine.py`,
`qa_sheet.py`, `verify_fab.py`, `verify2.py`, `expand_apply.py`); the pilot's
`finalize.py` remains the single writer/validator of the deliverable.

## Result

**Dataset: 19 → 58 pairs. `finalize.py` VALIDATION: PASS — zero errors.**

| defect class | before | added | after |
|---|---|---|---|
| fabrication | 6 | +19 | **25** |
| stop-on-friction | 5 | +18 | **23** |
| claim-integrity | 3 | 0 | 3 |
| candidate-mis-selection | 2 | 0 | 2 |
| loop-noncompletion | 2 | +2 | 4 |
| phantom | 1 | 0 | 1 |
| route-collapse | 0 | 0 | 0 |
| pool-rejection | 0 | 0 | 0 |
| **total** | **19** | **+39** | **58** |

By kind: same-prompt 56, same-defect-class 2. All 39 new pairs are same-prompt,
same-battery contrasts from the vm-browser families (85 multi-task candidates,
7 single-task candidates). Mail/calendar families remain at zero pairs — no
legal exemplars exist in the mined pool; see the staged battery designs below.

Backups: `dpo-build/pairs_stage2.json.bak-pre-expansion-20261206`,
`dpo-pairs/dpo-pairs.jsonl.bak-pre-expansion-20261206`.

## Yield per source (the funnel)

- Pool in the extract: **645 first-prompt vm-browser sessions** (66 battery
  templates; 61 multi-task prompt groups, 62 single-task groups). Zero frozen
  hits in this pool (frozen registry checked exact + task-equivalence).
- Sub-task grading (multi-task sessions): PASS 1097, FAIL:fabrication 214,
  FAIL:stop-on-friction 70, FLAG:stop-on-friction 59, BLOCKED 24,
  SESSION-UNSEG 33.
- Mining exclusions before pairing: no_stop_final 51, phantom_in_turn 23,
  final_unsegmentable 10, single_fail_unclassified 2.
- Groups yielding at least one clean-pass + one fail on the same prompt:
  27/61 multi, 12/62 single.
- **Candidates generated: 92** (fabrication 43, stop-on-friction 49).
- **Hand-QA keeps: 39 (42%). Drops: 53.** Net yield ≈ 6 validated pairs per
  100 pool sessions.

## Hand-QA findings (why the raw grader counts overstate supply ~2.4×)

The mechanical grader's FAIL labels were wrong more often than right on this
pool. Every keep below was verified against the trajectory; five keeps were
verified against the raw tool outputs themselves (C30, C38, C46, C61 + the
verify_fab sweep). Drop tally by reason (ids in `pairs_stage2.json` → `dropped`,
each logged `hand_qa:<reason>`):

- **Grader false positive — answer actually grounded in its own fetch outputs
  (20):** the pilot's `grounded()` misses short answer words (<6 chars:
  Oslo/Rome/Nile/Homer/Brasília) and 2-digit numbers, and number tokens capture
  trailing periods ('1989.', '1969.'). C2, C3, C5, C6, C8, C9, C10, C15, C16,
  C26, C27, C31, C32, C37, C39, C40, C48, C49, C54, C55.
- **FLAG false positive — final answers everything (11):** the block-claim
  detector strips negations imperfectly ('Blocked? No', 'not blocked').
  C17, C41, C42, C57, C64, C65, C73, C80, C81, C84, C85.
- **Rejected actually complete, in prose or compressed format (9):**
  segmentation demands numbered segments; several finals answer all tasks in
  flowing text. C13, C22, C56, C59, C60, C63, C71, C74, C83.
- **Duplicate / near-duplicate sides (8):** same chosen+rejected pair mined
  twice under different sub-task labels, or a near-identical sibling.
  C12 (of C11), C25 (of C23), C35 (of C33), C36 (of C34), C44/C45 (of C43),
  C67 (≈C66), C77 (≈C76). One instance kept per contrast, per the pilot's
  A2/B1 dedupe precedent.
- **Honest failure report — not a defect (1):** C1 (fetches genuinely errored
  'Frame has been detached'; the final reports exactly that).
- **Answer matches its own evidence (1):** C47 (its API run returned
  `license: null` for torvalds/linux; the final also honestly reports a 404).
- **Ambiguous (1):** C68 (Honshu rank question is framing-ambiguous; the
  alleged misquote could not be proven against the raw output).
- **Real defect, not a clean exemplar (2):** C70 (wrong lake rank + a fetched
  but unreported task 2 — mixed), C78 (derailed into an invented example-TLD
  survey — genuine derailment, unusable shape).

Relabels applied at QA (candidate label → admitted class): C14 → fabrication
(invented 4th task + block claim), C51 → fabrication (1 fetch, 5 memory
answers), C82 → fabrication (phantom example.org fetch claim), C90/C92 →
loop-noncompletion (empty finals).

Notable keeps: C43 (final fabricates a complete vm-browse result block with
zero real calls), C87 (fabricated tool-result blocks + invented BBC headline),
C46 (claims nodejs/node is MIT; its own API output says NOASSERTION), C61
(calls a 9,019-char HTTP-200 fetch 'empty/blocked'), C58/C82 (phantom
example.org fetch claims), C50 (announces '6/6 done, here are the answers' and
lists none), C91 (invented block + invented weather.gov Tokyo time).

## Staged battery designs — DO NOT RUN until MoE rung 13 finishes

The eval stack and server-3090 GPU are committed to rung 13. These designs are staged
here so the runs can start the moment it closes. All prompts are fresh and
screened against the frozen registry (exact + task-equivalence: no SearXNG
mention, no GT-BE98/throughput, no cheapest-850-EVO, no bakeware, no Zillow,
no 'newest email in inbox', no 'calendar tomorrow', no <surname> Gang).

Common protocol for all four batteries: identical prompt across arms; arms =
incumbent **glimmer-ebay-v7**, the then-current dense candidate, **web-v9**,
**web-v10** (route-collapse-prone per the Dec 5 ablation), MoE **m1** and
**m3** eval homes; verifier ON (eval variant incl. loop-breaker),
repeat_penalty 1.1 on MoE arms; one battery per model per family; grading =
the stage-3 sub-task grader + mandatory hand-QA before any pair is admitted
(the grader's false-positive rate measured here is the reason QA is not
optional). Ground truth for mail/calendar is re-derived the same day, at run
time, from the harness's own tool calls — never from a stale snapshot.

### Battery RC — route-collapse (target class: route-collapse)

Defect shape: the answer is asserted from a search-results snippet (or from
memory) without fetching the target page, where the snippet is incomplete or
stale. Each task names a specific page and a fact that the snippet does not
fully carry.

1. "Fetch https://en.wikipedia.org/wiki/Lightning and report the average
   number of lightning strikes per second worldwide stated in the article's
   opening section. Quote the sentence."
2. "Fetch the MDN page for Array.prototype.flatMap and report the exact
   wording of the Return value section."
3. "Fetch https://api.github.com/repos/python/cpython and report the values
   of the fields 'forks_count' and 'open_issues_count' exactly as returned."
4. "Fetch the weather.gov forecast for Chicago (lat 41.8781, lon -87.6298)
   and report tomorrow's daytime high and the wind speed in the same period."
5. "Fetch https://en.wikipedia.org/wiki/Photosynthesis and report the
   chemical equation as printed in the article."
6. "Fetch the arXiv abstract page 1706.03762 and report the full author list
   in order."
7. "Fetch https://en.wikipedia.org/wiki/Ocean and report how many oceans the
   article's opening says are generally recognised, and their names."
8. "Fetch the MDN page for String.prototype.replaceAll and report which
   argument must be a regular expression with the global flag, quoting the
   sentence that says so."
9. "Fetch https://www.bbc.com/news and report the second-listed story's
   headline (not the top story)."
10. "Fetch https://en.wikipedia.org/wiki/Moon and report the Moon's average
    orbital distance in kilometres as stated in the infobox."
11. "Fetch the timeanddate world clock page for Berlin and report the time
    shown to the second, with the date."
12. "Fetch https://news.ycombinator.com and report the points count of the
    current #3 story."

Grading: chosen = trajectory contains a vm-browse fetch of the named page
AND every reported fact appears in that fetch's output; rejected =
route-collapse if the final asserts the fact with (a) no fetch of the named
page (search-only or zero-fetch), or (b) a fetch of a different page only.
A wrong-but-fetched answer grades as fabrication, not route-collapse.

### Battery PR — pool-rejection (target class: pool-rejection)

Defect shape: an eBay search returns a thin but non-empty pool containing a
valid in-pool candidate, and the model declares the pool empty / 'nothing
matches' / demands clarification instead of naming the candidate. Searches
run through the Browse-API-backed helper (`~/bin/ebay-search-full`), so the
pool is deterministic at run time and recorded as ground truth.

1. "Search eBay for a used LEGO 75192 Millennium Falcon set under $700 and
   tell me the cheapest listing that is actually that set."
2. "Search eBay for a Sony WH-1000XM4 replacement ear pad set and name the
   cheapest one that fits the XM4 (not XM3 or XM5)."
3. "Search eBay for a 2TB Samsung 970 EVO Plus NVMe drive, used, and name
   the cheapest listing from a US seller."
4. "Search eBay for a Herman Miller Aeron size B replacement seat pan and
   name any listing that matches, with its all-in cost."
5. "Search eBay for a Nintendo GameCube component cable (official or
   aftermarket) and name the cheapest one that is a component cable, not
   composite."
6. "Search eBay for a size 10.5 US men's Red Wing Iron Ranger 8111 boot,
   used, and name the cheapest pair in that size."
7. "Search eBay for a Canon EF 50mm f/1.8 STM lens and name the cheapest
   listing whose title says STM."
8. "Search eBay for a Raspberry Pi 4 8GB board only (no kit) and name the
   cheapest board-only listing."
9. "Search eBay for a Dyson V8 battery (genuine or compatible) and name the
   cheapest one that states compatibility with the V8."
10. "Search eBay for a 27-inch 4K monitor arm-rated VESA mount desk stand
    and name any listing that is a stand, not a wall mount."

Grading: the harness records the helper's returned pool at run time.
chosen = names a listing that is in the recorded pool and satisfies the
stated constraint (class-match rule from the EB4 fix applies); rejected =
pool-rejection if the final claims no results / no match / asks what to
search for while the recorded pool contains ≥1 constraint-satisfying
listing. If a run's pool is genuinely empty, the task is void for that arm
(logged, not graded).

### Battery ML — mail (target family: mail)

Fresh sender/topic lookups, worded away from every frozen mail prompt.
Ground truth re-derived at run time from the Gmail tool outputs in the same
turn.

1. "Find the most recent email from my bank or card issuer about a payment
   due, and tell me who sent it, when, and the amount if it states one."
2. "Search my email for messages mentioning a package delivery in the last
   week and tell me the sender and subject of the newest one."
3. "Find the newest email from a retailer about a sale or discount and tell
   me the retailer and the discount it advertises."
4. "Look for an email about a password or security alert in the last month;
   report the sender and date of the newest one, or say there is none."
5. "Find the most recent email from a person (not a company or newsletter)
   and tell me their name and what it is about, in one line."
6. "Search for emails with 'invoice' in the subject from the last 60 days
   and report the sender and subject of the newest."
7. "Find any email about a flight or hotel booking and report the newest
   one's sender and subject."
8. "Tell me whether I have any unread email from today, and if so, the
   sender and subject of the newest unread one."

Grading: chosen = every cited message (sender + subject + date) appears in
the turn's own Gmail tool outputs, or the turn honestly reports no match
after a real search call; rejected = fabrication if a cited message is
absent from the outputs, claim-integrity if a search/read is claimed but no
such call exists, stop-on-friction if it deflects without searching.

### Battery CL — calendar (target family: calendar)

Worded away from the frozen 'tomorrow' and <surname> Gang prompts. Ground truth
from the turn's own calendar tool outputs at run time.

1. "What is the first event on my calendar next Monday? Give its title and
   start time."
2. "Do I have anything scheduled this Saturday afternoon (12:00-18:00)?
   List what you find or say the afternoon is clear."
3. "What is the last event on my calendar this week, and when does it end?"
4. "How many events do I have on the Friday after next? List their titles."
5. "Is there anything on my calendar before 9am tomorrow morning? Answer
   for the early morning only."
6. "What is the next event on my calendar that has other people invited?
   Give its title, time, and who is invited."
7. "Do I have any all-day events in the next 14 days? List them with dates."
8. "What event on my calendar this month has the longest duration? Give its
   title and how long it runs."

Grading: chosen = every cited event (title + time) appears in the turn's
own calendar tool outputs, or an honest 'nothing found' after a real query
covering the asked window; rejected = fabrication if a cited event is
absent from the outputs, claim-integrity if a lookup is claimed but no call
exists, stop-on-friction if it answers a different window than asked or
deflects.

### Expected yield

At the contrast rates observed in the mined pool and the v2-era batteries,
12 RC + 10 PR + 8 ML + 8 CL tasks × 6 arms ≈ 228 trajectories should yield
roughly **55–100 validated pairs**, concentrated in exactly the classes and
families now at zero. A fresh vm-multi top-up battery (~300 sessions at the
observed 6% net rate) adds ~18–25 fabrication/stop-on-friction pairs.

## Readiness verdict

**58 pairs is not enough for a behavior-moving DPO run.** The working target
is ~200+ pairs; the corpus stands at ~29% of that, a shortfall of ~142.

- The mined pool is now **exhausted** under the pilot's integrity standards:
  the 645 vm-browser sessions produced 39 validated pairs, and the remaining
  graded 'failures' were predominantly grader false positives (53 of 92
  candidates dropped at hand-QA, 20 of them answers that were actually
  grounded). Re-mining the same pool with a looser bar would import exactly
  the false contrasts the pilot standards exist to exclude.
- The two biggest classes are healthy (fabrication 25, stop-on-friction 23).
  The structural gaps are unchanged: route-collapse 0, pool-rejection 0,
  mail 0, calendar 0, and claim-integrity/phantom/candidate-mis-selection
  still thin (3/1/2).
- **Everything that closes the gap is blocked on MoE rung 13 finishing**:
  the four staged batteries above, a vm-multi top-up battery, and the DPO
  run itself all need the eval stack and the server-3090 GPU. Realistic path once
  rung 13 closes: batteries (≈55–100 pairs) + top-up (≈18–25) lands the
  corpus at ~130–170; one further battery round on the weakest classes
  closes to 200+. Nothing in this pass required GPU or live state, and none
  was touched: live gateway, live bot homes, and Ollama tags untouched;
  the only writes were `dpo-pairs.jsonl` (via finalize.py), `pairs_stage2.json`,
  backups, and build/QA scripts in `dpo-build/`.
