---
worth: no
where: src/lem/model/landing/moved_base.py:strict
added: 2026-12-03
---
# A read that asks another round loops when origin's base goes back to the run's base

Checks pass on tip T on base X in round 1; origin moves to Y, which T holds, and the read of T on Y says another round; a force-push puts origin back at X; in round 2 checks.holds takes the round-1 run on X, so no later run answers the read and phases.opened names start after each proposal, as on the base commit.

Seen outside the change by review round 1 of task another-round-ends-on-new-base (2026-12-03); the base commit has it.

Decided against: it needs a force-push that rewinds origin's base branch between a read and its round
