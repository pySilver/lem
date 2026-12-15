# The merge

Read the merge review when Lem calls you. To reserve a task’s merge for yourself, type
`/lem hold-merge <task>` or say “I review this one.”

## The merge review

A fresh agent reviews the [pull request](pull-request.md), task files, prior reviews and diff.
It changes nothing. Until its verdict, the task stays in **Checks and review**.

Open **Overview** on [the board](board.md#the-views) or read `merge-review.md`.
Check the verdict, results and explainer page. For a visual change, you see before and after pictures or a reason for their absence.
If the agent calls you, the last line tells you how to try the change.
**Check your read** is optional.

| What you see | Who merges |
| --- | --- |
| **Green**, verdict **merge**, and the task permits an [automatic merge](settings.md#branch) | Lem merges this safe change. The task goes to **Done** without a message. |
| **Call** | You do. **Waits for you** shows **Read the merge review** and the merge. |
| **Not green**, an autonomous task, a [whole feature](features.md#the-end) or a merge you reserved | You do, even with a verdict of **merge**. |
| **Merge** at [the review’s stop](when-lem-needs-you.md#the-reviews-stop) | You already approved the reasons you saw. With a verdict of **merge**, Lem can merge in your name, even for an autonomous task. |

A call can mean a defect, a changed criterion or work outside your request.

Say “make it careful” for a [full review](flow.md#careful).
For a careful change, the merge agent can ask a builder to fix one gap. For a second gap, it calls you.

A merge hold is permanent. The same checks and review apply.
To reserve every merge, set
`branch.land = "owner"` in [your settings](settings.md#which-file-wins).

## Merge it

- On GitHub, use **Merge**. The GitHub button sets the merge method.
  [`branch.history`](settings.md#branch) sets the method for Lem.
- In the [Inbox](phone.md#answer-from-the-inbox), check the commit, review, explainer page and pictures.
  Reply **Merge** to approve that commit or **Repair** to [ask for a repair](#repair-it) first.
  Choose **Not now** to leave the pull request open.
- In the task’s session, type “merge” or `/lem land <task>` for the commit in the Inbox question.
  If the latest question has not arrived, wait for it. Then type “merge” again.

### Your word on a merge

In a task’s session, approve a merge only after Lem asks. Earlier instructions cannot approve it.
Your words apply only to that task, even after Lem deletes its records at [`state.keep_days`](settings.md#state).

In a session with no task, you can approve later merges in advance.
The pull request calls this a standing word. Only that session can use it.
Lem must record “a session with no task” at the first start, before your first prompt.
Without that mark, approve the merge in the task’s Inbox thread.

The merged pull request shows your words and the time.

## Repair it

When Lem asks you to merge a commit, you can request a repair.

- In the Inbox, answer **Repair** with a note about the change.
- In the task’s session, type a full sentence such as “Repair the map because it shows the legend twice.”

The builder gets only your words. Lem ignores earlier requests, agent messages and pull request comments.

Until the repair ends, Lem blocks the merge even if you select **Merge**.
An earlier approval from you or the merge agent cannot override the repair.
**Waits for you** hides the merge rows.
The card says “A builder makes your repair, then one review round reads it.”

Within the approved criteria, the builder applies your repair wherever the same rule applies.
Lem checks the commit. One review round checks the repair at each place the builder lists.
This round counts toward [the review’s stop](when-lem-needs-you.md#the-reviews-stop).
A builder repairs each must-fix. Another round checks the fix.
With no must-fix, Lem proposes the pull request again and a fresh merge agent reads it.

- **Repair with no note**. Lem asks in the task’s thread what to change. **Waits for you** shows
  “Say what your repair of the pull request should change.” Answer there or in the session.
- **No commit**. The merge question comes again with “Lem asks again, since the repair ‘…’ made
  no commit” and the builder’s reason.

## One merge at a time

**Waits behind** names the task ahead.
For several tasks, specify the order in `/lem land`. Otherwise, Lem starts with the oldest pull request.

If the base moves, Lem rebases the first task and repeats the checks.
The pull request shows the result. If only the base moved, your approval stands. The same person or agent merges.

### After the merge

Lem updates the ticket and removes the worktree and both copies of the branch.
It keeps a branch with unmerged work and tells you how to delete it.

If you started the task from an untracked file in `docs/backlog/`, Lem removes it from your main checkout at cleanup.
The pull request omits this deletion.

Lem keeps the file if it changed since the task started, Git now tracks it or another open task uses it.
Lem skips symbolic links. Without a merge, the file stays.

## If the merge stops

- **Checks fail on the new base**. Lem pushes nothing. The next task goes first.
  After repair and review, the task returns in its original order.
- **A conflict**. An Inbox note replaces the merge question. Lem rebuilds [built files](settings.md#built)
  when it can. A builder resolves other conflicts. Lem checks and reviews the result.
  For a careful change you must merge, expect the question again.
- **Your approval**. After a rebase or conflict, the criteria must stay the same.
  Your approval stands if a review covers the change.
  It also stands if a clean merge of the approved commit onto the new base gives identical files.
  A new reason for **not green** suspends approval until Lem clears that reason.
  If approval ends, read why on the pull request. Approve it again.
- **GitHub refuses**. Check **Waits for you** and the branch rules on GitHub.
  After you fix the problem, type “merge” for that commit.
- **A teammate pushed**. Lem never pushes over a commit it did not push.
  Run the `git fetch` and `git rebase --no-update-refs` commands Lem gives.
  The commit gets checks and review.
- **Stop the task**. Type `/lem drop <task>` or close the pull request on GitHub.
  Lem removes the worktree, keeps a branch with its own commits and lists backlog items only that branch holds.
