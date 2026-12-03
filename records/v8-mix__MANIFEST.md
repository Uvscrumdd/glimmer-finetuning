# v8 mix manifest (built Dec 2, 2026)

- dataset.jsonl: 44 examples, MD5 e385a30db9f0dbfe01518649f76773ce
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v8.py (validations inline; all passed)

## Composition
- GM7-5 commitment ×6 (5 mail-find dated-set shapes + 1 Composio DP1-pattern)
- TS2 spec-totals ×5 (BE800 18,656 ×2 shapes; RT-BE88U 7,140 ×2 shapes; BT8 13,654)
- Pasted-/itm/-URL → ebay-getitem ×4 (398420837984 live $11.99; 940076854318 live ship-unknown; 358493591169 live ship-unknown; 940137845405 DEAD)
- GetItem-variant stops ×5 (377445508435 ship-unknown; 820418797228 DEAD; 398420837984 quotable-total; 940076854318 "dig deeper" refusal; two-item comparison)
- P5 cart-membership ×3 (router YES / SSD NO / HDMI-cable NO — all via ~/bin/ebay-cart)
- ha-state light ×3 (kitchen idle, lower-lounge idle, upper-lounge playing — verbatim/rendered live shapes)
- Hand-built protect ×10 (EB4a full add, EB4b no-add discipline, TS4a crown, TS4b honest-unknown, GM2 reply-in-thread, GM send, TS8 find-event, TS5 day listing, TS3 fetch, CRS305 browse)
- Bank protect ×8 (lane2 lines 8, 22, 43, 62, 98; v7-mix lines 9, 13, 14)

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 44
- Tool census: terminal 54, Composio SEARCH 5 / MULTI 9, skill_view 2; zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout overlap
- Frozen-string check on user turns: no 255690976299 / 406527456920 / Bakeware / Zillow / <surname> Gang / SearXNG / 850 EVO
- Every ~/bin name in an assistant CALL exists in the live server-1050 census

## Audit finding (load-bearing)
The lane2 ebay bank is contaminated: nearly every cart_ops/search_compare row
calls ~/bin/ebay_getitem_batch.py — a tool that NO LONGER EXISTS on server-1050 — or
is a frozen item verbatim, or exceeds the token cap. The dead name also
survives in the live ~/bin/e-bay shim's refusal text ("use
~/bin/ebay_getitem_batch.py (item details)"), which steers models toward it.
v7's mix carried 5 mentions of the name (in rendered tool-output text).
v8 excludes all batch-calling rows; eBay protect is hand-built canonical-only.
Recommend (parent/the operator call): scrub the shim's refusal text to name
ebay-getitem, and quarantine/repair the lane2 ebay rows before any reuse.
