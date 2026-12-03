#!/bin/bash
# usage: h2h_battery.sh <model-tag> <arm-label> <attempt>
# Canonical battery for head-to-head eval runs (lane0eval home).
# HARDENED Dec 1 2026: sources eval_battery_lib.sh and gates on eval_preflight
# before any launch — see ~/workspace/training-data/eval-gateway-env-hardening-2026-12-01.md
# (/tmp copies of this script are ephemeral; this workspace copy is canonical.)
set -u
TAG="$1"; ARM="$2"; ATT="$3"
HOME_DIR=/home/the operator/.hermes-3090-lane0eval
source /home/the operator/bin/eval_battery_lib.sh
eval_preflight "$HOME_DIR" || { echo "BATTERY ABORTED by preflight"; exit 1; }
OUT=/tmp/h2h_${ARM}_a${ATT}.jsonl
CFG=$HOME_DIR/config.yaml
# point config default at this arm's tag
python3 - "$CFG" "$TAG" <<'EOF'
import re, sys
p, tag = sys.argv[1], sys.argv[2]
s = open(p).read()
s2 = re.sub(r'(?m)^(\s*default:\s*)"[^"]*"', r'\g<1>"%s"' % tag, s, count=1)
assert s2 != s or tag in s, "default line not rewritten"
open(p, 'w').write(s2)
print("config default ->", tag)
EOF
grep -n 'default:' $CFG | head -1
wc -l $HOME_DIR/plugins/response-verifier/verifier.log > /tmp/h2h_${ARM}_a${ATT}.verifier_before 2>/dev/null || echo 0 > /tmp/h2h_${ARM}_a${ATT}.verifier_before
: > "$OUT"
while IFS=$'\t' read -r tid prompt; do
  echo "=== $ARM a$ATT $tid $(date) ==="
  eval_run_clean "$HOME_DIR" python3 /tmp/lane0drive.py --home $HOME_DIR --tag "$tid" --prompt "$prompt" --timeout 1500 --out "$OUT"
done < /tmp/lane0_prompts.tsv
wc -l $HOME_DIR/plugins/response-verifier/verifier.log > /tmp/h2h_${ARM}_a${ATT}.verifier_after 2>/dev/null || true
echo "BATTERY $ARM a$ATT COMPLETE $(date)"
