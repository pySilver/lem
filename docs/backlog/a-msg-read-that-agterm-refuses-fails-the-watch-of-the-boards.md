---
worth: no
where: src/lem/adapters/agterm_sessions.py:AgtermLooks.waiting
added: 2026-12-12
---
# A msg read that agterm refuses fails the watch of the boards

The list of sessions asks agterm, with `agtermctl msg read --as ID:LEFT --json`, whether the line
of a wake older than 10 minutes still waits in a live session's mailbox (`unheard.unheard_of`).
When agterm refuses that read, `AgtermLooks.waiting` raises `Unanswered`, which no caller catches
on its way up through `unheard_of`, `listing.list_sessions` and `snapshot.capture`: that run of
the watch of the boards fails. In the measuring world of task lighter-board-server (2026-12-12), a
stand-in agterm that refused every `msg read` failed the watch at each run, and the board's index
showed no link to the workspace for the 300 s the kit's tab waited. With the real agterm, a pane
that closes between the `tree` and the `msg read` could do the same for one run; nobody tried it.

Decided against: no run on the real agterm showed it, and a race of one closing pane fails one run of the watch, which runs again the next second.
