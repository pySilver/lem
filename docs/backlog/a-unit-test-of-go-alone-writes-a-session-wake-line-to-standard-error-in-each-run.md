---
worth: no
where: tests/unit/owner/test_later_go_alone.py:test_a_wake_the_terminal_does_not_take_is_missed_and_the_board_sends_it_again
added: 2026-12-07
---
# A unit test of go alone writes a session wake line to standard error in each run

`.venv/bin/python -I -B tests --level unit tests/unit/owner/test_later_go_alone.py` passes, and
its case `test_a_wake_the_terminal_does_not_take_is_missed_and_the_board_sends_it_again` writes a
line `lem serve: ... session wake` to standard error in each run, among the dots of the run
(builder 4 of the task decision-pages-put-the-decision-first saw it). The case passes, and the
line is the board's own log of the wake that the case makes fail.
Decided against: only a reader of the test run's output meets it, and the test passes
