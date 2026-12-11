---
worth: no
where: src/lem/board/views/panel/waiting.py:waits_for
added: 2026-12-10
---
# A parked queued task's panel names only the task before it

A queued task that the owner parked, whose task before it still runs, shows on its panel the line
"It starts after “TITLE” ends" (`waits_for`). The park holds its turn too: when TITLE lands, the
board's server still gives it no turn (`board/duties/queue.py`, `turn`, which needs no hold), so
the line names one wait of two. `main` at 9b4791661 says the same. Seen by the polish pass of the
task queued-task-waits-while-runs-wait (2026-12-10), whose change gives the panel no line at all
for a held queued task once the task before it ended.

Decided against: the panel's fact "Parked" stands beside the line, and the owner parked the task himself
