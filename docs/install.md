# Install

## What you need

Lem lands each task through a pull request on GitHub, so the `origin` remote of your repository
must be on GitHub. Lem assumes auto mode in Claude Code and Codex. A permission prompt stops an
agent.

Homebrew installs the programs. On a computer that has none of them, `lem doctor` gives these two
lines. It names only the programs that are absent. Any one browser of the list below serves:
`google-chrome` is in the line only when `lem doctor` finds no browser.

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
  `brew upgrade --cask claude-code`, or `claude update` for the native install.
- [git](https://git-scm.com) for branches and worktrees.
- [GitHub CLI](https://cli.github.com) 2.99.0 or newer for pull requests and issues. Install `gh`
  and sign in with `gh auth login`. Release 2.99.0 is the first with `gh pr comment --attach`, which
  puts the picture of the explainer page on each pull request. Lem's tests used 2.101.0 on
  2026-12-07.
- [revmux](https://github.com/umputun/revmux) for review rounds.
  Release 0.5.0 or newer is necessary. It is the first release that shows its progress bar on the
  row of the task in the sidebar of agterm while a round runs. `lem doctor` fails for an older
  release and names the command that updates it.
- [revmux skill](https://github.com/umputun/revmux#agent-skills) for agents that run reviews.
- [mailbox-chat](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup) for agent messages and session wake-ups.
- [mailbox-chat skill](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup) from the same recipe.
- [backlog skill](https://github.com/umputun/agterm/tree/master/cookbook/backlog-picker) to add and open backlog items.
- [Plannotator](https://plannotator.ai) 0.29.27 or newer to show plans, code reviews and the
  thread of a task over its session. Lem's tests used 0.29.27 on 2026-12-11.
- [Plannotator Inbox](https://plannotator.ai/inbox/) for [what waits for you, on your phone](phone.md#answer-from-the-inbox).
- [plannotator@plannotator plugin](https://plannotator.ai/inbox/) of Claude Code, to bring your
  reply in the Inbox back into the session of a task.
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
`backnotprop/plannotator` and install the plugin from it. `lem doctor` fails while the plugin is
not installed or is off. Do these steps before you start the task sessions. A session that
started before gets your reply only when it reads the thread again, at its next start or wake-up.

While the Inbox does not run, a task cannot ask you a question of the Inbox. A line or the
criteria of a talk, at the Mac, need no Inbox. A page of questions of a talk needs it: the page is
the task's thread, which shows over the session
([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). agterm loads the thread only
from `localhost`, a `.local` host or an IP address. When your Plannotator config sets `urlHost`,
`lem doctor` warns: remove `urlHost`, then run `plannotator inbox restart`.

#### The StopFailure hook

The mailbox chat wakes a task session through its hook in your Claude Code user settings,
`~/.claude/settings.json`. Lem needs this hook on the `StopFailure` event too. A turn that ends on
an error, such as the usage limit of your Claude plan, runs only the `StopFailure` hooks. Without
this entry, a session that [waits for the plan limit](board.md#the-plan-limit) does not wake.
`lem doctor` fails until the entry is there, and gives the block to add under `hooks`. Lem does
not change this file.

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

### Recommended

- [Codex](https://github.com/openai/codex) for a second model family. It reviews the larger
  changes and answers as a second expert. Codex is optional and highly recommended. It can also
  [run a task](#codex-as-the-agent-of-a-task).
- [Plannotator Inbox on the tailnet](https://plannotator.ai/inbox/), so that your phone opens the
  Inbox. With no Tailscale address, Lem still sends to the Inbox. Then `lem doctor` warns that your
  phone cannot open it, unless you set up Cloudflare Access for it.
  [The board on your phone](phone.md#answer-from-the-inbox) tells more.
- [plannotator-tui](https://github.com/umputun/agterm/tree/master/cookbook/annotate-in-plannotator-tui) to mark up pane text.

### Optional

- [cronn](https://cronn.umputun.dev) to start the night and the retro on a schedule. `/lem init`
  asks if you want them. Only then does it check cronn. [The scan](scan.md#when-it-runs) gives
  the lines of its own job.
- [`JEV_API_KEY`](settings.md#jev) for Jev. The [correction queue](#the-correction-queue) needs this key when it is on.

[Update and remove](update.md#remove) gives the steps to remove Lem and its `.lem/` folder.

## Install

Lem has two parts: the app, with the command `lem`, and the plugin for Claude Code.
Install the app once.

```bash
brew install pySilver/tap/lem
```

Install the plugin from the root of your repository.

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

1. Start Claude Code in agterm, at the root of the repository.
2. Type `/lem init`.
3. If a required recipe is absent, Lem names each recipe and the files that it writes. Type
   `install` to install them. Lem changes no recipe that you have.
4. Answer three questions: the product and its users, who a change affects, and what must never go
   wrong.
5. Read the page of assumptions, for example who merges. Type `change land owner` to correct one.
6. Type `land`. Lem puts its settings on your base branch through a pull request on GitHub.
7. Type `/lem` and your first request.

Lem pushes each task and opens its pull request on GitHub with no question. Your `land` approves
this.

A task's worktree has no `.env` file or test database. Put the commands that make them in
[`checks.setup`](settings.md#checks). Lem runs them again each time it brings new commits of the
base into the worktree. Each command must be safe to run again.

## Codex as the agent of a task

Claude Code in agterm is the default. Each job of a task can also run on Codex: the session of the
task, the planner, the builder, the tester and the writer, as well as the reviewer, the merge agent
and the experts. [`[seats]`](settings.md#seats) tells how to name a seat. When each seat names
Codex, Lem runs on a computer with no Claude Code. Lem does not change to Codex by itself: on a
computer with no Claude Code and no seat named, `lem doctor` gives the lines that name a Codex seat
for each job.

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

Lem sends its messages to a Codex session through the mailbox recipe, and types nothing into the
box where you type. A Codex builder, tester or writer starts with `codex exec`, with no plugin and
no hooks, so it needs only steps 1 and 2. It writes only in the worktree of its task, in the git
folders of that worktree and in the folder of the task.

## What Lem keeps

[The files of Lem](settings.md#other-files-of-lem) lists what Lem keeps in git, outside git and in
`~/.config/lem/`. `lem settings show` gives each setting and the file that it comes from.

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
