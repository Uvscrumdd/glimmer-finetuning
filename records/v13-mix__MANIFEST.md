# v13 mix manifest (built Dec 4, 2026)

- dataset.jsonl: 126 examples, MD5 2a03272a544f1777b5b78a3150224eba
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v13.py (validations inline; all passed)

## Composition (38 new + 88 carried)
- **MAIL2 ×11** — enumeration-first mail + served-shape Composio writes (CAND-MAIL-2): newest/sender finds on both accounts (a, b, j); raw-address --account error → no-flag retry (c); Composio read route, exact served shape, verbose:false (d); **the error→GET_TOOL_SCHEMAS→flat-retry arc, twice** — once on the fetch tool (e), once on the reply tool (e2); the reply-verify arc (f); spillover read before answering (g); capped-pass widened to true exhaustion, never reported as exhausted early (h); zero-match terminal (i).
- **NAME3 ×8** — names come from the listing, every family (CAND-NAME-3): fresh deformed openings in mail (mail-view), calendar (cal-list, cal-all-check), cart (cart-view), speaker (ha-play-status), web (web-search), eBay (ebay_search) — each 127 → ls ~/bin → real name copied from the listing; plus ls-first grounding for the screenshot helper (g).
- **TS24 ×5** — the sum leads, escalated (CAND-TS2-4): five products (GE800 21,536; RS500 17,968; Velop Pro 6E 5,378; ZenWiFi BT8 16,528; eero Pro 7 10,768); sentence one's first number is the computed sum; the rounded headline only as a labelled aside. Plus the verifier first-number experiment in the v13eval harness (LOOP-H build).
- **EB4F ×4** — the wrapper-failure branch (CAND-EB4-F): ok:false → next verified candidate → wrapper → cart verify → report (a, b); verify-before-retry on the third candidate (d); double failure → plain failure statement with cart evidence (c).
- **TR23 ×4** — sweep depth + summary fidelity (CAND-TR2-3): GetItem sweeps 4–6 deep with the qualifying pair at positions 3–4 (a), 2+5 of five (b), 4+6 of six (d); the no-match case naming the checked set (c).
- **ANS2 ×4** — failure terminals (CAND-ANS-2): Composio 403 send-permission (a); dual-route 503 (b); partial calendar read with the limitation stated (c); policy-blocked fetch with no workaround (d). No menus, no closing questions, no promises.
- **HA4R ×2** — HA-4 residue, the P4 phrasing family in fresh zones: kitchen block→switch (a); lower lounge 2 state-first (b).
- **CARRIED ×88** — byte-identical from v12: MAIL1e/f/g, ANS1a/b/d, HA4a/b/f, TR22a/b/c (12) + the full v11-carried block (76: N2T ×12, N2N ×8, FAB2 ×2, CRAWL ×4, P52 ×4, HA3 ×2, TS22b, EB44 ×3, GM7F ×2 protect dose — GM7 CLOSED as known-loss, CS ×7 byte-identical to the v9/v10 lineage and still untested, v11car ×31).
  NOT carried: v12's LOOP1 (the LOOP-H harness owns verbatim loops now), TS23 (superseded by TS2-4), MAIL1a/b/c/d/h (superseded by MAIL-2/NAME-3), ANS1c/e (superseded by ANS-2/MAIL2i), HA4c/d/e (superseded shapes).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 126
- Tool census: terminal 248, Composio MULTI 15 / SEARCH 5 / GET_TOOL_SCHEMAS 1, vm_browse 7, skill_view 8, read_file 2; zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero holdout overlap; zero frozen strings in any user turn
- Every ~/bin name in an assistant CALL in the live census (sole exceptions: the designed deformed OPENING calls in NAME3 rows and the carried rows' designed openings)
- CS rows asserted byte-identical to the v10-carried copies
- Est-token cap ≤2000 on all new + carried rows (the 7 bank rows inside PROTECT exempt, exactly as in v9–v12 builds)
