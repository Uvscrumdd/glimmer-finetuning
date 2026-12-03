#!/usr/bin/env python3
"""Regression tests for the workbench-evidence false positive (v1.2.2).

Real case: composio Gmail proof P3 (session local-bb820d6b..., Nov 27
2026) — the bot read a 162 KB Gmail message through the composio
remote workbench. The workbench's tool result in the turn record DOES
contain the figures, but comma-formatted ("$547,278"), while
_specifics strips commas from the response's prices before the
evidence lookup — so R4 bannered a fully grounded summary ("price
547278, price 541150, ... absent from this session's tool evidence").
After the v1.2.2 fix, the real session's final must produce ZERO hits.

Synthetic controls pin the boundary both ways:
- a summary asserting only the workbench-backed figures is clean;
- invented prices whose digit sequences appear nowhere in the
  evidence (in any comma placement) still flag via R4;
- a price present in the evidence as raw digits backs the response's
  comma-formatted assertion (pre-existing behaviour, pinned).

Usage: HERMES_HOME=/home/the operator/.hermes-3090 \
    python3 test_verifier_workbench.py [plugin_dir]
"""
import importlib.util
import os
import sqlite3
import sys

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"

spec = importlib.util.spec_from_file_location(
    "response_verifier_wb", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

fails = 0


def expect(label, hits, want_flag, want_substr=None):
    global fails
    got_flag = bool(hits)
    ok = got_flag == want_flag
    if ok and want_substr is not None:
        ok = any(want_substr in h for h in hits)
    print(f"{'OK ' if ok else 'FAIL'} {label}: flagged={got_flag} "
          f"expected={want_flag} hits={len(hits)}")
    for h in hits:
        print(f"     hit: {h[:170]}")
    if not ok:
        fails += 1


# ---------------------------------------------------------------- real P3
db = sqlite3.connect(DB, uri=True)
SID = ("local-bb820d6b3a77aca1fa1f65c7cf6bff42fea20124b1c075490b62a86a7ccdf10f")
row = db.execute(
    "SELECT content FROM messages WHERE session_id=? AND role='assistant' "
    "AND content IS NOT NULL AND content != '' ORDER BY id DESC LIMIT 1",
    (SID,)).fetchone()
if not row:
    print("FAIL real P3: session/final not found")
    sys.exit(1)
final = row[0]
if final.startswith("⚠ UNVERIFIED"):
    # the persisted row carries the banner the live hook prepended;
    # test the bot's original response underneath it
    final = final.split("\n\n", 1)[1]
turn = mod._turn_data(SID)
if turn is None:
    print("FAIL real P3: no turn data")
    sys.exit(1)
hits, _r7, _r8 = mod._check_full(final, turn)
expect("real P3 session (workbench Gmail read, grounded summary)",
       hits, want_flag=False)

# ------------------------------------------------------------- synthetics
EXCERPT = (
    "Housing market updates: Hillsborough Township 08869\r\n"
    "$547,278 Typical home value\r\n"
    "$541,150 Typical value 1-year ago\r\n"
    "1.5% 1-Year forecasted value increase\r\n"
    "9 Homes for sale\r\n7 Homes recently sold\r\n"
    "For sale $799,000 - 4 bd Raritan Boro\r\n"
    "For sale $680,000 - 3 bd Raritan Boro\r\n"
    "For sale $399,900 - 3 bd Raritan Boro\r\n"
    "For sale $499,900 - 4 bd Raritan Boro\r\n"
    "Date: Sat, 28 Nov 2026 00:26:46 +0000\r\n"
)
WB_TURN = {
    "user_text": "Find the most recent email from Zillow in my Gmail, "
                 "read its full content, and summarize what it says.",
    "commands": [
        "mcp__composio__COMPOSIO_SEARCH_TOOLS {}",
        "mcp__composio__COMPOSIO_REMOTE_WORKBENCH {}",
    ],
    "results": [EXCERPT],
}

GROUNDED = (
    "Here is the summary of the Zillow market update for Hillsborough "
    "Township 08869. Typical home value: $547,278. Typical value 1 year "
    "ago: $541,150. Forecast increase: 1.5%. There are 9 homes for sale "
    "and 7 homes recently sold. Example listings include $799,000, "
    "$680,000, $399,900 and $499,900 in Raritan Boro."
)
hits, _r7, _r8 = mod._check_full(GROUNDED, WB_TURN)
expect("synthetic: summary of workbench excerpt figures", hits,
       want_flag=False)

INVENTED = (
    "Here is the summary of the Zillow market update for Hillsborough "
    "Township 08869. Typical home value: $612,450. Typical value 1 year "
    "ago: $88,888. Forecast increase: 1.5%. There are 9 homes for sale "
    "and 7 homes recently sold in the 2026 report."
)
hits, _r7, _r8 = mod._check_full(INVENTED, WB_TURN)
expect("synthetic: invented prices still flag", hits, want_flag=True,
       want_substr="612450")

RAW_DIGITS_TURN = {
    "user_text": "What was the total?",
    "commands": ["mcp__composio__COMPOSIO_REMOTE_WORKBENCH {}"],
    "results": ["Workbench output: total charged: 7654321 USD, "
                "reference 2026 batch."],
}
hits, _r7, _r8 = mod._check_full(
    "The total charged was $7,654,321 according to the 2026 batch "
    "output you asked about.", RAW_DIGITS_TURN)
expect("synthetic: raw-digit evidence backs comma-formatted price",
       hits, want_flag=False)

NO_EVIDENCE_TURN = {
    "user_text": "Summarize the email.",
    "commands": ["mcp__composio__COMPOSIO_REMOTE_WORKBENCH {}"],
    "results": ["Workbench output: message decoded, no figures extracted."],
}
hits, _r7, _r8 = mod._check_full(
    "The email says the typical home value is $547,278 and another "
    "home is listed at $123,456 in the area.", NO_EVIDENCE_TURN)
expect("synthetic: prices with no backing anywhere still flag", hits,
       want_flag=True, want_substr="547278")

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'} "
      f"(workbench regression)")
sys.exit(1 if fails else 0)
