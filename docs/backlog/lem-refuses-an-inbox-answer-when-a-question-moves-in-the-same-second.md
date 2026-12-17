---
worth: later
where: src/lem/app/owner/asked.py:newest
added: 2026-12-17
---
# Lem refuses an Inbox answer when a question moves in the same second

At 12:00:00 UTC, Lem asks the owner to approve the criteria in the session. The owner is away,
so Lem moves the question to the Plannotator Inbox at 12:00:00 UTC. At 12:00:02 UTC, the owner
selects No in the Inbox.

Both questions have the same timestamp. `newest` selects the withdrawn question in the session.
Lem refuses the valid Inbox reply with `owner-word-reply`. When Lem moves the question at
12:00:01 UTC, it accepts the same answer.
