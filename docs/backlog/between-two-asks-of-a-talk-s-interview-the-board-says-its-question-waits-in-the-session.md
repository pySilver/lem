---
worth: no
where: src/lem/model/asks/place_kept.py:in_session
added: 2026-12-11
---
# Between two asks of a talk's interview the board says its question waits in the session

A task runs with the owner and waits on its interview, and its last ask is answered, so no ask
carries the hold. `place_kept.in_session` returns `place.talk_on(task, "interview")`, which is
True, so the board's panel says that the question waits in the task's session
(`board/views/panel/held.py`, `where_of`). The interview's next ask, when it is a page, goes to the
task's Inbox thread, which shows over the session; only a line stays in the session itself.

Decided against: at the Mac the thread shows over that session, so the row still leads him to it.
