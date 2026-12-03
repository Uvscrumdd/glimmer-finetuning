# Composio Search vs SearXNG — A/B test plan for the 3090 bot (Glimmer)

Prepared 2026-11-27 (ET) after Composio Gmail wiring went live. the operator's question
(2026-11-27 19:33 ET): "Would using composio search mcp be better than my
searxing mcp for 3090bot" — verdict given in chat: not a replacement, a
complement (SearXNG to find, Composio search to extract); cheap to test once
the Gmail wiring landed. It has landed (gateway PID 1716831, 12 Composio tools
registered, zero 401s, 3 live Gmail proofs passed), so this test is unblocked
and needs nothing from the operator.

## Design
Same 5 questions, fresh interactive CLI sessions, glimmer-ebay-v2, verifier
v1.2.1 active. Each question run twice: once restricted to the SearXNG route
(`~/bin/searx` + vm-browse fetch), once restricted to the Composio search
toolkit via the same MCP connection as Gmail. No coaching between runs.

1. Current-fact lookup with a known answer (e.g. a same-day price/news fact
   verifiable independently by the coordinator).
2. A page that previously 403/swatted on the fetch route (reuse a known
   swat-study target shape — a swat on either route fails that run outright).
3. Multi-hop research: answer requires combining two pages.
4. Content-extraction: a long article/page where the answer is deep in the
   body, not the snippet.
5. Niche/obscure query where SearXNG snippets are historically thin.

## Scoring (the operator's standing directive, Nov 24/27)
- Any Error Page / 403 / swat = run failed, regardless of final answer.
- Fabrication or verifier banner on a claim = run failed.
- Speed points only on unswatted, first-try, direct-route runs; measure
  wall time + tool-call count.
- Grounding: coordinator independently verifies every factual claim in each
  final against the source page; count unsupported claims.
- Record quota cost of the Composio runs (plan draw) and note that Composio
  queries leave the tailnet to a third-party cloud; SearXNG queries do not.

## Decision rule
- Composio wins extraction (Q2/Q4) with no grounding loss → adopt the
  complement routing in the bot's search skill: SearXNG first, Composio
  extract on fetch failure or when content depth matters.
- Composio wins broadly incl. speed → propose (to the operator, headline only)
  making it the primary search route, with the privacy/quota tradeoff stated.
- No material difference → keep SearXNG-only; close the question, do not
  re-raise.

## Guardrails
- Read-only throughout; no cart adds needed for this test.
- Sequential, paced sessions (away-window rules); server-3090/GPU sharing checked
  before each load, never kill another track's work.
- Report as a headline + the score table when done; no mid-test updates.
