---
worth: no
where: src/lem/board/views/activity/tell_sessions.py:WOKEN
added: 2026-12-12
---
# The activity view shows a wake of the board's server as a bare word

After a newer Lem lifts a task's hold of a release, the board's server sends the task's session
`lem: SLUG lifted` (`src/lem/board/duties/lifted.py`). The activity view then shows that wake under
"The board's server woke the task's session" with the bare word `lifted` as its line, since
`WOKEN` in `src/lem/board/views/activity/tell_sessions.py` has entries only for `merged`,
`conflict`, `queue` and `sync` and gives any other why as it is. The wakes `refused`, `owner` and
`inbox` show their bare words the same way.

Seen by the builders and the tester of task owner-refusals-hold-the-task (2026-12-12).

Decided against: the line's head already says that the board's server woke the session, and the bare word is the wake's own name, which the session's line `lem: SLUG lifted` shows too
