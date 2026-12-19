---
worth: later
where: src/lem/app/landing/checks_criteria.py:red
added: 2026-12-19
---
# A refused record write leaves the base output of a test that no recorded run made

A Lem 0.4.35 process that runs lem criteria red for a task whose record this release raised to form 2 writes red/criterion-N.M-base.log before tasks.applied, is then refused with record-form, and leaves a base log that no recorded run made; the newer release's next run writes the file again before its record, which limits the harm.

Seen outside the change by review round 1 of task older-release-keeps-new-fields (2026-12-19); the base commit has it.
