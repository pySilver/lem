---
worth: later
where: src/lem/model/landing/review_owed.py:seen
added: 2026-12-19
---
# The board still says a read is due after two unanswered reads

On an open pull request, a test that passed now skips on the same commit. Lem asks for a
short read of the new output. When neither attempt gets an answer, the panel still says
“one read of new test output is due”. A developer can wait for a read that Lem has stopped.

I reproduced this on Lem 0.4.36 with the test record `new-output-after-two-silent-reads`
in `tests/unit/landing/test_later_run_read.py`, from the review of PR 444. With zero or one
unanswered attempt, `phases.due` gave `start`. After the second it gave `merge-review`.
`merging.proposed_wait` still gave `relands` in all three cases.

Keep the proposal off green while the new output lacks a verdict. Use
`review_cover.later_held` to distinguish a read Lem will still request from one it stopped.
The existing test expects the same panel text in both cases.
