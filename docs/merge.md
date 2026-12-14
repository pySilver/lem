# The merge

Read the merge review when Lem calls you. To reserve a task’s merge for yourself, type
`/lem hold-merge <task>` or say “I review this one.”

## The merge review

A fresh agent reviews the [pull request](pull-request.md), task files, prior reviews and diff.
It changes nothing. Until its verdict, the task stays in **Checks and review**.

Open **Overview** on [the board](board.md#the-views) or read `merge-review.md`.
Check the verdict, results and explainer page. A visual change has before and after pictures
or a reason for their absence. On a call, the last line says how to try it.
**Check your read** is optional.

| What you see | Who merges |
| --- | --- |
| **Green**, verdict **merge**, and the task permits an [automatic merge](settings.md#branch) | Lem merges this safe change. The task goes to **Done** without a message. |
| **Call** | You do. **Waits for you** shows **Read the merge review** and the merge. |
| **Not green**, an autonomous task, a [whole feature](features.md#the-end) or a merge you reserved | You do, even with a verdict of **merge**. |
| **Merge** at [the review’s stop](when-lem-needs-you.md#the-reviews-stop) | You already approved the reasons you saw. With a verdict of **merge**, Lem can merge in your name, even for an autonomous task. |

A call can mean a defect, a changed criterion or work outside your request.

Say “make it careful” for a [full review](flow.md#careful).
On a careful change, the merge agent can send one gap back for repair, and a second gap calls you.

A merge hold is permanent. The same checks and review apply.
To reserve every merge, set
`branch.land = "owner"` in [your settings](settings.md#which-file-wins).

## Merge it

- On GitHub, use **Merge**. The GitHub button sets the merge method.
  [`branch.history`](settings.md#branch) sets the method for Lem.
- In the [Inbox](phone.md#answer-from-the-inbox), check the commit, review, explainer page and pictures.
  Reply **Merge** to approve that commit, **Repair** to [ask for a repair](#repair-it) first,
  or **Not now** to leave the pull request open.
- In the task’s session, type “merge” or `/lem land <task>` for the commit in the Inbox question.
  If the latest question has yet to arrive, wait and type “merge” again.

### Your word on a merge

In a task’s session, give your approval after Lem asks.
An instruction at the start of the task cannot approve a later merge.

In a session with no task, your instruction can apply to each later merge from that session.
The pull request calls this a standing word. Only the session can act in your name.

At each start of a session, Lem writes a mark that names its task or says “a session with no
task”. A standing word counts only in a session whose first mark says “a session with no task”.
In another session with no task, such as one that started before Lem wrote marks, reply in the
task’s Inbox thread to approve a merge.
The session of a task keeps its task after Lem deletes the task at
[`state.keep_days`](settings.md#state). Your words there count for no other task.

The merged pull request shows your words and the time.

## Repair it

When the merge is yours, you can ask for a repair of the commit in the merge question.

- In the Inbox, answer **Repair** with a note that says what to change.
- In the task’s session, type a full sentence, such as
  “repair it: the map shows two copies of the legend.”

The builder gets only your words. A word from before Lem asked you starts nothing.
A word that an agent or a comment on the pull request passes on also starts nothing.

One builder makes the repair. Until it ends, nothing merges that commit: not the merge agent’s
read, not your earlier approval and not your **Merge**. **Waits for you** shows no merge rows,
and the task’s card says “A builder makes your repair, then one review round reads it.”
The builder finds the rule in your words and repairs each place of it, inside the approved criteria.
After the builder commits, the checks run and one review round reads the repair and each place it lists.
With no must-fix, Lem proposes the pull request again and a fresh merge agent reads it.
A must-fix goes to a builder, and another round reads the fix.
The round of your repair counts toward [the review’s stop](when-lem-needs-you.md#the-reviews-stop).

- **Repair with no note**. Lem asks in the task’s thread what to change. **Waits for you** shows
  “Say what your repair of the pull request should change.” Answer there or in the session.
- **No commit**. The merge question comes again with “Lem asks again, since the repair ‘…’ made
  no commit” and the builder’s reason.

## One merge at a time

**Waits behind** names the task ahead.
For several tasks in one `/lem land` request, give the order or Lem starts with the oldest pull request.

If the base moves, Lem rebases the first task and runs the checks again.
The pull request shows the result. If only the base moved, your approval stands. The same person or agent merges.

After a merge, Lem updates the ticket and removes the worktree and both copies of the branch.
It keeps a branch with unmerged work and tells you how to delete it.

## If the merge stops

- **Checks fail on the new base**. Lem pushes nothing. The next task goes first.
  After repair and review, the task returns in its original order.
- **A conflict**. An Inbox note replaces the merge question. Lem rebuilds [built files](settings.md#built)
  when it can. A builder resolves other conflicts. Lem checks and reviews the result.
  For a careful change you must merge, expect the question again.
- **Your approval**. After a rebase or conflict, the criteria must stay the same.
  Approval stands if a review covers the change or a clean merge of the approved commit onto the new base gives identical files.
  A new reason for **not green** suspends approval until that reason goes.
  If approval ends, read why on the pull request. Approve it again.
- **GitHub refuses**. Check **Waits for you** and the branch rules on GitHub.
  After you fix the problem, type “merge” for that commit.
- **A teammate pushed**. Lem never pushes over a commit it did not push.
  Run the `git fetch` and `git rebase --no-update-refs` commands Lem gives.
  The commit gets checks and review.
- **Stop the task**. Type `/lem drop <task>` or close the pull request on GitHub.
  Lem removes the worktree, keeps a branch with its own commits and lists backlog items only that branch holds.
