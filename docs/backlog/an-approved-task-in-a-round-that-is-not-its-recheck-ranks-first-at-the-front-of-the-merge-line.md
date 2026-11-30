---
worth: later
where: src/lem/model/landing/merge_front.py:front
added: 2026-11-30
---
# An approved task in a round that is not its recheck ranks first at the front of the merge line

`merge_front.front` ranks first an approved task in its `landing` (`merge_recheck.rechecks`), also
when its round is not the recheck of its approval on a moved base. When that round ends green, the
open task keeps that rank, since its round began from `open` after the approval. Two rounds of
`phases.pending` come before `resumes` and ask for no front: the owner called the request careful
after its proposal (`careful_words.after_proposal`), and `checks.holds` is due on the proposed tip
because the definitions of the checks or the criteria's tests changed.

The owner approves task-a, then task-d. Task-a holds the front in its recheck on the moved base. A
merge changes the checks of `.lem/settings.toml`, which reaches every approved open task at once:
task-d starts its round of the checks and goes `landing`. Both now rank first, and task-d's run
goes at the same time as task-a's, not after it. One merge at a time still holds, so nothing
merges on a base that no run covered. What fails is the owner's addition of 2026-11-30: the extra
runs go one at a time, in the order of his approvals.
