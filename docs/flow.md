# How a task goes

Type `/lem` and your request. Lem’s first line gives the type of change, the track and your next step.

When Lem asks where to start, choose **here** for your session or **new** for a separate session.
Correct Lem in your own words. For example, say “take the standard track.”

Each task gets its own build session and Git worktree. Lem saves any picture you paste with your request.
Say “hand off” for a fresh session at any time.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/flow-dark.svg">
    <img src="assets/flow-light.svg" width="378" alt="On the fast track, Lem asks “Go?” Answer “y” or “careful” for one builder, or “n” for the standard track. The standard track includes an interview if needed, acceptance criteria, a plan and a build. Both tracks end with checks, a review and a pull request.">
  </picture>
</p>

## The fast track

One simple change, such as a typo or a rename, can take the fast track if no questions remain.
Unless the task is [autonomous](when-lem-needs-you.md#an-autonomous-task), Lem asks once before the builder starts.

- **y** starts the builder.
- **n** takes you to the standard track.
- **careful** keeps one builder and adds the full review. The pull request says “not green.”
  You merge it.

For someone else’s ticket, the same question asks you to approve its criterion.
There, **n** means no, and Lem asks what the criterion must say. Type “standard” to take the standard track.
If the builder finds that the change needs more work, Lem switches to the standard track.

## The standard track

In the interview, Lem asks what to build, who needs it and what load it must take. A complete ticket can skip
the interview. Say “interview me” if you want one.

The interview starts with three choices, and a fourth when a person sees the result.
Lem gives its guess for each. You can accept them all with “yes” or change one in your reply.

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
To skip the brainstorm, say “interview.” To end it early, say “just build it.”

Outside a task, type `/lem brainstorm <request>` to start one in your session.

## Careful

Your [topics](settings.md#flow) say what must never go wrong. For example, a customer must
never pay the wrong amount. A change that can affect a topic gets the full review.

Say “make it careful” to request that review. To reserve the merge for yourself, say
“I review this one.”

## The checks and the review

Lem runs [your checks](settings.md#checks). Only criteria that can affect a topic or a compatibility rule qualify for a new test.
If your tests already detect the defect, Lem uses them. Each criterion without a test explains why.

An agent who did not build the change checks the evidence.
A second agent tries a reported defect when reports disagree, when the harm is serious, such as lost work, or when the proof is incomplete.
One fresh agent on the [reviewer seat](settings.md#seats) tries all these reports of the review.
A review without such a report starts no agent and does not wait.

Then the reviewer marks each finding as a **must-fix**, a **should** or a **nit**.
If the agent cannot settle a report or gives no reply, the reviewer decides from the other evidence.
On the board, open **Artifacts** → **All files** → the latest review, for example **Review 2**.
It shows what the agent tried, what it saw and the reason for each decision.

Only a must-fix blocks the merge. A builder finds the rule it breaks
and fixes every violation. The next review checks each place.

For a **should** that [qualifies for a backlog item](pull-request.md#what-lem-saw-outside-the-task), check the pull request details.
You see the item, the branch commit with the fix or your reason to defer it.

The [pull request](pull-request.md) lists the decisions Lem made for you.
**Green** means nothing blocks the merge. The review can still have findings.

## A bug or a question

Lem investigates bugs with unclear causes. If it cannot reproduce the problem, it can ask you for more information.
A question ends with an answer.

## Many tasks at once

Builds and landings can run together. Lem merges one task at a time.
Your Mac has separate slots for checks and test runs
([`load.slots`](settings.md#configlemmachinetoml), 1 each by default, 0 for no limit).
Lem stops an agent’s test run at 30 minutes.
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
