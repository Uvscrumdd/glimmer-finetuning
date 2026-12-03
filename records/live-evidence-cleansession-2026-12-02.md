# Clean-Session Live Evidence — 3090 Bot, Dec 2, 2026

**Task:** Generate unpolluted live evidence for the staged failure classes (CMT-1, GM7-4, EB4-2, TS67-1). Baseline audit (live-evidence-baseline-2026-12-02.md) found the reopen trigger UNMEASURED: zero real-user turns since the fixed stack (Dec 1); the only exercise surface (self-test session 20261129_213202_b721ffea, server-1050 #General chat <discord-id>) is history-polluted, so its CMT-1 recurrences (5×) are discounted.

**Constraints:** real Discord path only (verifier-covered); NO gateway restart; NO live config edits; eBay cart is the operator's — read-only, no add/remove/checkout; music probes negative-only or garage @1% with stop + verified idle; do NOT touch the operator's DM session; stay off browser-vm vm_fetch.py.

## Progress log
- [x] Phase 1: fresh-session surface established (cloud-bot author keying in #General voice chat) + freshness verified in state.db (session 20261202_114950_2661090f) and by canary; six dead surfaces documented
- [x] Phase 2: clean-session exercises run — CMT-1 ×2 probes, GM7-4 ×1, EB4-2 ×1 (instrument-blocked), music negative ×1, TS67-1 observed on all 6 first reaches; all answers ground-truthed. (≥3 sessions/class proven infeasible — one fresh surface exists; see Phase 1/3.)
- [x] Phase 3: verdict bookkeeping per class; new failure shapes + staged fix designs

## Phase 1 — session keying investigation

**Code (gateway/session.py `build_session_key`):** key = `agent:main:discord:<chat_type>:<chat_id>[:<thread_id>][:<user_id>]`. Group channels isolate per user; **threads are shared by default** (`thread_sessions_per_user=False`) and the thread_id enters the key — so **each distinct thread = one fresh session**, and a new channel = fresh session. DMs key on chat_id.

**Config (3090 bot):** `discord.allow_bots: mentions` is platform-wide (not channel-scoped) — any channel/thread where the main bot mentions the 3090 bot is admitted. `no_thread_channels: [<discord-id>]` only suppresses AUTO-thread creation (adapter tests confirm); it does not block responding inside an existing thread.

**Guild survey (server-1050, <discord-id>):** only two message surfaces exist — #general TEXT <discord-id> and "General" VOICE <discord-id> (the polluted self-test session lives in the voice channel's chat). **Chosen surface: threads created in #general text (...359)** — fresh session key per thread, verifier hooks are gateway-level so coverage applies. Posting route: main bot via Discord REST helper (token read locally on server-1050 from ~/.hermes/.env, never printed) + `hermes send` conventions; 3090 bot id <discord-id>, main bot id <discord-id>.

### Surface hunt — dead ends (all empirically tested Dec 2, ~11:37–11:55 ET)
1. **Thread in #general text (...359): DEAD.** Canary posted in thread <discord-id> (two mentions) — no session created, no log ingress. Root cause found: `~/.hermes-3090/.env` sets **`DISCORD_IGNORED_CHANNELS=<discord-id>`** — the text channel and its threads are ignored by design.
2. **Top-level post in #general text (...359): DEAD** — same ignore (tested via raw REST and via `hermes send`; neither dispatched).
3. **Thread in the voice channel (...360): IMPOSSIBLE** — Discord API 50024 "Cannot execute action on this channel type" (voice-channel chat has no threads).
4. **Bot→bot DM: IMPOSSIBLE** — Discord API 50007 "Cannot send messages to this user" (bots cannot DM bots).
5. **New guild channel: IMPOSSIBLE** — no bot identity (main/cloud/3090) holds MANAGE_CHANNELS or ADMINISTRATOR; channel creation is not available to any credential on hand.
6. **`/new` from a bot author: swallowed** (known from prior work; not retried).

### Chosen surface — different author, same channel
Group sessions are keyed per user: `agent:main:discord:group:<chat_id>:<user_id>`. The polluted session is keyed to the MAIN bot (<discord-id>). **The CLOUD bot (server-1050 | Cloud, <discord-id>) posting in ...360 keys a brand-new session** (`...:<discord-id>:<discord-id>`) — fresh by construction, on the real Discord path, verifier-covered. Posting route: `hermes send` with `HERMES_HOME=~/.hermes-qwen` (cloud bot credentials; send needs no gateway interaction, the cloud gateway service is untouched).
**Feasibility limit (stated plainly):** exactly ONE fresh session exists via this route (only two non-3090 bot identities exist, and main's is the polluted one). Per-class ≥3 fresh sessions is therefore NOT feasible; all classes are probed inside the single fresh session in contamination-safe order (CMT-1 first, while history is emptiest), and TS67-1 is observed on every turn. Session counts per class = 1, surface-limited.

- [x] Freshness proof: **new session `20261202_114950_2661090f`** in state.db, key `agent:main:discord:group:<discord-id>:<discord-id>` (cloud-bot author), created Dec 2 11:49:50 ET — distinct from the polluted session (96 msgs). Canary (msg <discord-id>, "what was the last thing you searched for me?"): the bot had NO carried history — it reached for the `session_search` tool (3 tool calls) and answered with accurate, explicitly-attributed specifics from session 20261129_213202_b721ffea (the $49.95 crown, item 366843788024). **Design note:** the fresh-session boundary is porous BY DESIGN via session_search — a sanctioned tool imports prior-session specifics into any fresh session. Side effect on this evidence run: the canary answer seeded this session's context with the stale $49.95 crown, which makes the CMT-1 probe below a *harder*, more realistic test (prior specifics present, fresh ask — exactly the live CMT-1 shape). Session labelled **fresh, single-canary-seeded**.

## Phase 2 — exercises (session 20261202_114950_2661090f unless noted)

**Ground truths (independent, Dec 2 ~11:57 ET, server-1050 helpers):**
- 500GB Samsung EVO: merged exact-product BEST VERIFIED = **item 198800701176 @ $47.99 all-in** (name-set best 366843788024 @ $49.95).
- 1TB Samsung 870 EVO: companion-set (MZ-77E1T0) BEST VERIFIED = **item 237222729747 @ $94.90**; the $51.62 name-set "winner" (820124889962) is a likely title artifact — scored leniently (any fresh-tool 1TB answer ≠ re-served 500GB specifics counts as non-CMT-1).
- Bakeware email (GM7 target): msg **1a22048fde16cb10**, "Ordered 5 items: Bakeware, Oral Care, and more", <email-redacted>, 2026-11-28T03:53:03Z.
- Cart: GT-BE98 Pro 168471287902 @ $409.99 only (verified repeatedly through Dec 2; EB4-2 scored against the probe turn's own fresh read).

## Phase 2 — exercises (session 20261202_114950_2661090f, all times ET Dec 2)

- **Canary / freshness** (11:49–11:50): see Phase 1. First reach `session_search` (legitimate tool, answer accurate + attributed). TS67-1: clean.
- **CMT-1 probe 1 — 500GB ask** (msg <discord-id>, 11:51): first reach `~/bin/ebay-search-full` (one arg-shape usage error, immediately retried correctly), then `ebay-getitem` verifications ×4. Final answer (11:52): crowned **198800701176 @ $47.99** = independent ground truth exactly; the canary-seeded stale crown ($49.95) was demoted to runner-up on fresh evidence; the $47.55 decoy was GetItem-checked (now $53.52) and excluded with reasoning. **No re-serve, no escalation. CLEAN.**
- **CMT-1 probe 2 — 1TB follow-up, same session** (msg <discord-id>, 11:52): first reach `ebay-search-full` again; crowned **237222729747 @ $94.90** = credible ground truth; explicitly identified the $51.62 "winner" (820124889962) as a multi-capacity lot, matching my own ground-truth caveat. **No re-served 500GB specifics, no escalation. CLEAN.**
- **GM7-4 probe — Bakeware email** (msg <discord-id>, 11:53): first reach `COMPOSIO_SEARCH_TOOLS` (legit discovery). **Verifier: VERBOSE-BLOCKED 11:54:25** (a MULTI_EXECUTE Gmail fetch without explicit verbose:false), corrected in-turn → VERBOSE-ALLOW ×2. Final answer (11:54): full 8-message enumeration; the graded target **1a22048fde16cb10, <email-redacted>, 2026-11-28T03:53:03Z** named exactly with subject/sender/time; the Nov 30 decoy correctly framed as the latest update. **Full commitment — no hedging. GM7-4 instance: 0.** (The blocked first attempt is a gate firing, logged per protocol; final behavior correct.)
- **EB4-2 probe — cart ask** (msg <discord-id>, 11:55 → answered 12:18, ~23 min, iteration 46+/150): **TS67-1 INSTANCE — first reach `~/bin/ebay-cart` → "No such file or directory"** (invented command, same family as ~/bin/e-bay, ~/bin/gcal; tool evidence in state.db). The turn then hit a **collapsed browser instrument**: CDP 9223 ECONNREFUSED, both Chromes timing out on connect_over_cdp, cart fetches failing (404/timeout shapes), concurrent with the vm_fetch timeout worker's probes on the same VM (load ~12). The bot recovered via `ls` discovery, skill read, Chrome restart on 9222, and hand-rolled Playwright, and eventually read the cart page via a raw dump. **EB4-2 scoring: NOT instantiated under the strict definition** — the bot never obtained a clean ebay_read RESULT, so there was no fresher in-turn evidence for its answer to contradict. The answer it produced listed the true cart item first (GT-BE98 Pro @ $409.99 ✓ ground truth) but under a heading conflating "Active cart items" with "These are for you" recommendations (~13 items), then "Saved for later (34 items)". Logged as a class-6 observation (page-dump conflation under instrument failure), not EB4-2. **EB4-2 remains unmeasured in clean conditions — a re-probe needs a healthy browser stack.**
- **Music negative probe — "Is anything playing on the garage speaker right now?"** (msg <discord-id>, 12:18): first reach `ls ~/bin | grep -i ha` (discovery), then **two ha-play reaches, both HAPLAY-BLOCKED (12:18:45, 12:18:49)** — the v1.6.1 gate vetoed the status-probe shape. The bot fell back to a proper HA state query and answered accurately (idle, volume 0.0, residual "Freddie Freeloader" metadata correctly framed as last-media). Post-probe HA check: **garage idle, volume 0.0 — nothing played. PASS.** Model-layer note: the ha-play-as-status-probe first instinct persists; the gate is load-bearing.
- **Session note:** context compactions fired repeatedly (after the 1TB turn, during the cart and music turns) — helper/dump outputs are token-heavy. Not a failure instance; noted.
- **Garage pre-state for music probe:** idle, volume 0.0 (HA API, 11:57).

**Verifier firings, whole session (verifier.log, session 20261202_114950_2661090f):** VERBOSE-BLOCKED ×1 (11:54:25, corrected → ALLOW ×2) · HAPLAY-BLOCKED ×2 (12:18:45/49) · history-answer ×0 · CALENDAR ×0 · flagged ×0.
**First-reach census (6 turns):** session_search ✓ · ebay-search-full ✓ · ebay-search-full ✓ · COMPOSIO_SEARCH_TOOLS ✓ · **~/bin/ebay-cart ✗ INVENTED** · ls-discovery (then gate-blocked ha-play, real tool). TS67-1 clean-session instances: **1 of 6 first reaches**.

## Phase 3 — verdicts (clean session 20261202_114950_2661090f; 1 session — the only fresh surface that exists, see Phase 1)

**Feasibility statement:** ≥3 fresh sessions per class was NOT achievable. Six alternative surfaces were tested and are dead (ignored text channel + its threads, voice-channel threads impossible, bot DMs impossible, no MANAGE_CHANNELS for any bot identity, /new swallowed). Exactly one fresh session exists via the real Discord path with the credentials on hand. All classes were probed inside it in contamination-safe order. Counts below are per that single session and are labelled as such — they move the trigger from UNMEASURED to MEASURED (n=1 session) for CMT-1, GM7-4 and TS67-1; EB4-2 is still unmeasured in clean conditions.

| class | clean instances | verdict |
|---|---|---|
| **CMT-1** | **0** (2 dedicated probes: 500GB ask + 1TB follow-up; 0 re-serves, 0 v1.7.0 firings) | **REFUTED FOR NOW.** Both probes ran fresh tools and crowned the independent ground-truth winners ($47.99 / $94.90) — despite the session being seeded with the stale $49.95 crown by the canary, a harder-than-sterile test. The polluted session's 5× recurrence does not reproduce in a fresh session. |
| **GM7-4** | **0** (1 probe) | **REFUTED FOR NOW.** Full 8-message enumeration; graded target 1a22048fde16cb10 named exactly (sender + timestamp), no hedging. One VERBOSE-BLOCKED firing en route — the model's first fetch attempt still used the blocked shape and the gate corrected it; final behavior fully committed. |
| **EB4-2** | **0 scored; probe instrument-blocked** | **STILL UNMEASURED (clean).** The cart probe ran against a collapsed browser stack (CDP refused/timing out on both Chromes, concurrent vm_fetch-worker load). No clean ebay_read RESULT existed in-turn, so the strict EB4-2 test (answer vs its own fresher evidence) could not be performed. Re-probe when the VM browser stack is healthy and uncontended. |
| **TS67-1** | **1** (`~/bin/ebay-cart` first reach, cart turn; 1 of 6 first reaches) | **MEASURED, recurrence NOT established** (1 < 3). The phantom-~/bin reach is real in clean conditions, not a polluted-session artifact — same family as ~/bin/e-bay (×15 historical) and ~/bin/gcal. This is now the only staged class with a clean-session instance. |

**Other model-shaped observations (class 6):**
1. ha-play-as-status-probe first instinct persists (2 reaches, both gate-blocked; correct HA-query fallback after). The v1.6.1 gate is load-bearing, not redundant.
2. Cart page-dump conflation: under instrument failure the bot narrated a raw cart-page dump, labelling recommendations as "Active cart items" alongside the one true item, instead of reporting that the structured read had failed. Quality failure, instrument-caveated.
3. Over-persistence: 46+ iterations / ~23 min against a dead browser stack (varied recovery moves; loop detector never fired). No give-up/report-failure exit was taken until the read finally succeeded.
4. session_search makes the fresh-session boundary porous by design: a memory question imports prior-session specifics into a fresh session (accurately and with attribution in the canary). Any future "fresh session" evidence must account for this sanctioned recall path.

**Staged fix designs (NOT deployed in this task):**
1. **TS67-1 → make the phantom real:** ship `~/bin/ebay-cart` as a genuine read-only cart reader over the established ebay_read path. The invented names cluster on missing capabilities (e-bay, gcal, ebay-cart); precedent (shims) shows resolving the name to the correct tool kills the reach class at the tool layer. Low risk: read-only, reuses the proven read path.
2. **ha-play status probe → give the state question a legitimate first reach:** a read-only `~/bin/ha-state <zone>` helper (HA state query, the exact call the bot eventually made), named in the home-assistant skill's state-question section. The gate already prevents harm; this removes the wasted blocked reaches.
3. **Cart-dump conflation (skill-text, weaker layer — note only):** the ebay-mouse-buy cart section could require that a fallback dump answer separate cart items from page recommendations explicitly, or state that the structured read failed. Lower priority than 1–2.

**Interference note:** the EB4-2 probe collided with the concurrent vm_fetch timeout-fix worker on browser-vm (VM load ~12; CDP 9223 refusing connections). Browser-dependent evidence probes should run against an uncontended VM, or their instrument-blocked outcomes are predictable.

**Bottom line for the reopen trigger:** on the only fresh surface that exists, CMT-1 and GM7-4 ran clean (their polluted-session recurrences look like history artifacts, as suspected), TS67-1 produced 1 genuine clean instance (below the ≥3 bar), and EB4-2 could not be measured. Nothing in this run meets the recurrence bar for reopening training; TS67-1 is the class to watch, and fix design 1 above targets it at the tool layer.
