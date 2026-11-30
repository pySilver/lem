# The merge

## The merge review

A fresh merge agent reads the [pull request](pull-request.md), task files, reviews and diff.
It writes `merge-review.md` and changes nothing.
The review gives the work, purpose, results, decisions Lem took without you, time and tokens.

A small change gets three sentences. A visual change gets before and after
pictures, or a line that says why not. On a call, the last line says how to try it.

```mermaid
flowchart TD
    A["A merge agent reads the pull request"] --> D{"Is it green?"}
    D -->|"no"| Y["You read the review and merge"]
    D -->|"yes"| L{"branch.land"}
    L -->|"owner"| Y
    L -->|"agent"| K{"Is it careful?"}
    K -->|"no"| V{"The verdict"}
    K -->|"yes"| S{"branch.careful"}
    S -->|"owner"| Y
    S -->|"agent"| V
    V -->|"merge"| M["Lem merges"]
    V -->|"call, or a gap"| Y
    V -->|"careful: a first gap"| G["A builder closes the gap"]
    G --> A
```

Lem merges a **safe** change itself: it is green, the verdict is merge, and the
[settings](settings.md#branch) let the merge agent merge it. With `branch.land = "owner"`, you
merge every pull request after the merge agent's review. Until the verdict, the task stays in
"Checks and review": no row in "Waits for you", no notification.

A [careful](flow.md#careful) change gets the full review, and you merge it. With
`branch.careful = "agent"`, the merge agent merges a careful change that it finds right. It calls
you only for your eye, a criterion to change, or a change you did not ask for. A builder closes
its first gap, such as a missing test, and the checks and a fresh merge agent read the commit. A
second gap calls you. After `/lem be-careful <task>`, you always merge that task.

A call shows two rows in "Waits for you": "Read the merge review" and the merge.

A careful change that the merge agent merged shows "Read what merged" in "Waits for you" until
**Seen** or `/lem seen <task>`.

## Merge it

Use **Merge** on GitHub, **Merge…** then **Approve** on the [board](board.md#act-from-the-board),
or `/lem land <task>`. Lem records your approval for the commit you see.

If the base moved, Lem reads the change, and rebases when necessary. Lem always rebases an
approved task on a moved base, and runs the checks again before the merge.

After a rebase or conflict, approval stands if a review covers the change and while the reasons
for "not green" stay the same. The approved criteria must also stay the same. If your approval
ends, the pull request says why. Approve the pull request again if your approval ends.

## One merge at a time

- Lem merges one task at a time, and approved tasks in the order of your approvals. On a moved
  base, an approved task runs its checks again first, and no other task merges meanwhile. On the
  board, an approved task that waits for this run shows "Waits behind" and the name of the task
  that runs.
- If they fail, the next task merges. After a builder's fix, the task comes back with no second
  approval. It calls you only when the fix needs a criterion to change or a breaker applies.
- For several tasks in one `/lem land` request, Lem merges them in the order you give. If you give
  no order, Lem starts with the oldest pull request.
- GitHub applies the rules of your base branch. "Waits for you" shows its refusal.
- To merge only onto a base a read covered, turn on GitHub's rule "Require branches to be up to
  date before merging" for admins too. It binds every pull request, also your team's. Lem then
  rebases a branch behind its base and checks it again.

After the merge, the task removes its worktree and both copies of its branch, and updates its
ticket. A branch with an unmerged change stays, and Lem tells you how to delete it. The board
server sees a merge on GitHub within a few minutes.

On GitHub, you select the merge method. `branch.history` is for Lem's merge. With
`"squash"`, the body of Lem's commit lists the task's decisions, and the note about a moved base.
The board reads its last line, `Lem task: <task>`, to show which task added a backlog item. See
[Fixed on the way](pull-request.md#what-lem-saw-outside-the-task) for the fixes.

## A conflict

The board server wakes each task whose pull request now conflicts, to rebase its branch.
If only [built files](settings.md#built) conflict and each commit of the task applies, Lem
builds them again. Otherwise, a builder resolves the conflict. The checks run again and
one review reads the resolution. Lem changes no other open pull request. The pull
request says when the merge review carries. It names each file that Lem built again.

## A commit of a teammate

Lem never pushes over a commit that it did not push. Lem stops, and names the `git pull --rebase`
that brings it in. Then the commit gets the checks and a read.

## Stop a task

Type `/lem drop <task>`, or close the pull request on GitHub with no merge. Lem removes the
worktree. A branch with commits of its own stays, and Lem tells you how to delete it. Lem also
names each backlog item of the branch that the base does not hold, and how to keep it.
