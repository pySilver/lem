# When Lem needs you

## Three points

A task usually needs you at three points:

1. **The shape**, on the standard track: an interview if needed, and your yes to the acceptance
   criteria when [the task needs it](flow.md#the-standard-track).
2. **A circuit breaker**: a task stops, and leaves a document for you.
3. **A pull request that the merge agent calls you for**: you read its review, and merge.

You answer the first two in the session of the task, or in its thread in
[your Inbox](away.md#answer-from-the-inbox). The [board](board.md#where-you-answer) shows where.
The build asks you nothing. A task can also need you at other times:

- On the fast track, the one criterion of a ticket that another person wrote waits for your yes.
- A plan of `/lem plan` waits for your read.
- When the session of a task does no work for 55 minutes, the board server opens a fresh session
  one time. When that session also stops, or the server cannot read its work, the task waits for
  you as "stopped". A click on its row on the board starts a fresh agent, and goes to it.
- A task is blocked when a tool or the computer fails, or when it comes from an
  [older release](update.md#a-task-of-an-older-release).
- A request waits for a task whose result it needs, or that you put before it. When that task is
  dropped, the request waits for you: type `start <task> now` or `/lem drop <task>`.
- GitHub or Lem refuses a merge.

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

1. The question waited 30 minutes.
2. You sent no message in the same 30 minutes.

Lem counts a prompt that you type in a Claude Code session on this computer. It also counts a
reply in the Inbox that comes into such a session. `while_active = true` lets Lem take the option
also while you write in other sessions. Use it to test the rule.

The row of the question, `lem waiting` and the Inbox say the rule before it applies:

> With no answer, Lem takes the recommended option after 30 minutes with no message from the
> owner.

Lem never takes the option of these questions:

- A question whose next step destroys something while the task builds. Such a step deletes
  data, changes shared history or production, spends money, or sends a message to a person. Its
  row says that only you answer it. What a merge causes later is not such a step.
- The interview, your yes to the criteria, a breaker and a plan.

When Lem takes an option:

1. The session of the task says what Lem took, and the task goes on.
2. The question in the Inbox closes with one line: what Lem took, and when.
3. The session writes `event-N.md` in the folder of the task (`lem task dir <task>`). It says
   what was asked, what Lem took and what the task built on it. It gives the cost to change to
   each other option now.
4. The pull request is not green, so you merge it. Its text holds the document. The merge
   question in the Inbox holds it too, with the whole review of the merge agent.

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

The task takes the pick at once. A pick past the personas makes the pull request not green.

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

What the [night and the retro](away.md#the-night-and-the-retro) propose is not on the list. Each
proposal that passes a reviewer agent waits in the board's [**Backlog**](board.md#the-reviewers-items).

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*
