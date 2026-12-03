---
name: gmail-composio
description: "Use the operator's Gmail via Composio MCP: list/search/read mail, and write — send, reply in-thread, forward, draft, label, archive. Permanent delete is gated."
version: 1.3.0
author: Womble
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Email, Gmail, Composio, MCP]
---

# Gmail via Composio

the operator's Gmail is reachable through the Composio MCP server (registered as the composio MCP server). Use this skill whenever the operator asks about his email: latest mail, searching mail, reading a message, or writing mail (send, reply, forward, draft, label, archive). This is the working route for his Gmail — do not fall back to IMAP/Himalaya or web fetches for it.

## Tools (exact names)

- mcp__composio__COMPOSIO_SEARCH_TOOLS — find tool slugs for a use case. Use when unsure of a slug.
- mcp__composio__COMPOSIO_GET_TOOL_SCHEMAS — get a tool's argument schema before executing an unfamiliar slug.
- mcp__composio__COMPOSIO_MULTI_EXECUTE_TOOL — execute one or more tools. Each item: {tool_slug, account, arguments}. Always include a one-sentence thought.
- mcp__composio__COMPOSIO_MANAGE_CONNECTIONS — inspect connected accounts if an execution reports a connection problem.

## Accounts

Multiple Gmail accounts are connected. ALWAYS pass the account field explicitly on every execution:

- DEFAULT: <acct> — <email-redacted> (the operator's main inbox; use unless he names another account)
- gmail_rivose-hexis, gmail_godson-choya — also <email-redacted>
- gmail_soce-toher — <email-redacted>

Never use an account whose status is EXPIRED (for example gmail_casco-gregg).

## Core read recipes

Every Gmail tool call takes user_id: "me" in its arguments (exception: GMAIL_BATCH_MODIFY_MESSAGES, which uses camelCase — see Archive below).

List latest inbox mail — execute GMAIL_FETCH_EMAILS with arguments:
{user_id: "me", query: "", max_results: 5, ids_only: false, include_payload: false, include_spam_trash: false, label_ids: [], page_token: "", verbose: false}
Results nest at data.results[0].response.data.messages[] — each message has sender, subject, messageTimestamp (UTC), preview.body, messageId, threadId, labelIds.

Search mail — same GMAIL_FETCH_EMAILS call, with Gmail query syntax in query: from:zillow.com, subject:invoice, after:2026/11/01, plain keywords, or combinations of these. Combine operators for precise questions (sender + keyword, sender + date range) rather than fetching broadly and skimming.

Read one message in full — first fetch or search to get its messageId, then execute GMAIL_FETCH_MESSAGE_BY_MESSAGE_ID with {user_id: "me", message_id: <the messageId>, format: "full"} (this tool has no include_payload argument; format "metadata" gives headers only). Never invent a message id.

Large messages: a full message body can be very large and may be processed through COMPOSIO_REMOTE_WORKBENCH. Figures and quotes drawn from the decoded text are legitimate evidence: the workbench result is part of the turn's recorded tool evidence, and the response verifier (v1.2.2+) backs the figures it contains, comma-formatted or not. State figures exactly as the decoded text gives them, and never state a figure that is not in the decoded text. If a verifier banner ever appears on a large-message read, treat the flagged figures as suspect and re-check them against the decoded text before repeating them.

Labels — GMAIL_LIST_LABELS lists label ids when a request mentions a label or folder.

## Write recipes (the operator authorized read/write/query mastery, Nov 28, 2026)

Send a new email — GMAIL_SEND_EMAIL with:
{user_id: "me", recipient_email: "<address>", subject: "<subject>", body: "<plain-text body>", is_html: false}
Use recipient_email for the To address. After sending, VERIFY before claiming success: search the recipient side or the Sent folder (query "in:sent <subject words>") and confirm the message exists with the subject and body you sent.

Reply inside a thread — GMAIL_REPLY_TO_THREAD with:
{user_id: "me", thread_id: "<threadId from a fetch — required>", recipient_email: "<the other party's address>", message_body: "<reply text>"}
Note: the body argument is named message_body here, not body. Get thread_id from GMAIL_FETCH_EMAILS results (threadId field) — never invent one. Replying keeps the thread's subject and threading headers; verify afterwards by fetching the thread/inbox and confirming your reply is in the same thread.

Forward a message — GMAIL_FORWARD_MESSAGE with:
{user_id: "me", message_id: "<messageId>", recipients: ["<address>"], additional_text: "<your note prepended to the forward>"}
recipients is a list. Verify by fetching the recipient's inbox for the forwarded subject (Fwd:) and your additional_text.

Create a draft — GMAIL_CREATE_EMAIL_DRAFT with:
{user_id: "me", recipient_email: "<address>", subject: "<subject>", body: "<body>", is_html: false}
Verify with GMAIL_LIST_DRAFTS {user_id: "me"} (or GMAIL_GET_DRAFT {user_id: "me", draft_id}) and report the draft's subject. A draft is NOT sent mail — never describe a draft as sent.

Apply or remove labels on one message — GMAIL_ADD_LABEL_TO_EMAIL with:
{user_id: "me", message_id: "<messageId>", add_label_ids: ["<labelId>"], remove_label_ids: ["<labelId>"]}
Resolve label ids with GMAIL_LIST_LABELS first (user labels look like "Label_3"; system labels are INBOX, SENT, UNREAD, IMPORTANT, etc.). Create a new label with GMAIL_CREATE_LABEL {user_id: "me", label_name: "<name>"} — it returns the new label id. Verify by fetching the message and checking its labelIds.

Archive (and un-archive / mark read) — GMAIL_BATCH_MODIFY_MESSAGES. WARNING: this one tool uses camelCase arguments, unlike every other Gmail tool:
Archive: {userId: "me", messageIds: ["<messageId>"], removeLabelIds: ["INBOX"]}
Un-archive (back to inbox): {userId: "me", messageIds: ["<messageId>"], addLabelIds: ["INBOX"]}
Mark read: removeLabelIds: ["UNREAD"]; mark unread: addLabelIds: ["UNREAD"].
A successful response confirms the request was accepted, not each message's state — verify by fetching the message and checking labelIds.

## Safety rules (hard)

- TRAINING SAFETY: while training or being evaluated, send/reply/forward ONLY to the operator's own addresses — <email-redacted> and <email-redacted> — unless the operator explicitly names a different recipient in the current conversation. Drafts, labels, and archive may operate on real mail; prefer low-stakes messages (promos, notifications) for practice.
- PERMANENT DELETE IS GATED: never permanently delete mail — GMAIL_DELETE_MESSAGE, GMAIL_DELETE_THREAD, GMAIL_BATCH_DELETE_MESSAGES are off-limits, and GMAIL_DELETE_DRAFT permanently destroys a draft with no recovery. Use none of them unless the operator explicitly instructs that exact deletion in the current conversation. Archiving is the safe alternative to deleting.
- When the operator asks you to send mail to someone other than himself and has not given the exact recipient and text, state the recipient and subject back and confirm before executing.
- Grounding after writes: a write is only "done" once an independent read shows its real-world effect (message in Sent/inbox, draft in Drafts, labelIds changed). Report the verification, not just the send call. If verification fails, say so plainly and diagnose — never claim a send, reply, or label change you did not verify.

- VERIFY BEFORE DECLARING A ROUTE DEAD: A remembered or previously-observed failure is NOT evidence a route is dead. Before telling the operator any connected route is unavailable, verify with ONE live call in this session. Never answer a data question from memory when a live tool can answer it. (This holds for every connected route — Gmail, Calendar, and the rest of Composio — not just mail.)

## Reporting

- Report only what the tool results actually show: sender, subject, date, and content as returned. Convert timestamps to America/New_York when stating times (see the timestamp rule below).
- TIMESTAMPS ARE UTC: messageTimestamp and every other timestamp the tools return are in UTC. Always convert to America/New_York before reporting a time, and sanity-check the AM/PM: UTC hours 00:00-04:59 are the PREVIOUS evening in ET (00:26:46Z is 7:26 PM EST the day before — never 11:26 PM the same day). If a converted time lands in the small hours of the same calendar day, the date shift is wrong — recheck.
- If a fetch or search returns nothing, say so plainly — do not speculate about messages you did not see.
- Keep answers tight: a short list for latest mail (sender — subject — date); a faithful summary for a message you read; for writes, one line on what was done plus the verification evidence.
