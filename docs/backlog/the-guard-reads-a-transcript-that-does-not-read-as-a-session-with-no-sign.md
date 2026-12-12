---
worth: no
where: src/lem/adapters/claude_tail.py:Kept.of
added: 2026-12-12
---
# The guard reads a transcript that does not read as a session with no sign

A transcript whose open fails gives None and Newest(), the answers of a transcript with no sign, while claude_signs.signs_of still says read=True when the process reads; when the open fails at both looks of one tick, the guard can count a session that answered its status wake in its transcript as idle and open a fresh session 10 minutes after the wake; the base's file_sign and file_turn did the same.

Seen outside the change by review round 2 of task lighter-board-server (2026-12-12); the base commit has it.

Decided against: it needs one transcript to fail to open at both looks of one tick, which no run has shown
