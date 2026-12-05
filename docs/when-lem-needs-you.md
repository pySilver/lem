# When Lem needs you

## Three points

A task usually needs you at three points:

1. **The shape**, on the standard track: an interview if needed, and your yes to the acceptance
   criteria when [the task needs it](flow.md#the-standard-track).
2. **A circuit breaker**: a task stops, and leaves a document for you.
3. **A pull request that the merge agent calls you for**: you read its review, and merge.

You answer the first two in the session of the task, or in its thread in
[your Inbox](phone.md#answer-from-the-inbox). The [board](board.md#where-you-answer) shows where.
The build asks you nothing. A task can also need you at other times:

- On the fast track, the one criterion of a ticket that another person wrote waits for your yes.
- A plan of `/lem plan` waits for your read.
- When the session of a task does no work for 55 minutes, the board server opens a fresh session
  one time. When that session also stops, the task waits for you as "stopped". When the server
  cannot read the work of the session, the task waits for you as "no work seen". Look at the
  session in agterm first, because it can still work. A click on its row on the board starts a
  fresh agent, and goes to it.
- A step of an open pull request, or of the cleanup after a merge, can be due. The session of
  the task can show no work on it. After 45 minutes, the task waits for you with the name of the step.
  This needs a live session whose work Lem can read. Each other row of the task comes first.
  Lem sends the session no wake for it. With the Inbox on, the row goes there as a note. Go to the
  session from the row, and tell it to go on. The row goes when the step moves or the session
  works again.
- A task is blocked when a tool or the computer fails, or when it comes from an
  [older release](update.md#a-task-of-an-older-release).
- A request waits for a task whose result it needs, or that you put before it. When that task is
  dropped, the request waits for you: type `start <task> now` or `/lem drop <task>`.
- GitHub or Lem refuses a merge. When GitHub refuses a merge of the merge agent because of a
  conflict, the task does not wait for you. It puts its branch on the base again.

To change the acceptance criteria, tell the session of the task what to change, or answer No with
a note in the Inbox. The session shows each changed criterion beside its old text, and Lem asks
for your yes to the changed criteria. The pull request says that they changed after the personas'
read. When your note changes no criterion, Lem follows the instruction or answers your question. Then
it asks for your yes to the same criteria.

## How a task asks you

A task writes each question one time. The question goes to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox). At the Mac, the same question also shows in one of
two forms:

- **A line** in the terminal of the session, with the link to the thread. A line is a yes or no
  to the guess of the task, or a value that you type. The one criterion of the fast track is a
  line too.
- **A page** of Plannotator over the session of the task. A page is for options, a picture, a
  chart, the acceptance criteria, or more than one question. The page does not take the focus.
  While the page is open, the sidebar of agterm shows that the session waits for you.

Answer in one place: on the page, in the terminal, or in the Inbox. The first answer counts, and
Lem closes the same question in the other places. A second answer to the same question changes
nothing. The session then tells you in the thread which answer it took, and from where.

When you close a page with no answer, the session continues in the terminal. The question stays
open in the Inbox. The session opens the page again only when you tell it to.

The session of the task sends its own question, so your reply in the Inbox comes back to that
session. When no session runs the task, the board server sends the question, and your reply goes
to the next session of the task. When the Inbox does not run, a task cannot ask you, and
`lem doctor` tells you what to do.

### Your yes to the criteria

The criteria come to you as one page at the Mac, and as one question in the Inbox. Both show the
same text. At the top, the text has these parts:

- The result of the personas' read in one line, or why the personas did not read the criteria.
- Each criterion that a persona flagged, with the answers that flagged it.
- After a change: your note, each changed criterion before and after, and the load before and
  after.
- Your directions.

Under these parts are the full text of `criteria.md`, the result of the
[check against the code](flow.md#the-standard-track), and one question with Yes and No. Lem reads
your answer by one rule:

- Approve, or Yes, with no note: this is your yes.
- No with no note: this is your No. The session asks you in the thread what to change.
- A note that names a criterion or the scope: this is your No. The session changes that criterion
  and asks again.
- A note that only gives a direction: the session keeps it as a direction in `directions.md`.
  This file is in the folder of the task, which never goes into git. Your pick tells if the note
  is your yes.
- A page that you close: this is no answer. The criteria wait in the Inbox.

An example of a note that only gives a direction:

1. You press Approve and write "keep the export in UTF-8". This is your yes. The note goes into
   `directions.md`.
2. You pick No and write the same note. This is your No. The session keeps the note as a
   direction, changes no criterion, and asks for your yes again on the same text.
3. You write the same note and pick nothing. The session keeps the note as a direction, and the
   criteria wait for your Yes.

The session tells you in one line how it read each note. To put a note on one line of the
criteria in the Inbox, use the copy of `criteria.md` that the question attaches.

## A question after your yes

When a task asks you a question after your yes to its criteria, and the question is a page, the
page has these parts:

1. What you agreed, in one line.
2. What the task found, as one case in numbered steps, with real names and values.
3. A chart where the logic branches.
4. Each option, with what you see after it.
5. The guess of the task, with the reason.
6. What waits for your answer: a part of the work, or the whole task.

Lem refuses a page that does not have these parts. It does not check the chart and the reason:
the agents add them. The Inbox shows the same text. The task continues with the work that
does not wait for your answer. When your answer makes a part of the work wrong, the task repairs
it, and its report says so.

## When you do not answer

Lem never takes an option for you. A question waits until you answer it, and only the work that
needs the answer waits with it. A [night task](night.md) does not wait for you at the interview or
the criteria: it approves its own criteria without you.

## A decision in doubt

The build takes each decision in doubt up a ladder, until one level settles it:

1. **The question gate**: a test, a rule or one of your [rulings](settings.md#paths) settles it.
2. **The personas** vote: agents answer as each person that the decision affects.
3. **The dialectic**: two agents argue for and against the option with the most votes.
4. **Two experts** answer: the latest Anthropic Fable, and the latest OpenAI Astra through Codex.
   Without Codex, one expert answers alone.

The task takes the pick at once. A pick of the gate or the personas keeps the pull request green.
A pick of the two experts keeps it green when both experts chose the same option. A pick of
experts of one lab also keeps it green, for example of the one expert without Codex. The pull
request then says that one lab settled it. Set `branch.one_lab = "owner"` in
[the settings](settings.md#branch) to merge such a pull request yourself. A pick of the dialectic
or of the lead makes the pull request not green.

## The circuit breaker

The breaker stops one task, and the other tasks go on. It has two causes:

- the next step cannot be undone: it deletes data, writes to another system, sends a message to a
  person, or spends money;
- no option of the ladder keeps a criterion that you approved.

A task that takes longer than expected does not stop. The task writes `breaker.md`: the case that
broke, its root cause, the options, a recommendation and the assumptions. The board shows it first,
and the board server sends it to [your Inbox](phone.md#answer-from-the-inbox).

Answer in the session of the task, or in its thread in the Inbox:

- talk about it in the session, and decide. Your words go to the agent of the task, and the talk
  starts from them;
- `/lem park <task>`: the worktree, the branch and the files stay;
- `/lem drop <task>`: the worktree goes, and the files and the commits of the branch stay.

`/lem resume <task>` opens the talk again after a park or a drop. After
[`state.keep_days`](settings.md#state), Lem cannot resume a dropped task: type `/lem` and its
request to start a new task.

## A merge that is yours

The merge question comes to your Inbox with the merge agent's review, the explainer page of the
change and the pictures of the task. [The board on your phone](phone.md#answer-from-the-inbox)
tells what the message holds. To read the diff of the pull request and put notes on its lines,
type `plannotator review PR_URL` in a terminal. `PR_URL` is the address of the pull request. A
merge that the merge agent makes sends you no message. The weekly digest tells you about it.

## What Lem tells you

Two messages in your Inbox ask you nothing:

- **The weekly digest.** On Monday at 08:00 local time, the board server of each computer sends
  one message for each repository. When the server does not run at 08:00, it sends the message
  when it starts. The message lists each task that merged on that computer since the last digest.
  Each line gives the pull request, who merged it and how, and why from the read of the merge
  agent. A week with no merge sends nothing. The first time that the server looks at a repository, it sends nothing.
  The next digest then lists the merges since the Monday 08:00 before that look.
- **The proposals.** After its reviewer agent, each [retro](night.md#the-retro) sends one message
  for each night and retro whose proposals all have a verdict. The message attaches a file: each
  proposal, the verdict of the reviewer agent, and the Backlog item that the proposal became. Put
  a note on a line of the file. The note goes to the item of that proposal on the board, and the
  next retro reads it. A note starts no task and drops no item.

## What waits for you

Type `/lem` for the board and one list. Each task that waits for you is one entry, with its
things under it. A question that a task asks after your yes is not on the list: the Inbox shows
it.

The most urgent thing comes first: breakers and stopped sessions, then questions and other waits,
then plans to read, then merges. In a group, the oldest wait comes first.

A task is on the list only while it waits for you: not while its session works on your answer.
A careful change that the merge agent merged is not on the list. It is in **Done**, and its
Overview shows the review of the merge agent.

What the [night and the retro](night.md) propose is not on the list. Each
proposal that passes a reviewer agent waits in the board's
[**Backlog**](board.md#the-reviewers-items), and [a message](#what-lem-tells-you) tells you about
it.

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*
