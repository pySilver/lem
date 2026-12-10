---
title: Overview
description: Type a request in plain words, and get a pull request whose first line says green or not green.
---

# Overview

Lem makes each request a task, with its own agterm session and its own worktree. Agents plan,
build, test and review the change, and the task ends as a pull request that says green or not
green. Lem needs [agterm](https://agterm.com) and the tools of [Install](install.md), and your
repository must be on GitHub.

## How a task goes

Many tasks build and land at the same time. A task takes one of two tracks:

- The **fast track** is for one plain change with no open question: a typo, a rename, the fix of
  one rule. One builder makes it, and nothing waits for you. When another person wrote the
  ticket, its one criterion waits for your yes first.
- The **standard track** is for every other request. It has acceptance criteria, a plan and a
  larger review. [How a task goes](flow.md#the-standard-track) tells when Lem asks for your yes.

```mermaid
flowchart TD
  request["Your request"] --> read{"Lem reads it"}
  read -->|"fast track"| builder["One builder"]
  builder --> checks["Checks and one review"]
  read -->|"standard track"| talk["Interview if needed, then criteria"]
  talk -->|"approval if needed"| build["Build and review"]
  checks --> pr["Pull request: green or not green"]
  build --> pr
  pr --> merger{"The merge agent reads it"}
  merger -->|"a safe change"| merged["Merged"]
  merger -->|"every other change"| you["You merge"]
```

A task usually needs you at three points: its interview and criteria, a stop, and a merge that
the merge agent calls you for. A stop is a circuit breaker or the review's stop. The build asks you
nothing.
[When Lem needs you](when-lem-needs-you.md) gives the other times.

Two examples. They are illustrations, not the output of a run.

```text
you  /lem the footer says Terms, not Terms and Conditions
lem  docs: "the footer says Terms". Fast track: one builder, the checks, one read,
     then the pull request. Nothing waits for you.
lem  The pull request is open. Green. The merge agent found nothing for you, and Lem merged it.
```

```text
you  /lem the export holds the gift note of an order
lem  feat: "an export holds the gift note". Standard track: an interview here now,
     then acceptance criteria for your yes.
lem  An order with two notes: both in one cell, with a semicolon? My guess: yes.
you  yes
lem  The acceptance criteria, which two personas read:
     1. Order 1042 with the note "for Ania" has that text in its row.
     2. An order with no note has an empty cell.
you  yes
```

## What you can rely on

- Nothing merges before your tests pass and an agent that did not build the change reviews it.
- After an interview, a task that runs with you waits for your approval of the acceptance
  criteria before it builds.
- Every reviewer reads a change that can affect what you said must never go wrong. Such a change
  is **careful**, and it gets the full review.
- A step that nobody can undo stops the task, and waits for you.
- Lem never pushes over a commit that it did not push.

Each pull request says green or not green. An autonomous task's pull request gives its merge
notice first. [The pull request](pull-request.md) lists the reasons for "not green".
Green usually lets you merge without your own read.
A call from the merge agent still needs your read.
Lem merges a safe green change, and you merge the others.
[The merge](merge.md#the-merge-review) tells which change is safe.

## The board, tickets and files

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/board-dark.png">
  <img src="assets/screens/board-light.png" alt="The board of all tasks: a sidebar with the tasks that wait for you, and four columns of task cards" width="1440" height="900">
</picture>

*The board on a computer. The picture shows demo data.*

- [The board](board.md) shows each task in a column by who acts next, also
  [on your phone](phone.md).
- A ticket of Linear or GitHub Issues can be the request of a task:
  [Start from a ticket](tickets.md).
- Lem keeps what it learns about your repository in files of its git:
  [the files of Lem](settings.md#other-files-of-lem).

## What you type

| You type | What happens |
| --- | --- |
| `/lem <request>`, in any session | Lem opens a task in a session of its own, and the task tells you its type and track |
| `/lem` | the list of what waits for you, and the board |
| `/lem status <task>` | the board of one task |
| a chord in agterm (`ctrl+cmd+t`), after you add the keymap line that `lem doctor` gives | pick a task: you go to its session, or its board opens when no session runs it |
| `/lem new <request> --auto` | a task that runs without you up to its pull request. The merge is yours |
| `/lem <request>, plan only` | a standard-track task that stops after its plan. "build it" in its session builds it |
| `/lem land <task>` | you merge an open pull request yourself |
| `/lem park [task]`, `/lem resume [task]` | you put a stopped task aside, or go back to it |
| `/lem be-careful [task]`, `/lem standard-track [task]`, `/lem drop [task]` | you change a task: careful until the merge, the standard track until its pull request, or stopped |
| `/lem i-review [task]`, or "I review this one" | you merge that task after the merge review, also when Lem merges the other tasks |
| `/lem serve tailscale` | your phone gets the board |
| `/lem learn` | Lem puts your correction into the file that owns the step |

Plain words that say the same work too. Other work has no command. Tell Lem in your own words,
for example:

- "show me ABC-12" shows the ticket, and starts no task.
- "use codex/gpt-6.2-sol:high as the reviewer here" sets [the seat](settings.md#seats) for this
  repository on this computer.
- "which computers are joined" lists the
  [joined computers](two-computers.md#two-computers-one-address), and whether each answers.
- "stop the board's server" stops the [board server](board.md#the-server).

In the session of a task, an order on a task that names no task acts on that task: "drop it" drops
it. A new request there is a new task. When your words can mean two things, Lem asks one question
in one line, with its guess first.

After a `/lem` in a session, plain words also start a
skill. "Let's brainstorm this" starts `interview-me`. "Argue both sides" starts `dialectic`.

| You type | When you use it |
| --- | --- |
| `/lem root-cause the import stops at row 5000` | a defect comes back after two fixes |
| `/lem ask-expert` | you want expert models to answer a question |
| `/lem panel docs/backlog/export-drops-custom-columns.md` | you want the personas to read a text |

Lem needs your yes at setup to schedule [`/lem retro` or `/lem night`](night.md).
[`/lem scan`](scan.md) reads the task sessions of all the repositories on this computer, and runs
only when you start it.

Lem has the [MIT License](https://github.com/pySilver/lem/blob/main/LICENSE).
