---
worth: later
where: src/lem/app/asks/taking.py:settled
added: 2026-12-04
---
# An effect that fails after an Inbox take drops his own words in the replies it marked handled

A reply 'Two. Ship it before Friday' with a pick on Q1: lem ask took --inbox records Q1 and marks the reply handled in one write; when the withdrawal then finds no Inbox, ask-effect-due names the answers on record and not took.notes, and the next take leaves the reply out, so his words never reach the session.

Seen outside the change by review round 2 of task ask-answers-never-lost (2026-12-04); the base commit has it.
