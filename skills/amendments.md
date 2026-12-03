# ebay-mouse-buy — amendment ledger (Nov 26–29, 2026)

Reference for the `ebay-mouse-buy` skill: the full amendment texts, verbatim, behind the one-line headlines in SKILL.md. Background and rationale — the operative rules live in the core and the other references.

> **Nov 26 amendment (the operator redirect #2):** the **browsing-loop** skill is now the
> primary path for eBay work — browse to the item yourself (homepage, eBay search,
> click the item's own link; never a direct item-URL load), perceive/decide/act/
> observe, and add with your own clicks when the page lets you. THIS wrapper skill
> is the **fallback** for adds your browsing cannot complete and a **guardrail**:
> its refusals are final for the turn (no item switch, no port switch, no
> wait-out), and if a wrapper call times out with no RESULT, verify the cart
> fresh before concluding anything — never call it twice in a turn.

> **Nov 28 amendment (the operator, v2.4.0):** the testing-era checkout fence
> ("NEVER check out or purchase — adding to the cart is the end of this
> skill") is REPLACED by the authorized-checkout rule in the Checkout
> section below. the operator's actual standing rule: no checkout without his
> explicit go-ahead; WITH his explicit instruction naming what to buy, the
> bot MAY buy — following the Checkout procedure and its guards exactly.
> Never refuse an explicit purchase instruction by citing an add-only or
> "manual by design" rule; no such rule exists anymore.

> **Nov 28 amendment (v2.5.0):** two fixes from the first live checkout
> run. (1) **Checkout perception:** the checkout (rxo) page is perceived
> ONLY with `ebay_read.py --action checkout` — its text fetch via
> vm-browse/vm_fetch reloads the page on every call and does not expose
> the totals or the Confirm button, which looped the first run. See the
> Checkout section. (2) **Dedicated browser (the operator's standing rule):**
> your Chrome is Chrome 2 (port 9223); port 9222 is Womble's Chrome.
> Start on 9223 always; cross to 9222 ONLY as swat recovery. A direct
> `vm_fetch.py` call needs no explicit port — its built-in default is
> 9223, your own dedicated Chrome; port 9222 is Womble's red Chrome,
> crossed to ONLY as swat recovery, and landing in Womble's Chrome
> otherwise is a discipline failure. Prefer `vm-browse` (it forces 9223).

> **Nov 28 amendment (v2.5.1):** dry-run 1 of the checkout procedure
> failed at the cart → checkout step: no read reported the "Go to
> checkout" button, so the bot improvised scripts, fetched a bare
> pay.ebay.com URL, and swatted itself on a search load. Fix:
> `ebay_read.py --action find_checkout` (v4.1) locates the button, and
> the Checkout section now spells out the ONLY way in — find_checkout,
> mouse-click, one checkout read. Fetching into checkout and hand-written
> button scripts are explicitly banned there.

> **Nov 28 amendment (v2.5.2):** the Discord-route jets run died at
> payment selection: the checkout read returned the Confirm rect but no
> payment rects, find_btn cannot see payment rows, and vm-browse is
> policy-blocked from pay.ebay.com — the bot could read everything and
> click nothing, and aimed at the Confirm coordinates with NO method
> selected. Fix: ebay_read v4.3 — the checkout read now returns
> `payment.payment_options` (label + rect + selected per method) and a
> truthful `payment.selected`, and `--action select_payment --method
> <label>` clicks the named saved method's toggle inside ebay_read
> itself. Guard 2 below uses it; the Confirm click is fenced on
> `selected` matching the instructed method.
>
> **Nov 28 amendment (v2.5.3):** attempt 6 satisfied the ENTIRE v2.5.2
> gate — select_payment unprompted, verification read exact — and died
> at the Confirm click: the skill sent it through the browsing-loop
> mouse, but any vm-browse call naming the rxo URL is refused before
> its actions execute, so the bot held verified coordinates it could
> not click, improvised, and knocked the tab off the page with a
> guessed URL. Fix: ebay_read v4.4 — `--action confirm
> --expect-method <label> --expect-total <amount>` carries the gate
> INSIDE the tool (it re-reads the page and refuses unless the
> selected method and order total match the caller's expectation,
> then clicks Confirm itself, once, and returns the confirmation
> read), and `--action dismiss_allstate` dismisses the Allstate modal
> in-tool. Guards 2, 4 and 5 below use them; clicking Confirm or
> modal buttons with vm-browse is no longer part of the procedure at
> all.
>
> **Nov 28 amendment (v2.5.4):** attempt 8 PLACED THE ORDER (the
> v2.5.3 stack works end-to-end), but the cart → checkout entry still
> cost ~4 minutes of fumbling: two OS-pointer coordinate clicks at
> find_checkout's rect never submitted, plus eval probes and a
> guessed URL, before a selector click landed. Fix: ebay_read v4.5 —
> `--action enter_checkout` clicks "Go to checkout" inside ebay_read
> itself (URL-guarded to the cart page, CDP mouse, polls for the rxo
> landing, reports landed_url + checkout_sessionid). The Checkout
> section's entry step now uses it; a failed enter_checkout
> (ok: false) is a STOP, never an invitation to improvise a click.
> find_checkout remains a read-only coordinate locator for the
> browsing loop outside checkout flows.
>
> **Nov 29 amendment (v2.5.5):** the tab-identity fix (bug hunt
> round 5, probe 4). ebay_read binds whichever tab enumerates
> first, and that enumeration is unstable across calls — with two
> checkouts open, the checkout read and select_payment silently
> bound the NEWEST tab, and confirm's in-tool gate would faithfully
> verify a page the bot never verified. Fix: ebay_read v4.10 —
> every checkout RESULT carries a parsed `sessionid`, and checkout
> / select_payment / dismiss_allstate / confirm accept
> `--sessionid <id>`: the action binds the tab whose URL carries
> that sessionid, and refuses `sessionid_not_found` (acting on NO
> page) when none does. The Checkout section now pins every step
> to the sessionid from enter_checkout / the first checkout read.
> Folded in: a checkout read on the post-order success page
> reports `order_completed: true` instead of a verified-but-empty
> checkout, and enter_checkout polls past the create hop so its
> checkout_sessionid is a real handle instead of null.
>
> **Nov 29 amendment (v2.5.9):** the Discord-route proof ran a
> whole cheapest-SSD turn under ebay-price-find — a competing
> cheapest/top-N skill whose procedure conflicts with this one
> (pack token kept in the query, searx/vm-browse fallbacks) — so
> this skill's rules never reached the bot; and when the cheap
> helper's HINT named the general search, the bot burned ~9 calls
> re-deriving its ssh route from the thin CLI's source, because
> step 1 named scripts, not callable commands. Fixes:
> ebay-price-find is DISABLED (moved to skills-disabled/ — this
> skill is the only cheapest/top-N skill), a general-search thin
> CLI now exists on server-1050 (`~/bin/ebay-search-full`), the helpers
> (v5.1) print HINT/NOTE lines naming the callable CLIs, and
> step 1 below names the thin CLIs as the way to run every helper.
>
> **Nov 29 amendment (v2.5.10):** bug hunt round 7 hardened the
> page locators. ebay_read's find_btn / hover_btn are now the
> driver's fail-safe picker (qty-box anchor + cross-item veto)
> instead of first-match -- a page whose first "Add to cart"
> belongs to another item's card no longer yields that button's
> coordinates. find_btn reports `pick`, `candidates`, `disabled`
> and `covered` (something else is painted over the button's
> center): a `covered: true` or `disabled: true` pick is NOT
> clickable -- report it instead of clicking blind. find_proceed
> takes the first VISIBLE Proceed and reports `disabled` (it
> used to return the last match, including hidden templates at
> rect 0,0). Button labels with wrapped whitespace now match.
> Also: `~/bin/ebay-getitem` now passes full `v1|NUM|VARIANT`
> ids through intact (it used to split them into a shell
> pipeline and return nothing at all) -- the bare-numeric-id
> rule below is unchanged; a full id is simply no longer an
> error.
>
> **Nov 29 amendment (v2.5.11):** the corrected-GT T7 baseline
> isolated ONE remaining defect, in TS4: the bot's own v5.2 search
> output contained the true cheapest (168892921724, $40.00 +
> $5.83 = $45.83 all-in), but it GetItem-verified six OTHER
> listings, never that one, answered $47.99 — then made 5
> excursions (vm-browse ×2, searx ×3) after the helper route had
> already succeeded, and drew a genuine 403 Error Page swat on a
> browser load of the eBay SEARCH page. Fix: the
> **verification-order rule** in step 1 below — verify finalists
> in the search output's ranked order starting at #1; a
> "cheapest" claim is forbidden until every candidate that could
> still beat the best verified all-in has itself been verified
> (unknown shipping = unverified, never skippable); and once the
> API route has produced a healthy verified answer the task is
> DONE — no browser/searx excursions to double-check it, and
> never load ebay.com search/item pages in the browser for a
> task the API route covers.
>
> **Nov 29 amendment (v2.5.12):** cheapest-skill consolidation.
> The two TS4 retest passes that proved the v2.5.11 fix both ran
> under **ebay-price-research** — a subset skill the bot's own
> curator/self-improvement pass created at 19:54 on Nov 29,
> minutes after its baseline TS4 session ended (curator ledger
> `create`, evidence session 20261129_194229_11b42b34),
> distilling that turn's procedure. Two skills owning cheapest
> claims is the conflict v2.5.9 removed (ebay-price-find): which
> one a phrasing selects is an uncontrolled variable, and
> ebay-price-research carried neither the verification-order
> rule nor any cart/checkout governance. **ebay-price-research
> is DISABLED (moved intact to skills-disabled/)** — THIS skill
> is the sole owner of cheapest / top-N / price-comparison work
> on eBay, research-only questions included. Nothing in
> ebay-price-research went beyond what this skill already
> states (model-number second search, verified-live ranking by
> all-in, unknown shipping never cheapest, helper-only
> verification); its flat one-batch limit is superseded by the
> v2.5.11 ranked-batch exception above.
