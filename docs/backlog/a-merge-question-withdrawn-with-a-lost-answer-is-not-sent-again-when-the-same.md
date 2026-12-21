---
worth: later
where: src/lem/addons/inbox/delivery.py:withdraw
added: 2026-12-21
---
# a merge question withdrawn with a lost answer is not sent again when the same merge wait comes back

the owner of an open task whose merge question is in his Inbox meets it when a block takes the merge row away, the Inbox withdraws the question but Lem gets a refusal in place of its answer (withdraw keeps the entry), and the same wait comes back before the next delivery run, as when he confirms a repaired record at once; rules.action and same keep the old entry and no new merge question is sent, so his Inbox holds none; the board's sidebar and Waits for still show the merge row, and the next change of the wait sends a new question

Seen outside the change by review round 2 of task show-the-block-before-merge (2026-12-21); the base commit has it.
