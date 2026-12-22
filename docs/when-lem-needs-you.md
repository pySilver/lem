# When Lem needs you

Type `/lem` to see what waits for you. Each line names the task and tells you where to answer.

## What waits for you

Open **Waits for you** on [the board](board.md#where-you-answer). On the Mac, select a row to open the session.
On your phone, follow the row’s [Inbox link](phone.md#answer-from-the-inbox) if it has one.

## Three points

Lem usually needs you at the interview and criteria review, when work stops or at the merge.
During the build, Lem asks you nothing. On the [fast track](flow.md#the-fast-track), you usually answer one line before the builder starts.

### How a task asks you

| What you see | Where to answer |
| --- | --- |
| A line in the terminal | Type your answer in that session. |
| A review of the criteria | Use the Plannotator page over the session. |
| A page of questions | Reply in the Inbox thread over the session. |
| A stop, a plan or a merge | Open the task’s thread in the Inbox. |

Answer a mockup only on its card. For other Inbox questions, you can also type your reply in the task’s session.
Lem takes only the first answer you give after it asks.

### A question with options

Read the case and the cost of each option. Pick an option or answer in your own words.

### When you leave the Mac

After 10 minutes without input or 1 minute with the screen locked, Lem can move lines and criteria to the Inbox.
They stay there when you return. If another Mac shows the session, they stay in the session.

### When you do not answer

The question stays open. Lem continues any work that does not need your answer.
After you approve the criteria, check the Inbox for questions.

## A mockup to try

If you choose a mockup in [the interview](flow.md#the-standard-track), open it in the task’s Plannotator Inbox thread.
On the Mac, the thread opens over the session. The page uses demo data and says “Mockup, not the product.”

In a clickable mockup, you can adjust the visual details Lem chose for you.
The preview and the note show each change at once. To keep your choices, send them in your reply.

1. Select **Copy choices**. If the browser blocks the copy, select the note and copy it by hand.
2. Paste the note into your reply on the mockup card. You can also type your choices.
3. Send one answer with any notes on the mockup.

Only your reply on the card counts. If your notes conflict, Lem asks which value you want.

- **Change it** requires a note. The next mockup opens with your choices and the other changes you request.
- **It is right** without a note approves the version as it opened.
  With a note, your choices take priority over the mockup in the criteria and the design.
- **Cancel the task** ends the task. Lem builds nothing.

After you approve the mockup, Lem asks any other interview questions. You still review the criteria before the build.

A task on the fast track, an autonomous task and a task without an interview get no mockup.
The task’s **Artifacts** on [the board](board.md) show each version. The cleanup keeps only the one you approved.

## Your yes to the criteria

Read the criteria and the obstacles the agents found in the code.

- Choose **Approve** or **Yes** without a note to accept the criteria.
  The lead chooses how to resolve each obstacle.
- To change a criterion, choose **No** and write what you want. Lem asks again.
- To take an option, choose **No** and write its code in your note.
  `3b` means option b of criterion 3. `O1b` means option b of obstacle 1.
- A note about a criterion, the scope or an obstacle option counts as **No**, even with **Approve**.
- If your note only gives a direction, your choice stands. If you made no choice, Lem waits.

<details>
<summary>See the criteria page with demo data</summary>
<img src="assets/screens/criteria-page.png" alt="The criteria page shows the approval question, criteria and options for each obstacle." width="430" height="1757">
</details>

### The explainer page

The page shows what Lem will build and why.
If you approved a mockup, the page shows where your choices differ from it.
The original file opens next in the same review.
Press Esc, then click the mockup. Before Esc, a click adds a note.

To change a choice, paste or type the change in a note on the criteria. Choose **No**.
Lem asks you to approve the revised criteria.

Without a mockup, the page includes a sketch for a visible result.
If the page shows two sketches, write **A** or **B** in your note to choose one.
To get a page for another question, type “explain this” alone. The question stays open.

### A plan to read

If you asked for the plan first, read it in the Inbox. Choose **Build** or **Drop**.
Check that the plan lists where the code must follow each new or revised rule.

<details>
<summary>See the plan in the Inbox with demo data</summary>
<img src="assets/screens/plan-message.png" alt="Build and Drop appear above the plan summary and chart." width="430" height="1315">
</details>

## An autonomous task

Put `--auto` last in `/lem new <request> --auto`. Lem approves the criteria and opens the pull request.
You decide what to do if work stops. You merge each [night task](night.md).
For other autonomous tasks, you can permit [one link correction](merge.md#one-link-correction).
You cannot switch modes after the start.

## A decision in doubt

The pull request lists the decisions Lem made for you and gives its reasons.
Check [Settings](settings.md#branch) to see who merges when one model family made a decision.

## A merge that is yours

Read [the merge review](merge.md#the-merge-review). Choose **Merge** to approve the commit in the question.
Choose **Repair** to ask for a change.
If the question shows a fix and no **Check:** line, Lem sends the fix with your optional note.
Otherwise, [say what to change](merge.md#repair-it) in a note.
Choose **Not now** to leave the pull request open.
If Lem asks again for a new commit, the page opens with what changed since your last look.
For each change, you see the commit and the reason, such as a review finding or your repair request.
If the builder made no commit for your repair, you see why.
When the merge agent merges, the task goes to **Done** without a message.

## What Lem tells you

Outside a task, check [your Inbox](phone.md#answer-from-the-inbox) for two kinds of review.

- [The night and retro](night.md#the-review) share one thread per repository.
  If the questions stay the same, the retro sends only its count of decisions outside the plan.
- [The scan](scan.md#the-review-of-the-scan) has one thread for all repositories under `~/.config/lem/`.
  Check the repository in each question.

Open the explainer page. Each review asks about up to five findings that could cause the most harm.
**Keep** adds one item to that repository’s [**Backlog**](board.md#backlog) under **Later**.
If you choose **Drop**, Lem skips that change in later reviews.
Send any note with your choice. A text reply alone leaves the finding open.
The board checks the Inbox for answers between runs.

## If the task stops

### The circuit breaker

A task stops before a step that nobody can undo or when no option keeps an approved criterion.
If your answer changes a criterion, Lem asks for your yes again.

- Pick an option to have the session build it.
- Answer **Help** to discuss the options in the session.
- **Start again** ends the task and opens a new task, such as `<task>-2`, from the base with the same request.
  Before the interview, Lem reads `learned.md` for lessons from the first attempt.
  You see the criteria you approved for the old task.
- **Drop** ends the task without a merge. Lem removes the worktree and keeps the branch’s files and commits.

Type `/lem resume <task>` to return to a dropped task before [`state.keep_days`](settings.md#state) days pass.

To start a task again without a breaker, type “start it again” in its session before the merge.
Lem asks you once, and your answer starts it.

When a task starts again, the tag `lem/again/<task>` on this computer keeps the old commits. Lem does not push it.
Lem removes the old worktree and branch. It closes any open pull request with a comment that names the new task.
If the worktree has changes that are not in a commit, Lem names the files and changes nothing.
Commit or remove them, then tell Lem again.

### The review's stop

If three consecutive review rounds each leave a must-fix, choose one answer.
The round that reads your [repair at the merge](merge.md#repair-it) counts too.
The question shows each open must-fix with its risk and fix.
Lem recommends **Repair** if each must-fix has a fix that keeps the approved criteria.

- **Repair** sends the fixes and your optional note to one builder. One more review round follows.
  If the builder makes no commit, the question comes back with its reason.
- **Merge** puts the open findings in the backlog and approves the merge for the reasons you see.
  If the merge agent agrees and the approval stands, Lem merges without another question.
- **Drop** ends the task. Close any open pull request yourself.

### Other waits

- A fresh session can continue a stalled task. For “session stopped,” click the row.
- **No work seen**. Check the session in agterm first. Work can still be in progress.
- **Blocked**. If a tool or the computer failed, run `lem doctor`.
- **Waits for your step**. Do the step on the row. Type “go on” in the task’s session.
  If the row names a prompt of the plan talk’s reviewer, answer that prompt in its pane.
  Do not type “go on”. The talk continues by itself.
- If a step of an open pull request stalls, open the session from the row. Tell it to go on.
- At the [plan limit](board.md#the-plan-limit), Lem tries again without you.
- For “waits for a release,” [update Lem](update.md).

### Before the task exists

Answer “here or new?” in the session where you typed the request. The row on your phone names
that session.

## The words of the pages

- A **test reader (persona)** reads the criteria as one of your users.
- In the **code check**, agents look for obstacles in the code before you approve the criteria.
- **Lem’s read** is the option the session recommends.
