---
worth: later
where: src/lem/app/owner/heard.py:on_task
added: 2026-12-07
---
# The owner's go alone or busy takes no option of an answered task whose choice waits

Task `inbox-link-opens-on-phone` finds no bug, puts its three options for the owner in the task's
thread of his Inbox, moves the task to `answered` and waits for his pick. On his phone he replies
"go alone" in that thread at 10:33 UTC, to let Lem take the recommended option. The thread gets
'The owner's "go alone" of 10:33 UTC changed nothing, because inbox-link-opens-on-phone ended, and
Lem changes nothing of a task that ended.', though the question still waits there, and the
recommended option is not taken. His "busy" on the machine passes over the task too, and the
question waits for his own pick.

`on_task` runs `book.writable` (`src/lem/model/decisions/book.py`) first, which refuses every word
on a task in `ENDED` with the code `ended`, and `heard_told.py` gives that code's message. The sweep of "busy" reads only the tasks that did not end
(`src/lem/app/owner/busy_marks.py`, `going`). Step 4 of `skills/lem/stages/investigate.md` puts
the choice before the move to `answered` and keeps the session open, so an answered task can hold
an ask that waits.

The fix: his word on an answered task whose ask waits takes that ask's recommended option, as it
does for an open page of a talk.

Seen in the plan talk of task `answered-task-asks-its-choice` (2026-12-07, question 1, decision 1
of its plan), outside that task, which changed only the stage text.
