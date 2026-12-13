---
worth: later
where: src/lem/app/asks/took_inbox.py:one_ask
added: 2026-12-13
---
# A moved ask hands a reply with a criteria note through its other questions, so a retry approves

A moved ask holds an interview question and the criteria's; his Inbox reply picks Yes on the criteria and writes a scope change in its text; the first take gives the note, but questions_of records the interview answer and hands the reply on the same ask id, so a second take finds no unhandled reply, criteria_read.of_inbox gets no note, and his Yes approves the criteria with his note never settled.

Seen outside the change by review round 1 of task a-late-inbox-answer-delivers-its-note-once (2026-12-13); the base commit has it.
