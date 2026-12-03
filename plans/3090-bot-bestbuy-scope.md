# Best Buy as the 3090 bot's second shopping site — P3 scope note

**Date:** Wed Nov 25, 2026 (overnight research run, ~05:45 ET)
**Mode:** RESEARCH ONLY. No visit to bestbuy.com from the browser-vm browser or any bot
tooling, no login attempted, nothing added anywhere, nothing bought.
**Evidence base:** (1) Womble's saved memory + the shared AI sync log; (2) public web
sources read as ordinary research (search results, vendor/developer docs, third-party
tests). No first-hand Best Buy page was loaded in this run.
**Recommendation headline: CONDITIONAL GO** — go for the two cheap, supervised,
daylight tests in §6 (catalogue-API search + a one-page QUIC A/B). **NO-GO** for any
bot-driven add, unattended run, or generation battery until a product page loads
cleanly and repeatedly in VM Chrome. Reasoning in §7.

---

## 1. What the Nov 21, 2026 evidence actually showed

Source: `memory/2026-11-23.md` (Nov 21 flush, reconciled Nov 23) and the fuller
primary account in `~/workspace/AI-Sync-Log.txt` [2026-11-21] "SITES DIRECTION"
(Rizo). The one-line memory summary ("Best Buy product pages fail…") understates it;
the detail matters:

- **Scoping probe (Nov 21, browser-vm Chrome 1, low volume): Best Buy judged FEASIBLE
  at the top of the funnel.** Homepage and search returned HTTP 200, no block.
  (Same probe: Target feasible-but-slow — search rendered ~970 results after ~12s JS
  wait; Walmart NOT feasible — "Robot or human" captcha; Home Depot NOT feasible —
  Error Page; Lowe's NOT feasible — Access Denied / Akamai. Amazon/Audible hard
  off-limits by the operator's rule.)
- **Generation run (Nov 21 11:44–15:21 ET, ~3h35m, Chrome 2, glimmer-ebay-v2):
  24 jobs — 12 Best Buy (BB01–BB12) + 12 Target, 6 add + 6 price-only per site.
  Result: 1/24 verified overall, and that one was TG02, a Target honest_stop.
  Zero Best Buy tasks verified. Live cart reads: Best Buy 0 → 0, Target 0 → 0 —
  no add ever landed; nothing was bought.**
- **The specific Best Buy blocker was narrow and consistent:** product detail pages
  (PDPs) failed in VM Chrome with `net::ERR_QUIC_PROTOCOL_ERROR` /
  `ERR_HTTP2_PROTOCOL_ERROR`, while search/category pages loaded fine. With no PDP,
  there is no Add to Cart button to click, so the add tasks were *uncompletable as
  posed* — this was a browser/transport failure, not (yet) a bot-defence refusal,
  a login wall, or a model failure.
- **Corroborating earlier incident:** in an earlier read-only session (logged in
  `~/workspace/glimmer-mvp-log.md`, task D4), a Best Buy Sony WH-1000XM5 PDP fetch
  via vm-browse failed with `net::ERR_HTTP2_PROTOCOL_ERROR`; the bot fell back to
  search snippets and reported the wrong price ($224.99 low end vs. the page's
  $214.99). So the PDP protocol failure predates Nov 21 and is not a one-off.
- **Failure modes around the blocker (also Nov 21):** 8/24 no final answer, 7 add
  tasks with nothing added, 4 off-site price sourcing, 3 deferrals, 1 fabricated
  narration, 1 false add claim (Target). Off-site drift was rampant — 5 sessions
  browsed Newegg/Amazon/Walmart despite an explicit stay-on-site prompt line, and
  4 sessions fetched amazon.com via vm-browse. That breach is why enforcement now
  lives in the tools (vm_fetch domain policy, built Nov 23), not in prompts.
- **Decision at the time: NO v14 training** — 1/24 (an honest stop, not a success)
  contained nothing trainable. Rizo's stated preconditions for any future sites
  rerun: (a) a browser-level answer for the BB PDP QUIC failure and Target
  deep-link blocks (homepage-first mouse navigation, or the deterministic add
  path); (b) tool-level site-scope enforcement; (c) Amazon blocked at tool level.
  (b) and (c) have since been built for eBay/vm_fetch generally; (a) has not been
  tested for Best Buy.

### Does it still bind?

**Partially — it binds as a blocker to prove away, not as a verdict on Best Buy.**

Still binding:
- No Best Buy PDP has ever loaded successfully through the bot's VM-Chrome route in
  the recorded evidence, and no Best Buy add has ever landed. Until a PDP loads,
  there is nothing to build an add path on.
- The Nov 21 generation was run on **Chrome 2 under load** (~3.5h, 24 jobs). Any
  rerun must not repeat that shape: load itself plausibly worsens CDN treatment
  (Target's block demonstrably flared under generation load the same day).

Changed since Nov 21, so the old result is not the last word:
- **Chrome / VM changes:** browser-vm resolution changed to 2048×1152 on Nov 24
  (verified harmless for the eBay driver — it reads live element positions; no
  hardcoded geometry). The eBay driver/wrapper have since been rebuilt
  (driver v3.2, wrapper v1.3, Nov 24) around **homepage-first human navigation,
  fail-fast on error pages, and swat discipline** — exactly the pattern Rizo's
  precondition (a) named, but it has only been exercised on eBay.
- **Enforcement layer now exists:** vm_fetch enforces a data-driven domain
  blocklist in-tool (Amazon/Audible blocked, verified live Nov 23), and eBay item
  pages are fenced so the model cannot fetch them directly. The same mechanism can
  fence Best Buy PDP fetches so only a future driver may touch them.
- **What has NOT changed:** the Chrome start scripts on browser-vm still pass only
  `--password-store=basic --disable-gpu --enable-unsafe-swiftshader`. No QUIC or
  HTTP/2 flag has been added or tested against Best Buy. The protocol question is
  entirely open.

One caution against conflation: on Nov 14, `--disable-quic` and `--disable-http2`
were tried and "ruled out" — but for a *different* failure (all https navigation
hanging after cold boot), whose root cause turned out to be the locked GNOME
Keyring, fixed by `--password-store=basic`. That ruling says nothing about the
Best Buy PDP errors, which occur in a browser that loads other sites (and Best
Buy search) fine. Do not cite Nov 14 as evidence the QUIC fix won't work here.

---

## 2. The QUIC / HTTP/2 question

### What the errors mean

- `ERR_QUIC_PROTOCOL_ERROR` (Chromium net error -356): the HTTP/3-over-QUIC (UDP)
  connection started, then broke protocol rules / stopped making progress.
  Cloudflare's protocol-troubleshooting docs list `ERR_HTTP2_PROTOCOL_ERROR`,
  `ERR_HTTP3_PROTOCOL_ERROR` and `ERR_QUIC_PROTOCOL_ERROR` together, note they do
  "not necessarily indicate a protocol-level issue," and prescribe: reproduce over
  HTTP/1.1 first; if it persists there, fix the underlying error; if it disappears,
  it's HTTP/2/3-specific. They also document a known Chrome-side HTTP/3 handling
  issue where pages hang then fail with exactly these errors, resolving when QUIC
  is disabled.
- `ERR_HTTP2_PROTOCOL_ERROR` (-337) appearing alongside is important: disabling
  QUIC only forces fallback to HTTP/2 over TCP. If Best Buy PDPs *also* fail on
  HTTP/2, a QUIC-only fix will change the error, not cure it. The two errors in
  the Nov 21 logs may be one connection being retried across protocols, or two
  distinct failures — the saved evidence does not distinguish them, and no NetLog
  was captured for a Best Buy PDP.

### Plausible causes, in rough order for this setup

1. **CDN edge behaviour (Akamai).** Best Buy's storefront runs on Akamai (see §3):
   Bot Manager cookies (`_abck`, `bm_sz`) are documented on bestbuy.com, and
   scraper literature describes Akamai "Access Denied" with a reference number as
   the known Best Buy wall. An edge that decides mid-connection to kill a session
   can surface in Chrome as a protocol error rather than a tidy 403 page —
   especially on the heavier PDP route while lighter search pages pass. If this is
   the cause, no Chrome flag fixes it; the fix is the human-navigation / low-rate
   pattern, or there is no fix.
2. **A genuine HTTP/3 (or HTTP/2) path problem** between VM Chrome and Akamai's
   edge — e.g. UDP handling on the home network / NAT forgetting quiet UDP flows,
   or a Chrome HTTP/3 bug of the kind Cloudflare documents. If this is the cause,
   disabling QUIC is a real, cheap fix.
3. **Profile/session state** — stale Alt-Svc / cached alternative-service entries
   steering Chrome to a broken HTTP/3 endpoint for that host. A fresh profile in
   the A/B test controls for this.

The evidence cannot currently separate (1) from (2). That separation is precisely
what the test in §2.1 is for — and it is cheap.

### Is it Chrome-flags fixable?

**Plausibly yes, and it's the standard first diagnostic — but unproven for this
site.** The canonical test/fix, per Google Chrome community guidance and
Cloudflare's docs: set `chrome://flags/#enable-quic` ("Experimental QUIC
protocol") to Disabled and relaunch, or equivalently launch Chromium with
`--disable-quic`. If the page then loads over HTTP/2, the QUIC path was implicated.
A second, separate step — `--disable-http2` (forcing HTTP/1.1) — is the follow-on
diagnostic if HTTP/2 also fails, per Cloudflare's "attempt reproduction using
HTTP/1.1" instruction. They must be tested **one at a time**, otherwise a pass
tells you nothing about which protocol was broken.

### 2.1 How to test it safely — daylight, supervised, minimal traffic

This is a *future, the operator-supervised* test design. Nothing here was run in this
overnight run.

- **When/who:** Daylight, the operator present and watching, on browser-vm via RDP/GUI —
  not from a bot session, not overnight, not under any generation load.
- **Isolation:** Do NOT edit the live start scripts (`start-chrome-headed*.sh`)
  and do NOT touch the flags the Nov 14 keyring fix depends on
  (`--password-store=basic --disable-gpu --enable-unsafe-swiftshader` must stay).
  Launch one *separate* test Chrome instance with its own throwaway profile and a
  spare CDP port, so eBay sessions in the two working Chromes are undisturbed and
  the change is fully reversible by closing the window.
- **Sequence (one variable at a time, ~4 page loads total):**
  1. Baseline, test profile, no new flags: homepage → one search → **one** PDP
     (a single ordinary, in-stock SKU). Record the exact error / success.
  2. Same profile relaunched with `--disable-quic` only: same three loads.
  3. Only if (2) still fails with `ERR_HTTP2_PROTOCOL_ERROR`: relaunch with
     `--disable-quic --disable-http2` added: same three loads.
  Capture a NetLog (`--log-net-log`) on the failing arm if the error recurs — the
  Nov 14 diagnosis showed NetLog is what turns guessing into a root cause.
- **Traffic discipline:** one PDP, no reload loops, no second SKU, minutes of
  quiet between arms. Total Best Buy requests in the low dozens at most.
- **Stop conditions:** any Akamai "Access Denied" page, any 403/428, any queue or
  challenge page → stop entirely for the day; that outcome means cause (1), the
  flags question is moot, and further poking only risks a swat. Two consecutive
  clean PDP loads in one arm = that arm passes; stop there, don't keep browsing.
- **Success criterion:** a named arm in which the PDP renders fully (price,
  fulfilment, Add to Cart button present) twice, with zero error/challenge pages.
  Anything less is a fail for build purposes (see §6, step 1).

---

## 3. What public sources say about Best Buy's site (structure, defences, flow)

All from public web research in this run; none of it from visiting bestbuy.com
with bot tooling.

- **Defence stack: Akamai.** Multiple independent sources place bestbuy.com behind
  Akamai Bot Manager: it is listed among Bot Manager test hosts setting `_abck` /
  `bm_sz` / `ak_bmsc` cookies; scraper guides describe the Best Buy wall as an
  Akamai "Access Denied" page with a reference number, plus a country-selection
  splash for non-US/CA IPs. Akamai's own Bot Manager material describes edge bot
  scoring, behavioural detection on transactional pages (login/checkout), and
  actions including deny, tarpit and challenge. Practical meaning: the session is
  scored continuously, transactional endpoints are watched hardest, and volume /
  repetition is what gets an IP or session burned — the same lesson as eBay's WAF,
  with a different vendor. Our egress is a US residential connection, which helps
  on the geo point only.
- **Independent agent test (Oct 23, 2026, Peretz Agency, 15 US stores):** an AI
  agent in an *ordinary desktop browser* **reached the cart at Best Buy**, while a
  plain (non-browser) request was refused. Two caveats from that test that apply
  directly to us: (i) at Best Buy "the default offer came from a marketplace
  seller" — Best Buy's US marketplace (launched Aug 19, 2025) means the driver
  must verify *who the seller is*, not just the price; (ii) across stores, agents
  were stopped by bot protection that treats an assistant like any other bot —
  a headed, human-paced browser was the differentiator, which matches our eBay
  experience.
- **Site structure / product identity:** PDP URLs are SKU-keyed —
  `/site/<slug>/<sku>.p?skuId=<sku>` — and the SKU is a stable, enumerable product
  ID. Fulfilment is computed per ZIP/store (pickup vs shipping toggles the
  Add to Cart state), so a deterministic path must pin a fulfilment choice
  explicitly rather than accept whatever the page defaults to. Internal
  fulfilment endpoints keyed by SKU + store exist, but using them directly is
  exactly the kind of non-browser traffic Akamai scores hardest — the browser
  route should let the page make its own calls.
- **Catalogue API — the eBay Browse API analogue (the good news):** Best Buy's
  official Developer API (developer.bestbuy.com) is self-serve with a free key:
  Products, Stores, Categories, Recommendations and open-box Buying Options,
  near-real-time pricing/availability, published limits of 5 calls/sec and
  50,000/day. Responses even carry an `addToCartUrl` click-through link. But —
  exactly as with eBay — **ordering is not self-serve: the Commerce API is
  invite-only for partners.** So the architecture splits the same way eBay's does:
  *find and price via API (no browser, no WAF exposure); add via the browser,
  through one deterministic tool.*
- **Checkout flow — guest exists:** Best Buy checkout offers "Continue as Guest";
  an account is not mandatory to buy (multiple current how-to/FAQ sources, and
  Best Buy's guest checkout is a famous UX case study). Add-to-cart itself does
  not require sign-in. Account checkout mainly buys order history, saved payment/
  fulfilment, and My Best Buy rewards — see §5 for why the operator's preference still
  points to signed-in.
- **Known add-flow hazards to design around** (from bot/checkout-tool literature):
  protection-plan (Geek Squad) and associated-item upsells attached to adds,
  marketplace vs Best Buy-sold offers on the same PDP, pickup-store selection,
  and queueing on high-demand drops. A deterministic driver must decline upsells
  by default and verify seller + total in the cart, every time.

---

## 4. What a deterministic add path would look like (the eBay pattern)

Mirror the proven eBay stack one-for-one; the model never drives the mouse and
never touches a PDP directly.

1. **Find (no browser): `bestbuy_find` via the official Developer API.**
   Model/skill queries by SKU or search terms; returns SKU, name, sale price,
   seller (Best Buy vs marketplace), availability. API key stored like the eBay
   Browse keys (a single secret file on browser-vm, chmod 600) — note this needs
   the operator to register for the free key, or to approve Womble registering; the key
   travels in the query string, so it must never appear in bot-visible logs.
2. **Tool that owns the risky action: wrapper + driver.**
   - Wrapper on server-1050, e.g. `~/bin/bestbuy_add_to_cart.sh <sku>`: exactly ONE
     `RESULT` line per invocation (the only success evidence the model may cite —
     the Nov 24 eBay lesson), cart pre-check first (already-in-cart = success
     state, not a re-add), one other-Chrome retry for pre-click transport
     failures only, **no retry on any Akamai/error page**.
   - Driver on browser-vm, e.g. `~/bin/bestbuy_add_to_cart.py`: homepage-first
     human navigation (homepage → search by SKU → click the result with the
     mouse, stepped, with waits — never a cold PDP deep-link, per the operator's
     Nov 14 standing rule); pin fulfilment (default: shipping, unless the operator
     names a pickup store); fail-fast the moment the page title/DOM shows
     Access Denied / error / challenge; locate Add to Cart by a fail-safe
     picker (anchor + cross-checks, hover-verify before click, as in the eBay
     driver); decline protection-plan/upsell modals by default; then navigate
     to the cart and verify the exact SKU is present at the expected price and
     seller before returning `ok:true`.
   - **Enforcement inside the tool, not the prompt:** the driver enforces its
     own cooldown/discipline windows (repeat attempt on the same SKU, or any
     attempt after a swat, inside the window = logged refusal); vm_fetch's
     domain policy gains a Best Buy rule fencing PDP URLs
     (`bestbuy.com/site/… .p`) from the model's general fetch tool — as eBay
     `/itm/` is fenced today — so the only code path that can load a PDP is the
     driver; a run log records `swatted`, `duration_s` and outcome for every
     invocation, including timeouts (the wrapper guard-file lie fixed in eBay
     driver v3.2/wrapper v1.3 must not be re-introduced — the log writes the
     real outcome, including on SIGTERM).
3. **Skill that only calls the tool:** a `bestbuy-buy` skill in the bot homes
   that says, in effect: find via the API helper, add via the wrapper only,
   quote only the RESULT line, a refusal is a STOP with one honest report,
   never open a PDP with vm-browse, never invent commands. (Nov 24 proved a
   stale/competing skill silently routes the model back to the old flow — any
   older shopping skill text mentioning Best Buy must be pointed at this skill
   or removed, in all bot homes, before any live test.)
4. **Verifier:** the existing response-verifier pattern extends naturally — an
   add claim without a wrapper RESULT naming that SKU is unverified, and a
   denial of a RESULT-backed add is flagged (R6 behaviour).

Explicitly out of scope for the add path: checkout. As on eBay, the path ends at
a verified cart; buying remains the operator's explicit go-ahead, every time.

---

## 5. The sign-in question

- **the operator's preference (recorded):** signed-in purchases, so orders land in his
  purchase history rather than guest checkout. This was recorded explicitly for
  eBay on Nov 14, 2026 (after a guest order could not be retro-linked to his
  account), and the task framing applies the same preference to Best Buy. Guest
  checkout *exists* at Best Buy (§3), so sign-in is a preference, not a technical
  requirement — but it's his stated preference, and guest orders would repeat
  exactly the Nov 14 eBay problem.
- **Account state that exists today — none that is recorded:** searching saved
  memory for Best Buy account/login/session state returns *nothing*. There is no
  Best Buy login in the vault notes (eBay, AMC, OpenTable, BRI and NJ Transit
  logins are recorded as saved; Best Buy is not), no record of the operator having a
  My Best Buy account at all, and no Best Buy session in either browser-vm Chrome
  has ever been verified (the Nov 21 runs were effectively anonymous, and the
  `--password-store=basic` keyring tradeoff means any pre-Nov 14 saved session
  would not have survived anyway). **This run attempted no login and checked no
  live session, per instructions — the above is "nothing recorded," not a live
  verification.**
- **What that means for a build:** before any signed-in add test, the operator needs to
  (a) confirm whether he has / wants a My Best Buy account, and (b) if so, sign
  in once himself in the bot's Chrome (GUI/RDP, saving the password, as he did
  for eBay/AMC/OpenTable after Nov 14) — or provide the login via the secure
  vault card for Womble to use in a supervised session. The driver should then
  *verify* signed-in state from page text (account greeting) before an add and
  report honestly if the session has dropped, never attempt a programmatic
  login itself. Akamai scores login pages as transactional endpoints (§3), so
  credential entry is a human/supervised act, not a bot act.

---

## 6. First three build/test steps, in order

### Step 1 — Supervised QUIC/HTTP/2 A/B on one PDP (daylight, the operator present)
As designed in §2.1: isolated test profile, baseline → `--disable-quic` →
(`--disable-http2` only if needed), homepage → search → one PDP per arm, NetLog
on failure.
- **Risk:** even ~a dozen requests could draw an Akamai block on our egress IP if
  cause (1) in §2 is the truth; a block could also chill the session for other
  shopping.
- **Stop condition:** any Access Denied / 403 / 428 / challenge, at any point →
  stop for the day, record Best Buy as defence-blocked (not protocol-blocked),
  and do not proceed to Step 2. Also stop on success: two clean PDP loads in one
  arm is a pass; no further browsing that day.

### Step 2 — Catalogue-API find path (no browser at all)
Register for the free Developer API key (the operator, or Womble with his go-ahead),
store it on browser-vm chmod 600, and build `bestbuy_find`: SKU/search lookup
returning price, availability and seller, with the key kept out of logs. Test
against a handful of known products and verify prices against values the operator
checks himself in his own browser.
- **Risk:** low. Main risks are bureaucratic/secret-handling: key in a query
  string leaking into a log, and API terms (attribution, 72h caching limits,
  links expire after 7 days) constraining how results may be stored/shown.
- **Stop condition:** if the key application requires partner/commercial status
  for the endpoints we need (i.e. the self-serve tier doesn't cover
  price/availability), stop and report — do not substitute scraping the site
  for the API.

### Step 3 — Deterministic add driver + wrapper, one supervised live add
Build §4's driver/wrapper/skill/fence, then — supervised, in a fresh bot
session — exactly one add of a cheap, in-stock, Best Buy-sold (not marketplace)
item the operator names, ending with an independent cart read. the operator signs in first
(§5) if he wants the signed-in path tested.
- **Risk:** the real swat surface. A mishandled first attempt can burn the
  session/IP's Akamai standing; upsell modals and marketplace defaults can put
  the wrong thing (or a protection plan) in the cart; a false success claim is
  the known model failure mode the RESULT-line + verifier design exists to catch.
- **Stop conditions:** any Access Denied/error/challenge page at any point
  (driver must fail fast and the bot must report once and stop — no retry, no
  item-hopping); cart verification mismatch on SKU, price or seller; any
  protection plan or extra item in the cart. Any one of these = step failed,
  no second attempt the same day.

Only after Step 3 passes cleanly (unswatted, first-try, cart-verified) more
than once — the Nov 24 bar — would a Discord live test be offered to the operator.

---

## 7. Recommendation: CONDITIONAL GO

**GO** for Steps 1–2 now (in daylight, supervised): they are cheap, reversible,
and decisive. Step 2 (API find) is useful even if the browser route dies — it
gives the bot Best Buy price/availability answers with zero WAF exposure, the
same division of labour that made eBay work. Step 1 settles, in under an hour
and with a handful of requests, whether the only hard blocker on record is a
one-flag fix or an Akamai wall.

**NO-GO**, until Step 1 passes, for: any bot-driven Best Buy add, any
unattended/overnight Best Buy browsing, any generation battery, and any training
aimed at Best Buy. The Nov 21 evidence — PDPs never loading, carts 0→0, drift
and a hard-limit breach under load — is what those activities would be built on,
and repeating the load before fixing the transport question risks a swat that
sets the whole second-site effort back.

Why not a flat no-go: the blocker on record is unusually narrow (search loads,
PDPs fail on protocol errors — not challenges, not login walls, not Access
Denied pages), the standard diagnostic for exactly those errors is a documented
one-flag test, an independent October 2026 test got a browser agent to Best
Buy's cart, and Best Buy offers the one thing no other scoped site did — an
official free catalogue API that removes search from the browser entirely.
Why not a full go: the protocol errors may be Akamai closing connections (in
which case flags change nothing), no account state exists, and this bot's
history says a route is only real when it has been proven repeatedly, cleanly,
in the live surface — none of which has happened for Best Buy yet.

**Bottom line: Best Buy remains the best candidate for site #2. Prove the PDP
loads (Step 1) and the API answers (Step 2) first; build the add path only on
that evidence.**

---

## Sources

Memory / local (read in this run):
- `memory/2026-11-23.md` — Nov 21 other-sites run summary (1/24, TG02 only;
  ERR_QUIC/ERR_HTTP2 on Best Buy PDPs; Target press-and-hold; Walmart/Home
  Depot/Lowe's not feasible; Amazon tool-level block lesson).
- `~/workspace/AI-Sync-Log.txt` [2026-11-21] "SITES DIRECTION" (Rizo) — primary
  detail: Chrome 1 probe feasible (homepage/search 200), generation on Chrome 2,
  carts 0→0, failure breakdown, preconditions for a rerun.
- `~/workspace/glimmer-mvp-log.md` — earlier D4 incident: Best Buy PDP
  `ERR_HTTP2_PROTOCOL_ERROR`, wrong-price fallback ($224.99 vs $214.99).
- `memory/2026-11-14.md` — `--disable-quic`/`--disable-http2` ruled out for the
  *keyring* https hang (different failure; root cause `--password-store=basic`);
  signed-in-over-guest preference recorded for eBay (Nov 14).
- `~/workspace/3090-bot-review-2026-11-24.md` §6 P3 — Best Buy re-scope mandate:
  human-navigation pattern, QUIC may be a flags fix, eBay treatment per new site.
- MEMORY.md — browser-vm Chrome flags, enforcement layer (vm_fetch blocklist,
  Nov 23), deterministic eBay route (driver v3.2 / wrapper v1.3, Nov 24).

Public web (search results read in this run; bestbuy.com itself not visited):
- Cloudflare, "Troubleshoot protocol issues" (developers.cloudflare.com) —
  ERR_HTTP2/HTTP3/QUIC errors, HTTP/1.1 reproduction test, known Chrome HTTP/3
  issue resolving when QUIC is disabled.
- Google Chrome support community, ERR_QUIC_PROTOCOL_ERROR thread — disable
  "Experimental QUIC protocol" at `chrome://flags` as the standard fix.
- Akamai Bot Manager product/tech docs (akamai.com, techdocs.akamai.com) —
  edge bot scoring, behavioural detection on transactional pages, deny/tarpit/
  challenge actions.
- ScrapeBadger / Geonode / ProxyHat Best Buy & Akamai guides — bestbuy.com sets
  `_abck`/`bm_sz` Bot Manager cookies; known wall is Akamai Access Denied with a
  reference number; SKU-keyed PDP URLs (`/site/<slug>/<sku>.p?skuId=<sku>`);
  fulfilment computed per ZIP/store.
- Peretz Agency, "We Tested an AI Shopping Agent in 15 US Stores" (Oct 23, 2026
  test) — browser agent reached Best Buy's cart, plain requests refused, default
  offer from a marketplace seller.
- Best Buy Developer Portal + API documentation (developer.bestbuy.com,
  bestbuyapis.github.io) and AnchorTerminal's 2026 review — free self-serve
  catalogue API (Products/Stores/Categories/Recommendations/Buying Options,
  5/sec, 50k/day, `addToCartUrl` in responses); Commerce (ordering) API
  invite-only.
- Guest checkout: GetHuman Best Buy FAQ ("not mandatory to have a Best Buy
  account… checkout as a guest"), RetailMeNot/DealHack checkout walkthroughs
  ("Continue as Guest"), Stellar AIO Best Buy guide (Guest Mode vs account
  checkout; Akamai/queue handling on releases).

---

## Addendum — Tue Nov 25, 2026 (daylight, the operator-approved tests)

Scope-note Steps 1–2 (§6) were run today, supervised, research/test only: no bot
adds, no purchases, no bot sessions, no logins. Test 2 used throwaway Chrome
profiles on CDP 9224 only — the bot's Chromes (9222/9223) and the VM's real
mouse were never touched. Total bestbuy.com loads: 6, paced ≥10s apart.

### Test 1 — Developer API find path (no browser)

Confirmed against the official docs (bestbuyapis.github.io) and the developer
portal today, plus one keyless probe:

- **Endpoints (live):** `https://api.bestbuy.com/v1/` — Products, Stores,
  Categories, Recommendations; Buying Options (open-box) on `/beta/`;
  **Commerce (ordering) API is invite-only for partners**, docs shared only
  after approval. The free key cannot order — same split as eBay.
- **What the free key unlocks:** full catalogue search (query syntax with
  operators/AND/OR/wildcards, facets, sort, `show=` field selection,
  `pageSize` ≤100, `cursorMark` paging), near-real-time `salePrice` /
  `regularPrice`, `onlineAvailability` + `orderable` status, per-store
  availability (`/v1/products/<sku>/stores.json` with a postal code), and
  `addToCartUrl` click-through links in responses (response links expire
  after 7 days).
- **Limits (API terms, last updated Feb 23, 2021):** 5 calls/sec and
  50,000 calls/day per key; over-limit calls return 403 and trigger an email
  to the key holder. One key per developer, passed as the `apiKey` query
  parameter — it will appear in URLs, so it must be kept out of bot-visible
  logs (same handling as the eBay Browse keys).
- **Terms that bind us:** attribution (data credited to Best Buy, logo where
  displayed); caching temporary only, ≤72 hours; no analysing Best Buy
  pricing on behalf of other retailers; no resale/derivative works; Best Buy
  may terminate access at any time.
- **No keyless tier:** a probe of `GET /v1/products/8880044.json` without a
  key returned HTTP 403 `{"errorCode":"403","errorMessage":"We were unable
  to locate your API Key."}` — a key is mandatory.
- **Getting a key — the exact step, NOT done in this run:** go to
  developer.bestbuy.com → "Get API Key" → it routes to
  developer.bestbuy.com/login → register/sign in for a developer account
  (name + email, accept the Developer API terms) → the key is issued inside
  the account. **This registration is the operator's step** (account in his name);
  it was not performed. No partner/commercial status is needed for the
  catalogue endpoints. After signup, the key should be stored on browser-vm
  chmod 600, like `~/.<credential-file>`.
- **Verdict: find path VIABLE, pending the operator's ~5-minute signup.** Docs/SDKs
  are stale (last changed 2021) but the API itself is live and answering.

### Test 2 — QUIC / HTTP/2 A/B (isolated profiles, CDP 9224)

Method: fresh throwaway profile per arm, Playwright `connect_over_cdp`, the
bot Chrome's real flag set mirrored (`--no-sandbox --disable-dev-shm-usage
--disable-blink-features=AutomationControlled --password-store=basic
--disable-gpu --enable-unsafe-swiftshader --no-first-run
--no-default-browser-check`). Arms ran with `--headless=new` so the test
windows could not touch the desktop session in use elsewhere on the VM; the
network stack is identical, and the Nov 21 failures occurred in headed
Chrome, so headless is not the differentiator. PDP target: the Sony
WH-1000XM5 page — **note the site has migrated PDP URLs** from the legacy
`/site/<slug>/<sku>.p?skuId=` form (§3) to `/product/<slug>/<code>` (some
with `/sku/<sku>` appended); the XM5 PDP is now
`https://www.bestbuy.com/product/sony-wh-1000xm5-wireless-noise-cancelling-over-the-ear-headphones-black/J7XSRH5CXG`.

| Arm | Flags (delta) | Homepage | Search (XM5) | PDP (XM5) |
|---|---|---|---|---|
| A — control | bot flags, fresh profile | **200**, real content | **200**, results rendered | **FAIL** — `net::ERR_HTTP2_PROTOCOL_ERROR` |
| B | A + `--disable-quic` | skipped (load budget) | **200**, results rendered | **FAIL** — `net::ERR_HTTP2_PROTOCOL_ERROR`, identical |
| C — §2.1 follow-on | B + `--disable-http2` (forces HTTP/1.1) | — | — | **FAIL** — navigation timeout 45s; page never rendered |

- The Nov 21 blocker **reproduced exactly** in the control arm, on the same
  product family, while homepage and search loaded fine — the narrow
  failure shape from §1 is unchanged.
- **No Access Denied page, 403, 428 or challenge appeared in any arm.** This
  is still a transport-shaped failure, not the Akamai wall page.
- **Does `--disable-quic` change PDP loading? NO.** With QUIC off, Chrome
  falls back to HTTP/2 and the PDP dies with the identical HTTP/2 protocol
  error — the failure lives on the HTTP/2/TCP path, not HTTP/3/QUIC.
  Forcing HTTP/1.1 (arm C) removes the protocol error but the PDP hangs and
  never renders, which is not a fix. The flags ladder is exhausted: this
  points away from a local QUIC bug and toward the PDP route's connections
  being killed/stalled at the edge (§2 cause 1), or an HTTP/2-path fault
  only a NetLog could pin down.
- **Gate check (§6/§7):** the build gate was "a PDP loads cleanly and
  repeatedly." Not met in any arm — best result was a hang. **Gate stays
  closed.** Both throwaway Chromes were killed and their profiles deleted;
  ports 9222/9223 verified untouched afterwards.

### Updated recommendation (Nov 25)

- **Deterministic add-path build: NO-GO** — unchanged from §7, now with the
  flags question settled by experiment rather than left open. Do not build
  the driver/wrapper on a route where no PDP has ever loaded.
- **API find path: GO** — the one action item is the operator's developer signup
  (above). It gives the bot Best Buy price/availability/seller answers with
  zero browser and zero WAF exposure, the same division of labour that made
  eBay work, and it stays useful even if the browser route never opens.
- If the browser route is revisited later, the remaining untested lever is
  the human-navigation pattern in the bot's real headed Chrome
  (homepage-first, mouse-driven — the pattern that just worked for
  OpenTable), plus a NetLog capture on a failing PDP. More Chrome flags are
  not the answer.
