---
worth: later
where: src/lem/board/views/panel/opening.py:after_ended
added: 2026-12-09
---
# An autonomous task whose session ends before it decides a dropped task stays queued with no row

The task `export-the-notes-in-order` opens with `--auto` and is queued after
`gift-note-in-export`. The owner drops `gift-note-in-export`. The board's queue duty
(`board/duties/queue.py:turn`) counts the dropped task as ended for an autonomous task, and opens
the session once, with a wake on record since `Task.since`. The session closes, or the machine
restarts, before it reads the request again. Now nothing moves the task:

- `board/views/panel/opening.py:after_ended` returns `not behind.waited(...)`, and `waited` lists
  the dropped task, so the board offers no click to open the session.
- `model/owner/need.py:needs_agent` wants each task of `after` in `DONE`, so a gone session gives
  no row.
- `model/owner/held.py:after_rows` gives an autonomous task no `after_dropped` row, so "Waits for
  you" and the Inbox say nothing.
- The queue duty does not wake it again, since `wakes.since` finds its wake since `Task.since`.

The task stays `queued` and the owner sees nothing. The rule "a dropped task ends the wait of an
autonomous task" has four copies (`queue.turn`, `behind.behind`, `opening.after_ended`,
`need.needs_agent`), and the last two disagree with the first two. Found by review 2 of the
second landing of one-contract-autonomous-from-the-start, should 3.
