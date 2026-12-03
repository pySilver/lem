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
a note in the Inbox. Lem asks for your yes to the changed criteria, each beside its old text. The
pull request says that they changed after the personas' read. When your note changes no criterion, Lem follows the instruction or answers your question. Then
it asks for your yes to the same criteria.

## A question after your yes

When a task asks you a question after your yes to its criteria, the question is one page. The
page is in the session of the task, and the same question is in its thread in the Inbox. The page
has these parts:

1. What you agreed, in one line.
2. What the task found, as one case in numbered steps, with real names and values.
3. A chart where the logic branches.
4. Each option, as the end of that story, with its cost.
5. The one option that the agents recommend, with the reason.
6. What waits for your answer.

Lem refuses a page that does not have these parts. In the Inbox, Lem writes the question from
these parts only. More detail stays on the page in the session. The interview, your yes to the
criteria, a breaker and a plan that you asked to read keep their own form.

The page says what waits for your answer. The row in "Waits for you" and the Inbox show the same
line:

- "Only this waits for the answer: ... The rest of the task does not wait."
- "The whole task waits for this answer: ..."

When your answer makes a part of the work wrong, the task repairs it, and its report says so.

## When you do not answer

A question waits for your answer. Three settings let a task take the recommended option when you
do not answer. They are off at the start. Write them in `~/.config/lem/settings.toml`:

```toml
[auto_pick]
on = true
minutes = 30
while_active = false
```

With these settings, Lem takes the recommended option of a question after your yes when:

1. The question waited 30 minutes, and 30 minutes passed since you last changed
   `~/.config/lem/settings.toml`. A change of any setting in that file starts the 30 minutes
   again.
2. You were quiet for the same 30 minutes: Lem saw no message and no input from you.

What Lem sees on this computer:

- A prompt that you type in a Claude Code session that runs the current plugin of Lem.
- A reply in the Inbox that comes into such a session, or that the board server passes to the
  next session of the task.
- Any input in a window of agterm.

What Lem does not see:

- A Codex session outside agterm.
- The other computer.
- GitHub.
- The phone, while no session of the task runs.

When Lem cannot tell, it takes nothing. `while_active = true` lets Lem take the option also
while you are active. Use it to test the rule.

Only the question page that waits in the live session of the task takes the option. When that
session is gone, nothing takes it, and the question waits for you. The row of the question,
`lem waiting` and the Inbox say the rule before it applies:

> With no answer, Lem takes the recommended option after 30 minutes with no message and no input
> from the owner.

The question says how a later "no" undoes the next step, or what the next step destroys. Lem
never takes the option of these questions:

- A question whose next step destroys something while the task builds. Such a step deletes
  data, changes shared history or production, spends money, or sends a message to a person. Its
  row says that only you answer it. What a merge causes later is not such a step.
- A question of a task whose criteria you did not approve yourself, and a task of the night.
  Lem's approval of the one criterion of your own request on the fast track counts as yours.
- A question of a task in its landing, or with a pull request.
- The interview, your yes to the criteria, a breaker and a plan.
- The one question about how Lem reads a request.
- The criterion of a ticket that another person wrote.

A [night task](night.md) does not wait for you at the interview or the criteria: it approves its
own criteria without you.

When Lem takes an option:

1. The session of the task says what Lem took, and the task goes on.
2. The question in the Inbox closes with one line: what Lem took, and when.
3. Lem writes `event-N.md` in the folder of the task (`lem task dir <task>`). It says what was
   asked and what Lem took, with how a "no" undoes it.
4. The session adds what the task built on the option, and the cost to change to each other
   option now.
5. The pull request is not green, so you merge it. Its text holds the document. The merge
   question in the Inbox attaches it, with the review of the merge agent.

Your answer after the pick still counts, at the Mac or in the Inbox. The session acts on it,
puts right what the pick made wrong, and writes that into the document.

Read the document, talk about it in the session of the task, and decide:

- **Approve**: merge the pull request.
- **Changes**: tell the session what to change. The task goes on.
- **Start again another way**: `/lem drop <task>`, then `/lem` with the request and the other
  option.
- **Drop**: `/lem drop <task>`.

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
and sends a notification to [your phone](phone.md).

Answer in the session of the task, or in its thread in the Inbox:

- talk about it in the session, and decide. Your words go to the agent of the task, and the talk
  starts from them;
- `/lem park <task>`: the worktree, the branch and the files stay;
- `/lem drop <task>`: the worktree goes, and the files and the commits of the branch stay.

`/lem resume <task>` opens the talk again after a park or a drop. After
[`state.keep_days`](settings.md#state), Lem cannot resume a dropped task: type `/lem` and its
request to start a new task.

## What waits for you

Type `/lem` for the board and one list. Each task that waits for you is one entry, with its
things under it. A card is a question page that the session of a task shows.

The most urgent thing comes first: breakers and stopped sessions, then questions and other waits,
then plans to read, then merges. In a group, the oldest wait comes first.

A task is on the list only while it waits for you: not while its session works on your answer.
A careful change that the merge agent merged is not on the list. It is in **Done**, and its
Overview shows the review of the merge agent.

What the [night and the retro](night.md) propose is not on the list. Each
proposal that passes a reviewer agent waits in the board's [**Backlog**](board.md#the-reviewers-items).

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*
