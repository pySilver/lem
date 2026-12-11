# Codex as the agent of a task

Claude Code in agterm is the default. Each job of a task can also run on Codex: the session of the
task, the planner, the builder, the tester and the writer, as well as the reviewer, the merge agent
and the experts. [`[seats]`](settings.md#seats) tells how to name a seat. When each seat names
Codex, Lem runs on a computer with no Claude Code. Lem does not change to Codex by itself: on a
computer with no Claude Code and no seat named, `lem doctor` gives the lines that name a Codex seat
for each job. [Install](install.md) gives the other tools of a task.

## Set up Codex

`lem doctor` shows each part that a Codex seat needs and that is absent, with the line that adds
it. Lem changes no file of your Codex settings. Each step below is yours.

1. Install the `codex` program, for each Codex seat: `brew install --cask codex`.
2. Let Codex run `lem`, for a Codex session, planner, builder, tester or writer. This line adds
   the rule:

    ```bash
    mkdir -p ~/.codex/rules && printf '%s\n' 'prefix_rule(pattern=["lem"], decision="allow")' >> ~/.codex/rules/default.rules
    ```

3. Install Lem's plugin for Codex, for a Codex session or planner. `VERSION` is the release that
   `lem version` gives:

    ```bash
    codex plugin marketplace add pySilver/lem --ref vVERSION
    codex plugin add lem@lem
    ```

4. Open `/hooks` in Codex, and trust Lem's three hooks: `SessionStart`, `UserPromptSubmit` and
   `PreToolUse`. Codex runs no hook of a plugin before you trust it. When `/plugins` shows Lem as
   off, turn it on there.
5. Set up the Codex side of the
   [mailbox-chat recipe](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup),
   for a Codex session, planner or reviewer: its `SessionStart` hook in Codex, trusted in
   `/hooks`, its rule that sends a reply, and the `on message` hook of agterm. `lem doctor` gives
   the line of each part, with the path of `mailbox-chat.py` on your computer.
6. Install the skills of a Codex session: the revmux skill, the backlog skill, the mailbox-chat
   skill and the plannotator-visual-explainer skill. The first line installs the plugin of revmux
   for Codex. The other lines put each skill in `~/.agents/skills`, where Codex reads it.
   `lem doctor` gives only the lines of the skills that are absent:

    ```bash
    codex plugin marketplace add umputun/revmux && codex plugin add revmux@revmux
    mkdir -p ~/.agents/skills/backlog && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/backlog-picker/SKILL.md -o ~/.agents/skills/backlog/SKILL.md
    mkdir -p ~/.agents/skills/mailbox-chat && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/two-agent-mailbox-chat/SKILL-codex.md -o ~/.agents/skills/mailbox-chat/SKILL.md
    npx skills add backnotprop/plannotator/apps/skills/extra --global --agent codex --skill plannotator-visual-explainer --yes
    ```

## How each job runs

Lem sends its messages to a Codex session through the mailbox recipe, and types nothing into the
box where you type. A Codex builder, tester or writer starts with `codex exec`, with no plugin and
no hooks, so it needs only steps 1 and 2. It writes only in the worktree of its task, in the git
folders of that worktree and in the folder of the task.
