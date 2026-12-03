# Alias + Skill Cleanup — 2026-12-02

Task opened. Two server-1050-side closures:
1. Alias ~/bin/ebay-cart-check → ~/bin/ebay-cart (newest phantom name, first reach in session 20261202_125223_436f5716).
2. Clean garbled prose in the live 3090 home-assistant SKILL.md left by the Dec 1 --allow-bedroom scrub.

## Phase 0 — context
- [x] Read verifier-ebaycart-pattern-2026-12-02.md — ebay-cart-check was the FIRST reach in fresh session 20261202_125223_436f5716 (127) before `ls` discovery recovered to ~/bin/ebay-cart. Ground truth cart: GT-BE98 Pro 168471287902 @ $409.99, subtotal 409.99. House shim style proven same day: ~/bin/ha-status (bash, header + `exec "$HOME/bin/ha-state" "$@"`, 755).
- [x] Read phantom-tool-fixes-2026-12-02.md — garbled prose note: live home-assistant SKILL.md has sentences with holes + two empty code fences around the blocked-zones paragraphs (Dec 1 scrub residue). Live skill md5 after the Dec 2 ha-state section insert: 544b9783cffc979db82f0cb6a5135ff4; pre-edit backups live in ~/skill-backups-20261202/ on server-1050. Eval homes: 11 (incl. lane0eval + v6eval, which received the skill fresh in that task).

## Phase 1 — ebay-cart-check alias — DONE (Dec 2, ~12:55 ET)
- [x] browser-vm calm: load 0.20/0.26/0.33, CDP 9223 answering Chrome/157. Sole browser worker.
- [x] Created ~/bin/ebay-cart-check (769 bytes, 755) on server-1050 — house shim style mirrored from ha-status: header records the 20261202_125223_436f5716 first-reach that motivated it; body `exec "$HOME/bin/ebay-cart" "$@"`.
- [x] PROVEN: alias output byte-identical to ~/bin/ebay-cart run back-to-back — `{"ok": true, "cart_verified": true, "item_count": 1, "items": [{"id": "168471287902", "qty": 1, "title": "ASUS - ROG Rapture GT-BE98 Pro BE30000 Quad-Band Wi-Fi 7 Gaming Router - Black", "price": 409.99, "shipping": 0.0}], "subtotal": 409.99, "page_url": "https://cart.ebay.com/"}`. Exact ground-truth match; two consecutive reads identical → read-only, cart unchanged. The exact first reach that 127'd now lands on the real read-only tool.

## Phase 2 — home-assistant skill prose cleanup — DONE (Dec 2, ~12:57 ET)
- [x] Read the whole live SKILL.md first (8,292 bytes, md5 544b9783… — matched the phantom-fixes record exactly)
- [x] Pre-cleanup copy backed up: ~/skill-backups-20261202/home-assistant-SKILL-pre-cleanup-20261202.md (alongside the existing Dec 1/Dec 2 backups)
- [x] Rewrote ONLY the garbled passages (diff vs backup = exactly 4 hunks, everything else byte-identical — zone map, ha-state section, stop-music, rules, volume/automation notes untouched):
  1. Top blocked-zones block: heading "Blocked zones need a flag" + spliced sentence + hole text ("translating his words into the flag is YOUR job") + empty code fence + fragments → clean prose: the script refuses master bedroom / whole lower floor / whole house (exit 3), the refusal is unconditional — wording, asker, and anything added to the command change nothing; a blocked zone never plays through ha-play; the operator plays it himself in the HA/MA app; tests use lower lounge or garage only; a refusal is reported in plain words with a safe-zone ask.
  2. `<zone>` argument bullet: dangling fragment "(master bedroom…) in this request" → "The blocked zones (…) always refuse — see the blocked-zones rule above."
  3. Zone list ×3: "(BLOCKED by the zone guard unless the operator explicitly asks for it — see below)" → "(BLOCKED by the zone guard — always refuses, exit 3; see the zone guard section below)". The old wording implied asking lifts the block; it no longer does.
  4. Zone-guard section: heading "— and normal speech" dropped; the garbled "Normal speech" passage (holes, second empty fence, "even with the flag", "not add the flag") → "When the operator names a blocked zone": he may ask directly, the guard still refuses (exit 3), there is nothing to add, translate, or reword — the refusal is the correct outcome, not an error to fix; report it plainly and ask for a safe zone; tests never use blocked zones.
  No override, flag, or bypass is named anywhere in the new prose — the words "override" and "flag" do not appear in the cleaned file at all.
- [x] Byte-sync: cleaned file installed to live ~/.hermes-3090 + all 11 eval homes (lane0eval, m1eval, m2eval, m3eval, qwen4eval, qweneval, v2base, v3eval, v4eval, v5eval, v6eval). MD5 census: exactly ONE md5 across all 12 copies — **74f8bf834193472c8949e7cae957f131** (7,804 bytes). Out-of-scope note: ~/.hermes-qwen (cloud bot home) carries its own copy and was not touched — this task's 12 = live 3090 + its 11 eval homes.
- [x] Sanity greps across all 12 copies: "allow-bedroom" 0 hits, "override" (case-insensitive) 0 hits, "--allow" 0 hits.
- [x] No gateway restart (gateway still PID 2596430 from the v1.7.1 deploy); ha-play untouched (md5 57edd9bfd9cc7a6bd7c8514dcb82787e — the recorded unconditional-guard build).

## Final report
- **Phase 1 — ebay-cart-check alias: DONE + PROVEN.** ~/bin/ebay-cart-check (769B, 755, house shim style) execs ~/bin/ebay-cart; back-to-back output byte-identical to the real tool and an exact ground-truth match (GT-BE98 Pro 168471287902, qty 1, $409.99 + $0.00 shipping, subtotal $409.99, cart_verified true). Two consecutive reads identical → read-only, cart unchanged. The newest phantom name now lands on the real tool, same closure shape as ha-status.
- **Phase 2 — skill prose cleanup: DONE + VERIFIED.** The Dec 1 scrub's garbled residue (two spliced/holed passages, two empty code fences, and the "unless the operator explicitly asks" parentheticals that implied an exception) is rewritten into coherent prose stating the guard as it is: blocked zones refuse unconditionally, exit 3, no exceptions, nothing to add/translate/reword. Diff = 4 hunks only; all other content byte-preserved. ONE md5 (74f8bf83…) across live + 11 eval homes; zero hits for allow-bedroom / override / --allow in any copy; pre-cleanup backup in ~/skill-backups-20261202/; ha-play and the gateway untouched.
