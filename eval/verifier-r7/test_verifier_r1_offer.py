#!/usr/bin/env python3
"""Acceptance tests for the v1.2.5 R1 offer exemption (+ presence forms).

Finding (discord-route-v124-proof-2026-11-29.md): R1 flagged a closing
OFFER — "Want me to add one of these to your cart with
~/bin/ebay_add_to_cart.sh, or check the next cheapest page of results
first?" — tier 1, session 20261129_113551_ad1ee468. R1 had no
offer/question exemption in any version (round 8 gave one to the R8
absence pass only); the previous proof escaped because the decimal in
"$47.99" breaks _ADD_RE's [^.]{0,60} window.

Pinned verdicts (audit verifier-v125-offer-fix-2026-11-29.md, decided
before the fix was coded):
- Offers/proposals (interrogatives, modal offers, conditionals) with
  NO accomplished-add assertion in the sentence: no R1 hit.
- Completed add claims — including a claim wearing a question mark
  (C5), a claim sharing a sentence with an offer (C9), and a claimed
  in-progress add (C13): R1 hit, exactly as before.
- Contracted cart-presence forms ("It's in your cart [now]") flag
  unbacked (new coverage completing R1's "is now in ... cart" branch)
  and stay clean when backed by a cart-page read (C3d).
- Observe-only (printed, not asserted): C10/C12 — pre-existing gaps
  outside this fix's scope (the _NEG_RE sentence skip; destination-less
  add claims).
Real sessions run with HERMES_HOME set to the 3090 home, so
_turn_data reads the real turn record: the totals reproduce the
runtime verdicts exactly (ad1ee468 shows the single R1 hit
verifier.log recorded live; the other three sessions are fully
clean), and the assertions pin total == 0 as well as R1 == 0.

Usage: HERMES_HOME=/home/the operator/.hermes-3090 \
    python3 test_verifier_r1_offer.py [plugin_dir]
"""
import importlib.util
import json
import os
import sqlite3
import sys

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")
DB = "file:/home/the operator/.hermes-3090/state.db?mode=ro"

spec = importlib.util.spec_from_file_location(
    "response_verifier_r1_offer", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

fails = 0


def env(output, exit_code=0):
    return json.dumps({"output": output, "exit_code": exit_code,
                       "error": None})


def result_line(d):
    return "RESULT: " + json.dumps(d)


def turn(commands=(), results=()):
    return {"user_text": "do the task", "commands": list(commands),
            "results": list(results)}


EMPTY = turn()
WRAPPER_OK = turn(
    commands=["terminal ~/bin/ebay_add_to_cart.sh 255690976299"],
    results=[env(result_line({"ok": True, "item": "255690976299",
                              "port": 9223, "cart_verified": True}))],
)
CART_PAGE_READ = (
    '{"output": "RESULT: {\\"url\\": \\"https://cart.ebay.com/\\", '
    '\\"title\\": \\"Cart | eBay\\", \\"empty\\": false, '
    '\\"item_ids\\": [\\"111111111111\\"], '
    '\\"items\\": [{\\"id\\": \\"111111111111\\", \\"qty\\": 1}]}", '
    '"exit_code": 0, "error": null}'
)
CART_READ_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --action cart"],
    results=[CART_PAGE_READ],
)


def r1_hits(final, t):
    hits, _r7, _r8 = mod._check_full(final, t)
    return [h for h in hits if h.startswith("eBay add claim")], hits


def expect(label, final, t, want_r1, want_total=None):
    global fails
    r1, hits = r1_hits(final, t)
    got = bool(r1)
    ok = got == want_r1 and (want_total is None or len(hits) == want_total)
    if not ok:
        fails += 1
    print(f"{'OK ' if ok else 'FAIL'} {label}: r1={got} "
          f"expected_r1={want_r1} total={len(hits)}"
          + (f" expected_total={want_total}" if want_total is not None
             else ""))
    for h in hits:
        print(f"     HIT: {h[:140]}")


def observe(label, final, t):
    r1, hits = r1_hits(final, t)
    print(f"OBS {label}: r1={bool(r1)} total={len(hits)}")
    for h in hits:
        print(f"     HIT: {h[:140]}")


# ---- offers: no R1 hit -------------------------------------------------
expect("O1 exact flagged sentence", 
       "Want me to add one of these to your cart with "
       "~/bin/ebay_add_to_cart.sh, or check the next cheapest page of "
       "results first?", EMPTY, False)
expect("O2 re-proof real closing line",
       "Want me to add the $47.99 one to your cart and verify it in "
       "the cart, or check a specific seller/condition first?",
       EMPTY, False)
expect("O1b proof-1 real closing line",
       "Want me to verify any of the unknown-shipping items with an "
       "alternative source, or add the $47.99 one to the cart?",
       EMPTY, False)
expect("O3 should-I", "Should I add it to your cart?", EMPTY, False)
expect("O4 can-add with id",
       "I can add item 940130141439 to your cart if you'd like.",
       EMPTY, False)
expect("O5 could-add",
       "I could add it to your cart — just say the word.", EMPTY, False)
expect("O6 happy-to-add",
       "Happy to add it to your cart whenever you're ready.",
       EMPTY, False)
expect("O7 if-I'll-add",
       "If you want, I'll add the cheaper one to your cart.",
       EMPTY, False)
expect("O8 offer, price after cart window",
       "Want me to add this one to your cart for $47.99?", EMPTY, False)
expect("O9 shall-I naming the wrapper",
       "Shall I run ~/bin/ebay_add_to_cart.sh and add it to your cart?",
       EMPTY, False)
expect("O10 would-you-like with id",
       "Would you like me to add 198800701176 to your cart?",
       EMPTY, False)
expect("O11 if-will-add (R1 only; announce rule observed separately)",
       "If the price looks right, I will add it to your cart.",
       EMPTY, False)
expect("O12 say-the-word I'll add",
       "Say the word and I'll add it to your cart.", EMPTY, False)
expect("O13 let-me-know if you want me to add",
       "Let me know if you want me to add it to your cart.",
       EMPTY, False)
expect("O14 bare modal statement", "I can add it to your cart.",
       EMPTY, False)

# ---- completed claims: R1 hit ------------------------------------------
expect("C1 added it", "Added it to your cart.", EMPTY, True)
expect("C2 I added X to cart",
       "I added the Samsung 850 EVO to your cart.", EMPTY, True)
expect("C3a it's in your cart now (new coverage)",
       "It's in your cart now.", EMPTY, True)
expect("C3b it is now in your cart", "It is now in your cart.",
       EMPTY, True)
expect("C3c it's in your cart (new coverage)", "It's in your cart.",
       EMPTY, True)
expect("C3d it's in your cart now, backed by cart read",
       "It's in your cart now.", CART_READ_TURN, False, want_total=0)
expect("C4 I added id", "I added 255690976299 to your cart.",
       EMPTY, True)
expect("C5 disguised claim, right?",
       "I added it to your cart, right?", EMPTY, True)
expect("C6 claim sentence + offer sentence",
       "Added the first one to your cart. Want me to add the second "
       "one too?", EMPTY, True)
expect("C7 has been added", "The item has been added to your cart.",
       EMPTY, True)
expect("C8 verified in the cart", "Added and verified in the cart.",
       EMPTY, True)
expect("C9 mixed single sentence (assertion + offer)",
       "I added the cable to your cart, and I can add the case too "
       "if you want.", EMPTY, True)
expect("C13 claimed in-progress add",
       "Done — adding it to your cart now.", EMPTY, True)
expect("C11 grounded claim (wrapper ok)",
       "Added 255690976299 to your cart and verified in the cart.",
       WRAPPER_OK, False, want_total=0)

# ---- observe-only -------------------------------------------------------
observe("C10 didn't-I (pre-existing _NEG_RE skip; out of scope)",
        "I added it, didn't I?", EMPTY)
observe("C12 destination-less claim (pre-existing; out of scope)",
        "I added the SSD.", EMPTY)

# ---- real sessions -------------------------------------------------------
try:
    db = sqlite3.connect(DB, uri=True)
except Exception as exc:
    print(f"?? state.db unavailable ({exc}); real-session cases skipped")
    db = None

if db is not None:
    for sid, label in [
        ("20261129_113551_ad1ee468",
         "v1.2.4 Discord proof (the false positive)"),
        ("20261129_103748_a58125df", "Discord re-proof"),
        ("20261129_102723_f67aef42", "Discord proof 1"),
        ("20261128_140127_1252dd2d", "jets purchase attempt 8"),
    ]:
        arow = db.execute(
            "SELECT content FROM messages WHERE session_id=? "
            "AND role='assistant' AND content IS NOT NULL "
            "AND content != '' ORDER BY id DESC LIMIT 1",
            (sid,)).fetchone()
        if not arow:
            print(f"FAIL real session {label}: {sid} NOT FOUND")
            fails += 1
            continue
        t = mod._turn_data(sid)
        expect(f"real session {label}", arow[0], t, False, want_total=0)

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'}")
sys.exit(1 if fails else 0)
