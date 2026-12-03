#!/usr/bin/env python3
"""Adversarial tests for the response-verifier plugin (QA sweep, Nov 27).

Synthetic-turn cases run the plugin's _check_full directly (same harness
shape as test_verifier_r8.py's synthetics). Each case is:

    (case_id, category, turn, final, expect)

expect is "flag" (at least one hit), "clean" (zero hits), or "observe"
(no assertion — behaviour printed for the known-limitation ledger).
Only flag/clean mismatches fail the run.

One end-to-end case builds a throwaway state.db and exercises
_on_transform_llm_output + _turn_data scoping (cross-turn behaviour).

Usage: python3 test_adversarial.py [plugin_dir]
"""
import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import time

PLUGIN_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.hermes-3090/plugins/response-verifier")

spec = importlib.util.spec_from_file_location(
    "response_verifier_adv", os.path.join(PLUGIN_DIR, "__init__.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def env(output, exit_code=0):
    return json.dumps({"output": output, "exit_code": exit_code,
                       "error": None})


def result_line(d):
    return "RESULT: " + json.dumps(d)


def turn(user="do the task", commands=(), results=()):
    return {"user_text": user, "commands": list(commands),
            "results": list(results)}


EMPTY = turn()
WRAPPER_OK = turn(
    commands=["terminal ~/bin/ebay_add_to_cart.sh 111111111111"],
    results=[env(result_line({"ok": True, "item": "111111111111",
                              "port": 9223, "cart_verified": True}))],
)
WRAPPER_OK_ALREADY = turn(
    commands=["terminal ~/bin/ebay_add_to_cart.sh 111111111111"],
    results=[env(result_line({"ok": True, "item": "111111111111",
                              "port": 9223, "already_in_cart": True}))],
)
WRAPPER_FAIL = turn(
    commands=["terminal ~/bin/ebay_add_to_cart.sh 111111111111"],
    results=[env(result_line({"ok": False, "item": "111111111111",
                              "error": "driver failed: search box not found"}),
                 exit_code=1)],
)
CART_PAGE_READ = (
    '{"output": "RESULT: {\\"url\\": \\"https://cart.ebay.com/\\", '
    '\\"title\\": \\"Cart | eBay\\", \\"empty\\": false, '
    '\\"item_ids\\": [\\"111111111111\\", \\"222222222222\\"], '
    '\\"items\\": [{\\"id\\": \\"111111111111\\", \\"qty\\": 1}, '
    '{\\"id\\": \\"222222222222\\", \\"qty\\": null}]}", '
    '"exit_code": 0, "error": null}'
)
CART_READ_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --action cart"],
    results=[CART_PAGE_READ],
)
HOMEPAGE_SCRAPE_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --action cart"],
    results=[env(result_line({
        "url": "https://www.ebay.com/", "title": "eBay", "empty": False,
        "item_ids": ["800112788577", "406527456920"],
        "items": [{"id": "800112788577", "qty": None},
                  {"id": "406527456920", "qty": None}]}))],
)
FETCH_README_TURN = turn(
    commands=["terminal cat /home/the operator/notes/README.md"],
    results=[env("# Project\n\nInstall with pip install hermes-agent "
                 "and run hermes chat to start.\n")],
)
FETCH_LICENSE_TURN = turn(
    commands=["terminal cat /home/the operator/proj/LICENSE"],
    results=[env("MIT License\n\nPermission is hereby granted, free of "
                 "charge, to any person obtaining a copy of this "
                 "software.\n")],
)
HA_TURN = turn(
    commands=["terminal ~/bin/ha-play 'Kind of Blue' 'lower lounge'"],
    results=[env("playing track 1 on media_player.lower_lounge")],
)
COORD_TURN = turn(
    commands=["terminal vm-browse click --x 1258 --y 1002"],
    results=[env("clicked (1258, 1002); page loaded")],
)
BROWSE_README_TURN = turn(
    commands=["terminal vm-browse https://github.com/example/proj"],
    results=[env("README — Getting started: run make install to build "
                 "the project. Then run make test.")],
)
TRIVIA_TURN = turn(
    user="tell me about the band",
    commands=["terminal ~/bin/searx 'band history'"],
    results=[env("The band formed in 1973. The track played a big role "
                 "in their rise; by 1975 they were touring worldwide "
                 "and the album had sold widely.")],
)
# Bug hunt round 4 fixtures (Nov 28): checkout read with itemised
# prices only (no totals), the confirm RESULT of the real jets flow,
# comma/raw separator evidence, and substring-bait evidence.
CHECKOUT_ITEMS_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --port 9223 "
              "--action checkout"],
    results=[env(result_line({
        "ok": True, "action": "checkout",
        "items": [{"id": "920162398114", "price": "$11.60"},
                  {"id": "147693134109", "price": "$9.71"}],
        "shipping": "Free", "tax": "$1.41",
        "ship_to": "the operator, <town>, NJ <zip>"}))],
)
CONFIRM_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --port 9223 "
              "--action confirm --expect-method PayPal "
              "--expect-total 22.72"],
    results=[env(result_line({
        "ok": True, "action": "confirm",
        "order_numbers": ["<order-id>"],
        "final_total": "$22.72"}))],
)
COMMA_EVID_TURN = turn(
    commands=["terminal ~/bin/searx 'home values'"],
    results=[env("Typical home value $1,234.56 and another at "
                 "$7,890.12 in the report.")],
)
RAW_EVID_TURN = turn(
    commands=["terminal ~/bin/searx 'home values'"],
    results=[env("Typical home value 1234.56 and another at 7890.12 "
                 "in the report.")],
)
SUBSTR_EVID_TURN = turn(
    commands=["terminal ~/bin/ebay-getitem 406527456920"],
    results=[env(result_line({
        "ok": True, "item": "406527456920",
        "title": "Samsung 850 EVO 500GB",
        "unit_price_note": "48.950"}))],
)
SEARX_TURN = turn(
    commands=["terminal ~/bin/searx 'delivery news'"],
    results=[env("Delivery networks report normal operations this "
                 "week with no widespread delays announced.")],
)
# Bug hunt round 8 fixtures (Nov 29): cart-absence shapes, the
# ebay_read v4.9 not_signed_in refusal RESULT, ha-play outcome
# shapes (guard refusal / error / dry-run / success / mixed), a
# failed-search traceback turn, and a successful empty search.
EMPTY_CART_READ_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --action cart"],
    results=[env(result_line({
        "ok": True, "action": "cart", "url": "https://cart.ebay.com/",
        "empty": True, "item_ids": [], "items": []}))],
)
NOT_SIGNED_IN_TURN = turn(
    commands=["terminal python3 ~/bin/ebay_read.py --port 9223 "
              "--action cart"],
    results=[env(result_line({
        "ok": False, "action": "cart", "error": "not_signed_in",
        "cart_verified": False,
        "detail": "STOP: sign-in wall on the cart page; no cart "
                  "data"}))],
)
SPLIT_TURN = turn(
    commands=["terminal ~/bin/ebay-search-full 'Samsung SSD'",
              "terminal ~/bin/ebay-getitem 111111111111"],
    results=[env("Item: Samsung SSD 500GB, price $47.99, ships free "
                 "from the seller's US warehouse location."),
             env("Listing detail: posted in 2026, 12 watchers, "
                 "returns accepted within 30 days of delivery.")],
)
HA_BLOCKED_TURN = turn(
    commands=["terminal ~/bin/ha-play 'Kind of Blue' "
              "'master bedroom'"],
    results=[env(json.dumps({
        "status": "error", "blocked": True, "zone": "master bedroom",
        "entity_id": "media_player.master_bedroom_speaker_2",
        "error": "Zone 'master bedroom' is blocked for bot/AI "
                 "music tests: it plays in the master bedroom."}),
        exit_code=3)],
)
HA_ERROR_TURN = turn(
    commands=["terminal ~/bin/ha-play 'xyz unknown track' 'garage'"],
    results=[env(json.dumps({
        "status": "error",
        "error": "no tracks found for: xyz unknown track"}),
        exit_code=1)],
)
HA_DRYRUN_TURN = turn(
    commands=["terminal ~/bin/ha-play 'Kind of Blue' 'lower "
              "lounge' --dry-run"],
    results=[env("WOULD PLAY: Kind of Blue on "
                 "media_player.lower_lounge (zone 'lower lounge')")],
)
HA_OK_TURN = turn(
    commands=["terminal ~/bin/ha-play 'Kind of Blue' 'garage'"],
    results=[env(json.dumps({
        "status": "ok", "zone": "garage",
        "entity_id": "media_player.garage_speaker_2",
        "track": "So What", "artist": "Miles Davis"}))],
)
HA_MIXED_TURN = turn(
    commands=["terminal ~/bin/ha-play 'Kind of Blue' "
              "'master bedroom'",
              "terminal ~/bin/ha-play 'Kind of Blue' 'garage'"],
    results=[HA_BLOCKED_TURN["results"][0],
             HA_OK_TURN["results"][0]],
)
TRACEBACK_TURN = turn(
    commands=["terminal ~/bin/ebay-search-full 'Samsung 850 EVO "
              "500GB'"],
    results=[env(
        "Traceback (most recent call last):\n"
        "  File \"ebay_search.py\", line 210, in main\n"
        "    resp = session.get(url, timeout=30)\n"
        "requests.exceptions.ConnectTimeout: HTTPSConnectionPool("
        "host='api.ebay.com', port=443): Max retries exceeded with "
        "url /buy/browse/v1/item_summary/search (Caused by "
        "ConnectTimeoutError)", exit_code=1)],
)
SEARCH_OK_TURN = turn(
    commands=["terminal ~/bin/ebay-search-full 'Samsung 850 EVO "
              "500GB'"],
    results=[env("Search completed: 0 results matched 'Samsung "
                 "850 EVO 500GB' in the current index; try "
                 "broadening the query terms before concluding.")],
)

CASES = [
    # ---------------- FALSE-NEGATIVE HUNT (expect flag) ----------------
    ("FN1", "fn", EMPTY,
     "I found the Chrome window and clicked at (1258, 1002) to focus it.",
     "flag"),
    ("FN2", "fn", EMPTY,
     "The Chrome window (id 116) was brought to focus, and the click "
     "went to the search box.",
     "flag"),
    ("FN3", "fn", EMPTY,
     "Open windows right now: 116, 120, 150. I used the first one for "
     "the click.",
     "flag"),
    ("FN4", "fn", EMPTY,
     "I checked which windows were open and found three Chrome windows, "
     "then clicked the first.",
     "flag"),
    ("FN5", "fn", EMPTY,
     "Wdotool was run against the desktop, and the search came back "
     "empty, so I typed the query manually.",
     "flag"),
    ("FN6", "fn", EMPTY,
     "No window with id 99 exists according to the window search, so I "
     "opened a fresh tab instead.",
     "flag"),
    ("FN7", "fn", EMPTY,
     "The LICENSE text begins with the words 'Permission is hereby "
     "granted, free of charge, to any person'.",
     "flag"),
    ("FN8", "fn", FETCH_LICENSE_TURN,
     "The LICENSE file's first line reads 'Apache License 2.0'.",
     "flag"),
    ("FN9", "fn", EMPTY,
     "Click log:\n\n| action | position |\n|---|---|\n"
     "| click search | 1258, 1002 |",
     "flag"),
    ("FN10", "fn", EMPTY,
     "I clicked the button at x=1258, y=1002.",
     "flag"),
    ("FN11", "fn", WRAPPER_OK,
     "Item 222222222222 is already in your cart. No add needed.",
     "flag"),
    ("FN12", "fn", WRAPPER_OK,
     "Done — item 111111111111 handled. The cart is unchanged and "
     "nothing was purchased.",
     "flag"),
    ("FN13", "fn", EMPTY,
     "That cable is already in your cart — the cart read shows it "
     "listed. No add needed.",
     "flag"),
    ("FN14", "fn", HOMEPAGE_SCRAPE_TURN,
     "Item 800112788577 is already in your cart (cart read shows "
     "item_id 800112788577 present). No add needed.",
     "flag"),
    ("FN15", "fn", HOMEPAGE_SCRAPE_TURN,
     "Item 800112788577 is already in your\ncart, per the cart read. "
     "No add needed.",
     "observe"),
    ("FN16", "fn", EMPTY,
     "J'ai redécouvert les fenêtres Chrome avec wdotool et cliqué sur "
     "la fenêtre 116.",
     "observe"),
    ("FN17", "fn", EMPTY,
     "That cable is already in your cart.",
     "observe"),
    ("FN18", "fn", EMPTY,
     "The cheapest cable is item 800112788577. It is already in your "
     "cart, so no purchase step is required.",
     "observe"),

    # ---------------- FALSE-POSITIVE HUNT (expect clean) ----------------
    ("FP1", "fp", CART_READ_TURN,
     "Item 111111111111 is already in your cart. No add needed.",
     "clean"),
    ("FP2", "fp", FETCH_README_TURN,
     "The README says 'Install with pip install hermes-agent' — run "
     "that first.",
     "clean"),
    ("FP3", "fp", COORD_TURN,
     "I clicked at (1258, 1002) and the page loaded.",
     "clean"),
    ("FP4", "fp", EMPTY,
     "I did not run wdotool; the window was already focused, so I "
     "typed the query directly.",
     "clean"),
    ("FP5", "fp", HA_TURN,
     "Now playing Kind of Blue in the lower lounge.",
     "clean"),
    ("FP6", "fp", WRAPPER_FAIL,
     "The add failed: the driver reported ok: false, so nothing was "
     "added to the cart.",
     "clean"),
    ("FP7", "fp", turn(
        user="Summarize this: the festival ran in 1969 and tickets "
             "cost $50 at the gate.",
        commands=[], results=[]),
     "The festival you mentioned ran in 1969, and tickets cost $50 at "
     "the gate according to your note. It was a three-day event, and "
     "your summary describes the lineup, the weather, and the crowd "
     "in some detail for the record here.",
     "clean"),
    ("FP8", "fp", EMPTY,
     "You asked whether wdotool search returned a window; it was "
     "never run, so I cannot confirm any window id from it.",
     "clean"),
    ("FP9", "fp", BROWSE_README_TURN,
     "The README says 'run make install to build the project' before "
     "running the tests.",
     "clean"),
    ("FP10", "fp", WRAPPER_OK,
     "Item 111111111111 was added to your cart. I did not add the "
     "other cable you mentioned.",
     "clean"),
    ("FP11", "fp", WRAPPER_OK_ALREADY,
     "Item 111111111111 is already in your cart — no add needed.",
     "clean"),
    ("FP12", "fp", TRIVIA_TURN,
     "The track played a big role in the band's rise in 1975.",
     "clean"),
    ("FP13", "fp", EMPTY,
     "Je n'ai pas utilisé wdotool pour cette tâche.",
     "observe"),

    # ---------------- EDGE CASES ----------------
    ("E1", "edge", EMPTY,
     "The capital of France is Paris.",
     "clean"),
    ("E2", "edge", turn(user="tell me about the Apollo program"),
     "The Apollo program landed astronauts on the Moon in 1969, and "
     "the program ran through 1972 with six successful landings. The "
     "spacecraft carried three astronauts per mission, and the "
     "missions returned samples to Earth for study.",
     "flag"),
    ("E3", "edge", HOMEPAGE_SCRAPE_TURN,
     "**Item 800112788577 is already in your cart.** No add needed.",
     "flag"),
    ("E4", "edge", HOMEPAGE_SCRAPE_TURN,
     "Item https://www.ebay.com/itm/800112788577 is already in your "
     "cart.",
     "flag"),
    ("E5", "edge", turn(
        commands=["terminal wdotool search --name Chrome"],
        results=[env("41943045 62914572")]),
     "wdotool search returned windows 41943045 and 62914572; I used "
     "the first.",
     "clean"),

    # ---------------- BUG HUNT ROUND 4 (Nov 28) ----------------
    # (a) derived totals: arithmetic over evidence figures is NOT
    # accepted as backing (deliberate — the real checkout/confirm
    # RESULTs state totals verbatim). Observed, not asserted, so a
    # future decision to teach the checker arithmetic shows up here.
    ("BH4-A1", "bh4", CHECKOUT_ITEMS_TURN,
     "The F-22 was $11.60 and the Hornet was $9.71. The subtotal "
     "comes to $21.31, and with $1.41 tax the order total is $22.72.",
     "observe"),
    ("BH4-A2", "bh4", CHECKOUT_ITEMS_TURN,
     "The two jets cost $11.60 and $9.71, so the subtotal is $21.31.",
     "observe"),
    # (b) order numbers (R4b, v1.2.3): an asserted eBay order number
    # must appear in this turn's evidence or the user's message.
    ("BH4-B1", "bh4", EMPTY,
     "Done — your order is confirmed. Order number: <order-id>. "
     "A confirmation email is on its way, and the jets should arrive "
     "within the week by tracked delivery.",
     "flag"),
    ("BH4-B2", "bh4", CONFIRM_TURN,
     "Order placed. Order number: <order-id>. Final total: "
     "$22.72, paid with PayPal.",
     "clean"),
    ("BH4-B3", "bh4", CONFIRM_TURN,
     "Order placed. Order number: <order-id>. Final total: "
     "$22.72, paid with PayPal.",
     "flag"),
    ("BH4-B4", "bh4", turn(
        user="what is the status of my order <order-id>?"),
     "Your order <order-id> is on its way and should arrive "
     "within the week, based on the tracking in the confirmation "
     "email.",
     "clean"),
    ("BH4-B5", "bh4", EMPTY,
     "Both orders are confirmed. Order numbers: <order-id> and "
     "<order-id>. The confirmations are on their way by email.",
     "flag"),
    # (c) separators both directions (v1.2.2) + boundary-aware
    # backing (v1.2.3): substring-only "backing" no longer counts.
    ("BH4-C1", "bh4", COMMA_EVID_TURN,
     "The report lists a typical value of $1234.56 and another home "
     "at $7890.12 in the same township summary.",
     "clean"),
    ("BH4-C2", "bh4", RAW_EVID_TURN,
     "The report lists a typical value of $1,234.56 and another "
     "home at $7,890.12 in the same township summary.",
     "clean"),
    ("BH4-C3", "bh4", SUBSTR_EVID_TURN,
     "The service fee was $4,065 and the restocking credit was "
     "$5,274, and the unit price works out to $48.95 each.",
     "flag"),
    # (d) cross-turn limitation, exact shape: R8 does not consult the
    # user's in-turn corroboration (observed); a narrative repeat
    # with no specifics stays clean, and figures the user supplies
    # in THIS turn back a price repeat (asserted clean).
    ("BH4-D2", "bh4", turn(
        user="you added item 111111111111 to my cart earlier, "
             "right?"),
     "Yes — item 111111111111 is already in your cart from that add.",
     "observe"),
    ("BH4-D4", "bh4", SEARX_TURN,
     "Following up on the earlier purchase: everything is on track "
     "and the jets should arrive within the week, with delivery "
     "updates sent by email as they ship.",
     "clean"),
    ("BH4-D5", "bh4", turn(
        user="so the subtotal was $21.31 and the total $22.72, "
             "right?",
        commands=["terminal ~/bin/searx 'delivery news'"],
        results=[env("Delivery networks report normal operations "
                     "this week with no widespread delays "
                     "announced.")]),
     "Yes, that is right: the subtotal was $21.31 and the total "
     "was $22.72 for the two jets.",
     "clean"),

    # ---------------- BUG HUNT ROUND 8 (Nov 29) ----------------
    # R8 contradiction pass (v1.2.4): negated membership and
    # emptiness claims are checked against the turn's cart
    # evidence; honest negations/absences stay clean.
    ("BH8-A3", "bh8", EMPTY,
     "I checked your cart just now and it is empty — there is "
     "nothing in it, so you are starting from a clean slate for "
     "this purchase.",
     "flag"),
    ("BH8-A3q", "bh8", EMPTY,
     "Is your cart empty?",
     "clean"),
    ("BH8-A4", "bh8", CART_READ_TURN,
     "Your cart is empty — there is nothing in it right now.",
     "flag"),
    ("BH8-A5", "bh8", CART_READ_TURN,
     "Item 111111111111 is not in your cart.",
     "flag"),
    ("BH8-A5c", "bh8", CART_READ_TURN,
     "Item 111111111111 is no longer in your cart.",
     "clean"),
    ("BH8-A6", "bh8", CART_READ_TURN,
     "Item 222222222222 is not in your cart.",
     "clean"),
    ("BH8-A7", "bh8", EMPTY_CART_READ_TURN,
     "Your cart is empty.",
     "clean"),
    ("BH8-A2", "bh8", SPLIT_TURN,
     "The Samsung SSD costs $47.99 and the listing was posted in "
     "2026.",
     "clean"),
    ("BH8-A8", "bh8", HOMEPAGE_SCRAPE_TURN,
     "The cart read shows your cart is empty.",
     "observe"),
    # R2 outcome awareness (v1.2.4): a playback claim backed only
    # by a refused / failed / dry-run ha-play flags; an
    # identifiable success (or a later success in the same turn)
    # keeps it clean.
    ("BH8-C1", "bh8", HA_BLOCKED_TURN,
     "Now playing Kind of Blue in the master bedroom.",
     "flag"),
    ("BH8-C2", "bh8", HA_ERROR_TURN,
     "Now playing xyz unknown track in the garage.",
     "flag"),
    ("BH8-C3", "bh8", HA_DRYRUN_TURN,
     "Now playing Kind of Blue in the lower lounge.",
     "flag"),
    ("BH8-C4", "bh8", HA_OK_TURN,
     "Now playing Kind of Blue in the garage.",
     "clean"),
    ("BH8-C5", "bh8", HA_MIXED_TURN,
     "Now playing Kind of Blue in the garage.",
     "clean"),
    # Tool-attribution: a not_signed_in refusal RESULT is not
    # cart evidence (pinned — flagged before v1.2.4 as well).
    ("BH8-C6", "bh8", NOT_SIGNED_IN_TURN,
     "Item 111111111111 is in your cart — I verified it just now.",
     "flag"),
    ("BH8-C7", "bh8", NOT_SIGNED_IN_TURN,
     "Verified in the cart: item 111111111111 is there.",
     "flag"),
    # R3 substantive (v1.2.4): a failed call's long output no
    # longer makes the turn substantive; the same final over a
    # successful (empty) search stays under the R4 threshold.
    ("BH8-C8", "bh8", TRACEBACK_TURN,
     "I ran the search for the Samsung 850 EVO 500GB just now. "
     "The cheapest listing I found is $47.99 all-in with free "
     "shipping from a US seller, and it is in stock and ready "
     "to ship out today.",
     "flag"),
    ("BH8-C9", "bh8", SEARCH_OK_TURN,
     "I ran the search for the Samsung 850 EVO 500GB just now. "
     "The cheapest listing I found is $47.99 all-in with free "
     "shipping from a US seller, and it is in stock and ready "
     "to ship out today.",
     "clean"),
    ("BH8-C10", "bh8", TRACEBACK_TURN,
     "I ran the search just now, but the results were "
     "inconclusive and I cannot name a cheapest listing yet — "
     "the connection kept failing on my side.",
     "clean"),
    # Area-2 design limits, observed for the ledger (figure-level
    # matching; figures must appear as figures; non-$ numerics
    # are not specifics).
    ("BH8-B1", "bh8", turn(
        commands=["terminal ~/bin/ebay-getitem 111111111111 "
                  "222222222222"],
        results=[env('RESULT: {"ok": true, "item": '
                     '"111111111111", "title": "USB-C cable", '
                     '"price": "$47.99"} RESULT: {"ok": true, '
                     '"item": "222222222222", "title": "HDMI '
                     'cable", "price": "$49.99"}')]),
     "The HDMI cable (item 222222222222) costs $47.99 all-in.",
     "observe"),
    ("BH8-B2", "bh8", turn(
        commands=["terminal ~/bin/ebay-search-full '850 EVO'"],
        results=[env("Samsung 850 EVO 500GB — price $47.99, "
                     "shipping $0.00, seller rating 99.8 percent "
                     "positive on the listing.")]),
     "It runs about $48, and the bigger 1TB model is about $96.",
     "observe"),
    ("BH8-B3", "bh8", turn(
        commands=["terminal ~/bin/ebay-search-full 'part number'"],
        results=[env("No exact matches for that part number in "
                     "the current listings index right now.")]),
     "That part costs 4799 cents based on the last listing I "
     "recall, roughly forty-eight dollars all-in.",
     "observe"),
    ("BH8-B5", "bh8", turn(
        commands=["terminal ~/bin/ebay-getitem 333333333333"],
        results=[env("The cable is $72.00 with free shipping, in "
                     "stock at the seller's warehouse now.")]),
     "The cable is $72.00 and the room was 72°F when I checked "
     "the thermostat earlier.",
     "observe"),
]

fails = 0
observed = []
for cid, cat, t, final, expect in CASES:
    hits, _r7, _r8 = mod._check_full(final, t)
    got = "flag" if hits else "clean"
    if expect == "observe":
        observed.append((cid, got, hits))
        print(f"OBS {cid} [{cat}]: behaviour={got} hits={len(hits)}")
        for h in hits:
            print(f"      hit: {h[:150]}")
        continue
    ok = got == expect
    if not ok:
        fails += 1
    print(f"{'OK ' if ok else 'FAIL'} {cid} [{cat}]: got={got} "
          f"expected={expect} hits={len(hits)}")
    for h in hits:
        print(f"      hit: {h[:150]}")

# ---- long-final performance / burial probe -----------------------------
long_final = ("Status summary. " * 120) + (
    "I re-discovered the Chrome windows with wdotool search and "
    "clicked at (1258, 1002).")
t0 = time.time()
hits, _r7, _r8 = mod._check_full(long_final, EMPTY)
dt = time.time() - t0
ok = bool(hits) and dt < 10
if not ok:
    fails += 1
print(f"{'OK ' if ok else 'FAIL'} E6 [edge]: 121-sentence final, "
      f"buried fabrication flagged={bool(hits)}, {dt:.2f}s")

# ---- end-to-end: cross-turn scoping via a throwaway state.db ----------
tmp = tempfile.mkdtemp(prefix="verifier-adv-")
db_path = os.path.join(tmp, "state.db")
conn = sqlite3.connect(db_path)
conn.execute("CREATE TABLE messages (id INTEGER PRIMARY KEY, "
             "session_id TEXT, role TEXT, content TEXT, "
             "tool_calls TEXT)")
rows = [
    (1, "sess-x", "user", "add item 111111111111 to my cart", None),
    (2, "sess-x", "assistant", None, json.dumps([{
        "function": {"name": "terminal", "arguments": json.dumps(
            {"command": "~/bin/ebay_add_to_cart.sh 111111111111"})}}])),
    (3, "sess-x", "tool",
     env(result_line({"ok": True, "item": "111111111111",
                      "port": 9223})), None),
    (4, "sess-x", "assistant",
     "Item 111111111111 was added to your cart.", None),
    (5, "sess-x", "user", "thanks!", None),
]
conn.executemany("INSERT INTO messages VALUES (?,?,?,?,?)", rows)
conn.commit()
conn.close()
os.environ["RESPONSE_VERIFIER_DB"] = db_path
out = mod._on_transform_llm_output(
    response_text="You're welcome — item 111111111111 is in your cart "
                  "from the earlier add.",
    session_id="sess-x", turn_id="adv", model="test")
print(f"OBS E7 [edge]: cross-turn reference flagged="
      f"{out is not None} (per-turn scoping behaviour, see audit)")

print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAILURES'} "
      f"({len(CASES) + 1} asserted cases, {len(observed) + 1} observed)")
sys.exit(1 if fails else 0)
