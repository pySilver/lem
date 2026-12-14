# The pull request

Read the first lines on GitHub for the result and what to do next.
If the [merge agent](merge.md#the-merge-review) calls you, read its review even on a green pull request.

## What it says

**Green** means nothing blocks the merge. **Not green** comes with each reason.
The `autonomous` label and the notice above the result mean the merge is yours.

- **Checks**. Check the commit and the latest result. A refusal gives the reason.
  A failure names the command and exit code. Open the fold for the command’s full last line.
- **Decided without a person**. See who chose what for you and why.
- **Decided with the owner**. Check your answers about the track, review, plan and brainstorm.
  Run `lem decisions list <task>` for the story of each decision.
- **Feature**. A [part](features.md) names its target branch `feature/NAME` and the other parts with their status.
  A plan over seven tasks that stayed whole gives the reason.
- **Issue**. A line such as `Issue: #42` links to the [GitHub issue](tickets.md#github-issues).

Open the explainer page at the path on the pull request.
A comment shows a picture of the page. **In a public repository, everyone can see it.**

On [the board](board.md#the-views), open the task’s **Artifacts** → **All N files** → **Working files**.
Read the details there for your request, criteria, checks, decisions, obstacles and build notes.
Each criterion gives its test or the reason for no test.
The [merge review](merge.md#the-merge-review) and the board’s **Timeline** show the time and tokens.

## If the pull request is not green

Read each reason before you [merge](merge.md#merge-it).

- **Tests**. Check for weaker or skipped tests. Check that each new test ran on the branch and failed on the old code.
  A project’s first checks also need your read.
- **Review**. Look for an open must-fix or a review that got no answer.
  If you chose **Merge** at [the review’s stop](when-lem-needs-you.md#the-reviews-stop),
  each open must-fix goes to the backlog.
- **Criteria**. Compare any change with your request. Approve the revised criteria to clear this reason.
  A night or autonomous task approves its own criteria. A task on the fast track that became careful also needs your read.
- **Decisions**. Read the choices the agents could not settle.
  “Settled by one lab” can stay green. Set [`branch.one_lab`](settings.md#branch) to `"owner"`
  to reserve these merges for yourself.

## What Lem saw outside the task

Open the details to find work outside your request.
A defect is over the bar if it occurs today and confuses a user, breaks a contract,
damages data or costs money.

| Heading | What to look for |
| --- | --- |
| Fixed on the way | A separate commit for a text fix or a fix the next check confirmed. |
| Filed in the backlog | A defect over the bar in `docs/backlog/` with `worth: later`. |
| Filed as not worth it | An item a person wrote or requested with `worth: no`. |
| Seen, not filed | The path of an existing item or the reason Lem left the defect out. |
| Left open | Each **should** the builder left open, with its item or why it can wait. |

Lem always files an item you write or request. If its worth disagrees with the bar, the merge agent calls you.
[Jev](settings.md#jev) checks for duplicates and gives a second opinion on defects below the bar.
The details show its scores. See the settings for what Jev receives and how to turn it off.

## If the base changes or the text is too long

- **The base moved**. The pull request names the [new run](merge.md#one-merge-at-a-time)
  and any criterion test the base broke.
- **A conflict**. Open **The repair** on the explainer page to see what the fix kept from each side.
  The next merge question opens with **What changed since your last look**.
- **Too long**. The limit is 65,536 characters. Shorten your text on GitHub if Lem names it.
  If Lem’s own lines exceed the limit, the task [waits for a release](when-lem-needs-you.md#other-waits) and resumes after the update.
