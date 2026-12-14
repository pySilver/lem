# The night and the retro

## The night

`/lem night` takes one item of `docs/backlog/`, the smallest. `/lem night N` takes N items, the
smallest first. It builds each item without you, one after another, to its pull request. Lem
approves the criteria for you, so each of these pull requests is not green. A night opens nothing
while two or more pull requests of earlier nights wait for your merge. A night also opens nothing
while another task builds, and its report names that task. While a session on your Mac
[waits for the plan limit](board.md#the-plan-limit), a night opens no session, and its report
names the wait. A task that waits for you or for its
merge does not stop a night. A task whose session stopped still builds, so it stops each night
until you look at it ([Three points](when-lem-needs-you.md#three-points)). A night leaves out an
item that can affect what must never go wrong. A night task is an
[autonomous task](when-lem-needs-you.md#an-autonomous-task), and no word of yours changes that.
Lem decides the task's ordinary questions. The circuit breaker, the review's stop or a block of
the computer can still wait for you. Its pull request has the GitHub label `autonomous`. The
line "Autonomous: it ran without the owner from its start; the merge is the owner's." comes
first in it. The merge waits for you.

## The retro

`/lem retro` reads the tasks since the last retro and the transcripts of their sessions. It also
reads your words from each channel: your messages, your notes in Plannotator, your replies in the
Inbox and your answers on question pages. In the transcripts, it only searches for some words, such
as the words of a correction. For each task of the [standard track](flow.md#the-standard-track),
it counts the decisions that the agents of the build took and the plan did not. It reads these
decisions in the reports of the agents. It changes no file that git tracks. It writes each thing
that it finds as a **proposal**: a change that it suggests, such as a lesson, a ruling or a topic.
A thing that came back in two tasks or in two channels is one proposal. When the retro cannot read
a channel, that channel is a proposal too, so its message to your Inbox tells you. When your
`AGENTS.md` asks for it, a night also writes proposals.

After each retro, a reviewer agent reads the new proposals. A refuted proposal gets no item, and
its reason stays with the proposal. A proposal that passes becomes an open **finding** of the
[review](#the-review). It gets an item only when you keep it there. These items wait in the
board's [**Backlog**](board.md#the-reviewers-items). Git holds `docs/backlog/`, and ignores
`.lem/state/backlog/`, the folder of these items. The reviewer gives each finding a harm from 1 to
5 and one line of why. It also reads each open finding again on the code, and closes a finding
that the code fixed.

- The **Backlog** key and the totals of each folder leave out the items with `worth: no`. The
  **Decided against** chip counts them.
- While a task builds an item, the item shows the task's name, and leaves the backlog when the
  task merges. When you drop the task, the item is "undecided" again.
- To drop a reviewer's item, tell a session, or run `lem proposals drop <item>`, which the item's
  button **Copy drop command** copies on the board. The item goes at once, and no later reviewer passes that proposal again. While a
  task builds the item, Lem refuses the drop and names the task.

## The review

Each repository has one review, in one thread of [your Inbox](phone.md#answer-from-the-inbox).
After the reviewer agent, the retro sends one message to this thread, or none. A review asks Keep or Drop on
the open findings of the night and the retro with the highest harm, 5 or fewer. The other open
findings wait, and the review does not ask them. The findings of [the scan](scan.md) are not in
this review: they are in [the review of the scan](scan.md#the-review-of-the-scan).

- When the findings to ask change, a new review goes, and it replaces the old review in the same
  thread. It attaches a page that explains its findings, by their names.
- When the findings to ask do not change, no new review goes.
- When no finding is open, Lem withdraws the questions of the review.
- When the Inbox did not take a message, the next retro sends it again first. But when that
  review asks a finding that you decided since then, Lem does not send it, and the retro chooses
  the findings again.

Your answer to a question decides its finding:

- **Keep**: Lem writes one item for the finding on the board's
  [**Backlog**](board.md#the-reviewers-items), and starts no task. Start a task from the item
  when you choose.
- **Drop**: Lem writes your no in the record of that day. No review asks the finding again. When
  a later run finds the same change, the reviewer refutes it.
- No answer writes nothing. The finding stays open, and the Backlog gets no item.
- An answer with your own words, or a skipped question, also writes nothing. A review asks that
  finding again only when the findings to ask change.

The board server reads your answers at each look at your Inbox. The retro also reads them before
it chooses the findings to ask, and after it sends a message. Lem takes each answer one time. An
answer that you sent before a new review replaced the old review counts for the finding of its
question. An answer on a finding that is not open any more changes nothing, for example a
finding that the code fixed. The log of the board server names each answer that Lem did not take,
and why.

While the item of a finding that you kept is on the Backlog, the reviewer refutes the same
change. When the task of the item merges, the item goes. Then a later run can find the same change
again as a new finding. Its question says that it came back after that work merged.

A message also attaches the record of each run that no message gave yet. This file is for agents:
each proposal with its verdict, and for a finding its harm and its state in the review. A run that
proposed nothing has a line in it. The message also gives the count of each retro run that no
message gave yet, in one line:

> builder decisions the plan did not take: 23 in 9 tasks (gift-note-in-export 3, ...)

A task whose reports Lem removed shows "reports gone" in place of its number, and a task with no
reports shows "no build". When the findings to ask do not change, the count goes alone, with no
question.

You keep or drop a finding on its question in the review, not on the file. A note on the lines of
the file does not go to an item. Write your note with your answer to the question. The item of a
Keep shows that note, and a Drop keeps it as the reason of your no.

## The correction queue

With this optional queue, a retro finds a correction that you gave more than one time. A hook sends
each message that you type, with the agent's message before it, to the Jev decision model. Commands
that start with `/` stay local. A message that you did not type also stays local, such as a
scheduled prompt or the first message of Lem to a task. In Claude Code, when Lem cannot tell who
wrote a message, it sends it, and writes one line in its log. In Codex, Lem sends only a message
that you typed in the terminal of the session. Without the queue, the retro still reads your words
on this computer.

The queue is on or off for your computer, in every repository on it. `/lem init` asks you one time
for each computer. When the queue is on, it needs `JEV_API_KEY` in the environment. The default
provider is [OpenRouter](https://openrouter.ai); `JEV_API_URL` names another.

Run one command to set `collect` in `[corrections]` of `~/.config/lem/machine.toml`.
The other lines stay. A repository file cannot control the queue.

```bash
lem settings set corrections.collect no --machine
lem settings set corrections.collect yes --machine
```

## When they run

Both run when you type them. [cronn](https://cronn.umputun.dev) can also start them on a schedule:
the night at night, and the retro each morning. `/lem init` adds such a job only on your yes.

A retro reads one repository. [The scan](scan.md) reads the task sessions of all the
repositories on this computer, and runs only when you start it.
