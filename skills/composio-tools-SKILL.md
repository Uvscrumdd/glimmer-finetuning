---
name: composio-tools
description: "Use Composio tools for web search and external API data."
version: 1.1.0
author: Womble
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Composio, Web, API, Data]
---

# Composio tools — web and API access

## When to Use

Use when the user asks for web search, page fetch, or external API data (financials, news, etc.). Use when the user explicitly requires Composio-only web access.

Do NOT fall back to ~/bin/searx, ~/bin/vm-browse, or any other web route when the user has explicitly required Composio-only access. Do NOT run local browsers or curl for the same task.

## Google services via Composio

the operator's Google account is connected through Composio. There is NO direct Google API token on this machine — the old google-workspace skill/route is retired; never look for google_token.json or run its setup.

- Gmail: use the `gmail-composio` skill (GMAIL_* tools).
- Google Calendar: use GOOGLECALENDAR_* tools through this same Composio MCP (find slugs with COMPOSIO_SEARCH_TOOLS, e.g. GOOGLECALENDAR_EVENTS_LIST). Two calendar accounts are connected — if a query on one returns nothing, check the other before concluding the calendar is empty.
- For "when is X / do I have X" questions: FIRST list events over a date window covering today through the next 14 days (GOOGLECALENDAR_EVENTS_LIST across BOTH accounts) and scan the titles yourself, including suffixed or variant one-off instances (e.g. "<surname> Gang Dinner - Thanksgiving Edition"). Use GOOGLECALENDAR_FIND_EVENT only as a supplement, never as the sole source — its name matching can return a recurring series' next regular instance and hide a one-off happening today.

## Discovery → execution flow

1. Find the right tool(s) first.
   - Call mcp__composio__COMPOSIO_SEARCH_TOOLS with queries[].
   - Read toolkit_connection_statuses: has_active_connection and instant_account.allowed_tool_slugs.
   - If a tool is missing from the allowed list, do not try it — it needs the user's own account via COMPOSIO_MANAGE_CONNECTIONS.

2. Check credits before you run.
   - If the search result shows prices, note the cost.
   - If a tool is on an instant account, be prepared for a "wallet is out of credits" error.

3. Get the schema if the slug is unfamiliar.
   - Call mcp__composio__COMPOSIO_GET_TOOL_SCHEMAS for tool slugs with schemaRef.
   - Build arguments strictly from the returned input_schema — do not invent fields.

4. Execute.
   - Use mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL with one item per tool.
   - Include thought, session_id from the search result, and a one-sentence rationale.

5. Cite sources.
   - Return URLs/IDs from the tool output inline with the answer.
   - Never answer from memory of a previous turn; always answer from the fresh tool output.

## Pitfalls

- Instant accounts run out of credits fast. The error is "The user's Composio wallet is out of credits, so Instant calls are paused.". Stop after the first such error for that toolkit — retrying the same tool will fail again. Offer to add credits or connect a personal account.
- Do not assume a symbol or ticker is correct. Verify it with a search tool (e.g., TWELVE_DATA_SEARCH_SYMBOLS, EODHD_APIS_SEARCH_INSTRUMENTS) before querying for data.
- Do not guess dates or timezones. Use the time_info.current_time_utc from the search result to construct parameters.
- Do not execute a tool without an ACTIVE connection. If COMPOSIO_SEARCH_TOOLS reports no active connection, call COMPOSIO_MANAGE_CONNECTIONS first.

## User preferences

- When the user says "use ONLY Composio tools for web access", treat it as a hard constraint for that task. Do not mix in searx/vm-browse.
- When the user asks for a closing value or price, return the value with the date it applies to, and state whether the date is the most recent trading day.
