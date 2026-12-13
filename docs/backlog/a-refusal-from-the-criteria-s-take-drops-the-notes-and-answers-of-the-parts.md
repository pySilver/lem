---
worth: later
where: src/lem/app/asks/took_inbox.py:took
added: 2026-12-13
---
# A refusal from the criteria's take drops the notes and answers of the parts taken before it

A late reply with a note after closed ask 2, then his Yes on the criteria's ask 3 in the same thread: the take of ask 2 marks the reply read, then criteria_took.yes_taken runs answer_asks.ran, which raises ask-effect-due when an effect fails, before merged or taking.settled can say read.notes; a retry no longer gives the reply, so his note is lost.

Seen outside the change by review round 1 of task a-late-inbox-answer-delivers-its-note-once (2026-12-13); the base commit has it.
