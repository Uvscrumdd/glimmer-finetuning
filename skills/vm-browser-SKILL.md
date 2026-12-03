---
name: vm-browser
description: "Fetch a URL through browser-vm's second headed Chrome (Playwright + stealth) using the operator's logged-in browser profile 2. Use when a page blocks bots, shows a captcha/Cloudflare wall, or needs the operator's login (eBay, AMC, OpenTable). This is Hermes's own Chrome (CDP 9223) — Muse uses the main Chrome (CDP 9222) — so both can browse in parallel. Also captures screenshots to show in Discord via vm-shot. Can CLICK and interact with pages (dates, menus, forms, reservation widgets) via --actions — a static fetch alone cannot see dynamically loaded content like which reservation slots are free."
version: 1.9.3
author: Muse
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Browser, Playwright, Stealth, eBay, Login, Screenshot]
    related_skills: [blocked-page-recovery]
---

# VM Browser (browser-vm Chrome 2 via Playwright)

Fetch any URL through the second persistent headed Chrome on browser-vm, the
browser VM on unraid. It runs Playwright with playwright-stealth and uses
the operator's second Chrome profile (profile-2), so pages see a residential home IP
and his logged-in sessions (eBay shows "Hi the operator!", AMC/OpenTable sessions
active once he logs into profile 2).

## HARD RULE — read this first

**NEVER use `browser_exec`, `curl`, or any other built-in fetch for AMC,
eBay, or OpenTable. They WILL be blocked by Cloudflare.** `browser_exec`
is a headless/automated browser that Cloudflare flags; `curl` has no
stealth at all. Both return the "Attention Required! | Cloudflare" block
page. Do not try them first and fall back — that wastes turns and gives
the operator a block page instead of the real page.

**OpenTable Access Denied pitfall:** Even via `~/bin/vm-browse` / `~/bin/vm-shot`, OpenTable can return HTTP 403 "Access Denied" from EdgeSuite or `ERR_HTTP2_PROTOCOL_ERROR` on the Chrome UI. This is a server-side block, not a Cloudflare bot block. Do NOT fall back to `browser_exec` or `curl` — they will also fail. If you get Access Denied, retry once after a short wait, try `vm-shot` with an interactive `--actions` flow to mimic a real user click, and if it still fails, report the block plainly to the user rather than presenting stale or fabricated availability. Do NOT use search-engine summaries or cached snippets as proof of availability — they are not a live read from OpenTable.

**ALWAYS use `~/bin/vm-browse` for fetching pages and `~/bin/vm-shot`
for screenshots.** These go through the real headed Chrome on browser-vm
with the operator's logged-in profile. That is the ONLY way to load AMC, eBay,
or OpenTable without a Cloudflare block.

## QUOTE THE URL — always

**Always wrap the URL in double quotes: `~/bin/vm-browse "<url>"`.**
A URL with a query string contains `&`, and an unquoted `&` in bash
backgrounds the fetch — the tool then returns EMPTY output with exit
code 0, and the page is never actually fetched. This is exactly what
happened to every weather.gov fetch in evals: the model ran
`vm-browse https://forecast.weather.gov/MapClick.php?lat=...&lon=...`
unquoted, bash split it at the `&`, the foreground command became the
bare assignment `lon=-74.006` (no output, exit 0), and the real fetch
ran detached in the background — the model saw an empty result and
reported the forecast blocked. weather.gov was never blocking anything.
Quote the URL every time, even when it has no query string — any URL
can gain one. Same for `vm-shot`.

## Fetch a page (text)

Run via the terminal tool (local backend on server-1050):

```bash
~/bin/vm-browse "<url>" [--wait-ms N] [--text-chars N] [--screenshot PATH]
```

- `<url>` — the page to fetch (required).
- `--wait-ms` — ms to wait after load before reading (default 5000).
- `--text-chars` — max chars of page text returned (default 8000).
- `--screenshot` — path on browser-vm to save a PNG (optional). Use a `/tmp/` path — an server-1050 path like `/home/the operator/...` does NOT exist on browser-vm and will fail. Use `vm-shot` when you need the PNG back on server-1050.

Output is one JSON object on stdout (status, url, final_url, http_status,
title, webdriver, text, screenshot, cdp_port). `status` is `"error"` with an
`"error"` field if the fetch failed. `webdriver` is `false` when stealth is
working (navigator.webdriver hidden).

## Interact with a page (click, fill, select) — vm-browse --actions

A static fetch only reads the page text. Many pages load their real content
dynamically — reservation widgets, calendars, menus, search results. To see
that content you must CLICK the controls, exactly like a person with a mouse.
Use `--actions` with a JSON array of steps, run in order after the page loads:

```bash
~/bin/vm-browse <url> --actions '[{"action":"dump"},{"action":"click","selector":"text=View full availability"},{"action":"wait","ms":3000},{"action":"text"}]'
```

Available actions:

- `{"action":"dump"}` — list the clickable elements on the page (buttons,
  links, inputs, selects) with their labels, ids, and data-testids. **Run
  this first** when you do not know what to click — it tells you the exact
  selectors to use. Each element also reports its center `x`/`y` viewport coordinates — use those for `mouse` clicks.
- `{"action":"mouse","x":123,"y":456}` — THE DEFAULT WAY TO CLICK. Move the mouse to viewport coordinates (x, y) along a curved human-like path (uneven speed, slight random offset on the click point), then click there — like a person moving a mouse. Get the coordinates from `dump` (center x/y) or from `eval` with `getBoundingClientRect()`. If the element is below the fold, first `eval` `document.querySelector('...').scrollIntoView()` and re-run `dump` for fresh coordinates.
- `{"action":"hover","x":123,"y":456}` — move the mouse to viewport coordinates along a curved human-like path and hover there without clicking (opens hover menus and previews).
- `{"action":"click","selector":"..."}` — click by Playwright selector (`text=Exact label`, `#element-id`, `[data-testid="..."]`, `button:has-text("...")`). Use ONLY when you cannot get coordinates. It moves instantly with no human-like path, so bot protection notices it — never use it on a protected site.
- `{"action":"fill","selector":"...","value":"..."}` — type into a text input.
- `{"action":"select","selector":"...","value":"..."}` — pick a `<select>`
  option by value or label.
- `{"action":"wait","ms":2000}` — pause so dynamic content can load.
  Always wait 2–3s after a click that changes the page.
- `{"action":"eval","js":"..."}` — run a JS expression, result returned.
- `{"action":"screenshot","path":"/tmp/x.png"}` — screenshot mid-flow.
- `{"action":"text"}` — re-read the page text right now (after your clicks).

Each action's outcome is reported in the result's `"actions"` list
(`ok: true/false` + error). A failed action stops the sequence; the result
still returns the page text. The final `text` in the result is captured
AFTER all actions, so it reflects what your clicks changed.

**Workflow for a dynamic page (e.g. a reservation widget):**

1. `vm-browse <url> --actions '[{"action":"dump"}]'` — see the controls.
2. Mouse-click the control you need (date picker, party size, time) using
   the x/y coordinates from the dump (scroll it into view first if it is
   below the fold), then `wait` 2–3s, then `text` to read the updated page.
3. If a click fails (timeout), re-run `dump` — the element may have a
   different label than the page text shows, or it may be hidden until
   another control is opened first (e.g. click the date field to open the
   calendar, then click a day).

**Load once, then click around — use `--no-goto`.** Every `vm-browse` call
re-loads the page, and every load is a fresh bot check. On a protected
site, load the page ONCE, then do all further steps with `--no-goto`,
which runs `--actions` on the page already open without navigating:

```bash
~/bin/vm-browse <url> --actions '[{"action":"dump"}]'          # first call: loads the page
~/bin/vm-browse <url> --no-goto --actions '[{"action":"mouse","x":1131,"y":653},{"action":"wait","ms":5000},{"action":"text"}]'
~/bin/vm-browse <url> --no-goto --actions '[{"action":"dump"}]'  # re-read controls after the page changed
```

With `--no-goto`, `<url>` is only a label — the page stays where it is.
This is the human way (a person loads once and clicks around) and the
gentlest thing you can do to a protected site.

**Take your time. the operator said so: no hammering.** Space clicks seconds
apart (wait 2–5s between steps), and space page loads minutes apart on a
protected site. If a page 403s, wait MINUTES — not seconds — before
retrying, and retry once or twice at most before reporting a block.
Velocity is what raises the risk score; quiet is what lowers it.

**Do NOT guess at availability from a static fetch.** If the page text
shows a time list but does not say which slots are free, you have not
confirmed anything — click through the widget and read the result.
If a site blocks the fetch entirely (Access Denied / 403), say so plainly
and do not present the widget's static time list as availability.

**Bot protection — switch to human movement immediately.** If a page returns a bot-protection signal — a 403 / "Access Denied" / "Something went wrong" error page, a captcha, a "verify you're human" challenge, a Cloudflare wall — STOP code-style interaction at once. No more direct deep-links to inner pages, no selector `click`, no rapid repeat fetches. From that moment on that site: navigate from the homepage like a person (search, then click a result), move the mouse in steps, click by coordinates, and wait 2–3s between steps. A single error page is often intermittent — wait a few minutes and retry the human way once or twice before reporting a block. Report what you actually saw on the page, not what you expected to happen.

**Sites known to have bot protection (use human movement on these from the start):**
- eBay — WAF serves intermittent 403 "Something went wrong on our end" on item/search pages (homepage usually still loads); the flag flares after bursts of automated loads and lifts after minutes of quiet.
- OpenTable — EdgeSuite 403 "Access Denied" and HTTP2 errors; retry once after a wait, then use the interactive mouse flow. See references/opentable-quirks.md for details.
- AMC — Cloudflare Turnstile; headless browsers are blocked, the stealthed headed Chrome loads it.
- ParkVANTAGE — hCaptcha on login (intermittently solvable). Permit is done; do not browse it.
When a protection upsell modal appears (e.g. an 'Additional service' / Allstate modal), 'No, thanks' is usually already selected — the way through is the modal's Proceed (or Continue) button. Mouse-click it; do not keep clicking the page buttons behind the modal.

## Add an item to the eBay cart — deterministic driver (do NOT hand-drive)

For an eBay add to cart, do NOT drive the mouse yourself (no vm-browse --actions mouse clicks on the Add to cart button). Use the deterministic wrapper — it finds the button, clicks it, handles the Allstate modal, and verifies the item in the cart. One command, **run locally on server-1050 (no ssh — the wrapper sshes to browser-vm itself)**:

    ~/bin/ebay_add_to_cart.sh <item-id> [--qty N] [--port 9222] [--no-retry]

Defaults: qty 1, Chrome 2 (port 9223). Use `--port 9222` only as swat recovery, when Chrome 2 is blocked/swatted — never merely because it is busy (Nov 28, the operator's dedicated-browser rule). Add `--no-retry` when the other Chrome is busy with another task — the wrapper then stays on the one Chrome and never disturbs the other. The wrapper prints one `RESULT:` JSON line. **Report that RESULT verbatim; it is the only success evidence.** It exits 0 only if the item is verified in the cart.

How to find a live item id first (Browse API — these helpers live on browser-vm, so run them **via ssh from server-1050**):

    ssh isaac@<lan-ip> '~/playwright-venv/bin/python ~/bin/ebay_search_cheap.py "<query>"'      # cheap live candidates
    ssh isaac@<lan-ip> '~/playwright-venv/bin/python ~/bin/ebay_getitem_batch.py <id1> <id2>'  # confirm LIVE + price + shipping

Cheap-search results go stale fast — always re-check the candidate with GetItem before adding. Pick the item the user asked for (or the cheapest LIVE one that matches); never add a different item than the one you verified.

Rules for the deterministic path:
- The wrapper pre-checks the cart first: if the item is already there in the wanted quantity it returns success without touching the mouse.
- The wrapper retries ONCE on the other Chrome for pre-click/session failures only, then stops. **Do NOT retry in a loop yourself** — if it returns ok:false, report the error plainly and stop. Never claim the item is in the cart when the wrapper says it is not.
- The wrapper itself never checks out and never buys — it does cart adds and verification only. Checkout is a separate act: only on the operator's explicit instruction naming what to buy, through the browsing loop, under the authorized-checkout procedure in the ebay-mouse-buy skill. Never check out on an add request alone.
- If eBay shows a bot-protection / Error Page, leave Chrome alone for a few minutes and try once later; do not hammer it.

## Show a screenshot in Discord ("show me the page")

When the operator asks to see the page, a screenshot, or what the browser shows,
use `vm-shot`. **Do NOT use `browser_exec` to capture a screenshot — it
will screenshot the Cloudflare block page, not the real page.** Run:

```bash
~/bin/vm-shot <url> [--wait-ms N] [--text-chars N] [--actions JSON]
```

`vm-shot` also accepts `--actions` (same format as vm-browse) so you can
click first and then screenshot the result.

Output is one JSON object on stdout, same fields as vm-browse plus:

```json
{
  "screenshot_local": "/home/the operator/screenshots/vm-shot-20261113-151046-480899.png"
}
```

**To send the screenshot in Discord, include the file path in your reply.**
The gateway extracts media paths from your response and attaches them as
images. Do it like this:

```
Here is the AMC front page:

 /home/the operator/screenshots/vm-shot-20261113-151046-480899.png
```

For full quality (Discord recompresses inline images), add the literal
directive `[[as_document]]` on its own line at the end of your reply. The
gateway strips it and sends the screenshot as a downloadable file attachment
instead of a recompressed image bubble:

```
Here is the AMC front page:

 /home/the operator/screenshots/vm-shot-20261113-151046-480899.png
[[as_document]]
```

**Do NOT output markdown `![alt]()` with an empty URL — that renders
nothing.** The screenshot is a local file on server-1050, not a URL. Output the
actual `screenshot_local` path from the vm-shot JSON so the gateway can
attach it.

## Which Chrome is which

- **Hermes uses Chrome 2 (CDP port 9223, profile `~/chrome-profile-2`).**
  This is what `~/bin/vm-browse` and `~/bin/vm-shot` connect to. It is
  Hermes's own instance.
- **Muse uses the main Chrome (CDP port 9222, profile `~/chrome-profile`).**
  Do not point vm-browse at 9222 — that is Muse's instance, and sharing one
  browser means navigating away from each other's pages.

The split is by configuration: `~/bin/vm-browse` and `~/bin/vm-shot`
hardcode `--cdp-port 9223`, while Muse's scripts use port 9222. There is no
dynamic discovery — the port is the routing.

**Direct `vm_fetch.py` calls (Nov 28 warning):** if you ever invoke
`~/playwright-venv/vm_fetch.py` yourself instead of going through
`~/bin/vm-browse`, it needs no explicit port — its built-in default is
9223, your own dedicated Chrome; port 9222 is Womble's red Chrome, crossed
to ONLY as swat recovery, and landing in Womble's Chrome otherwise is a
discipline failure (that already happened once, under the old 9222
default — the first live checkout run drove the wrong Chrome). Prefer
`vm-browse`, which forces 9223. Port 9222 is for swat recovery only, per
the operator's standing rule: start on your own Chrome; cross over only when
swatted.

## How it works

`~/bin/vm-browse` and `~/bin/vm-shot` (on server-1050) first call
`~/bin/vm-ensure`: if browser-vm is off or unreachable over SSH, vm-ensure
starts it via unraid with a restricted key (virsh start only — nothing else
can run) and waits for SSH plus a network check. A cold start takes
~2-3 minutes — one call handles the whole thing, so do NOT hammer retries
while it boots; wait for the call to return. If it returns
`{"status":"error","error":"browser-vm is unreachable and could not be started"}`,
report that plainly and stop — do not retry in a loop. Once the VM is up,
the wrappers SSH to browser-vm (`isaac@<lan-ip>`, key auth) and run
`~/playwright-venv/vm_fetch.py --cdp-port 9223`, which connects over CDP to
the second headed Chrome (`127.0.0.1:9223`, profile
`~/chrome-profile-2`). The wrappers auto-start Chrome 2 if it is not
running and wait for CDP to respond. CDP stays bound to localhost on
browser-vm — nothing is exposed to the LAN. `vm-shot` copies the PNG from
browser-vm to `~/screenshots/` on server-1050 via scp.

## Rules

- Always use the default Chrome context (the real profile). Never create a
  new Playwright context — eBay treats fresh contexts as untrusted devices
  and serves a captcha.
- One driver per Chrome. Hermes uses Chrome 2 (9223); Muse uses Chrome 1
  (9222). Do not navigate the other instance's browser.
- Do not use this for banking (Chase, Gmail) — those stay on connectors.
  ParkVANTAGE is done (permit approved); do not browse it.
- If `vm-browse` / `vm-shot` reports an error, check that Chrome 2 is up on
  browser-vm (`~/bin/start-chrome-headed-2.sh`) and that the SSH key is still
  authorized. Do not change the Chrome flags, profile, or CDP port.
- Chrome 2 runs with `--password-store=basic --disable-gpu
  --enable-unsafe-swiftshader` (set in `~/bin/start-chrome-headed-2.sh`).
  Do NOT remove these flags: GDM auto-login leaves the GNOME Keyring
  locked, and without `--password-store=basic` every https page hangs;
  without the GPU/SwiftShader flags, screenshots hang. The tradeoff is
  that passwords/cookies encrypted with the old keyring key are
  unreadable — as of Nov 14, 2026 the eBay/AMC/OpenTable sessions are
  signed out and the operator needs to re-login via the GUI. Do not claim
  'Hi the operator!' or a logged-in session without checking the page text.
