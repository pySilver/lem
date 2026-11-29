---
worth: later
where: src/lem/app/sessions/guard_due.py:due
added: 2026-11-24
---
# A shell command keeps the row of a stopped session after a readable turn

`due` returns None at once when the task's session runs a shell command (`Facts.working` is
false while `shell` is true), before it looks at the session's turn. `guard_acts.refusal` does the
same and answers `working`. The step `worked`, which puts on record a turn read after an unread
status message and so ends the stop (`Timeline.stop_stands`), is never due while a shell command
runs.

The run, `due` called at b179e9b0 on the events of `UNREAD_STOPPED` in
`tests/unit/board/views/test_cases_sessions.py`; the refusal and the board's words read in the
code, not run:

1. Lem cannot read the signs of `refund-rounding`'s session. The unread status message goes out
   at 11:39, and the unread stop is logged at 11:49. "Waits for you" shows the row of the stop.
2. At 11:55 the signs read again: a turn at 11:52, and `shell` true, since the agent runs the
   test suite, which takes 30 minutes.
3. Each look until the suite ends gives no step: `due` returns at its first test of `shell`
   (None at 11:56 and at 12:30). The row stays, with "Open a session" on it.
4. The owner presses it. `guard_acts.refusal` answers `working` at its test of `shell`, before it
   looks at the stop, and the board says "Its session works again, so no session was opened"
   (`board/acts/restarting.py`), beside the row that says it stopped.
5. When the suite ends, the next look gives `worked` from the turn of 11:52 (at 12:26, with
   `shell` false), and the row goes.

The rebuild of 0.4.0 takes the step `worked` with no switch (`guard_rule.py`, 8cc7e514), so step
5 holds today. The row stays only while the shell command runs.

- (a) Nothing now. Cost: the false row, and an open the guard refuses, for as long as the shell
  command runs.
- (b) `worked` is due while a shell command runs: the test of `shell` moves after the step
  `worked` in `due`, and `guard_acts.refusal` lets `worked` pass it. A turn read after the
  message is proof the session works, whatever runs in its shell. Cost: two conditions and a
  unit case of each.
- (c) The board shows no row of the stop while a shell command of the session runs
  (`board/views/sessions.py:stop_of`), with no record. Cost: the row comes back each time the
  command ends with no turn after the message.

Recommendation: (b).

Seen by a builder of 2026-11-24 in the guard of a stopped session; read again for this item the
same day.
