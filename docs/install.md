# Install

## What you need

Lem lands each task through a pull request on GitHub, so the `origin` remote of your repository
must be on GitHub. Lem assumes auto mode in Claude Code and Codex. A permission prompt stops an
agent.

Homebrew installs the programs. `lem doctor` gives these two lines with only the programs that are
absent. It names `google-chrome` only when it finds no browser.

```bash
brew install git gh
brew install --cask umputun/apps/revmux umputun/apps/agterm google-chrome codex claude-code
```

The skills and hooks come from recipes. `/lem init` installs the required recipes that are absent
when you type `install`.

### Required

- [agterm](https://agterm.com) for task sessions and pages.
- [agterm skill](https://agterm.com) from the agterm Help menu.
- [Claude Code](https://code.claude.com/docs) for the agents. Use release 2.1.98 or newer. With
  an older release, `lem doctor` fails and Lem opens no task session. To update it, run
  `brew upgrade --cask claude-code`, or `claude update` for the native install. When the seat of
  each job names Codex, Lem needs Claude Code only for the optional brainstorm
  ([Codex as the agent of a task](codex.md)).
- [git](https://git-scm.com) for branches and worktrees.
- [GitHub CLI](https://cli.github.com) 2.99.0 or newer for pull requests and issues. Sign in with
  `gh auth login`. Lem uses `gh pr comment --attach` to put the picture of the explainer page on
  each pull request.
- [revmux](https://github.com/umputun/revmux) for review rounds.
  Release 0.5.0 or newer is necessary. It is the first release that shows its progress bar on the
  row of the task in the sidebar of agterm while a round runs. `lem doctor` fails for an older
  release and names the command that updates it.
- [revmux skill](https://github.com/umputun/revmux#agent-skills) for agents that run reviews.
- [mailbox-chat](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup) for agent messages and session wake-ups.
- [mailbox-chat skill](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup) from the same recipe.
- [backlog skill](https://github.com/umputun/agterm/tree/master/cookbook/backlog-picker) to add and open backlog items.
- [Plannotator](https://plannotator.ai) 0.29.27 or newer to show plans, code reviews and the
  thread of a task over its session.
- [Plannotator Inbox](https://plannotator.ai/inbox/) for [what waits for you, on your phone](phone.md#answer-from-the-inbox).
- [plannotator@plannotator plugin](https://plannotator.ai/inbox/) of Claude Code, to bring your
  reply in the Inbox back into the session of a task. Lem needs it only when the session of a task
  runs on Claude Code, the default of [`seats.session`](settings.md#seats).
- [plannotator-visual-explainer skill](https://github.com/backnotprop/plannotator/tree/main/apps/skills/extra/plannotator-visual-explainer)
  for the explainer pages of the criteria, a changed criterion, a breaker and each pull request.
  Without it, a task stops before each page that needs it.
- [A browser](https://www.google.com/chrome/) for the picture of each pull request's explainer:
  Google Chrome or Chromium in `/Applications`, or Playwright's Chromium in
  `~/Library/Caches/ms-playwright`. `lem doctor` names the browser that it finds. Without one, a
  task stops before its pull request.

The line below installs the skill into `~/.agents/skills` and links it into `~/.claude/skills`,
where Claude Code reads it.

```bash
npx skills add backnotprop/plannotator/apps/skills/extra --global --agent claude-code --skill plannotator-visual-explainer --yes
```

Install Plannotator, then open the Inbox one time to turn it on. `plannotator update` installs a
newer release.

```bash
curl -fsSL https://plannotator.ai/install.sh | bash
plannotator inbox
```

Plannotator sends an anonymous daily ping and daily usage totals from your computer.
`DO_NOT_TRACK=1` stops the usage totals, and `NO_ANON_PING=1` stops both.
[Plannotator's privacy policy](https://plannotator.ai/privacy) tells where to set them.

If `claude plugin list` does not show the plugin `plannotator@plannotator`, add the marketplace
`backnotprop/plannotator` and install the plugin from it. When the session of a task runs on
Claude Code, `lem doctor` fails while the plugin is not installed or is off. Do these steps before
you start the task sessions. When `seats.session` names Codex, `lem doctor` does not look for the
plugin. It fails while Codex does not have the tools of the Inbox
([Set up Codex](#set-up-codex), step 7).

While the Inbox does not run, a task cannot ask you a question of the Inbox. A line or the
criteria of a talk, at the Mac, need no Inbox. A page of questions of a talk needs it: the page is
the task's thread, which shows over the session
([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). agterm loads the thread only
from `localhost`, a `.local` host or an IP address. When your Plannotator config sets `urlHost`,
`lem doctor` warns: remove `urlHost`, then run `plannotator inbox restart`.

#### The Claude Code mailbox hook

The mailbox chat wakes an agent on Claude Code through its hook in your Claude Code user settings,
`~/.claude/settings.json`. With Lem's default settings, the session of a task, the planner and the
reviewer run on Claude Code, and each of them needs this hook. Lem does not change this file: you
add the hook to it yourself, with the steps of the
[mailbox-chat recipe](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup).

Lem needs this hook on the `StopFailure` event too. A turn that ends on an error, such as the
usage limit of your Claude plan, runs only the `StopFailure` hooks. Without this entry, a session
that [waits for the plan limit](board.md#the-plan-limit) does not wake. Add this entry under
`hooks`:

```json
{
  "StopFailure": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "mailbox-chat.py claude-hook",
          "timeout": 2000000,
          "asyncRewake": true,
          "rewakeSummary": "chat received"
        }
      ]
    }
  ]
}
```

`lem doctor` checks the hook on four events: `SessionStart`, `Stop`, `StopFailure` and
`UserPromptSubmit`. For each event that has no hook, it gives the block to add. When the session of
a task runs on Claude Code, the hook is required: its row is `mailbox-chat`, and `lem doctor` fails
until the hook is there.

When [`seats.session`](settings.md#seats) names Codex, a planner or a reviewer on Claude Code
gives the row `Claude Code mailbox hook`. This row is required too. It is only recommended when
each planner or reviewer on Claude Code has a fallback on another agent, and the program of that
agent is on your `PATH`. A fallback on Claude Code does not count, and Lem's default fallback is on
Claude Code. When the session, the planner and the reviewer all run on Codex, `lem doctor` does
not check the hook.

### Recommended

- [Codex](https://github.com/openai/codex) for a second model family. It reviews the larger
  changes and answers as a second expert. It can also [run a task](codex.md).
- [Plannotator Inbox on the tailnet](https://plannotator.ai/inbox/), so that
  [your phone opens the Inbox](phone.md#answer-from-the-inbox).
- [plannotator-tui](https://github.com/umputun/agterm/tree/master/cookbook/annotate-in-plannotator-tui) to mark up pane text.

### Optional

- [cronn](https://cronn.umputun.dev) to start the night and the retro on a schedule. `/lem init`
  asks if you want them. Only then does it check cronn. [The scan](scan.md#when-it-runs) gives
  the lines of its own job.
- [`JEV_API_KEY`](settings.md#jev) for Jev. The [correction queue](night.md#the-correction-queue) needs this key when it is on.

[Update and remove](update.md#remove) gives the steps to remove Lem and its `.lem/` folder.

## Install

Lem has two parts: the app, with the command `lem`, and the plugin for Claude Code or for Codex.
Install the app once.

```bash
brew install pySilver/tap/lem
```

Install the plugin for Claude Code from the root of your repository.
[Set up Codex](#set-up-codex) gives the plugin for Codex.

```bash
claude plugin marketplace add pySilver/lem --scope project
claude plugin install lem@lem --scope project
```

`/lem init` commits `.claude/settings.json` only if git does not track it and it has only the two
Lem entries. They are `extraKnownMarketplaces` for `lem` and `enabledPlugins` for `lem@lem`.
Commit any other `.claude/settings.json` yourself. Each person installs Lem in their own clone
unless they already have it for every repository.

The first time a session reads a file of Lem, Claude Code asks for permission to read outside the
working directories. Answer it one time, or put the rule that `lem doctor` gives, such as
`Read(//opt/homebrew/Cellar/lem/**)`, under `permissions`, `allow` in `~/.claude/settings.json`.

## Set up the repository

1. Start Claude Code in agterm, at the root of the repository. When each seat names Codex, start
   Codex there.
2. Type `/lem init`, or `$lem init` in Codex.
3. If a required recipe is absent, Lem names each recipe and the files that it writes. Type
   `install` to install them. Lem changes no recipe that you have.
4. Answer three questions: the product and its users, who a change affects, and what must never go
   wrong.
5. Read the page of assumptions, for example who merges. Type `change land owner` to correct one.
6. Type `land`. Lem puts its settings on your base branch through a pull request on GitHub.
7. Type `/lem` and your first request, or `$lem` and your first request in Codex.

Lem pushes each task and opens its pull request on GitHub with no question. Your `land` approves
this.

A task's worktree has no `.env` file or test database. Put the commands that make them in
[`checks.setup`](settings.md#checks). Lem runs them again each time it brings new commits of the
base into the worktree. Each command must be safe to run again.

## Set up Codex

Do these steps only for a job that runs on Codex
([Codex as the agent of a task](codex.md)). `lem doctor` gives each step that is not done, with
its line. Lem changes no file of your Codex settings.

1. Install the `codex` program: `brew install --cask codex`.
2. For a Codex session, planner, builder, tester or writer, let Codex run `lem`:

    ```bash
    mkdir -p ~/.codex/rules && printf '%s\n' 'prefix_rule(pattern=["lem"], decision="allow")' >> ~/.codex/rules/default.rules
    ```

3. For a Codex session or planner, install Lem's plugin for Codex. `VERSION` is the release that
   `lem version` gives:

    ```bash
    codex plugin marketplace add pySilver/lem --ref vVERSION
    codex plugin add lem@lem
    ```

4. Open `/hooks` in Codex, and trust Lem's three hooks: `SessionStart`, `UserPromptSubmit` and
   `PreToolUse`. When `/plugins` shows Lem as off, turn it on there. Lem opens no Codex task
   session while its `SessionStart` or `PreToolUse` hook is off or not trusted.
5. For a Codex session, planner or reviewer, set up the Codex side of the
   [mailbox-chat recipe](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup):
   its `SessionStart` hook, trusted in `/hooks`, its rule that sends a reply, and the
   `on message` hook of agterm.
6. For a Codex session, install the revmux, backlog, mailbox-chat and
   plannotator-visual-explainer skills. The first line installs the plugin of revmux for Codex.
   The other lines put each skill in `~/.agents/skills`, where Codex reads it:

    ```bash
    codex plugin marketplace add umputun/revmux && codex plugin add revmux@revmux
    mkdir -p ~/.agents/skills/backlog && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/backlog-picker/SKILL.md -o ~/.agents/skills/backlog/SKILL.md
    mkdir -p ~/.agents/skills/mailbox-chat && curl -fsSL https://raw.githubusercontent.com/umputun/agterm/master/cookbook/two-agent-mailbox-chat/SKILL-codex.md -o ~/.agents/skills/mailbox-chat/SKILL.md
    npx skills add backnotprop/plannotator/apps/skills/extra --global --agent codex --skill plannotator-visual-explainer --yes
    ```

7. For a Codex session, connect the Plannotator Inbox to Codex, then start a new Codex session.
   While the Inbox runs and Codex does not have its tools, `lem doctor` gives this line with the
   full path of `plannotator`:

    ```bash
    codex mcp add plannotator-inbox -- plannotator inbox mcp
    ```
