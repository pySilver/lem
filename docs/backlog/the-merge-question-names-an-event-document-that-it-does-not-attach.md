---
worth: later
where: src/lem/addons/inbox/merge_reasons.py:not_green
added: 2026-12-07
---
# The merge question names an event document that it does not attach

A task whose request is not green because Lem took decision 1 by time ("What should an empty cell show?", Lem chose "A dash" after its card waited 31 minutes with no answer) gets its merge question in the owner's Inbox. The question's "Not green:" lines copy each saved reason word for word, and the reason that `green_owner.decided` writes for a pick by time ends with "the owner reads `event-1.md` and rules". The message attaches only the merge agent's review, `merge-review-1.md`, and no `Attached:` or `Missing:` line names `event-1.md` (the case of `tests/unit/addons/outside/test_inbox_merge.py` asserts that the attachments are `merge-review-1.md` alone). So on his phone, at a decision that is his, the owner is told to read a file that the message does not carry. The review file follows the opposite rule: the question names it only beside its `Attached:` or `Missing:` line. A repair leaves the clause that names the event document out of the question's line, or attaches the document with its framed line, and asserts what the body says about `event-1.md`.

Seen in the change by review round 2 of task merge-question-gives-the-verdict-reason (2026-12-07), its finding 1 (should), also review 1's finding 6.
