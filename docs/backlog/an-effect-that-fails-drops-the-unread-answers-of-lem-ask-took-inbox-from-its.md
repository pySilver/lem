---
worth: later
where: src/lem/app/asks/taking.py:settled
added: 2026-12-04
---
# An effect that fails drops the unread answers of lem ask took --inbox from its refusal

A reply with a pick on Q1 and Other words on Q2: lem ask took --inbox records Q1, marks the reply handled, and when the withdrawal finds no Inbox, ask-effect-due names Q1 and nothing of Q2's words, and lem ask show no longer lists the reply.

Seen outside the change by review round 1 of task ask-answers-never-lost (2026-12-04); the base commit has it.
