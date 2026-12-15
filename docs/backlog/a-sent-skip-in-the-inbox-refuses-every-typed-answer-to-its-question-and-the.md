---
worth: later
where: src/lem/app/asks/inbox_first.py:checked
added: 2026-12-14
---
# A sent skip in the Inbox refuses every typed answer to its question, and the take the refusal names records nothing

He presses Skip on a question in the Inbox (msg_3); lem ask took --inbox msg_3 records nothing and gives no fault; his typed answer is refused with inbox-answer-first and --inbox msg_3, and again after that take (a probe on the tip printed outcomes inbox-answer-first twice, state open, handled False); the base refuses the same for any ask

Seen outside the change by review round 2 of task clickable-mockup-before-the-yes (2026-12-14); the base commit has it.
