---
worth: later
where: src/lem/board/pages/kept.py:Tick.found
added: 2026-12-12
---
# A task record that fails to read once stays off the board until another watched file moves

When a task.json stamps but its open fails once, the survey lists the task as unread, and later ticks with the same digest of the watched files reuse that survey (before.found.read if before and unmoved), so the card stays absent; the base's kept.py reused before.found.read on the same digest in the same way.

Seen outside the change by review round 2 of task lighter-board-server (2026-12-12); the base commit has it.
