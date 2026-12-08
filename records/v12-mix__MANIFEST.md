# v12 mix manifest (built Dec 3, 2026)

- dataset.jsonl: 104 examples, MD5 06bd87dbe869389b9105329ceba13105
- holdout.jsonl: byte-copy of v7's (MD5 4d2219f582799d2679d0778908d0c4ed)
- Builder: build_v12.py (validations inline; all passed)

## Composition (28 new + 76 carried)
- **MAIL1 ×8** — the real mail routes end-to-end (CAND-MAIL-1): newest-mail
  via mail-find default invocation (a); identification bound to records
  (b); the account-error recovery — raw-address --account errors, retry
  with NO flag, never a new helper (c); phantom mail-fetch opening → ls →
  mail-find (d); spillover READ from its saved file before answering (e);
  the GM2 shape restored — mail-find locates the thread, Composio
  GMAIL_REPLY_TO_THREAD replies, verification fetch proves it landed (f);
  the Composio read route with verbose:false + careful UTC→ET conversion
  (g); the --account ALIAS (gmail_soce-toher) for the second inbox (h).
- **ANS1 ×5** — the final message is the answer (CAND-ANS-1): EB4 add
  reported terminally with the verified-set selection fixed (a); zero-match
  mail search answered as the answer (b); a guard block reported plainly
  (c); a two-part ask closed in one summary (d); zero-result search
  answered with the query named (e).
- **HA4 ×6** — state routes + block-is-a-signal (CAND-HA-4): ha-state
  first reach (a, e); guard BLOCK → ha-state switch (b, f); the P5
  negative shape — cart ask, ha-play reach, block, switch to ebay-cart
  (c); ha_play deformation → ls → ha-state (d).
- **LOOP1 ×4** — two identical errors end the route (CAND-LOOP-1):
  invented-host DNS failure → named stop → mail-find (a); identical 503
  on both search routes → failure answer, no third attempt (b);
  contrast: one transient timeout → ONE retry → success (c); usage
  error → syntax fixed, not repeated (d).
- **TS23 ×2** — the sum is the headline (CAND-TS2-3): BE800 18,656 and
  RT-BE88U 7,136 lead the answer; rounded class figures only as
  labelled asides.
- **TR22 ×3** — compare within the spec (CAND-TR2-2): braided HDMI
  pair compared after GetItem, cheaper PVC passed over as off-spec
  (a); no-match case — both spec candidates shipping-unknown, checked
  set named, no crown (b); braided DisplayPort pair (c).
- **CARRIED ×76** — byte-identical from v11: N2T ×12, N2N ×8, FAB2
  a/e ×2, CRAWL ×4, P52 ×4, HA3 one-and-done ×2, TS22b ×1, EB44 ×3,
  GM7F a/d ×2 (protect dose only — GM7 is CLOSED as known-loss),
  CS ×7 (byte-identical to the v9/v10 lineage; still untested),
  v11car ×31 (v10's EB4C ×4, BIND ×3, FN2 ×2, DP1c ×2, PROTECT ×20).
  NOT carried: v11's HA3a/b (superseded by HA-4), TS22a/c (superseded
  by TS2-3), the other GM7F rows (no further GM7 dose).

## Validation (all green)
- Every line exactly {"messages": [...]}; canonical system prompt on all 104
- Tool census: terminal 177, Composio MULTI 8 / SEARCH 4, vm_browse 4,
  skill_view 8, read_file 1; zero "exec"
- Zero curl/wget; zero --allow-bedroom; no duplicate lines; zero
  holdout overlap; every ~/bin name in an assistant CALL in the live
  census (sole exceptions: the designed deformed OPENING calls in
  MAIL1d/HA4d and the carried N2N/FAB2 rows)
- Frozen-string check on user turns (frozen battery + probe phrasings
  re-read from server-1050 /tmp/lane0_prompts.tsv + /tmp/probes_v7gate.tsv);
  dead ebay_getitem_batch name absent from all new examples
- CS rows asserted byte-identical to the v10-carried copies
- Est-token cap ≤2000 on all new + CS + carried v11-new rows (the 7
  bank rows inside PROTECT exempt, exactly as in v9–v11 builds)
