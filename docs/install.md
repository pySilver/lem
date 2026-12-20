# Install

Check what you need first. Then install the Lem app once, and set up the plugin and the repository
in agterm.

## What you need

Check this list before you install Lem. Homebrew installs most of the programs.

```bash
brew install git gh
brew install --cask umputun/apps/revmux umputun/apps/agterm google-chrome codex claude-code
```

After the install, run `lem doctor` in your repository. It checks most items below, but not the
Mac, the GitHub `origin` or auto mode in Codex. Its Homebrew commands list only the programs you
still need.

### Required

- A Mac with Apple silicon. Lem and agterm run on macOS, and Homebrew installs Lem only on
  Apple silicon.
- [agterm](https://agterm.com) and the agterm skill from its Help menu.
- [Claude Code](https://code.claude.com/docs) 2.1.98 or newer for the default setup.
  If you set all jobs to Codex, also the optional brainstorm, you do not need Claude Code.
- Auto mode in each agent that you use. A permission prompt stops an agent.
  In Claude Code, put `"defaultMode": "auto"` under `"permissions"` in `~/.claude/settings.json`.
  In Codex, put `approvals_reviewer = "auto_review"` in `~/.codex/config.toml`.
- [Git](https://git-scm.com) for branches and worktrees.
- A repository with an `origin` on GitHub.
  Each task goes to your base branch through a pull request.
  To push a repository to GitHub, run `gh repo create` at its root.
- [GitHub CLI](https://cli.github.com) 2.99.0 or newer.
  Sign in with `gh auth login`.
- [revmux](https://github.com/umputun/revmux) 0.5.0 or newer and its
  [skill](https://github.com/umputun/revmux#agent-skills) for reviews.
- [mailbox-chat and its skill](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup)
  for messages between agents.
- The [backlog skill](https://github.com/umputun/agterm/tree/master/cookbook/backlog-picker)
  for work you keep for later.
- [Plannotator](https://plannotator.ai) 0.29.27 or newer for plans and reviews.
- [Plannotator Inbox](https://plannotator.ai/inbox/) for questions and replies.
  [Set up Plannotator](#set-up-plannotator) turns it on. For task sessions in Claude Code,
  install the `plannotator@plannotator` plugin from `backnotprop/plannotator`.
  Turn on the plugin before you start a task.
- The [plannotator-visual-explainer skill](https://github.com/backnotprop/plannotator/tree/main/apps/skills/extra/plannotator-visual-explainer)
  for explainer pages.
- [Chrome](https://www.google.com/chrome/) or Chromium for the picture on each pull request.

### Recommended

- [Codex](https://github.com/openai/codex) for a second model family.
  By default, `/lem init` gives the reviewer seat to Codex, and the two expert seats to Claude and Codex.
  Sign in with `codex login`. If Codex is not signed in, Claude gets the reviewer seat and the one expert seat.
- [Plannotator Inbox on your tailnet](https://plannotator.ai/inbox/) for
  [replies from your phone](phone.md#answer-from-the-inbox).
- [plannotator-tui](https://github.com/umputun/agterm/tree/master/cookbook/annotate-in-plannotator-tui)
  to mark up text in a pane.

### Optional

- [cronn](https://cronn.umputun.dev) to schedule [the night and the retro](night.md).
- [`JEV_API_KEY`](settings.md#jev) for Jev. If you turn on the
  [correction queue](night.md#the-correction-queue), it needs this key.

## Install

Use Homebrew for the app.

```bash
brew install pySilver/tap/lem
```

For Codex, go to [Set up Codex](#set-up-codex).
For Claude Code, run these commands at the root of your repository.

```bash
claude plugin marketplace add pySilver/lem --scope project
claude plugin install lem@lem --scope project
```

Install the plugin in your own clone unless you already have it for all repositories.
`/lem init` commits `.claude/settings.json` only if Git does not track it and it contains only
Lem’s two entries. Otherwise, commit your changes to that file yourself.

## Set up Codex

Follow [the Codex steps](codex.md) for each job that runs on Codex.
Then continue with [Set up Plannotator](#set-up-plannotator).

## Set up Plannotator

Install Plannotator. Open the Inbox once to turn it on.

```bash
curl -fsSL https://plannotator.ai/install.sh | bash
plannotator inbox
```

For Claude Code, install the skill that makes the explainer pages.

```bash
npx skills add backnotprop/plannotator/apps/skills/extra --global --agent claude-code --skill plannotator-visual-explainer --yes
```

[Plannotator’s privacy policy](https://plannotator.ai/privacy) explains how to turn off usage reports.

## The Claude Code mailbox hook

If your session, planner or reviewer uses Claude Code, check the mailbox hook.
Follow the [mailbox-chat recipe](https://github.com/umputun/agterm/tree/master/cookbook/two-agent-mailbox-chat#setup)
for Claude Code. Run `lem doctor`. It shows you which block to add for each event without the hook.
Add those blocks under `hooks` in `~/.claude/settings.json`. Include `StopFailure` so a session
can wake after a [plan limit](board.md#the-plan-limit).

## Set up the repository

1. Start Claude Code or Codex in agterm at the root of the repository.
2. Type `/lem init` in Claude Code or `$lem init` in Codex.
3. If Lem lists missing recipes, check the files it will write. Type `install` to add the recipes.
4. Tell Lem about the product, its users, who a change affects and what must never go wrong.
5. Check Lem’s assumptions. To reserve every merge for yourself, type `change land owner`.
6. Type `land` to put the settings on your base branch through a pull request.
   This also lets Lem push each task and open its pull request without another question.
7. Type `/lem` or `$lem` and [your first request](index.md#how-a-task-goes).

If your tests need a database or a local `.env` file, put the setup commands in
[`checks.setup`](settings.md#checks). They must be safe to run again in the task’s worktree.

## If setup stops

- **Claude Code asks to read Lem’s files.** You can approve the request.
  You can also add the rule from `lem doctor` to `permissions.allow` in `~/.claude/settings.json`.
- **The Inbox thread does not open over the session.** Check `lem doctor` for a warning about
  `urlHost`. If it warns, remove `urlHost` from the Plannotator settings. Run `plannotator inbox restart`.
- **Plannotator is too old.** Run `plannotator update`.
- **`lem doctor` shows `"signed_in": false` in the row `codex login`.** Run `codex login`.
- **`lem doctor` shows `"signed_in": false` in the row `Claude login of Lem's roles`.**
  Claude Code is not signed in. Run `claude`, then type `/login`.
- **`lem doctor` shows `"signed_in": false` in a row named `Claude login of the ...`.**
  Claude Code has a login when you start it directly.
  The role has no login with the options that Lem starts it with.
  Lem's options can leave out a settings file, for example of an `apiKeyHelper` or a `claude` wrapper.
  Then put the login settings in the Claude Code managed settings.
  Or make your `claude` wrapper merge the `--settings` value of Lem into its own settings.
