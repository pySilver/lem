# The night and the retro

Type `/lem night` to build a backlog item while you are away.
Type `/lem retro` to review recent work in this repository.

With your yes, `/lem init` adds [cronn](https://cronn.umputun.dev)
jobs for the night and the morning retro.

## The night

`/lem night` takes one item from `docs/backlog/`. Use `/lem night N` for up to N items, one at a time.
Items on the fast track come first. Lem skips [careful changes](flow.md#careful), tickets and
[the reviewer’s items](board.md#the-reviewers-items).

Each night task stays [autonomous](when-lem-needs-you.md#an-autonomous-task).
Lem answers ordinary questions and approves the criteria for you.
A circuit breaker, the review’s stop or a problem on the computer can still require your help.

Type `/lem` in the morning. Read the report and the pull requests with the `autonomous` label.
Each night pull request is **not green** because Lem approved the criteria. **You decide each merge.**

If your `AGENTS.md` asks the night for proposals, look for them after the retro.

## The retro

Lem reads the tasks since the last retro and searches their transcripts for corrections.
It also reads your messages, Plannotator notes, Inbox replies and answers on question pages.
For several repositories, use [the scan](scan.md).

The retro changes no file that Git tracks. It proposes changes such as a lesson, ruling or topic.
If Lem cannot read a channel, it reports the problem as a proposal.

- In [your Inbox](phone.md#answer-from-the-inbox), open the attachment for each proposal and the reviewer’s verdict.
  For a proposal that passed, you see its backlog item. For a refuted proposal, you see the reason and no item.
  For the standard track, the retro counts decisions the agents made outside the plan.
  With no new proposal, you get only the count.
- Add a note to a proposal while at least one item in the attachment stays open.
  For a proposal that passed, look under **The owner’s notes** on its item.
  A note on a refuted proposal stays with that proposal. The next retro reads both kinds of notes.
  If the reviewer refuted every proposal in the file, Lem reads no notes on it.
  A note starts no task and drops no item.
- Open [**Backlog**](board.md#the-reviewers-items) to start or drop a reviewer’s item.
  To drop one, run `lem proposals drop <item>`. Later reviews skip that proposal.
  While a task builds an item, you cannot drop it. A merge removes it.
  If you drop the task, the item becomes **undecided** again.

## The correction queue

Turn this on to find corrections you gave more than once.
`/lem init` asks once per computer. Your choice applies to every repository on it.
With the queue off, the retro still reads your words on this computer.

**With the queue on**, Jev gets each message you type and the agent’s message before it.
Commands that start with `/` and messages Lem identifies as automatic stay local.
In Claude Code, Lem also sends a message if it cannot tell who wrote it.
In Codex, Lem sends only messages you type in the session’s terminal.

Set `JEV_API_KEY` in the environment. The default provider is [OpenRouter](https://openrouter.ai).
Use `JEV_API_URL` for another provider.

To turn the queue off, run `lem settings set corrections.collect no --machine`.
To turn it on, run `lem settings set corrections.collect yes --machine`.

## If the night starts nothing

Read the report. Lem starts no task if two or more night pull requests await your merge.
It also skips a night if another task builds or this Mac [waits for the plan limit](board.md#the-plan-limit).
A task that waits for you or its merge does not stop a night.
A stopped build session blocks each night until you [check the task](when-lem-needs-you.md#other-waits).
