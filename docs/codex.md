# Codex as the agent of a task

Claude Code in agterm is the default. Each job of a task can also run on Codex: the session of the
task, the planner, the builder, the tester and the writer, as well as the reviewer, the merge agent
and the experts. [`[seats]`](settings.md#seats) tells how to name a seat. When the seat of each
of these jobs names Codex, Lem runs on a computer with no Claude Code. Only the optional
[brainstorm](flow.md#the-brainstorm) needs Claude Code. Lem does not change to Codex by itself: on a
computer with no Claude Code and no seat named, `lem doctor` gives the lines that name a Codex seat
for each job. [Set up Codex](install.md#set-up-codex) gives the steps that install Codex for a
job, and [Install](install.md) gives the other tools of a task.

## How each job runs

Lem sends its messages to a Codex session through the mailbox recipe, and types nothing into the
box where you type. A Codex builder, tester or writer starts with `codex exec`, with no plugin and
no hooks, so it needs only steps 1 and 2 of [Set up Codex](install.md#set-up-codex). It writes
only in the worktree of its task, in the git folders of that worktree, in the folder of the
task and in its own temporary folder. Its sandbox has no network. A test command that it runs
as `lem fence -- COMMAND` or `lem serial -- COMMAND` gets the network.
