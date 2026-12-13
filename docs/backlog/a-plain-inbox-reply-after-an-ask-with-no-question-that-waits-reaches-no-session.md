---
worth: later
where: src/lem/app/asks/late_listed.py:owed
added: 2026-12-13
---
# A plain Inbox reply after an ask with no question that waits reaches no session

Ask 2 of task export-notes holds the one question "Which export form?", and the owner answered A
on the page at the Mac, so no question of ask 2 waits. The session that put ask 2 is gone, and a
new session of export-notes is the live one, so Plannotator brings no reply into the session that
sent the ask. In the task's thread in the Inbox, after the message of ask 2, he replies msg_5
"also sort the rows by date", with no pick. At the next look of Lem's board server, `woken` wakes
no session for msg_5, `lem ask show export-notes` lists no reply, and `lem ask took export-notes
--inbox msg_5` gives empty `notes`: `late_listed.owed` counts a reply after an ask none of whose
questions waits only when it carries a pick, or words Lem cannot read, for one of its questions.
His instruction "also sort the rows by date" reaches no session, and nothing tells him so.

It is decision 3 of `docs/plans/2026-12-04-answered-reply-clears.md` (question 5 of its plan
talk), which keeps a plain note or a skip after such an ask unlisted so that a "thanks" wakes no
session. Seen by task a-late-inbox-answer-delivers-its-note-once (2026-12-13), whose criterion 3
keeps that rule, and named as a risk by two of its personas and one expert.
