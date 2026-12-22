# The pull request

Read the first lines on GitHub for the result and what to do next.
If Lem calls you, read the [merge review](merge.md#the-merge-review) even on a green pull request.

## What it says

**Green** means the change passed Lem’s checks and review. GitHub can still require checks or approvals.
For **not green**, Lem lists each reason.
The `autonomous` label means the task ran without you. The first line tells you if the [link rule](merge.md#one-link-correction) applies.

- **Checks**. Check the commit and the latest result. A refusal gives the reason.
  A failure names the command and exit code. Expand the section to read the command’s full last line.
- **Review rounds**. Lem numbers the rounds across the task, for example “round 2.”
  An attempt without a reply has no round number. The review of your [repair at the merge](merge.md#repair-it) shows the commit, your answer, its time and the merge agent’s fix if your answer sent one.
  The results include that round and the latest review. Here is an illustration.

    > Round 3 read the owner’s repair at the merge (commit e4f5a6b12; the owner replied “Repair” in the Inbox at 2026-12-14 10:40 UTC): no must-fix.

- **Repairs**. Each **Repair** has a line with where and when you chose it.
  At the merge, the line gives the agent’s fix, your answer or a request for more detail.
  At a review stop, the line names the round and says the fixes came from the review.
  If the builder made no commit, the line gives the reason.
  The line omits your note and the rest of your message. Lem keeps them on your computer for the builder.
  Each commit for a must-fix or a repair you requested gives the rule and the search.
  Each place where the rule applies says “fixed” or “keeps it.”
- **Removed tests**. Each file that lost a test has a line with its count of removed tests.
  The line gives the builder’s reason and the review’s verdict.
  When more than 20 files lost a test, the fold shows 20 lines and the count of the other files.
  The details show each file.
- **Decided without a person**. See who chose what for you and why.
- **Decided with the owner**. Check your answers about the track, review, plan and brainstorm.
  Run `lem decisions list <task>` for the story of each decision.
- **Feature**. A [part](features.md) names its target branch `feature/NAME` and the other parts with their status.
  If Lem kept a plan with more than seven tasks together, you see why.
- **Issue**. A line such as `Issue: #42` links to the [GitHub issue](tickets.md#github-issues).

Open the explainer page at the path on the pull request.
A comment shows a picture of the page. **In a public repository, everyone can see it.**

On [the board](board.md#the-views), open the task’s **Artifacts** → **All files** → **Working files**.
Read the details there for your request, criteria, checks, decisions, obstacles and build notes.
If an agent could not look at a changed page or take its pictures, the task session did it.
The details then have the part **Looked at**, with the widths and pictures, or why no look was possible.
If Lem cannot get an installed version of a test tool from your version manager, the details give the fix.
Each criterion gives its test or the reason for no test.
The [merge review](merge.md#the-merge-review) and the board’s **Timeline** show the time and tokens.

## If the pull request is not green

Read each reason before you [merge](merge.md#merge-it).

- **Tests**. Check for weaker, skipped or removed tests. The details count them by file and say how many are removed tests.
  Check that each new test ran on the branch and failed on the old code.
  Review your project’s first checks too.
  If a test prints other output than the review read, Lem asks an agent to read it. For example, `OK` can change to `OK (skipped=1)`.
  A test that fails after the review and then passes also needs a new review.
  At the next check of the pull request, Lem shows “the review does not cover the latest test run”.
  Lem tries this review two times.
  Wait for the result before you merge.
  If no attempt gets an answer, the pull request stays **not green**. Read the merge review before you merge.
  A new test time from pytest, unittest or the Lem test runner is not other output.
  A new temporary folder from Python `tempfile`, pytest or Lem is not other output.
  A time or a folder in another form, for example from Jest or `mktemp`, gets one more read.
- **Review**. Look for an open must-fix or a review that got no answer.
  A reason such as “the fix of round 2 needs the owner” means that the builder changed nothing. The merge agent tells you why.
  If you chose **Merge** at [the review’s stop](when-lem-needs-you.md#the-reviews-stop),
  each open must-fix goes to the backlog.
- **Criteria**. Compare any change with your request. Approve the revised criteria to clear this reason.
  A night or autonomous task approves its own criteria. Review any fast track task that became careful.
- **Decisions**. Read the choices the agents could not settle.
  “Settled by one lab” can stay green. Set [`branch.one_lab`](settings.md#branch) to `"owner"`
  to reserve these merges for yourself.

## What Lem saw outside the task

Open the details to find defects outside your request.
A defect that is **over the bar** qualifies for an item.
It is over the bar if a realistic input now confuses a user, breaks a contract,
loses work, damages data or costs money.
A record or run must show the input, or it must occur in normal use of a feature.
A chain of rare conditions without such evidence does not count.
A defect also qualifies if you request an item.

| Heading | What to look for |
| --- | --- |
| Fixed on the way | A separate commit for a text fix or a fix the next check confirmed. |
| Filed in the backlog | A defect that qualifies for an item in `docs/backlog/` with `worth: later`. If an existing item holds a defect that the review saw, its path. |
| Filed as not worth it | An item a person wrote with `worth: no`. |
| Seen, not filed | An existing item’s path for a defect that a builder saw, a reason after `under:` (under the bar) or `fixed in this change by COMMIT`. With a high score and no cited record, a line ends, for example, “not filed: no record of real use cited; Jev: 0.93.” |
| Left open | Each **should** the builder left open, with its item or why it can wait. |

Lem files each item you write or request. Agents mark requested items `worth: later`.
The merge agent reads the commit of each `fixed in this change` line.
It calls you if the defect remains or the item’s `worth` conflicts with the rule.
It accepts your decision to defer a finding.

[Jev](settings.md#jev) checks for duplicates and gives a second opinion on defects the agents say do not qualify.
Before `under:`, check who uses the input, how it occurs, what happens and what limits the harm.
The details show Jev’s scores.

Jev can add an item for a defect that the review calls under the bar.
The score must be 0.7 or more, and the review must cite a record of real use.
The item names that record after `Real use:`.
Lem checks only the form of the citation. The merge agent opens the record.
Lem can keep an earlier [merge review](merge.md#the-merge-review) after a resolved conflict or a repair.
Then no second agent checks the record of an item that Jev added after that review.

## If a step stops

- **`item-gone`**. If the branch removes a review item from the backlog, Lem stops before the pull request.
  The session can restore it or name the fix without your help.
  To defer the finding, tell the session why it does not qualify for an item.
  Look under **Seen, not filed** for the commit or your reason after `under:`.
- **The base moved**. The pull request names the [new run](merge.md#one-merge-at-a-time)
  and any criterion test the base broke.
- **A conflict**. Open **The repair** on the explainer page to see what the fix kept from each side.
  The next merge question opens with **What changed since your last look**.
- **No picture of the page**. Lem takes the picture with Chrome or Chromium. If it fails, Lem makes the page again.
  A second failure stops the task with the cause. Run `lem doctor` and read its row `browser`.
  Then type “go on” in the task’s session.
- **Too long**. The limit is 65,536 characters. Shorten your text on GitHub if Lem names it.
  If Lem’s own lines exceed the limit, the task [waits for a release](when-lem-needs-you.md#other-waits) and resumes after the update.
