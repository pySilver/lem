---
worth: later
where: src/lem/model/owner/waiting.py:choice_rows
added: 2026-12-20
---
# A "Pick an option in your Inbox" row with no live session never clears

An answered investigation put its choice in the owner's Inbox and its session then ended before his pick; the board and lem waiting show Pick an option in your Inbox, he picks in the Inbox, but no session takes his reply, a new session for an ended task is refused and the server skips an ended task's waiting asks, so the row stays and still says the session takes his answer until lem prune or lem ask close; nothing is lost, as his answer stays in the Inbox.

Seen in the change by review round 1 of task show-what-still-waits (2026-12-20), as a should over the bar.
