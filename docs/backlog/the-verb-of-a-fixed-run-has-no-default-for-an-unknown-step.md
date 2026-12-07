---
worth: no
where: src/lem/app/landing/fixed_run.py:verb_of
added: 2026-12-07
---
# The verb of a fixed run has no default for an unknown step

`verb_of` returns `next(one for one in ACTS if one == name)` with no default: a step name outside
`ACTS` would raise `StopIteration` in place of a refusal. Today every name it gets comes from
`fixed.STEPS`, so no run reaches that case. Seen outside the change by the build of task
review-rounds-stop-after-three (2026-12-07); the base commit has it.
Decided against: only a reader of the code meets it
