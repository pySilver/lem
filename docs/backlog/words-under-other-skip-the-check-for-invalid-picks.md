---
worth: no
where: src/lem/model/asks/unread.py:unread_of
added: 2026-12-07
---
# Words under Other skip the check for invalid picks

An Inbox answer with selected Yes and No and other 'Yes' on a change ask skips picked.words_fault and gives typed 'Yes', a line that records Yes for an answer that picked both; the base has the same code.

Seen outside the change by review round 1 of task change-ask-five-gaps (2026-12-07); the base commit has it.

Decided against: only a malformed answer reaches it, which the Inbox's single-choice question does not make today
