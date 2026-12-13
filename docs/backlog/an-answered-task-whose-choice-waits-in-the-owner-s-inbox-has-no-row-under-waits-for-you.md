---
worth: later
where: src/lem/model/owner/waiting.py:rows_of
added: 2026-12-07
---
# An answered task whose choice waits in the owner's Inbox has no row under Waits for you

Task `inbox-link-opens-on-phone` finds no bug, and its report leaves the owner three options for
the real fix. Its session puts the choice in the task's thread of his Inbox, moves the task to
`answered` and waits for his pick, as step 4 of `skills/lem/stages/investigate.md` says. At the
Mac the owner opens the board: "Waits for you" has no row for the task, and `lem waiting` does not
count it. The question waits only in his Inbox.

`rows_of` gives a task in `ENDED` only its session's rows and the row of a cleanup that refused
(`unclean_rows`); the row of a wait of his comes from `going_rows`, which an ended task never
reaches. For the app an answered task waits for nobody (`ENDED` in `model/owner/need.py`), while
the row of `answered` in the table of statuses of `skills/lem/SKILL.md` names the owner while its
choice waits.

Seen by the experts of task `answered-task-asks-its-choice` (2026-12-07), outside that task, which
changed only the texts.
