---
worth: later
where: src/lem/app/sessions/limit_hold.py:LATER
added: 2026-12-12
---
# The plan limit's refusal names a next try the board hides while a wake waits unread

While the session of `export-notes-in-order` waits for the plan limit, a merge asks `lem session open other-task --why merged`. Lem refuses it with the code `plan-limit` and the way on "run this again after the wait ends: the board's row of the waiting task shows its next try". The wake line `lem: export-notes-in-order limit` of the try of 15:25 still waits unread in that session's mailbox, so the card of `export-notes-in-order` says "wake unread" and its header says "waits for the plan limit since 15:10, wake unread in session export-notes-in-order", and neither shows a next try. The way on names a time that the board does not show then; the header names the session to look at in its place.
