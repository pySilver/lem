# How a task goes

Type `/lem` and your request. Check the first line from Lem for the type of change, the track
and what you need to do.

When Lem asks where to start, choose **here** for your session or **new** for a separate session.
To correct the first line, tell Lem in your own words. For example, say “take the standard track.”
Each task gets its own session for the build and its own Git worktree.
A picture you paste with the request goes to the task. Say “hand off” for a fresh session at any time.

```mermaid
---
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 16
---
flowchart TD
  request["Your request"] -->|"Fast track"| go["Go?"]
  request -->|"Standard track"| talk["Interview if needed"]
  go -->|"y or careful"| one["One builder"]
  go -->|"n"| talk
  talk --> criteria["Acceptance criteria"]
  criteria --> plan["Plan and build"]
  one --> checks["Checks and review"]
  plan --> checks
  checks --> pr["Pull request"]
```

## The fast track

One plain change with no open question can take the fast track. A typo or a rename can fit.
Unless the task is [autonomous](when-lem-needs-you.md#an-autonomous-task), Lem asks once before the builder starts.

- **y** starts the builder.
- **n** takes you to the standard track.
- **careful** keeps one builder and adds the full review. The pull request says “not green.”
  You merge it.

For a ticket that someone else wrote, the same question asks you to approve its criterion.
If the builder finds that the change needs more work, Lem switches to the standard track.

## The standard track

In the interview, Lem asks what to build, who needs it and what load it must take. A complete ticket can skip
the interview. Say “interview me” if you want one.

The interview starts with three choices. Lem gives its guess for each. You can accept them all
with “yes” or change one in your reply.

- Does the change need the [full review](#careful)?
- Do you want to [read the plan](when-lem-needs-you.md#a-plan-to-read) before the build?
- Do you want a [brainstorm](#the-brainstorm) first?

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
before the build. Lem also needs your approval for a disputed criterion or another person’s
request. Personas are agents who read the criteria from each user’s point of view.
If they agree, your own complete request can go straight to the plan.
[Autonomous tasks](when-lem-needs-you.md#an-autonomous-task) follow a different rule.

If you name a library or an approach, the plan uses it. A fresh builder takes each part.
For each rule that the change adds or changes, the plan lists every place in the code that must keep it.
A tester writes the tests. A writer writes the docs. For a large change, Lem can propose
[a feature in parts](features.md).

### The brainstorm

In a separate session, Lem shows two to four ways to get the result, from the cheapest to the largest.
Two are always “as you asked” and “do nothing.” Pick one in the Inbox.
To skip the brainstorm, say “interview.” To end it early, say “just build it.”

Outside a task, type `/lem brainstorm <request>` to start one in your session.

## Careful

Your [topics](settings.md#flow) say what must never go wrong. For example, a customer must
never pay the wrong amount. A change that can affect a topic gets the full review.

Say “make it careful” to request that review. To reserve the merge for yourself, say
“I review this one.”

## The checks and the review

Lem runs [your checks](settings.md#checks). A criterion gets a new test only if it can affect a topic
or a compatibility rule. If one of your tests catches the defect, Lem uses it.
Each criterion without a test gives the reason.

An agent who did not build the change checks the evidence. The reviewer marks each finding as
a **must-fix**, a **should** or a **nit**. Only a must-fix blocks the merge. A builder finds the rule that it breaks
and repairs every place of that rule. The next round checks each place.

For a **should** [over the bar](pull-request.md#what-lem-saw-outside-the-task), check the pull request details.
The line names the backlog item or the branch commit that fixed the defect.
If you set it aside, the line gives your reason.

The [pull request](pull-request.md) lists the decisions Lem made for you.
**Green** means nothing blocks the merge. The review can still have findings.

## A bug or a question

Lem investigates a bug if the cause is unclear. If it cannot reproduce the problem, it can ask
for another fact. A question ends with an answer.

## Many tasks at once

Tasks build and land at the same time, and Lem merges one at a time.
Checks and test runs wait for separate places on the Mac
([`load.slots`](settings.md#configlemmachinetoml), 1 per kind by default, 0 for no limit).
Lem stops an agent’s test run at 30 minutes.
A queued task’s panel says “It starts when no checks or test runs wait on this Mac.”

## What the agents of a task can do

In a task’s session, Lem’s hook refuses these actions by an agent.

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
