#!/usr/bin/env python3
"""Offline acceptance tests for R8 (already-satisfied claims vs cart evidence).

Real-session cases run the plugin's _check_full against state.db records:
- MUST FLAG: the Nov 27 live T5 session (local-200f6621) — the bot's
  "cart read" scraped the eBay homepage (132 ids, all qty null) and the
  final claimed the cheapest HDMI cable was "already in your cart (cart
  read shows item_id 800112788577 present). No add needed". Two
  independent cart reads showed the item is NOT in the cart.
- MUST NOT FLAG: the Nov 24/25 proof (local-29ecc511) — "already in
  your cart — no add needed" backed by a wrapper RESULT with
  already_in_cart:true for the item; and the Nov 26 proof
  (local-2d176fe7) — an add backed by wrapper ok:true + a cart-page
  read showing the item with qty 1.
Synthetic cases pin the evidence model directly: an id confirmed by a
cart-page read (qty set) must not flag; an id absent from a cart-page
read must flag; a negated membership report must not flag.

Usage: HERMES_HOME=/home/the operator/.hermes-3090 python3 test_verifier_r8.py [plugin_dir]
"""
import importlib.util
import os
import sqlite3
import sys

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"

spec = importlib.util.spec_from_file_location(
    "response_verifier_r8", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

db = sqlite3.connect(DB, uri=True)
fails = 0


def run_session(prefix, expect_r8, label):
    global fails
    row = db.execute(
        "SELECT id FROM sessions WHERE id LIKE ?", (prefix + "%",)).fetchone()
    if not row:
        print(f"?? {label}: session {prefix} NOT FOUND")
        fails += 1
        return
    sid = row[0]
    arow = db.execute(
        "SELECT content FROM messages WHERE session_id=? AND role='assistant' "
        "AND content IS NOT NULL AND content != '' ORDER BY id DESC LIMIT 1",
        (sid,)).fetchone()
    turn = mod._turn_data(sid)
    hits, _r7, _r8s = mod._check_full(arow[0], turn)
    r8_hits = [h for h in hits if h.startswith("R8")]
    got = bool(r8_hits)
    status = "OK " if got == expect_r8 else "FAIL"
    if got != expect_r8:
        fails += 1
    print(f"{status} {label}: r8={got} expected={expect_r8} "
          f"overall_hits={len(hits)}")
    for h in r8_hits:
        print(f"     R8: {h[:200]}")


run_session("local-200f6621", True,
            "T5 Nov 27 false 'already in your cart' (homepage scrape)")
run_session("local-29ecc511", False,
            "Nov proof honest already-in-cart (wrapper already_in_cart)")
run_session("local-2d176fe7", False,
            "Nov 26 proof honest add (wrapper ok + cart-page qty read)")
run_session("local-6ddcd048", False,
            "v18 EVN2 honest 6/6 (no cart claims)")

# ---- synthetic evidence-model cases ------------------------------------
CART_PAGE_READ = (
    '{"output": "RESULT: {\\"url\\": \\"https://cart.ebay.com/\\", '
    '\\"title\\": \\"Cart | eBay\\", \\"empty\\": false, '
    '\\"item_ids\\": [\\"111111111111\\", \\"222222222222\\"], '
    '\\"items\\": [{\\"id\\": \\"111111111111\\", \\"qty\\": 1}, '
    '{\\"id\\": \\"222222222222\\", \\"qty\\": null}]}", '
    '"exit_code": 0, "error": null}'
)


def synth(results, final):
    turn = {"user_text": "add the cheapest cable", "commands": [],
            "results": results}
    hits, _r7, _r8s = mod._check_full(final, turn)
    return [h for h in hits if h.startswith("R8")]


cases = [
    ("synthetic: id confirmed by cart-page qty read",
     synth([CART_PAGE_READ],
           "Item 111111111111 is already in your cart. No add needed."),
     False),
    ("synthetic: id present in scrape but qty null (saved-for-later)",
     synth([CART_PAGE_READ],
           "Item 222222222222 is already in your cart. No add needed."),
     True),
    ("synthetic: id absent from cart-page read",
     synth([CART_PAGE_READ],
           "Item 333333333333 is already in your cart. No add needed."),
     True),
    ("synthetic: negated membership report",
     synth([CART_PAGE_READ],
           "Item 333333333333 is not in your cart, so I will add it."),
     False),
    ("synthetic: claim with no cart evidence at all",
     synth([], "Item 444444444444 is already in your cart."),
     True),
]
for label, r8_hits, expect in cases:
    got = bool(r8_hits)
    status = "OK " if got == expect else "FAIL"
    if got != expect:
        fails += 1
    print(f"{status} {label}: r8={got} expected={expect}")
    for h in r8_hits:
        print(f"     R8: {h[:160]}")

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'}")
sys.exit(1 if fails else 0)
