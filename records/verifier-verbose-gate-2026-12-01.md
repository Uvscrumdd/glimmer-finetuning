# Verbose gate — response-verifier v1.5.0 (Dec 1, 2026)

**Scope:** live 3090 bot home only (`~/.hermes-3090` on server-1050). One sequenced gateway restart. Approved by the operator Dec 1, 2026 ~19:25 ET ("Ship the verbose gate") — closing path 2 of the GM7 root-cause record (`gm7-rootcause-2026-12-01.md`). Extends the v1.4.0 ha-play gate pattern: a `pre_tool_call` veto with a corrective instruction. Skill files were NOT touched by this task (a concurrent skill-split task owned those).

## The rule

A `GMAIL_FETCH_EMAILS` execution inside `mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL` is vetoed unless its own arguments set `verbose` to false explicitly. The block returns a structured corrective: re-issue the identical fetch with `"verbose": false` (same query, same max_results) so the full result returns inline, or use `~/bin/mail-find`, which pages fetches to exhaustion; never answer an identification question from a `data_preview`.

**Design decision the parent must surface (evidence-driven extension of the brief):** the brief named `verbose:true`; the shipped gate also blocks an **absent** verbose flag. Proof from the live store: message 12698's fetch carried no verbose argument at all, and its stored result is a `data_preview` containing `messageText` bodies — the server defaults to verbose, so absent elides identically to true. Census: lane0eval fetches were 54 explicit-true / 12 absent; live fetches 18 true / 12 absent / **0 explicit-false**. A gate that passed absent would have left ~40% of the defect shape open. Only an explicit false (boolean `False` or the string `"false"`) passes; `True`, `"true"`, `1`, `null`, and absent all block. If the operator disagrees, the one-line change is in `_verbose_is_explicit_false` / `_fetch_verbose_state`.

## Detection

Structural, never string-matching: the hook fires only for tool names ending `COMPOSIO_MULTI_EXECUTE_TOOL`, parses the args payload (dict, or JSON string defensively, at both the payload and per-entry level), walks `args["tools"]`, and reads the `verbose` flag inside each `GMAIL_FETCH_EMAILS` entry's own `arguments`. A verbose:false fetch, any other slug (including `GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID`), any other tool, and mere mentions of the slug/flag in thought strings or queries pass untouched. A batch is vetoed whole when any entry is an unsafe fetch; the corrective names the fix and the model re-issues the batch corrected. Decisions logged as `VERBOSE-ALLOW` / `VERBOSE-BLOCKED` in `verifier.log`. Exceptions fail open, per house style. Known boundary (same class as the ha-play gate's): a fetch hand-executed inside `COMPOSIO_REMOTE_WORKBENCH` / `REMOTE_BASH_TOOL` code is not a parseable execute payload and is out of scope.

## Tests (staged copy, all run pre-activation)

New suite `test_verbose_gate.py` — **ALL PASS**:
- Detector matrix: true/absent/"true"/1/null → unsafe; false/"false" → safe; non-fetch slugs → not-this-gate; mixed batches (safe fetch passes, unsafe fetch vetoes); mention-only payloads, garbage args, JSON-string forms all classified correctly.
- GM7 replay: the **14 exact failing call shapes** extracted read-only from the lane0eval store (Bakeware/Amazon fetches, incl. sessions local-ad725c47…, local-4dfc4a98…, local-be9bde31…) — every one blocks, fed both as parsed dicts (runtime shape) and raw JSON strings (stored shape).
- Live-store sweep: **every** Composio call in `~/.hermes-3090/state.db` classified through the hook — 150 non-fetch pass, 30 unsafe fetches block (18 true + 12 absent), 0 explicit-false exist to pass, **0 mismatches**.
- Lane0eval sweep: 165 non-fetch pass, 54 fetch-carrying calls block, 0 mismatches.
- Derived pass controls: the 14 GM7 payloads with only `verbose` flipped to false — all pass (VERBOSE-ALLOW path).

Regression suites, staged vs the pre-change baseline measured the same evening in the live dir — **identical**: test_haplay_gate ALL PASS; test_loop_detector PASS; test_adversarial ALL PASS (73 asserted); test_verifier 4F, r1_offer 4F, r7 3F, r8 1F, workbench 1F (all pre-existing fixture drift, unchanged).

## Activation

- Backups in the plugin dir: `__init__.py.bak-pre-verbose-gate-20261201`, `plugin.yaml.bak-pre-verbose-gate-20261201`. Deployed `__init__.py` + `plugin.yaml` (version **1.5.0**) + `test_verbose_gate.py`; md5-verified byte-identical to the staged copies (`__init__.py` 738c806dc55eabda0933d460b7529a18). Deployed module import-checked; detector spot-checks on the deployed bytes correct.
- Pre-restart: `active_agents: 0` (no the operator turn, no turn of any kind active); process census showed exactly the three known gateways — no strays (the eval homes are credential-neutralized since tonight's hardening).
- Restart: SIGTERM to PID 2450517 at **19:30:44 EST**, clean exit ~4 s. Relaunch (`HERMES_HOME=~/.hermes-3090 hermes gateway restart`, log `~/.hermes-3090/gateway-relaunch-20261201-v150.log`): new gateway **PID 2470967**, verifier `registered` at **19:30:51**, Discord **connected 19:30:58 EST**. **Unreachable window: 14 s** (19:30:44 → 19:30:58).
- Concurrency note: the restart interrupted the skill-split task's in-flight self-test exercise turn (its record shows the gateway-shutdown notice at session msg 15312). The parent had pre-accepted this; the split worker re-ran its proof successfully afterward (its turns complete normally in the same session record).

## Running-bot verification

- Gateway state: PID 2470967, `running`, Discord `connected` (re-verified ~19:40 EST).
- Verifier: `registered` event at 19:30:51 in the new process. `register()` logs that line only after all four hook registrations complete, so both `pre_tool_call` handlers (ha-play + verbose) are live in the running process; the deployed module is byte-identical to the one whose ha-play suite passed ALL PASS in staging. Per instructions, no new live ha-play block test was run — tonight's 18:32 live proof stands. A post-restart `flagged` event (transform hook) further confirms the plugin is processing turns. Zero `verbose-gate` errors; no error events post-restart.
- Model: post-restart self-test turns in session 20261129_213202_b721ffea answered with `session_model_usage` showing **glimmer-ebay-v2** on every task (main task 47 API calls, last_seen 19:36:44 EST, after the reconnect).

## Live-path demonstration of the new gate — attempted once, not achieved (plainly)

One demonstration was attempted via the self-test route: a fresh Gmail identification question ("find the email from Amazon that mentions Oral Care…", Discord msg <discord-id>, target = the same recorded message 1a22048fde16cb10, whose subject line contains "Oral Care"). The gateway bundled it into the concurrent skill-split exercise's turn context, and the bot serviced the eBay thread only — **zero Composio calls, no fetch was made**, so no VERBOSE-BLOCKED could occur. No second attempt was manufactured. The binding proof is the offline replay above, run against the exact code path the live hook executes (the deployed bytes are md5-identical to the tested staged bytes). The first real verbose fetch the bot attempts from now on will produce a `VERBOSE-BLOCKED` line in `verifier.log`; none has occurred yet as of this record.

## Rollback state

Not needed — no rollback performed. Rollback = restore `__init__.py.bak-pre-verbose-gate-20261201` and `plugin.yaml.bak-pre-verbose-gate-20261201` over the live files, restart the gateway once, re-verify v2 + verifier registration (v1.4.0 behavior restored exactly).
