---
worth: no
where: tests/unit/landing/test_review.py:test_under_or_cheap_with_no_why_and_an_open_that_is_no_file_at_the_base_are_refused
added: 2026-12-12
---
# A refusal test of the review checks the whole words of its messages

The case `test_under_or_cheap_with_no_why_and_an_open_that_is_no_file_at_the_base_are_refused`
of `tests/unit/landing/test_review.py` asserts the whole `why` and the whole `fix` of each refusal
that `review_outside.refused` gives. When the task four-token-cuts-with-no-trial changed one phrase
of the fix (from "in what `lem land read` printed" to "in the file that `lists` of the review's
brief names"), the case failed with no change of behavior, and its tester rewrote the expected
string. Rule 5 of "The rules of a test" asks a test to check a message's code and its key facts,
not its whole text.

Seen by the tester of task four-token-cuts-with-no-trial (2026-12-12), and older than that task.

Decided against: only a reader or an editor of the test meets it, and its rewrite costs one string
