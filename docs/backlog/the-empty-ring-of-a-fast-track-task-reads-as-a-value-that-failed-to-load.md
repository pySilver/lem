---
worth: later
where: src/lem/board/views/panel/progress.py:ring
added: 2026-12-07
---
# The empty ring of a fast-track task reads as a value that failed to load

A task with no plan progress, which is every task on the fast track, gets `Ring(done=0, current=0,
total=1, big="–", small="plan tasks")` from `ring` in `src/lem/board/views/panel/progress.py`. Its
Progress card then shows an empty gray ring with "–" over "plan tasks" at every width, as for the
fast-track task `coupon-has-a-slug` of `tests/fixtures/board/working.py`, in Checks. The newcomer
persona of the task progress-steps-fit-a-phone (its fourth personas' read, 2026-12-07) read it as
"a value that failed to load". A fast-track task has no plan, so the ring stands for nothing there,
on the card of each such task the owner opens.
