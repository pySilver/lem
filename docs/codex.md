# Codex as the agent of a task

Use Codex for one job, such as the review, or for all the jobs of a task.
[Install the Lem app](install.md#install) first.

## How each job runs

In [Settings](settings.md#seats), a seat names the agent and model for a job.
Claude Code in agterm is the default. To work without Claude Code, set each job to Codex.
This includes the optional [brainstorm](flow.md#the-brainstorm).

Install Codex.

```bash
brew install --cask codex
```

Sign in with `codex login`. `lem doctor` shows the install and the sign-in in two rows.

For the merge agent or an expert, you need only the program and the sign-in.
For other jobs, follow the steps in the table.

| Job on Codex | What to set up |
| --- | --- |
| Task session | [Command rule](#command-rule), [plugin](#plugin), [mailbox](#mailbox), [skills and Inbox](#skills-and-inbox) |
| Planner | Command rule, plugin and mailbox |
| Builder, tester or writer | Command rule |
| Brainstorm or its fallback | Command rule |
| Reviewer | Mailbox |

## Command rule

Let Codex run Lem commands.

```bash
mkdir -p ~/.codex/rules && printf '%s\n' 'prefix_rule(pattern=["lem"], decision="allow")' >> ~/.codex/rules/default.rules
```

A builder, tester or writer runs without the plugin or its hooks.
The sandbox keeps the worker and its tests off the network.
If the worker cannot enter the test queue, the task session takes a place and runs the test in a sandbox.

## Plugin

Replace `VERSION` with the release number from `lem version`.

```bash
codex plugin marketplace add pySilver/lem --ref vVERSION
codex plugin add lem@lem
```

In Codex, open `/plugins`. Turn on Lem. Open `/hooks`.
Trust Lem’s hooks for `SessionStart`, `UserPromptSubmit` and `PreToolUse`.

## Mailbox

Follow the Codex steps in the
[mailbox-chat recipe](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup).
Trust its `SessionStart` hook in `/hooks`. Add the reply rule in Codex. Add the `on message` hook in agterm.

## Skills and Inbox

Install the revmux plugin and the skills for the task session.

```bash
codex plugin marketplace add umputun/revmux && codex plugin add revmux@revmux
mkdir -p ~/.agents/skills/backlog && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/backlog-picker/SKILL.md -o ~/.agents/skills/backlog/SKILL.md
mkdir -p ~/.agents/skills/mailbox-chat && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/two-agent-mailbox-chat/SKILL-codex.md -o ~/.agents/skills/mailbox-chat/SKILL.md
npx skills add backnotprop/plannotator/apps/skills/extra --global --agent codex --skill plannotator-visual-explainer --yes
```

[Start the Plannotator Inbox](install.md#set-up-plannotator). Connect it to Codex.

```bash
codex mcp add plannotator-inbox -- plannotator inbox mcp
```

Start a new Codex session. Check [the required tools](install.md#what-you-need).
Use `$lem init` to [set up the repository](install.md#set-up-the-repository).

## Use your own thread for a task

Lem can ask “here or new?” for a new task. To answer `here`, start Codex in agterm without its shared background server.

```bash
codex --no-daemon
```

Lem cannot use a thread of that server for the interview.
If Lem cannot use your thread, it says why in one line. Then it opens the task in a new session. Answer the interview there.

With `here`, answer the interview and approve the criteria in your thread.
Your replies in the Inbox come back to this thread.
A yes that you type in another thread or in the brainstorm’s session does not approve the criteria.
The build starts in a new session. Your thread stays open with its name.

## If a job cannot start

Run `lem doctor`. It shows you the commands for any missing steps.
If your Mac lacks Claude Code, it also shows you how to select Codex for jobs that use the default seat.
