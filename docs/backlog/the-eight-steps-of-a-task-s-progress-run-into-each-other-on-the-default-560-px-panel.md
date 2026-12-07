---
worth: later
where: skills/lem/assets/board.css:.phases
added: 2026-12-07
---
# The eight steps of a task's progress run into each other on the default 560 px panel

A task's panel wider than 520 px keeps the Progress card's row of steps: `.phases` is a flex row
with no wrap, and each `.phase` has `flex: 1 1 auto; min-width: 0` (`skills/lem/assets/board.css`,
"the phases"). The panel is 560 px wide by default (`--pw: 560px` on `.stage`), so on a 1440 px
screen a task with all eight steps, as the bug `export-misses-the-last-day` of
`tests/fixtures/board/eight_steps.py` (standard track, with an investigation, in Build at task 2 of
3), draws its names into each other: "InvestigationCriteriaPlan" and "ChecksReviewProposedLanded"
with no space between the names, and the note "task 2 of 3" broken over two lines as "task 2 of"
and "3". The picture of that card at 1440 px, taken in the task progress-steps-fit-a-phone on
2026-12-07, shows it, the same as on the base. The column that fits each name starts only on a
panel of 520 px or less.
