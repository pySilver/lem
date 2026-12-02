---
worth: later
where: src/lem/model/landing/carry.py:source
added: 2026-11-30
---
# A carried review runs again on the same tip after origin moves a second time

A task's review read tip T1 on base X. Origin moved to Y with no conflict, and `base` rebased the
branch to T2 on Y; `based` records `carried`, with `based.base` Y, so `carry.source` says the
review of T1 carried onto T2. Then origin moves again, to Z, with no conflict, and a passed run
covers T2, so `base.holds` leaves the branch on Y. `carry.source` compares `based.base` (Y) with
the world's base (Z), finds them different and returns None, so `review_cover.covers` says no
review covers T2, and the review runs once more on the same tip T2. No run of the checks comes from it,
but each such second move costs one more full run of the reviewers. Before the task
`moved-base-does-not-starve-a-task`, the second move rebased the branch again, so the case did not
come up.
