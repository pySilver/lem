---
worth: later
where: src/lem/app/landing/checks_early.py:sent
added: 2026-12-21
---
# the early read's line goes to a session that Lem closed and the owner brought back with undo

The owner undoes Lem's close of a fast task's session in agterm while the task's checks run; checks_early.sent takes log.carrier and Seen.to with no check of log.let_go, so that reopened session gets lem: SLUG early; the line only starts early work that the review reads again after the checks.

Seen outside the change by review round 1 of task reach-the-session-in-another-window (2026-12-21); the base commit has it.
