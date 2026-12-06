---
worth: no
where: src/lem/app/owner/busy.py:busied
added: 2026-12-05
---

# A second typed busy after a stopped first runs no due withdrawal

The owner types `lem owner busy` at 08:00 on a machine where export-notes-in-order goes alone by
"busy" and one question of it waits in his Inbox. The command writes the task's record (the
question's withdrawal due, its pick taken), then stops before the withdrawal runs. He types `lem
owner busy` again at 08:01. The sweep finds the record as the first run left it, so
`alone_one.gone` writes nothing and runs no due withdrawal: it only wakes the task's live session,
though decision 6 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md` says that a second
run finishes what a stopped first run left. While he is busy and the Inbox runs, the board
server's Inbox poll runs the due withdrawal at its next look, every 10 seconds
(`addons/inbox/busy_retry.py`; `model/owner/owed.py`, `owes`, counts an effect still due). When
he says "back" before that look, the question stays in his Inbox until that session's next `lem ask` command, or the board server's look at a task with no live session,
runs the due effects (`app/asks/due.py`).

Decided against: only a stop inside the command meets it, and the session the second run wakes runs the due withdrawal at its next `lem ask` command
