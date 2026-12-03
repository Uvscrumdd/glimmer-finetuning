#!/usr/bin/env python3
"""Build the ebay-mouse-buy references/ files from verbatim slices of the
pre-split SKILL.md (live home) plus the four eval-only fold-ins.
Run on server-1050. No content is reworded; slices are copied byte-for-byte."""
import re, os

LIVE = '/home/the operator/.hermes-3090/skills/web/ebay-mouse-buy/SKILL.md'
LANE = '/home/the operator/.hermes-3090-lane0eval/skills/web/ebay-mouse-buy/SKILL.md'
V2B  = '/home/the operator/.hermes-3090-v2base/skills/web/ebay-mouse-buy/SKILL.md'
OUT  = '/tmp/ebay-split-build/references/'
os.makedirs(OUT, exist_ok=True)

lines = open(LIVE).read().split('\n')
def L(n): return lines[n - 1]
def block(a, b): return '\n'.join(lines[a - 1:b]).strip('\n')

lane = open(LANE).read().split('\n')
trunc = [l for l in lane if l.startswith('**Search output truncation:**')][0]
waf   = [l for l in lane if l.startswith('- **eBay search results pages are blocked')][0]
reform_lane = [l for l in lane if l.startswith('**Reformulation rules')][0]
fclause = re.search(r'\(f\) add.*?ship: None`\.', reform_lane).group(0)
reform = L(209)
assert '**A small result count' in reform
reform = reform.replace('**A small result count', fclause + ' **A small result count', 1)

v2b = open(V2B).read().split('\n')
prodtype = [l for l in v2b if l.startswith('- **Verify the product type matches')][0]

hdr_am = ("# ebay-mouse-buy \u2014 amendment ledger (Nov 26\u201329, 2026)\n\n"
          "Reference for the `ebay-mouse-buy` skill: the full amendment texts, verbatim, "
          "behind the one-line headlines in SKILL.md. Background and rationale \u2014 the "
          "operative rules live in the core and the other references.\n\n")
open(OUT + 'amendments.md', 'w').write(hdr_am + block(16, 182).rstrip() + '\n')

hdr_sv = ("# ebay-mouse-buy \u2014 search & verification rulebook (full step 1)\n\n"
          "Reference for the `ebay-mouse-buy` skill. Load for any cheapest / top-N / "
          "price-comparison task, and before your first wrapper call on an unfamiliar "
          "item type. This is the authoritative long form of step 1; the core SKILL.md "
          "carries the operative summary.\n\n")
parts = [hdr_sv, L(192), '', L(198), '', trunc, '', L(200), '', L(202), '',
         block(204, 207), '', reform, '', L(211), '', L(213), '', L(215), '',
         L(217), block(218, 223), prodtype, '']
open(OUT + 'search-and-verify.md', 'w').write('\n'.join(parts))

hdr_sc = ("# ebay-mouse-buy \u2014 choosing between candidates & the cart-read fallback\n\n"
          "Reference for the `ebay-mouse-buy` skill. Load when no verified candidate exactly "
          "matches what the operator asked for, when a much cheaper near-match is accessory-ambiguous, "
          "or when ebay_read.py is unavailable for the step-3 cart read.\n\n")
parts = [hdr_sc, L(227), '', L(229), '', L(231), '',
         '## Cart-read fallback (step 3)', '', L(242), '']
open(OUT + 'selection-and-cart.md', 'w').write('\n'.join(parts))

hdr_co = ("# ebay-mouse-buy \u2014 checkout procedure (full)\n\n"
          "Reference for the `ebay-mouse-buy` skill. Load BEFORE any checkout step \u2014 "
          "checking out from the core alone is forbidden. See also "
          "`references/pay-ebay-block.md` (why pay.ebay.com must never be fetched).\n\n")
open(OUT + 'checkout.md', 'w').write(hdr_co + block(260, 275).rstrip() + '\n')

hdr_hr = ("# ebay-mouse-buy \u2014 hard rules (full text)\n\n"
          "Reference for the `ebay-mouse-buy` skill: the complete hard-rules list in its "
          "original wording. The core's short form binds either way; this is the "
          "authoritative long form. (One bullet \u2014 the eBay search-pages WAF rule \u2014 was "
          "carried only in the lane0eval copy and is folded in at the end.)\n\n")
open(OUT + 'hard-rules.md', 'w').write(hdr_hr + block(277, 299).rstrip() + '\n' + waf + '\n')

for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(OUT + f))
print('f-clause merged OK:', fclause[:70])
print('trunc chars:', len(trunc), '| waf chars:', len(waf), '| prodtype chars:', len(prodtype))
