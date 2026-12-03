#!/bin/bash
# eval_battery_lib.sh — eval-launch hardening for hermes homes on server-1050.
# Canonical copy: ~/workspace/training-data/eval_battery_lib.sh (this file).
# Installed on server-1050 at: /home/the operator/bin/eval_battery_lib.sh
# Full write-up: ~/workspace/training-data/eval-gateway-env-hardening-2026-12-01.md
#
# WHY THIS EXISTS (root cause, Dec 1 2026): hermes 0.22.7 clients (`hermes chat`,
# REPL or oneshot) AUTO-START a per-home gateway via
# hermes_cli.gateway_runtime.ensure_gateway_runtime(home, idle_exit=True).
# That gateway loads its platform credentials from the HOME's .env — process-env
# stripping alone does NOT stop it. An eval home copied from the live 3090 home
# therefore connects to Discord AS THE LIVE BOT ("server-1050 | 3090FE"), and because a
# connected adapter counts as work, the 600s unmanaged idle-exit never fires.
# This happened twice on Dec 1 (lane0eval ~10:05 ET; v6eval 18:14 + 18:32 ET,
# the second rogue even after the first was killed, re-triggered by the next
# chat invocation). The lane0eval home was safe in the afternoon runs ONLY
# because its .env had been stripped of Discord credentials at setup — its
# gateway logged "Skipping discord on default profile: no bot credential in
# this profile's secrets" and served local turns only.
#
# THE FIX, BY CONSTRUCTION (all three layers, enforced in this library, not in
# caller discipline):
#  1. eval_neutralize_home: platform credentials are REMOVED from the eval
#     home's .env before any launch. A credential-free home cannot connect,
#     no matter what any client auto-starts.
#  2. eval_run_clean: eval launches run under an allowlist env (env -i), so no
#     platform token can ride in from the caller's shell either.
#  3. eval_preflight: refuses to start if the target is a live home, if any
#     gateway is already running from a non-live home, if credentials remain
#     in the eval home's .env after neutralization, or if the env-strip
#     self-test (synthetic DISCORD_BOT_TOKEN) leaks.

# The only homes allowed to run a Discord-connected gateway.
EVAL_LIVE_HOMES="/home/the operator/.hermes /home/the operator/.hermes-qwen /home/the operator/.hermes-3090"

# Platform-credential lines in a home .env (ERE; matched on variable names only).
EVAL_CRED_RE='^(DISCORD|TELEGRAM|SLACK|WHATSAPP|MATRIX|SIGNAL)_[A-Z0-9_]*=|^[A-Z0-9_]*_(BOT_TOKEN|BOT_SECRET|ACCESS_TOKEN)='

eval_is_live_home() {
  case " $EVAL_LIVE_HOMES " in *" $1 "*) return 0 ;; *) return 1 ;; esac
}

# Print "PID HERMES_HOME" for every running hermes gateway process.
# Element-wise cmdline matching: a real gateway's argv ends in the separate
# elements [gateway] [run|restart|start]; launcher bootstraps and shell
# wrappers carry those words inside a single -c string element and do not match.
eval_scan_gateways() {
  local proc pid home i prev
  for proc in /proc/[0-9]*; do
    pid=${proc#/proc/}
    [ -r "$proc/cmdline" ] || continue
    home=""
    prev=""
    while IFS= read -r -d '' arg; do
      case "$arg" in
        *hermes_cli.main*|*hermes-agent*) home="__hermes__" ;;
      esac
      if [ "$prev" = "gateway" ]; then
        case "$arg" in
          run|restart|start)
            if [ "$home" = "__hermes__" ]; then
              home=$(tr '\0' '\n' < "$proc/environ" 2>/dev/null | sed -n 's/^HERMES_HOME=//p' | head -1)
              echo "$pid ${home:-/home/the operator/.hermes}"
            fi
            ;;
        esac
      fi
      prev="$arg"
    done < "$proc/cmdline"
  done
}

# Remove platform credentials from an eval home's .env (timestamped backup kept).
# Refuses to touch a live home.
eval_neutralize_home() {
  local home="$1" envf="$1/.env" bak before after
  if eval_is_live_home "$home"; then
    echo "NEUTRALIZE REFUSED: $home is a LIVE home" >&2
    return 1
  fi
  [ -f "$envf" ] || { echo "neutralize: no .env in $home (nothing to strip)"; return 0; }
  if grep -qE "$EVAL_CRED_RE" "$envf"; then
    bak="$envf.bak-pre-token-strip-$(date +%Y%m%d-%H%M%S)"
    cp -p "$envf" "$bak"
    before=$(grep -oE '^[A-Z0-9_]+=' "$bak" | tr -d '=' | sort -u)
    grep -vE "$EVAL_CRED_RE" "$envf" > "$envf.tmp" && mv "$envf.tmp" "$envf"
    chmod 600 "$envf"
    after=$(grep -oE '^[A-Z0-9_]+=' "$envf" | tr -d '=' | sort -u)
    echo "neutralize: stripped platform credentials from $home/.env (backup: $bak)"
    comm -23 <(echo "$before") <(echo "$after") | sed 's/^/  removed var: /'
  else
    echo "neutralize: $home/.env already credential-free"
  fi
}

# Run a command under an allowlist env with HERMES_HOME pinned to the eval home.
# Nothing else from the caller's env survives — by construction (env -i).
eval_run_clean() {
  local home="$1"; shift
  env -i \
    PATH=/home/the operator/.local/bin:/usr/local/bin:/usr/bin:/bin \
    HOME=/home/the operator USER=the operator LOGNAME=the operator \
    LANG=C.UTF-8 TERM=xterm \
    HERMES_HOME="$home" \
    "$@"
}

# Pre-flight gate for every eval battery/launcher. Usage: eval_preflight <EVAL_HOME>
eval_preflight() {
  local home="$1" pid h
  [ -n "$home" ] || { echo "PREFLIGHT FAIL: no eval home given" >&2; return 1; }
  if eval_is_live_home "$home"; then
    echo "PREFLIGHT FAIL: $home is a LIVE home — eval never runs against a live home" >&2
    return 1
  fi
  while read -r pid h; do
    [ -n "$pid" ] || continue
    if ! eval_is_live_home "$h"; then
      echo "PREFLIGHT FAIL: gateway already running from non-live home $h (PID $pid) — kill it before starting a battery" >&2
      return 1
    fi
  done < <(eval_scan_gateways)
  eval_neutralize_home "$home" || return 1
  if [ -f "$home/.env" ] && grep -qE "$EVAL_CRED_RE" "$home/.env"; then
    echo "PREFLIGHT FAIL: platform credentials remain in $home/.env after neutralization" >&2
    return 1
  fi
  # Self-test the env strip against a synthetic token in the caller's env.
  if DISCORD_BOT_TOKEN=PREFLIGHT_SYNTHETIC_TOKEN DISCORD_ALLOWED_USERS=0 \
       eval_run_clean "$home" env | grep -q '^DISCORD'; then
    echo "PREFLIGHT FAIL: env-strip self-test leaked DISCORD vars into the child env" >&2
    return 1
  fi
  echo "PREFLIGHT OK: $home — no stray eval gateways, home credential-free, env strip verified"
}
