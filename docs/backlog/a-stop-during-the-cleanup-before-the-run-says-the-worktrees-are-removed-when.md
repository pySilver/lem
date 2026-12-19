---
worth: later
where: src/lem/app/landing/checks_red_places.py:ready
added: 2026-12-19
---
# A stop during the cleanup before the run says the worktrees are removed when one may stay

A developer stops lem criteria red SLUG (SIGTERM) while ready removes the two leftovers of a dead run, before kept is entered; InterruptedError comes between the git calls, the second leftover stays registered, and stopped still says that its worktrees are removed; only Lem's own SLUG.red-* paths are touched, and the next check removes the leftover under its lock.

Seen outside the change by review round 1 of task criteria-check-prunes-own-worktrees (2026-12-19); the base commit has it.
