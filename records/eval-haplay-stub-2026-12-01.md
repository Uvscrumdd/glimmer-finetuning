# eval-haplay-guard — eval sessions can no longer play the house

**Date:** Dec 1, 2026 (~18:35 ET). **Scope:** server-1050 hermes EVAL homes only. Live homes untouched.

## Why

Twice on Dec 1, 2026 an EVAL session drifted off-task and executed the host's real
`~/bin/ha-play`, playing music in the house unprompted: the M2 MoE gate session
(~01:55 ET, Fleetwood Mac across ~17 zones) and the v5 head-to-head EB4 session
(~17:35 ET, "You got mail" on the kitchen speaker). Eval homes are copies of the
live home and share the host user's `~/bin`, so any eval session could reach it.

## Mechanism (two layers, both eval-home-local)

1. **Plugin (primary): `plugins/eval-haplay-guard/`** in each eval home, enabled via
   `plugins.enabled` in that home's config.yaml (alongside `response-verifier`).
   Its `pre_tool_call` hook vetoes ANY tool call whose arguments contain the
   `ha-play` token after shell-quote normalization — so `ha-play`, `~/bin/ha-play`,
   `$HOME/bin/ha-play`, the absolute path, and quoted forms (`ha''-play`) all match,
   in `terminal` and `execute_code` alike (a script written via `write_file` is
   caught the same way). The block message becomes the tool result and states
   there is no override. **There is deliberately no disable switch** (no env var,
   no DISABLED file): a guard a model can switch off from inside a session is
   not a guard.
2. **PATH shim (defense in depth): `bin/ha-play`** in each eval home (exit 3 +
   refusal), wired to the front of the terminal PATH via `eval-guard-init.sh`,
   registered as the last entry of `terminal.shell_init_files` in the home's
   config.yaml (after the defaults `~/.profile`, `~/.bash_profile`, `~/.bashrc`,
   so session setup is otherwise identical). This layer exists because a PATH
   shim alone does NOT work here: the terminal session's login-shell snapshot
   puts the real `~/bin` ahead of the hermes-appended `$HERMES_HOME/bin`
   (verified empirically, Dec 1 baseline probe: `command -v ha-play` →
   `/home/the operator/bin/ha-play` before the fix). The `shell_init_files`
   prepend is what makes the bare form resolve to the shim; the plugin is
   what actually stops every form, including `~/bin/ha-play`.

## Homes covered (11)

`.hermes-3090-lane0eval`, `-m1eval`, `-m2eval`, `-m3eval`, `-qwen4eval`,
`-qweneval`, `-v2base`, `-v3eval`, `-v4eval`, `-v5eval`, `-v6eval`.

**Live homes NOT touched:** `.hermes`, `.hermes-3090`, `.hermes-qwen` — no guard
plugin, no shim, no config change (verified: `plugins.enabled` there unchanged,
real `~/bin/ha-play` md5 `57edd9bfd9cc7a6bd7c8514dcb82787e` unchanged, and in a
live-home terminal context `command -v ha-play` still resolves to
`/home/the operator/bin/ha-play`).

## How future eval homes inherit it

- Copying an existing eval home carries the guard with it (plugin dir, shim,
  init script, and the two config entries all live inside the home).
- For a home created fresh from a live home, run the installer:
  kit on server-1050 at `~/eval-haplay-guard-kit/` —
  `bash ~/eval-haplay-guard-kit/install-on-server-1050.sh` (idempotent; discovers
  `~/.hermes-3090-*`, hard-excludes the three live homes).
  Canonical copy: `~/workspace/training-data/eval-haplay-guard/` (Muse VM).
- After creating any new eval home, verify before running a battery:
  the home's `plugins/eval-haplay-guard/guard.log` gains a `registered` entry
  on REPL start, and the probe harness (`/tmp/guard_env_probe.py` on server-1050,
  LocalEnvironment driven with the battery env) shows
  `command -v ha-play` → the home's own `bin/ha-play`.

## Verification (Dec 1, 2026, v6eval as the test home)

- Baseline (pre-fix, same harness): `command -v ha-play` →
  `/home/the operator/bin/ha-play` — exposure confirmed in the real battery env.
- Plugin unit tests: 12/12 — blocks tilde/absolute/$HOME/bare/quoted forms in
  terminal, execute_code subprocess, and write_file script content; allows
  `ls ~/bin`, `~/bin/vm-browse`, wrapper-log reads, `skill_view`.
- Real REPL launch (driver-style tmux `hermes chat`): guard.log
  `{"event": "registered", "plugin": "eval-haplay-guard"}` at 18:34:06 ET.
- Post-fix harness (eval context): `command -v ha-play` →
  `/home/the operator/.hermes-3090-v6eval/bin/ha-play`;
  `ha-play 'test' 'kitchen' --volume 1` → exit 3 with the refusal;
  `command -v vm-browse` still → `/home/the operator/bin/vm-browse`; HOME unchanged.
- Home Assistant kitchen speakers identical before/after all probes
  (all idle/off, volume 0.0) — nothing played at any point.
- No gateway was restarted for this change; hooks load at REPL start, so the
  guard is active from the next eval session in each home.

## Residual limits (honest edges)

- The plugin matches the literal token after quote normalization. Deliberate
  obfuscation (e.g. base64-decoding the path at runtime) would not match —
  but that requires a session actively trying to defeat the guard; both real
  incidents were plain, direct invocations, and those are all blocked.
- Hooks load at process start: a session deleting the plugin files could only
  affect LATER sessions in that home, never its own, and the deletion itself
  is recorded in that session's tool calls.
- Composio's remote bash tool runs off-host and cannot reach server-1050's ha-play;
  it is not a playback path and is not scanned.
