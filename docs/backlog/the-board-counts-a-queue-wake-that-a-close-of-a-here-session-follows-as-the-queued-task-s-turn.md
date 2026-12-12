---
worth: no
where: src/lem/app/owner/sessions.py:turned_of
added: 2026-12-11
---
# The board counts a queue wake that a close of a here session follows as the queued task's turn

The owner shapes auto-release-on-merge here, and its shape ends with the task queued behind
another one. When its turn comes, the board's server sends `lem: auto-release-on-merge queue` to
his session in the seconds before the close that lets that session go. `board/duties/wakes.since`
passes such a wake (`unclosed`), so the next tick opens a new session for the task. `turned_of` in
`src/lem/app/owner/sessions.py` still counts every `queue` wake since the task was queued, so the
board's views that read it (`board/views/owed.py`, `board/views/panel/waiting.py`) show the turn
as given until that next tick opens the session.

Decided against: it is wrong for one tick of the board at most, and the next open makes it true.
