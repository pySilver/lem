---
worth: no
where: src/lem/app/owner/heard_inbox.py:from_inbox
added: 2026-12-06
---
# A session's take of his words refuses a task of an older release before it reads any word

A session's take of the owner's words (`lem ask show`, `lem ask took --inbox`) runs
`release.checked` before it reads any word (`app/owner/heard_inbox.py`, `from_inbox`). In the
session of a task begun on a release older than `BEFORE` (0.4.24), the owner's "busy" in that
task's thread is not read by the session: the take stops with the hold `release`. The board
server's look reads the same "busy" at its next look (`addons/inbox/words_taken.py`), and runs it
for every task of the machine.

Decided against: every command of a task older than `BEFORE` stops with the same hold by design,
and the server's look still runs his "busy" and "back".
