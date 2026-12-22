# How a task goes

Type `/lem` and your request. Lem’s first line gives the type of change, the track and your next step.

When Lem asks where to start, choose **here** for your session or **new** for a separate session.
Correct Lem in your own words. For example, say “take the standard track.”

Each task gets its own build session and Git worktree. Lem saves any picture you paste with your request.
Say “hand off” for a fresh session at any time.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
    <img src="assets/flow-light.svg" width="378" alt="The fast track starts with “here” when you ask for it, or with your answer to “Go?”. One builder makes the change. The standard track includes an interview if needed, acceptance criteria, a plan and a build. Both tracks end with checks, a review and a pull request.">
  </picture>
</p>

## The fast track

One simple change, such as a typo or a rename, can take the fast track if no questions remain.
If you ask for the fast track, Lem asks about the session and the review in one line.
Answer **here** to start in this session. Add **careful** for the full review and your own merge.

If you choose **new**, the new session asks “Go?” before the builder starts.
Lem also asks “Go?” when it selects the fast track for you.
[Autonomous tasks](when-lem-needs-you.md#an-autonomous-task) skip this question.

- **y** starts the builder.
- **n** takes you to the standard track.
- **careful** keeps one builder and adds the full review. The pull request says “not green.”
  You merge it.

For someone else’s ticket, the same question asks you to approve its criterion.
There, **n** means no, and Lem asks what the criterion must say. Type “standard” to take the standard track.
If the builder finds that the change needs more work, Lem switches to the standard track.

In the Inbox, **Yes** approves only the criterion. If you have not selected the
[full review](#careful), Lem then asks “Go?” before the builder starts.

## The standard track

In the interview, Lem asks what to build, who needs it and what load it must take. A complete ticket can skip
the interview. Say “interview me” if you want one.

The first Inbox question shows Lem’s choices for the review, the plan and the interview.
Select **Keep all three** or select only the changes you want.
If you already chose the full review, **Keep both** accepts the other two choices.
The mockup has its own question when a person sees the result.

- Does the change need the [full review](#careful)?
- Do you want to [read the plan](when-lem-needs-you.md#a-plan-to-read) before the build?
- Do you want a [brainstorm](#the-brainstorm) first?
- Do you want a [mockup](when-lem-needs-you.md#a-mockup-to-try) first? Answer **clickable**,
  **a quick look** (one page with nothing to click) or **no mockup**.

An acceptance criterion says what the change must do. This exchange is an illustration.

```text
you  /lem the export holds
     the gift note of an order
lem  The acceptance criteria:
     1. Order 1042 has the note
     "for Ania" in its row.
     2. An order with no note
     has an empty cell.
```

After an interview, [approve the criteria](when-lem-needs-you.md#your-yes-to-the-criteria)
before the build. Lem also needs your approval for a disputed criterion or someone else’s request.
Personas are agents who read the criteria as your users would.
If they agree, Lem can take your own complete request directly to the plan.
[Autonomous tasks](when-lem-needs-you.md#an-autonomous-task) follow a different rule.

The plan uses the library or approach you name. It lists where the code must follow each new or revised rule.
Each part gets a fresh builder. A tester writes the tests. A writer updates the docs.
For a large change, Lem can propose [a feature in parts](features.md).

### The brainstorm

In a separate session, Lem shows you two to four options, from the cheapest to the largest.
They always include “as you asked” and “do nothing.” Choose one in the Inbox.
Then type your choice in one sentence in that session. Lem records only a choice that you type there.
To skip the brainstorm, say “interview.” To end it early, say “just build it.”

If no seat can start the brainstorm, Lem shows you the error on a page.
Choose **continue the interview without a brainstorm** or **brainstorm again**.
Before you brainstorm again, correct the error or set a [fallback](settings.md#seats).

Outside a task, type `/lem brainstorm <request>` to start one in your session.

## Careful

Your [topics](settings.md#flow) say what must never go wrong. For example, a customer must
never pay the wrong amount. A change that can affect a topic gets the full review.

Say “make it careful” to request that review. To reserve the merge for yourself, say
“I review this one.”

## The checks and the review

Lem runs [your checks](settings.md#checks). A criterion gets a new test only if its change can break a topic or a compatibility rule with no error.
A bug fix follows the same rule. A main path that people use each day gets one end-to-end test.
If your tests already detect the defect, Lem uses them. Each criterion without a test explains why.

For a small fix, Lem can open a draft pull request after the local checks.
GitHub can then run its checks while an independent reviewer reads the draft.
If the review covers the final change and its tests, Lem can use it for the merge.

An agent who did not build the change checks the evidence. The reviewer marks each finding as
a **must-fix**, a **should** or a **nit**. Only a must-fix blocks the merge. A builder finds the rule it breaks
and fixes every violation. The next review checks each place.
If the second round finds a must-fix, a third round checks its fix before Lem proposes the pull request.
Three rounds in a row with a must-fix [stop the task](when-lem-needs-you.md#the-reviews-stop).
If a fix changes a criterion, adds a risk you did not approve or takes a step nobody can undo, the builder changes nothing.
The merge agent then calls you.

For a **should** that [qualifies for a backlog item](pull-request.md#what-lem-saw-outside-the-task), check the pull request details.
You see the item, the branch commit with the fix or your reason to defer it.

The [pull request](pull-request.md) lists the decisions Lem made for you.
**Green** means the change passed Lem’s checks and review. GitHub can still require checks or approvals.

## A bug or a question

Lem investigates bugs with unclear causes. If it cannot reproduce the problem, it can ask you for more information.
A question ends with an answer.

## Many tasks at once

Builds and landings can run together. Lem merges one task at a time.
Your Mac has separate slots for checks and test runs
([`load.slots`](settings.md#configlemmachinetoml), 1 each by default, 0 for no limit).
An agent’s test run waits for a slot when it starts with a command from [`checks.tests`](settings.md#checks).
This also applies inside `bash -c`, `sh -c` or `zsh -c` when the command text has no `$`, backtick or `<<`.
Other commands and scripts take no slot, unless `checks.tests` lists them as written (such as `"make test"`).
A run through `lem fence` or `lem serial` also takes a slot.
Lem stops each agent’s run through `lem fence` or `lem serial` at 30 minutes, also when `load.slots` is 0.
A queued task’s panel says “It starts when no checks or test runs wait on this Mac.”

## What the agents of a task can do

In your task’s session, Lem’s hook blocks these actions by agents.

- A push or merge on GitHub.
- An edit to your main checkout, another task’s worktree or Lem’s records.
- A Git command that changes another branch, tag or worktree.
- `git stash`.
- A rebase that moves other branches.
- A command in your name from an agent the session starts.

A [Codex builder, tester or writer](codex.md#command-rule) runs without hooks.
Its sandbox limits where it writes. Lem does not check your own commands.

## If the task stops

Open [Waits for you](when-lem-needs-you.md#what-waits-for-you) to see the next step.
If you closed the session before the interview ended, click the task’s row to continue.
