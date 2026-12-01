---
worth: no
where: src/lem/board/views/frame/status.py:trouble
added: 2026-12-01
---
# A failed look that forge.json keeps is not red after a restart of the server

The last look at GitHub fails and forge.json keeps failed and failure newer than looked; the server restarts, so its memory holds no problem, and until the next look the sign is green live, the failure only in a missed look's hover; the base's footer said the age of the last good look, not red, in the same case.

Seen outside the change by review round 1 of task board-status-highlights-clear-2 (2026-12-01); the base commit has it.

Decided against: it lasts at most until the next look, about 3 minutes, and a look that fails again puts the failure in the server's memory, which shows it red
