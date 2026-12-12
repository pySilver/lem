---
worth: no
where: src/lem/app/landing/polish_done.py:touched
added: 2026-12-12
---
# The freeze compares a test line's path as written with git's changed paths

On the base, polish.frozen gives a test line's files as the plan spells them and touched keeps those in checks_diff.paths, so a green criterion whose line names ./tests/x.py is not refused when the pass edits tests/x.py.

Seen outside the change by review round 1 of task base-broken-criteria-tests-get-repaired (2026-12-12); the base commit has it.

Decided against: no plan of record spells a test path with ./
