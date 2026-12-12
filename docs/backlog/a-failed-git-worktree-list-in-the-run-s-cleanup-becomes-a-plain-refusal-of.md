---
worth: no
where: src/lem/app/landing/checks_red_places.py:removed
added: 2026-12-12
---
# A failed git worktree list in the run's cleanup becomes a plain refusal of stuck worktrees, with no mark and no hold

when git worktree list --porcelain -z exits non-zero, removed names every worktree as stuck, and ready or kept raise a plain criteria refusal, so the git failure puts no hold for the owner's step

Seen outside the change by review round 2 of task owner-refusals-hold-the-task (2026-12-12); the base commit has it.

Decided against: it needs git to fail at the listing of worktrees after it made them, and the refusal names the run again
