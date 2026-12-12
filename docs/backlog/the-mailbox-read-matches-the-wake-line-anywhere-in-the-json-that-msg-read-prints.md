---
worth: later
where: src/lem/adapters/agterm_sessions.py:AgtermLooks.waiting
added: 2026-12-12
---
# The mailbox read matches the wake line anywhere in the JSON that msg read prints

waiting returns line in printed over the whole msg read output, so a mail that quotes the line, such as Did you receive lem: gift-note limit?, counts as the wake waiting after the session took it: delivered sends no line and the chip says wake unread

Seen outside the change by review round 2 of task unread-wake-shows-on-the-board (2026-12-12); the base commit has it.
