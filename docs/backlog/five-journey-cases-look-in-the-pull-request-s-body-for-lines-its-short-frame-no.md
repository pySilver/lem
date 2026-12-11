---
worth: later
where: tests/journeys/landing/test_review.py
added: 2026-12-11
---
# Five journey cases look in the pull request's body for lines its short frame no longer holds

on this tip, which does not touch pr_text.py, test_skeleton.py::test_a_fast_track_task_lands_and_each_step_is_the_due_one asserts the criterion's 'no test' line in the body, two test_jev_checks_the_contents_of_an_item_and_requires_its_reason_on_retry cases assert 'Jev: 0.85', and two more cases look for the items' lines; since base commit 50490429e the body is a short frame and those lines are in the details (collected 34, passed 29, failed 5)

Seen outside the change by review round 1 of task second-look-opens-with-what-changed (2026-12-11); the base commit has it.
