---
worth: no
where: src/lem/kernel/logs.py:fault
added: 2026-11-29
---
# The fault log is written past the fence's resolved-path look

Under the test entry, fault opens lem.log with log.open("a") and the fence checks only the home folder and the lock beside it, so a case whose home held lem.log as a link outside the run's root would have a traceback appended there with no trip; the base opens it the same way.

Seen outside the change by review round 1 of task full-run-guard-ignores-other-tasks (2026-11-29); the base commit has it.

Decided against: only a case that links its home's lem.log out of the run's root meets it, and none does
