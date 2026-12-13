---
worth: later
where: src/lem/board/views/tasks.py:COLUMNS
added: 2026-12-13
---
# The first column says nothing waits for you beside a count of waits it does not hold

The board's first column, "Waits for you", holds only the tasks with a step of the owner's on
them (`board/views/standing.py`, `YOURS`), and when it holds none it reads "Nothing waits for
you" (`board/views/tasks.py`, `COLUMNS`). The sidebar's count, the page title and the phone's
icon count every row of what waits, also the rows that stand in no first column: a task with no
session, and a stopped one. So a task `export-notes` in its build, whose session agterm no longer
lists, stands in Building with the row "No session runs this task", the sidebar says "Waits for you 1" and
lists it, and the first column beside it says "Nothing waits for you". A line of an open that
waits (`lines/` of the state folder) counts the same way and never stands in a column: with S's
line "plan-limit-chip-fits-the-card: here or new?" waiting, the sidebar counts 1 and the first
column still says "Nothing waits for you". "No task waits for you" would be false for the task
with no session too (decision 14 of `docs/plans/2026-12-13-shape-question-waits-on-the-board.md`).
