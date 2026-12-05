---
worth: no
where: src/lem/app/asks/took_typed.py:took
added: 2026-12-05
---
# A typed take with a question number the ask lacks is refused for a stopped Inbox first

The ask 2 of the task export-notes holds two questions, 2/1 and 2/2, and the Inbox does not run.
The session runs `lem ask took export-notes --typed "a file per week" --question 2/9 --reply
msg_3`, with a number the ask lacks. `took_typed.took` calls `carried_of` before `question_of`
checks the number, and `carried_of` reads the Inbox for any ask with another question, so the
take is refused with `plannotator-no-inbox` and not with `no-question` ("the ask 2 has no
question 9 (it has 2)"). The session starts the Inbox, runs the line again, and only then learns
that the number is wrong.

Seen by the polish pass of task answered-reply-clears (2026-12-05).

Decided against: the take is refused either way, and the next run names the wrong number.
