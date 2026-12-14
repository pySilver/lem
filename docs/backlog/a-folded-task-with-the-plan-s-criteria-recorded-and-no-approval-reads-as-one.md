---
worth: later
where: src/lem/board/views/panel/pruned.py:held_of
added: 2026-12-14
---
# A folded task with the plan's criteria recorded and no approval reads as one whose criteria went

held_of returns neither with no approval and no criteria.md, so the tab says the acceptance criteria went with the events, while the fold of the base kept the parsed criteria and listed.criteria_rows shows them under that line; the branch does not touch pruned.py or listed.py

Seen outside the change by review round 3 of task ended-task-goes-whole-after-keep-days (2026-12-14); the base commit has it.
