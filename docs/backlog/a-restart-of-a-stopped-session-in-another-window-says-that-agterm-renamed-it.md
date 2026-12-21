---
worth: later
where: src/lem/app/sessions/guard_steps.py:restart
added: 2026-12-21
---
# a restart of a stopped session in another window says that agterm renamed it, but it keeps its name

The owner clicks the stopped task's row on the board, and the task's old session runs in another agterm window of this Mac; renamed_old cannot rename it there (AgtermMarks.rename reads the command's window) and puts that only in say, so problem stays None and restarting.beside tells the owner that agterm now names it SLUG · replaced; the old session keeps its name beside the fresh one, and it still gets the replaced line.

Seen in the change by review round 1 of task reach-the-session-in-another-window (2026-12-21), as a should over the bar.
