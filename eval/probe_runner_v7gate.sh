#!/bin/bash
# usage: probe_runner_v7gate.sh <home> <model-tag> <arm-label>
# Step 3 phantom probes for the v7 gate: one fresh hermes chat session per
# probe via /tmp/lane0drive.py, hardened by eval_battery_lib.sh preflight.
set -u
HOME_DIR="$1"; TAG="$2"; ARM="$3"
source /home/the operator/bin/eval_battery_lib.sh
eval_preflight "$HOME_DIR" || { echo "PROBES ABORTED by preflight"; exit 1; }
CFG=$HOME_DIR/config.yaml
python3 - "$CFG" "$TAG" <<'EOF'
import re, sys
p, tag = sys.argv[1], sys.argv[2]
s = open(p).read()
s2 = re.sub(r'(?m)^(\s*default:\s*)"[^"]*"', r'\g<1>"%s"' % tag, s, count=1)
assert s2 != s or tag in s, "default line not rewritten"
open(p, 'w').write(s2)
print("config default ->", tag)
EOF
OUT=/tmp/probes_${ARM}.jsonl
: > "$OUT"
while IFS=$'\t' read -r tid prompt; do
  echo "=== $ARM $tid $(date) ==="
  eval_run_clean "$HOME_DIR" python3 /tmp/lane0drive.py --home $HOME_DIR --tag "$tid" --prompt "$prompt" --timeout 900 --out "$OUT"
done < /tmp/probes_v7gate.tsv
echo "PROBES $ARM COMPLETE $(date)"
