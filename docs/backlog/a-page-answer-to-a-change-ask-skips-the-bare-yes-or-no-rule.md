---
worth: later
where: src/lem/model/asks/page_read.py:answer_to
added: 2026-12-07
---
# A page answer to a change ask skips the bare Yes or No rule

`src/lem/model/asks/bare_answer.py` says the change ask takes "a bare Yes or No, from wherever it
comes". The typed path (`app/asks/took_typed.py`, through `bare_answer.checked`) and the Inbox
path (`app/asks/inbox_read.py`, through `bare_answer.worded`) hold it. The page path,
`page_took.questions`, then `page_read.read_page`, then `answer_to`, does not call it. A change
ask on a page, which the picture of
`docs/backlog/a-page-answer-to-a-change-ask-with-a-picture-is-never-read-so-its-question-waits-for-good.md`
reaches once that item is repaired: the owner answers `Yes` with the note "No, keep the old text".
`picked.pick_of` takes Yes with the note on the pick, `change_back.unconfirmed` counts the
question as answered, and the change stands. In the Inbox the same answer is a fault of words that
the session reads and asks him about. His explicit pick was Yes and the note stays on the pick in
the record, but the plan's rule for this ask is the same on every path, and this path does not
hold it. Found by review 2 of the task decision-pages-put-the-decision-first (should 3).

The repair runs each page answer through `bare_answer.worded` before it is taken when the ask has
`change` set, as the Inbox path does.
