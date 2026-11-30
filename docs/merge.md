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
    V -->|"call, or a second gap"| Y
    V -->|"a first gap"| G["A builder closes the gap"]
    G --> A
```

Lem merges a **safe** change itself: it is green, the verdict is merge, and the
[settings](settings.md#branch) let the merge agent merge it. With `branch.land = "owner"`, you
merge every pull request after the merge agent's review. Until the verdict, the task stays in
"Checks and review": no row in "Waits for you", no notification.

A [careful](flow.md#careful) change gets the full review, and you merge it. With
`branch.careful = "agent"`, the merge agent merges a careful change that it finds right. It calls
you only for your eye, a criterion to change, or a change you did not ask for. After `/lem be-careful <task>`, you always merge that task.

A gap that a builder can close, such as a missing test, goes to one builder. The checks and a
fresh merge agent read its commit. A second gap calls you.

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

- Lem merges one task at a time. A task whose checks ran on the current base merges first.
- If the checks fail after a rebase, the task leaves the queue until a builder fixes it. It
  calls you only when the fix needs a criterion to change or a breaker applies.
- For several tasks in one `/lem land` request, Lem merges them in the order you give. If you give
  no order, Lem starts with the oldest pull request.
- GitHub applies the rules of your base branch. "Waits for you" shows its refusal.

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
