---
worth: later
where: src/lem/board/views/panel/answer.py:going
added: 2026-12-21
---
# the panel of an open task with a repaired block and a waiting repair question tells the owner to merge

an owner whose task's record was repaired with a block while his repair question waits gets a blocked row beside the repair row; fixed_of returns None for the pair before and after this change, and going returns the merge words since the repaired block matches no hold that waits_for reads; it needs a record repair after partial data loss during the repair question

Seen outside the change by review round 2 of task show-the-repair-question (2026-12-21); the base commit has it.
