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

## The review

After the retro, check the repository’s thread in [your Inbox](phone.md#answer-from-the-inbox).
It covers the night and the retro. [The scan](scan.md#the-review-of-the-scan) has its own thread.

A refuted proposal has a reason and no item. Each proposal that passes becomes an open **finding**.
The reviewer checks the code and closes findings for problems that no longer occur.

Open the attached page for up to five findings with the highest harm. The others wait.
Each question gives the reviewer’s score from 1 to 5 and the reason. Send one choice per question.

- **Keep** puts one item on [**Backlog**](board.md#the-reviewers-items). You start the task yourself.
- **Drop** records your decision. Lem rules out the same change in later reviews.
- A skip, a text answer or no reply leaves the finding open without an item.

To comment, add a note to your choice. **Keep** puts it on the item. **Drop** saves it as your reason.
A note on the attachment never reaches the item.

When the chosen findings change, a new review replaces the old one in the same thread.
Otherwise, Lem sends no new questions. With no open findings, Lem withdraws the questions.
Lem takes each answer once, even one you sent before a replacement. Answers to closed findings have no effect.

Lem attaches the records of runs you did not see in earlier messages.
They list proposals, verdicts, harm scores and review status. A run with no proposals gets one line.
Each retro counts decisions outside the plan for each task on the standard track.
`reports gone` means Lem removed the reports. `no build` means the task had none.
If the questions stay the same, you get the count alone.

While a kept item is on the Backlog, the reviewer refutes the same change. To drop the item, run `lem proposals drop <item>`. Later reviews skip that proposal.
While a task builds it, you cannot drop the item. If you drop the task, the item becomes **undecided** again.
A merge removes the item. If the problem returns, the question names the earlier work.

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

## If a step stops

If the Inbox missed a message, the next retro retries it first. Lem skips questions you already decided.
Check `~/.config/lem/serve.log` for answers the board rejected and why.

Read the night report. Lem starts no task if two or more night pull requests await your merge.
It also skips a night if another task builds or this Mac [waits for the plan limit](board.md#the-plan-limit).
A task that waits for you or its merge does not stop a night.
A stopped build session blocks each night until you [check the task](when-lem-needs-you.md#other-waits).
