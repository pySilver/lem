---
worth: later
where: docs/pull-request.md
added: 2026-12-14
---
# the guide promises a Repairs line for a repair at the merge that made no commit

the Repairs part promises a line for each repair at the merge, but src/lem/app/landing/pr_repair_lists.py builds its lines from blocks in commit messages, so a repair with no commit has no line; the base made the same promise

Seen outside the change by review round 1 of task texts-read-casual-and-plain (2026-12-14); the base commit has it.
