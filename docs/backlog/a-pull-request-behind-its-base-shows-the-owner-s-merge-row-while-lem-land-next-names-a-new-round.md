---
worth: later
where: src/lem/model/owner/merging.py:proposed_wait
added: 2026-12-03
---
# A pull request behind its base shows the owner's merge row while lem land next names a new round

The base branch has GitHub's rule "Require branches to be up to date before merging". Pull
request 192 of serve-log-notes-problem-once is not green, and the merge agent's read of tip `abc`
on base tree T1 says `call`. Another task merges, origin's base moves to tree T2, and GitHub shows
pull request 192 `BEHIND`. The read on T1 is kept for the owner, so `merging.proposed_wait` gives
`owner`: "Waits for you" shows his merge row and his Inbox question stays. `phases.pending` reads
`moved_base.round_due` before any read, so `lem land next serve-log-notes-problem-once` names
`start`: a new round onto T2. The two places disagree on whose step it is. Nothing wakes the
session for that round, and his merge rebases first (`merge_recheck`), which is the same catch-up,
so the task merges; but the session that runs `lem land next` meanwhile starts a round the owner
list does not show. Before the task `owner-merge-keeps-row-on-moved-base` the case showed no row
and woke nobody; that task kept `lem land next` as it was and left the disagreement.
