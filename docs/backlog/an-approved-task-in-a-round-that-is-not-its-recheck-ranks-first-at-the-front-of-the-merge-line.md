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

The same rank can merge a later approval first (GPT 6.2 Sol's read of the one rule, finding 4,
2026-12-02; checked in the code, not run): the owner approves task-a, then task-b, and both wait
on the current base. The check commands of `.lem/settings.toml` change. `phases.pending` names
`start` (`checks.holds`) before `merge_front.resumes` asks for the front, and task-b's session
starts first. `merge_recheck.rechecks` ranks task-b first in its round and after it passes, so
task-b holds the front and merges before task-a. GitHub's `BEHIND` path (`moved_base.round_due`)
starts a round the same way. The repair: check the front before `start` for an approved task.
No task record shows two approved tasks at once with a changed check command; both changes are
the owner's own.

A refusal that the server's merge keeps for a changed check command stays after its cause goes
(GPT 6.2 Sol's second read, 2026-12-02; checked in the code, not run): the board dispatches the
merge agent's merge, the check commands change, and the server's step keeps its refusal as not
due, of kind `tip` (`app/landing/merge_kept.py`). The owner puts the old commands back before the
new round starts. The refusal stays until the next proposal: the task's row waits for him and
the task stays out of the line, though nothing is due but the merge. The repair: the refusal
expires when the cause it was kept for clears.
