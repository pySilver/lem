---
worth: no
where: src/lem/board/views/frame/counted.py:counted
added: 2026-12-12
---
# The count of rows scans every row once for each task

`counted` calls `mine(rows, seen)` for each task, and `mine` scans every row of what waits once
for each call: with the 454 tasks of the measuring world of task lighter-board-server
(2026-12-12), each whole page and each stream redraw scans the rows 454 times. The result is
right; only its time grows with the tasks times the rows.

Decided against: a cost the measured hour of that task held under 0.1 core with it.
