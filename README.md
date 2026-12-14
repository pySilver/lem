<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/lem-night.svg">
    <img src="assets/lem.svg" alt="Lem's logo: a tall hooded figure with a red eye holds a long line over a field. Four small figures and the word Lem hang from it. A small glow goes from the tall figure's hands down to the four small figures and lights their red eyes." width="720">
  </picture>
</p>

# Lem

Come back to a reviewed pull request.

## The problem

When one coding agent writes, tests and approves its own code, you are the only reviewer.
You also have to settle every question.

With Lem, a second agent reviews the change.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/problem-dark.svg">
  <img src="assets/problem-light.svg" alt="A lone agent writes, tests and approves its own code, so you are the only reviewer. With Lem, a fresh agent reviews the change and sends defects back to the builders before you read the reviewed pull request." width="432">
</picture>

## How Lem helps

- After the interview, Lem waits for you to approve [the criteria](https://pysilver.github.io/lem/docs/when-lem-needs-you/#your-yes-to-the-criteria).
- During [the build](https://pysilver.github.io/lem/docs/flow/#the-standard-track), one agent writes the code and another writes the tests.
- You can choose [the models](https://pysilver.github.io/lem/docs/settings/#seats). One model family can build and another can review.
- [The pull request](https://pysilver.github.io/lem/docs/pull-request/) says green or not green and lists each decision Lem made for you.
- Lem can [merge](https://pysilver.github.io/lem/docs/merge/) a safe green change if your settings permit it.
- [The board](https://pysilver.github.io/lem/docs/board/) shows what waits for you. You can answer in
  [the Inbox](https://pysilver.github.io/lem/docs/phone/#answer-from-the-inbox), even on your phone.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/board-dark.png">
  <img src="assets/screens/board-light.png" alt="The board groups tasks by who acts next. The sidebar lists what waits for you." width="960">
</picture>

*The board shows demo data.*

## What you use it for

| You have | You type | You get |
| --- | --- | --- |
| A typo | `/lem <request>` | After you answer “y”, you get one builder and a reviewed pull request. |
| A feature | `/lem <request>` | An interview, your yes to the criteria, a reviewed pull request. |
| No time | `/lem new <request> --auto` | A pull request that lists each decision Lem made for you. |
| A Linear ticket | `/lem new ABC-12` | A pull request. The ticket moves to `completed` when the task lands. |

You can use Lem alone or with a team on Linear or GitHub Issues.

In Codex, type `$lem` in place of `/lem`.

## A task from start to end

This brief exchange is an illustration.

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

**Read the docs at [pysilver.github.io/lem](https://pysilver.github.io/lem/).**

## Install

The Lem plugin works closely with [agterm](https://agterm.com) and runs in its sessions.
You need a GitHub repository and the tools in [Install](https://pysilver.github.io/lem/docs/install/).

Run the first command once to install the app. For Claude Code, run the other two at the root of your repository.

```bash
brew install pySilver/tap/lem
claude plugin marketplace add pySilver/lem --scope project
claude plugin install lem@lem --scope project
```

For Codex, follow [Set up Codex](https://pysilver.github.io/lem/docs/install/#set-up-codex) after the first command.

Open an agterm session at the root of your repository. Start Claude Code or Codex.
Type `/lem init` in Claude Code or `$lem init` in Codex.

## Guides

- [How a task goes](https://pysilver.github.io/lem/docs/flow/)
- [When Lem needs you](https://pysilver.github.io/lem/docs/when-lem-needs-you/)
- [The pull request](https://pysilver.github.io/lem/docs/pull-request/)
- [The board](https://pysilver.github.io/lem/docs/board/)
- [Settings](https://pysilver.github.io/lem/docs/settings/)

The source of each page is a file of [`docs/`](docs/).

## Develop Lem

If you want to change Lem itself, follow the rules and steps in [AGENTS.md](AGENTS.md).

## License

Lem has the [MIT License](LICENSE).
