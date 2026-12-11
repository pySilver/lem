---
worth: later
where: src/lem/app/tasks/heads.py:cut
added: 2026-12-11
---
# The cut of a task whose local branch is gone says no task here holds the branch origin has

The task `report-dates` is open, its record names the branch `fix/report-dates`, and it pushed that
branch to origin earlier. Its worktree was removed, and the developer deleted the local branch
`fix/report-dates`. `lem task worktree report-dates` then runs `heads.cut` with `recorded` true:
the local head is gone, so the cut fetches, finds `fix/report-dates` on origin, and refuses with
`branch-taken` and the words "origin has the branch fix/report-dates already, and no task here
holds it". The words are false: the task itself holds the branch. The cut could take origin's
branch for a task whose record names it, in place of the refusal, and the developer has no way on
that the refusal names but to give the task another branch.

Seen by the builder of task 1 of small-landing-defects-from-the-suite-designs (2026-12-11); the
cut on the base gives the same refusal.
