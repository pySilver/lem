---
worth: later
where: src/lem/board/views/panel/waiting.py:queued_words
added: 2026-12-21
---
# r1.1 a queued task whose turn was given still shows the queue's stored line on its card and large card

the owner looks at the board just after the server gives a queued task its turn once part-one and part-two landed; waits_for returns None once turned_of is true, so the card and the large card fall back to the stored line Queued: it starts after part-one and part-two while the header shows no Waits for; the base does the same; it ends when the new session writes its first state line, and the status Queued stays true

Seen outside the change by review round 1 of task link-to-the-current-waits (2026-12-21); the base commit has it.
