<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/lem-night.svg">
    <img src="assets/lem.svg" alt="Lem's logo: a tall hooded figure with a red eye holds a long line over a field. Four small figures and the word Lem hang from it. A small glow goes from the tall figure's hands down to the four small figures and lights their red eyes." width="720">
  </picture>
</p>

# Lem

Type a request in plain words, and get a pull request that says green or not green.

For a developer who works alone, and for a team on Linear or GitHub Issues.

Each task gets its own terminal session and its own Git worktree. Agents plan, build, test and
review the change. With `/lem new <request> --auto`, a task runs without you up to its pull
request. Lem then makes each decision from the settings and notes of your project, and the pull
request lists each decision.

A fresh merge agent reviews each pull request. You merge each task that ran without you. For the
other tasks, Lem merges a safe green change when your settings let it, and you merge the others.
[The merge](https://pysilver.github.io/lem/docs/merge/) tells which change is safe.

Each job of a task can run on its own agent and model, as
[Settings](https://pysilver.github.io/lem/docs/settings/#seats) tells. For example, one model family
can build the change, and a different family can do the merge review.

[Lem's board](https://pysilver.github.io/lem/docs/board/) shows the tasks that wait for you. You
can answer questions and approve a merge in
[your Inbox](https://pysilver.github.io/lem/docs/phone/#answer-from-the-inbox), also on your phone.

**The documentation is on the site: [pysilver.github.io/lem](https://pysilver.github.io/lem/).**

## Install

Lem is a plugin that works closely with [agterm](https://agterm.com) and runs in its sessions, and
it needs a repository on GitHub and the tools of [Install](https://pysilver.github.io/lem/docs/install/).

Install the app one time. Then install the plugin for Claude Code at the root of your repository:

```bash
brew install pySilver/tap/lem
claude plugin marketplace add pySilver/lem --scope project
claude plugin install lem@lem --scope project
```

For Codex, do the steps of [Set up Codex](https://pysilver.github.io/lem/docs/install/#set-up-codex)
after the first command.

Then open one of those sessions at the root of your repository, and start Claude Code or Codex in
it. Type `/lem init` in Claude Code, or `$lem init` in Codex.

## Guides

- [How a task goes](https://pysilver.github.io/lem/docs/flow/)
- [When Lem needs you](https://pysilver.github.io/lem/docs/when-lem-needs-you/)
- [The pull request](https://pysilver.github.io/lem/docs/pull-request/)
- [The board](https://pysilver.github.io/lem/docs/board/)
- [Settings](https://pysilver.github.io/lem/docs/settings/)

The source of each page is a file of [`docs/`](docs/).

## Develop Lem

[AGENTS.md](AGENTS.md) gives the rules and the steps for a person who changes Lem itself.

## License

Lem has the [MIT License](LICENSE).
