---
worth: later
where: src/lem/app/tasks/plan_read.py:waits
added: 2026-12-07
---
# A second plan-waits changes the summary file and not the message the owner reads

The lead of a planned task runs `lem task plan-waits SLUG --summary A.md`. The task gets the
owner's hold on the plan, and the board's server sends him the plan's message with summary A beside
Build and Drop. The lead then changes the plan and runs `lem task plan-waits SLUG --summary B.md`.
The command exits 0. `plan_summary.kept` writes `plan-summary.md` again with summary B, but
`plan_read.waits` is true, so `waits` leaves the hold as it is: its `since` stays, the Inbox's wait
is the same, and no new message goes out. The owner decides Build or Drop beside summary A, which
is no longer the plan's. The docstring of `waits` says a plan that waits already "takes the summary
again", and does not say that the message he reads stays the same. Found by review 2 of the task
decision-pages-put-the-decision-first (should 1, review 1's should 2 still open).

The repair refuses a summary that differs from the stored one once the plan waits, or puts the
summary's digest into the plan's wait so that a new summary sends a new message, and makes the
docstring say which.
