# The merge

## The merge review

A fresh merge agent reads the [pull request](pull-request.md), task files, reviews and diff.
It changes nothing, and replies with its review. Lem writes the review as `merge-review.md`.
Lem takes its optional "Check your read" questions out of that file and puts them on your
explainer page.
The review starts with the verdict. Then it gives the results in five lines or fewer and the
path of the explainer page. Then it gives the work, purpose, decisions that no person made, time
and tokens.

A small change gets three sentences and the path. A visual change gets before and after
pictures, or a line that says why not. On a call, the last line says how to try it.

```mermaid
---
config:
  layout: dagre
  flowchart:
    nodeSpacing: 15
    minNodeWidth: 60
    wrappingWidth: 90
---
flowchart TD
    A["A merge agent reads the pull request"] --> D{"Is it green?"}
    D -->|"no"| S{"Your Merge at the review's stop?"}
    S -->|"no"| Y["You read the review and merge"]
    S -->|"yes"| R{"The verdict"}
    R -->|"merge"| O["Lem merges in your name"]
    R -->|"call,<br>or a gap"| Y
    D -->|"yes"| L{"branch.land"}
    L -->|"owner"| Y
    L -->|"agent"| V{"The verdict"}
    V -->|"merge"| M["Lem merges"]
    V -->|"call,<br>or a gap"| Y
    V -->|"careful:<br>a first gap"| G["A builder closes the gap"]
    G --> A
```

Lem merges a **safe** change itself: it is green, the verdict is merge, and the
[settings](settings.md#branch) let the merge agent merge it. Such a merge sends you no message,
and its task goes to the column **Done** of [the board](board.md#the-views). With
`branch.land = "owner"`, you merge every pull request after its merge review. Your own `~/.config/lem/settings.toml` or
`.lem/settings.local.toml` can also say it, for the tasks on your computer
([Which file wins](settings.md#which-file-wins)). Until the verdict, the task stays in
"Checks and review": no row in "Waits for you", no message in your Inbox.

A [careful](flow.md#careful) change gets the full review. The merge agent merges it when it
finds it right, as any green change. It calls you for the same reasons as for any change. Some
of these reasons are a defect that the review missed, your eye, a criterion to change, and a
change you did not ask for. A builder closes its first gap, such as a missing test, and a fresh
merge agent reads the checked commit. A second gap calls you. After your "make it careful",
that task gets the full review. After "I review this one" or `/lem hold-merge <task>`, you merge
that task, but its review and its checks do not change. Nothing removes this word. In this
release, `/lem i-review <task>` still does the same, and Lem gives you its new name. You also
merge each [autonomous task](when-lem-needs-you.md#an-autonomous-task). Your Merge at
[the review's stop](when-lem-needs-you.md#the-reviews-stop) is your merge too, also of a pull
request that is not green or autonomous. After a read that says merge, Lem merges it in your name.
A call sends you the merge question.
A careful
change that the merge agent merged is in **Done**, and its Overview shows the merge review.

A call shows two rows in "Waits for you": "Read the merge review" and the merge.

## Merge it

Use **Merge** on GitHub, or answer the merge question in
[your Inbox](phone.md#answer-from-the-inbox). The question attaches the review and the
[explainer page](when-lem-needs-you.md#a-merge-that-is-yours), and shows the pictures of the task.
Lem records your approval for the commit you see.

You can also type "merge" or `/lem land <task>` in the task's session. Then Lem merges the commit
of the merge question in your Inbox. Your Inbox may not have the question of the last checked
commit yet. Then the session merges nothing, and tells you to type "merge" again later. After
GitHub refuses your merge, "merge" in the session merges that commit.

If the base moves and the merge is yours, your rows and your Inbox question stay, and no merge
agent reads the change again. For a task that the merge agent cleared (its read says merge), no
merge agent reads the change again either. That task stays the merge agent's merge, never yours.
Before an approved or cleared
task merges on a moved base, the board server rebases it onto the new base and runs the checks
one time there. Then the server pushes the new commit and merges it. No session wakes for these
steps, and you get no new question. The pull request says that Lem rebased it, and shows the
checks of that run. The server does these steps only when git's merge of the approved commit onto
the new base gives the files of the new commit, and nothing else changed after the approval or
the read, such as a criterion or its test. Otherwise, or at a step that the server does not do, such as a new explainer page, the
server wakes the task's session one time for that step.

If the read names a gap that a builder closes, and the base moves before
the builder starts, the board server wakes the task's session one time for the gap. It does not
wake the session while a builder works on the task. If the merge agent called you for a commit, the merge of that commit
stays yours.

After a rebase or conflict, approval stands if a review covers the change. It also stands if git's
merge of the commit you approved onto the new base gives the same files. The approved criteria
must also stay the same. A reason for "not green" in other words is the same reason. If a reason
is new, your approval waits until that reason goes. The pull request says when your approval does
not stand, and why. Approve the pull request again if your approval ends.

### Your word on a merge

Lem merges in your name only on your word in one of two forms:

- your reply "Merge" to the merge question, in the thread of the task in your Inbox;
- a complete sentence that you typed in the session of the task after Lem proposed the pull
  request, such as "ok, merge it please". A part of a sentence, such as "merge it", does not
  count.

A word that you typed before the pull request does not count, for example "merge it when it is
green" when you opened the task. The session then asks you again. In a session that holds no
task, a sentence that you typed there counts for each later merge from that session, such as
"Monitor the board for merges and approve in my name." The pull request then shows it as a
standing word.

The merged pull request shows your sentence, all of your message, and its time, or your reply and
its time. Lem does not read the meaning of your words, so a wrong quote is easy to see there. A
squash commit of Lem shows the same line. A merge that Lem makes by its own rule names that rule,
for example "Merged by Lem: the merge agent's read says merge." Only a session runs a merge in
your name: an agent that the session starts cannot, also with your words. The same rule
applies to your other answers ([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)).

## One merge at a time

- Approved and cleared tasks wait in one merge line, in the order of your first approvals and the
  merge agent's first reads that say merge. Lem merges the first task in the line (the front)
  first. While the board server runs the checks of the front again on a moved base, no other task
  merges, and the board shows "Waits behind".
- If the checks on the new base fail, nothing merges and nothing is pushed. The task leaves the
  front, and the next task takes it. A builder fixes the task. The fix goes onto the newest base
  before its checks start, and a move of the base after its checks waits for the next turn at the
  front.
- If git's merge of the approved commit onto the new base gives other files than the rebased
  commit, the task gives up the front too. A review reads the new result.
- After a review covers the fix or the new result, the task comes back with no second approval,
  before each task approved or cleared after it. It calls you only for a criterion to change or
  a breaker.
- For several tasks in one `/lem land` request, Lem merges them in the order you give. If you give
  no order, Lem starts with the oldest pull request.
- GitHub applies the rules of your base branch, and "Waits for you" shows its refusal. Its rule
  "Require branches to be up to date before merging", for admins too, refuses a branch behind its
  base, also your team's. Lem then rebases its own branch and checks it again.

After the merge, the task removes its worktree and both copies of its branch, and updates its
ticket. It keeps a branch with an unmerged change and tells you how to delete it. The board
server sees a merge on GitHub within minutes.

`branch.history` sets Lem's merge method, and GitHub's button sets yours. With
`"squash"`, the body of Lem's commit lists the task's decisions, and the note about a moved base.
The board reads its last line, `Lem task: <task>`, to show which task added a backlog item. See
[Fixed on the way](pull-request.md#what-lem-saw-outside-the-task) for the fixes.

## A conflict

If only [built files](settings.md#built) conflict and each commit of the task applies, Lem
builds them again, and the rebase continues. For another conflict of the task at the front, the
board server undoes the rebase. The task gives up the front, and the server wakes its session one
time. The server also wakes each other open task whose pull request now conflicts. A task that
waits behind the front gets no wake: the conflict waits for its turn at the front.
In your Inbox, a note about the conflict replaces the merge question.

A builder resolves the conflict. The checks run again and one review reads the resolution. When
the review finds nothing, the task comes back before each task approved or cleared after it. For
a careful change that is yours to merge, the merge question comes again after the resolution. Lem
changes no other open pull request. The pull request says when the merge review carries. It names
each file Lem built again.

## A commit of a teammate

Lem never pushes over a commit that it did not push: it stops and names the `git fetch` and the
`git rebase --no-update-refs` that bring it in. Then the commit gets the checks and a read.

## Stop a task

Type `/lem drop <task>`, or close the pull request on GitHub. Lem removes the worktree, keeps a
branch with commits of its own, and names each backlog item that only the branch holds.
