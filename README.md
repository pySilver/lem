<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/lem-night.svg">
    <img src="assets/lem.svg" alt="Lem's logo: a tall hooded figure with a red eye holds a long line over a field. Four small figures and the word Lem hang from it. A small glow goes from the tall figure's hands down to the four small figures and lights their red eyes." width="720">
  </picture>
</p>

# Lem

Come back to a reviewed pull request.

## The problem

A lone coding agent writes the code, tests it and calls it done. You become the only reviewer,
and every doubt waits for you.

With Lem, a second agent reviews the change.

```mermaid
flowchart LR
  subgraph lem["With Lem"]
    direction TB
    l1["Agents build and test the change"] --> l2["A fresh agent reviews it"]
    l2 -->|"a defect to fix"| l1
    l2 -->|"nothing blocks the merge"| l3["You read a reviewed pull request"]
  end
  subgraph alone["One agent alone"]
    direction TB
    a1["The agent writes the code"] --> a2["The agent tests it"]
    a2 --> a3["The agent approves its own work"]
    a3 --> a4["You are the only reviewer"]
  end
```

## How Lem helps

- **[The criteria](https://pysilver.github.io/lem/docs/when-lem-needs-you/#your-yes-to-the-criteria)**:
  after the interview, the build waits for your yes.
- **[The build](https://pysilver.github.io/lem/docs/flow/#the-standard-track)**: then one agent writes
  the code, and another writes the tests.
- **[The models](https://pysilver.github.io/lem/docs/settings/#seats)**: one model family can build,
  and another can review.
- **[The pull request](https://pysilver.github.io/lem/docs/pull-request/)**: it says green or not
  green, and lists each decision Lem made for you.
- **[The merge](https://pysilver.github.io/lem/docs/merge/)**: Lem merges a safe green change when
  your settings permit it.
- **[The board](https://pysilver.github.io/lem/docs/board/)**: it shows what waits for you. Answer in
  [the Inbox](https://pysilver.github.io/lem/docs/phone/#answer-from-the-inbox), also on your phone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/board-dark.png">
  <img src="assets/screens/board-light.png" alt="The board groups tasks by who acts next. The sidebar lists what waits for you." width="960">
</picture>

*The board shows demo data.*

## What you use it for

| You have | You type | You get |
| --- | --- | --- |
| A typo | `/lem <request>` | One builder and a reviewed pull request, after your “y”. |
| A feature | `/lem <request>` | An interview, your yes to the criteria, a reviewed pull request. |
| No time | `/lem new <request> --auto` | A pull request that lists each decision made for you. |
| A Linear ticket | `/lem new ABC-12` | A pull request. The ticket moves to `completed` when the task lands. |

For a developer who works alone, and for a team on Linear or GitHub Issues.

In Codex, type `$lem` in place of `/lem`.

## A task from start to end

This brief exchange is an illustration, not a real run.

```text
you  /lem the footer says Terms,
     not Terms and Conditions
lem  Shape footer-says-terms
     here or in a new session?
     (here/new)
you  here
lem  Fast track. Go?
     (y / n / careful)
you  y
lem  The pull request is green.
     Lem merged it.
```

**The documentation is on the site: [pysilver.github.io/lem](https://pysilver.github.io/lem/).**

## Install

Lem is a plugin that works closely with [agterm](https://agterm.com) and runs in its sessions, and
needs a repository on GitHub and the tools of [Install](https://pysilver.github.io/lem/docs/install/).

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
