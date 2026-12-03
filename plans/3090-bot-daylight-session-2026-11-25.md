# Daylight supervised session plan — Wed Nov 25, 2026

Updated by the proactive research run (09:05 ET, Nov 25) after the OpenTable
driver proof landed. Supersedes the 07:05 ET version: Items 1 and 3 and the
prerequisite from that version are DONE, and T3 is no longer excluded.
Nothing below has been run yet.

## Closed since the first version
- **Chrome 2 eBay re-sign-in — DONE.** the operator re-signed in; Womble confirmed
  the cart page loads clean and greets "Hi the operator!". Chrome 2 is again the
  bot's signed-in primary browser; the main-Chrome fallback is no longer
  needed for adds.
- **OpenTable — DONE, driver build proven.** Mouse test passed end-to-end
  (Google click-through, Trattoria Carina, party 2→4, 6:45 PM slot, review
  page, zero Access Denied), and the eBay-pattern driver build then passed
  its supervised bot proof cleanly in 42.6s: Trattoria Carina, Sat Nov 28,
  party of 2, 6:30 PM, stopped at the review/seating screen, no booking,
  no personal data, zero verifier flags. Note: Parc is not on OpenTable
  (it books through Resy) — Trattoria Carina is the test target.
- **Best Buy — SETTLED for now.** Browser route is a NO-GO by experiment:
  control and QUIC-disabled both died with ERR_HTTP2_PROTOCOL_ERROR on the
  Sony XM5 product page; forcing HTTP/1.1 hung forever. API route is a GO
  in principle but blocked at signup: Best Buy will not issue a free
  Developer API key to a free email address (the operator's Gmail was rejected).
  It reopens only if the operator registers with an email on a domain he owns.
  Do not re-run the flag A/B.

## The one remaining session item — Gauntlet pass #2
P2 bar: each task passes twice consecutively. Standing after the overnight
run (Nov 25): T1, T2, T4, T5 each have 1 of 2 passes; T6 has a dry-run pass
only; T3 has 0.

Blockers cleared since the overnight run:
- Verifier R6.3 is verified and live — a truthful "no items were added"
  sign-off no longer flags when no add succeeded, while a session that did
  add still flags that sentence as a denial. T3's overnight failure mode
  is fixed.
- Skill v2.3.9 is synced to all bot homes — every listing presented in a
  ranking must be GetItem-verified that turn. T3 is INCLUDED in pass #2 now.
- Chrome 2 is signed in (above).

Run order (the operator present, prompts handed to him a couple at a time):
1. T1, T2, T4 — no-add tasks, cheap, no WAF heat.
2. T3 retest — shopping judgment, no add, all presented listings verified.
3. ONE T5 add — fresh item-type rotation, one wrapper call, cart verified.
4. Live T6 — "Play some jazz on the garage speaker" (garage only, per
   the operator's music-test rule; never master bedroom / whole lower floor).

Stop rules: any eBay Error Page / 403 stops eBay work for the day (a swat
fails the task regardless of outcome — the operator, Nov 24). No gateway restarts
while one of the operator's bot turns is live.

## Open decisions that are the operator's alone (already put to him in chat)
- Battery swap: the bot's $44.99 Philips pack (3000mWh) is in the cart;
  the operator's own find, listing 336148892976 ($28.99, 3600mWh, charger box,
  free shipping), is not. Adding it is one wrapper call on his word;
  removing the $44.99 pack is a manual eBay click only he can do.
- Best Buy API key: only if he has a domain email (see above).

## What this session does NOT do
No checkout or purchase anywhere, no unattended runs, no training/generation
batches.
