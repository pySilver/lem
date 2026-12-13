---
worth: no
where: src/lem/board/views/activity/happenings.py:by_question
added: 2026-12-13
---
# The owner's Yes or No on a changed criterion has no row on Timeline or Activity

by_question reads task.questions, and change_back.answered writes his answer into task.asks with no journal entry, so neither the view nor the fold of Timeline shows it

Seen outside the change by review round 1 of task each-tab-opens-with-an-overview (2026-12-13); the base commit has it.

Decided against: under the bar, the owner's word of 2026-12-13: the Criteria tab shows the change and his answer; only Timeline's list lacks the row
