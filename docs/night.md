# The night and the retro

Type `/lem night` to build a backlog item while you are away.
Type `/lem retro` to review recent work in this repository.

If you agree, `/lem init` adds [cronn](https://cronn.umputun.dev) jobs for the night and the morning retro.

## The night

`/lem night` takes one item from `docs/backlog/`. Use `/lem night N` for up to N items, one at a time.
Fast track items come first. Lem skips [careful changes](flow.md#careful), tickets and **Decided against**.
Lem also skips each item that your **Keep** added in [the review](#the-review).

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

For a rejected proposal, you see a reason and no item. Each accepted proposal becomes an open **finding**.
The reviewer checks the code and closes findings for problems that no longer occur.

Review up to five of the most harmful findings on the attached page. The others wait.
Each question gives the reviewer’s score from 1 to 5 and the reason. Send one choice per question.

- **Keep** adds a file to `docs/backlog/` in the main checkout. Look under [**Later**](board.md#backlog).
- **Drop** records your decision. Lem skips that change in later reviews.
- A skip, a text reply or no answer leaves the finding open without an item.

To comment, add a note to your choice. **Keep** puts it on the item. **Drop** saves it as your reason.
A note on the attachment never reaches the item.

A scheduled retro that sends you a review keeps its session open. Answer in the review’s thread.
That session saves your choices and tells you in the thread what it saved. Then it does what your reply asks.
If your reply asks for a task, the task starts in a new session.
The session stays open until you close it, or until the next retro if your job script closes the session of its last run.
If you close the session first, the next retro takes your answer.
A scheduled retro that sends no review closes its session at its end.

When the chosen findings change, a new review replaces the old one in the same thread.
Otherwise, Lem sends no new questions. With no open findings, Lem withdraws the questions.
Lem takes each answer once, even one you sent before a replacement. Answers to closed findings have no effect.

Lem attaches the records of runs you did not see in earlier messages.
They list proposals, verdicts, harm scores and review status. A run with no proposals gets one line.
Each retro counts decisions outside the plan for each task on the standard track.
`reports gone` means Lem removed the reports. `no build` means the task had none.
If the questions stay the same, you get the count alone.

**Keep** starts no task. You start one from the item. `/lem night` does not take it.
When the task merges, Lem removes the item from `docs/backlog/`, unless you changed the file.
Delete a changed file yourself when the work is done.

The reviewer skips the same change while the item exists.
If the problem returns, the question names the earlier item.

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
