---
worth: later
where: src/lem/model/landing/moved_base.py:round_due
added: 2026-11-30
---
# An approved task behind the front starts its run when GitHub shows it behind before Lem's fetch

The owner approved task-a, then task-d; task-a holds the front of the merge line. `main` moves to
Y, and GitHub's rule "Require branches to be up to date before merging" shows task-d's pull
request `BEHIND` before Lem's fetch of origin shows Y. In that window `merge_recheck.due` sees no
move for task-d, so `merge_front.resumes` gives None, and `moved_base.round_due` names `start` for
task-d. Task-d then starts its round and its run on the new base while task-a still holds the
front, so two runs on a moved base go at the same time, against the owner's addition of
2026-11-30: the extra runs go one at a time, in the order of his approvals.
