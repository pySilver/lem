# The merge

Read the merge review when Lem calls you. To reserve a task’s merge for yourself, type
`/lem hold-merge <task>` or say “I review this one.”

## The merge review

A fresh reviewer checks the [pull request](pull-request.md) against your request.
The reviewer gives the result and the evidence for each criterion. Lem applies your merge rules.
On the fast track, one complete review of the same draft and test results can supply that evidence.

Open **Overview** on [the board](board.md#the-views) or read `merge-review.md`.
Check the verdict, results and explainer page. For a visual change, you see before and after pictures or a reason for their absence.
If Lem calls you, read the reason before you decide.

| What you see | Who merges |
| --- | --- |
| **Green**, verdict **merge**, and the task permits an [automatic merge](settings.md#branch) | Lem merges this safe change. The task goes to **Done** without a message. |
| **Call** | You do. **Waits for you** shows **Read the merge review** and the merge. |
| **Not green**, an autonomous task outside the [link rule](#one-link-correction), a [whole feature](features.md#the-end) or a merge you reserved | You do, even with a verdict of **merge**. |
| **Merge** at [the review’s stop](when-lem-needs-you.md#the-reviews-stop) | You already approved the reasons you saw. With a verdict of **merge**, Lem can merge in your name, even for an autonomous task. |

A call can mean a defect, a changed criterion or work outside your request.

Say “make it careful” for a [full review](flow.md#careful).
If one defect has a clear fix within the approved criteria, Lem can send it to a builder once.
The fix gets checks and review. A second defect at this step comes to you.

A merge hold is permanent. The same checks and review apply.
To reserve every merge, set
`branch.land = "owner"` in [your settings](settings.md#which-file-wins).

### One link correction

By default, you merge autonomous tasks. Your project can permit one exception with [`branch.fix_link_case`](settings.md#branch).
For example, the only edit changes `Install.md` to `install.md` in a link between two pages in `docs/`.
The original target must be absent. Exactly one file must match the new name, even if you ignore letter case.
The link must occupy a line by itself.

Lem checks the change against the base before it merges.
Only a fast task with one criterion, one commit and no other decision qualifies.
A night task, a careful change or a merge you reserved still needs you.

## Merge it

- On GitHub, use **Merge**. The GitHub button sets the merge method.
  [`branch.history`](settings.md#branch) sets the method for Lem.
- In the [Inbox](phone.md#answer-from-the-inbox), check the commit, review, explainer page and pictures.
  Reply **Merge** to approve that commit or **Repair** to [ask for a repair](#repair-it) first.
  Choose **Not now** to leave the pull request open.
- In the task’s session, type “merge” or `/lem land <task>` for the commit in the Inbox question.
  If the latest question has not arrived, wait for it. Then type “merge” again.

### Your word on a merge

In a task’s session, give your approval after Lem asks.
An instruction at the start of the task cannot approve a later merge.

In a session with no task, your instruction can apply to each later merge from that session.
The pull request calls this a standing word. Only the session can act in your name.

Each time a session starts, Lem records which task it belongs to, if any.
A standing word applies only if the first mark says “a session with no task.”

If your session has no task and lacks that mark, approve the merge in the task’s Inbox thread.
This includes sessions that started before Lem recorded marks.
A task’s session still belongs to that task after Lem deletes its records at
[`state.keep_days`](settings.md#state). Your words there apply only to that task.

The merged pull request and its commit show only the sentence or option that you gave, and the time.
Lem keeps all of your message only in the task record on your computer.

## Repair it

When the merge is yours, you can ask for a repair of the commit in the merge question.
A call can show what failed, the risk, a fix and a recommendation.
When the call has more than one problem, each defect shows a **Failure:** and a **Fix:**.
Each problem that only you can decide or verify, such as how a page looks, shows a **Check:**.
In the **Failure:**, **Risk:**, **Fix:** and **Check:** lines, each problem starts with its criterion, or with “Outside the criteria.”
**Failure:** gives the shortest case that breaks the criterion, who ran it and the result, or that the merge agent only read the code.
**Fix:** names the places to change and the check to run again.
If the question shows no **Failure:**, read the case in its reason or in the merge review that it names.

- In the Inbox, answer **Repair**. If the question shows a fix and no **Check:**, a note is optional.
- In the task’s session, type “repair”, or a full sentence such as “repair it: the map shows two copies of the legend.”

The builder gets the fix with your note, or only your words. Lem ignores earlier requests and comments on the pull request.
A change to an approved criterion still waits for your yes.

One builder makes the repair. Until it ends, Lem blocks the merge even if you select **Merge**.
This also applies if you or the merge agent already approved the commit. **Waits for you** hides the merge rows.
The card says “A builder makes your repair, then one review round reads it.”

The builder finds the rule in your request and fixes each place it applies within the approved criteria.
After the builder commits, Lem runs the checks. One review round checks the repair and each place it lists.
With no must-fix, Lem proposes the pull request again and a fresh merge agent reads it.
A must-fix goes to a builder, and another round reads the fix.
The round of your repair counts toward [the review’s stop](when-lem-needs-you.md#the-reviews-stop).

- **Repair with no note and no fix**. Lem asks in the task’s thread what to change. **Waits for you** shows
  “Say what your repair of the pull request should change.” Answer there or in the session.
  To return to the merge question, type only **Back**. Lem waits for your approval.
- **An older question**. If a newer merge review replaced it, nothing starts. The thread links the new question.
- **No commit**. The merge question comes again with “Lem asks again, since the repair ‘…’ made
  no commit” and the builder’s reason.

## One merge at a time

If GitHub blocks the merge or still checks the pull request, Lem waits.
You can approve the commit in Lem during this wait. Your approval stands when GitHub clears the merge.

**Waits behind** names the task ahead.
For several tasks in one `/lem land` request, specify the order. Otherwise, Lem starts with the oldest pull request.

If the base moves, Lem rebases the first task and runs the checks again.
The pull request shows the result. If only the base moved, your approval stands. The same person or agent merges.

### After the merge

After a merge, Lem updates the ticket and removes the worktree and both copies of the branch.
It keeps a branch with unmerged work and tells you how to delete it.

If you started the task from an untracked file in `docs/backlog/`, Lem removes it from your main checkout at cleanup.
The pull request omits this deletion.

Lem keeps the file if it changed since the task started, Git now tracks it or another open task uses it.
Lem skips symbolic links. Without a merge, the file stays.

## If the merge stops

- **Checks fail on the new base**. Lem pushes nothing. The next task goes first.
  After repair and review, the task returns in its original order.
- **A conflict**. An Inbox note replaces the merge question.
  If you chose an answer and did not send it, the question stays with your answer. Lem adds the note below it.
  Lem rebuilds [built files](settings.md#built) when it can. A builder resolves other conflicts. Lem checks and reviews the result.
  For a careful change you must merge, expect the question again.
- **Your approval**. After a rebase or conflict, the criteria must stay the same.
  Your approval stands if a review covers the change.
  It also stands if a clean merge of the approved commit onto the new base gives identical files.
  A new reason for **not green** suspends approval until Lem clears that reason.
  If approval ends, read why on the pull request. Approve it again.
- **GitHub refuses**. Check **Waits for you** and the branch rules on GitHub.
  You can request a [repair](#repair-it) of the proposed commit or fix the problem and type “merge”.
- **GitHub checks or reviews are due**. Run `gh pr checks NUMBER --required` with the pull request number.
  Check the required jobs and the open reviews on GitHub.
  If a job failed and the merge is yours, you can request a repair during the wait.
- **A teammate pushed**. Lem never pushes over a commit it did not push.
  Run the `git fetch` and `git rebase --no-update-refs` commands Lem gives.
  The commit gets checks and review.
- **Stop the task**. Type `/lem drop <task>` or close the pull request on GitHub.
  Lem removes the worktree, keeps a branch with its own commits and lists backlog items only that branch holds.
