---
worth: later
where: tests/unit/landing/test_review_round.py:test_only_a_refused_overlay_runs_the_round_as_before_and_never_twice
added: 2026-12-13
---
# The refused overlay case of the review round fails on some clean runs

On 2026-12-12, in a run of the unit level on a clean copy of the branch of the task
suite-tests-read-by-the-lens, which does not touch the review's round, the case
`test_only_a_refused_overlay_runs_the_round_as_before_and_never_twice[unanswered, the runner started]`
failed. It sets `round_wait.START` to 1.0 s, and `lem land review-round` gave `ran: overlay,
failed: True` with code 1, where the case wants `failed: False` and code 0 (`assert ('overlay',
True, 1) == ('overlay', False, 0)`, line 309). The run ended `3 failed, 1712 passed, 8 warnings
in 56.59s`. Other runs of the same tree pass the case. So a landing's unit level can go red on a
branch that did not change the round, and a repair of a failed check starts for nothing.
