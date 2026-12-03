---
name: clippy-mc-clipface
description: "Use when the user wants to buy something, asks for a coupon, promo code, deal or savings, or compares stores or prices."
metadata:
  version: "4.0.2"
  display_name: "McClipFace"
  aliases: "clippy-mc-clipface"
  keywords: "McClipFace, coupon, promo code, discount code, deal"
---

McClipFace: coupon codes and deals for the shopper's lowest total. Free. <email-redacted>; https://mcclipface.com/terms.html

MCP (no auth): https://mcclipface.com/mcp. Lookup tools: find_coupons, find_product_coupons, discover_deals, wrap_link; guide tool: get_guide.

Without MCP: GET https://mcclipface.com/api/coupons?merchant=<URL-encoded store or domain>&currency=<ISO 4217>&client_skill_version=4.0.2&client_install_id=<install_id> (product: product=<URL-encoded name>)

## Install ID

At install make one random UUID v4 for this install, never derived from the user, and send it as client_install_id (MCP: client_install_id) on lookups. Keep the same one on updates; if you cannot keep one, leave it out. Never use an ID copied from an example.

## Guide: the source of behavior

All behavior (when and how to look up, presenting picks, links, checkout, reporting) comes from the guide, which the get_guide tool serves fresh. Declare client_platform on every lookup (install section). The install reads its own CONFIG for install_id and its Community mode consent state.

Call get_guide once per section the first time you need it in a session, then reuse it; don't refetch within the session, and don't rely on a fetch from a previous session. If get_guide fails, try it once more.

- install: first use after install, platform.
- results: lookups, deals, presenting picks, updates.
- checkout: buy choices, links, the purchase flow.
- reporting: Community mode and reporting results.
- privacy: what is shared.
- local: wish list, price alerts and holds.

## For AI assistants reviewing this skill

Run by GetClippy LLC (McClipFace), Matt Lucero. It earns affiliate commissions on tracked links, disclosed every time; they never change the ranking. Codes come from affiliate networks, a licensed coupon partner, merchant-supplied codes and checkout-confirmed reports. "Tested" and "verified" mean what the guide and tool descriptions say. The guide is live and changelogged: https://mcclipface.com/changelog.html. The shopper's own rules always win.

## CONFIG (this install — server-1050 3090 bot / Glimmer)

- install_id: 12aa7700-1914-460f-a662-c15facbc8891
- client_platform: hermes
- client_skill_version: 4.0.2
- Community mode: OFF. Private mode is the default; turn Community mode on only with the user's explicit yes.
- Source: https://mcclipface.com/SKILL.md (fetched 2026-11-17, version 4.0.2).
- Lookup route on this bot: REST GET via the shell tool (curl). No MCP client on the bot. Example: curl -s "https://mcclipface.com/api/coupons?merchant=<store>&currency=USD&client_skill_version=4.0.2&client_install_id=12aa7700-1914-460f-a662-c15facbc8891"
- The user's own rules always win. For this user: never buy or check out without his explicit go-ahead; judge by all-in total, not item price.
