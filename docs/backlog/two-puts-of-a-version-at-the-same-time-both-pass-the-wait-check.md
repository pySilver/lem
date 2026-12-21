---
worth: later
where: src/lem/app/asks/put.py:put
added: 2026-12-21
---
# two puts of a version at the same time both pass the wait check

a session that runs two lem ask put --mockup mockup-2.html at once: each reads the record, mockup_checks.read_first passes for both before the write lock of recorded.written, and each makes its own ask and card, so two cards wait; one session puts one ask at a time, which limits it

Seen outside the change by review round 1 of task recover-the-mockup-question (2026-12-21); the base commit has it.
