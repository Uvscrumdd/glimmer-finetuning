#!/bin/bash
# eval-haplay-guard installer — run ON server-1050 as the operator.
#
# Installs, into every EVAL hermes home:
#   1. plugins/eval-haplay-guard/   — pre_tool_call plugin vetoing any tool
#      call whose args contain the ha-play token (primary mechanism; covers
#      ~/bin/ha-play, $HOME/bin/ha-play, absolute path, bare and quoted forms,
#      in terminal and execute_code alike).
#   2. bin/ha-play                  — refusing PATH shim (exit 3).
#   3. eval-guard-init.sh           — prepends the home's bin/ to PATH; wired
#      in via terminal.shell_init_files in the home's config.yaml (appended
#      after the default ~/.profile, ~/.bash_profile, ~/.bashrc so it wins),
#      which makes a bare `ha-play` resolve to the shim in terminal sessions.
#
# Live homes are hard-excluded: ~/.hermes, ~/.hermes-3090, ~/.hermes-qwen.
# Eval-home discovery: ~/.hermes-3090-* (every such home is an eval copy;
# the live 3090 home is ~/.hermes-3090 itself, which this glob cannot match).
# A new eval home inherits the guard by being copied from an existing eval
# home, or by re-running this script after the home is created.
set -eu
KIT="$(cd "$(dirname "$0")" && pwd)"

is_live() {
  case "$1" in
    /home/the operator/.hermes|/home/the operator/.hermes-3090|/home/the operator/.hermes-qwen) return 0 ;;
    *) return 1 ;;
  esac
}

installed=0
for home in /home/the operator/.hermes-3090-*; do
  [ -d "$home" ] || continue
  if is_live "$home"; then
    echo "SKIP live home: $home"
    continue
  fi
  mkdir -p "$home/plugins" "$home/bin"
  rm -rf "$home/plugins/eval-haplay-guard"
  cp -a "$KIT/plugin/eval-haplay-guard" "$home/plugins/eval-haplay-guard"
  rm -rf "$home/plugins/eval-haplay-guard/__pycache__"
  cp -a "$KIT/bin/ha-play" "$home/bin/ha-play"
  chmod +x "$home/bin/ha-play"
  cat > "$home/eval-guard-init.sh" <<EOF
# eval-haplay-guard: this eval home's shim dir first on PATH, so a bare
# \`ha-play\` in a terminal session resolves to the refusing shim at
# $home/bin/ha-play instead of the real ~/bin/ha-play.
export PATH="$home/bin:\$PATH"
EOF
  # Wire shell_init_files into the home's config.yaml (idempotent), and
  # enable the plugin in plugins.enabled (alongside response-verifier).
  python3 - "$home/config.yaml" "$home/eval-guard-init.sh" <<'PYEOF'
import sys
cfg_path, init_file = sys.argv[1], sys.argv[2]
lines = open(cfg_path).read().splitlines(keepends=True)
changed = False
if any("shell_init_files" in l and not l.lstrip().startswith("#") for l in lines):
    print(f"  config already has shell_init_files: {cfg_path}")
else:
    out = []
    inserted = False
    for line in lines:
        out.append(line)
        if not inserted and line.rstrip("\n") == "terminal:":
            out.append("  shell_init_files:\n")
            out.append('    - "~/.profile"\n')
            out.append('    - "~/.bash_profile"\n')
            out.append('    - "~/.bashrc"\n')
            out.append(f'    - "{init_file}"\n')
            inserted = True
    if not inserted:
        print(f"  ERROR: no top-level 'terminal:' line found in {cfg_path}")
        sys.exit(1)
    lines = out
    changed = True
    print(f"  config patched (shell_init_files): {cfg_path}")
if any(l.strip() == "- eval-haplay-guard" for l in lines):
    print(f"  plugin already enabled: {cfg_path}")
else:
    out = []
    inserted = False
    for i, line in enumerate(lines):
        out.append(line)
        if (
            not inserted
            and line.strip() == "- response-verifier"
            and i > 0
            and lines[i - 1].strip() == "enabled:"
        ):
            out.append("    - eval-haplay-guard\n")
            inserted = True
    if not inserted:
        print(f"  ERROR: plugins.enabled/- response-verifier not found in {cfg_path}")
        sys.exit(1)
    lines = out
    changed = True
    print(f"  config patched (plugins.enabled): {cfg_path}")
if changed:
    open(cfg_path, "w").write("".join(lines))
PYEOF
  echo "installed: $home"
  installed=$((installed + 1))
done
echo "eval-haplay-guard installed into $installed eval homes"
