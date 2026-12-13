---
title: Overview
description: Type a request in plain words, and get a pull request that says green or not green.
---

# Overview

Lem makes each request a task, with its own agterm session and its own worktree. Agents plan,
build, test and review the change, and the task ends as a pull request that says green or not
green. Lem needs [agterm](https://agterm.com) and the tools of [Install](install.md), and your
repository must be on GitHub. Each job of a task can run on Claude Code or on [Codex](codex.md),
with its own model ([`[seats]`](settings.md#seats)).

## How a task goes

Many tasks build and land at the same time. A task takes one of two tracks:

- The **fast track** is for one plain change with no open question: a typo, a rename, the fix of
  one rule. Lem asks you one line first, with its guess: go, the standard track, or careful. Then
  one builder makes it. When another person wrote the ticket, that line also asks your yes to its
  one criterion.
- The **standard track** is for every other request. It has acceptance criteria, a plan and a
  larger review. [How a task goes](flow.md#the-standard-track) tells when Lem asks for your yes.

```mermaid
flowchart TD
  request["Your request"] --> read{"Lem reads it"}
  read -->|"fast track"| builder["One builder"]
  builder --> checks["Checks and review"]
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
lem  Shape footer-says-terms here or in a new session? (here/new)
you  here
lem  docs: "the footer says Terms". Fast track: one builder, the checks, one read,
     then the pull request. One question to you comes before the builder starts:
     go, the standard track, or careful. Wrong read? Say so here.
lem  I read this as one plain change, not careful: the fast track. Go? (y / n / careful)
you  y
lem  The pull request is open. Green. The merge agent found nothing for you, and Lem merged it.
```

```text
you  /lem the export holds the gift note of an order
lem  Shape export-holds-gift-note here or in a new session? (here/new)
you  here
lem  feat: "an export holds the gift note". Standard track: an interview here now,
     then acceptance criteria for your yes.
lem  Careful? Lem's guess: no
     Stop after the plan for your read, or build? Lem's guess: build
     Brainstorm first, or the interview? Lem's guess: brainstorm first
you  interview
lem  An order with two notes: both in one cell, with a semicolon? Lem's guess: yes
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
- No agent of a task pushes or merges on GitHub. Lem merges in your name only on your own words
  ([What the agents of a task can do](flow.md#what-the-agents-of-a-task-can-do)).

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

In Codex, type `$lem` in place of `/lem`.

| You type | What happens |
| --- | --- |
| `/lem <request>`, in any session | Lem opens a task and asks one line: the shape runs in this session or in a new session. Then the task tells you its type and track |
| `/lem` | the list of what waits for you: one line for each thing, with the task, what waits, and the session, Inbox thread or pull request where you answer it |
| `/lem new <request> --auto` | a task that runs without you up to its pull request. The merge is yours |
| `/lem <request>, plan only` | a standard-track task that stops after its plan. "build it" in its session builds it |
| `/lem land <task>` | you merge an open pull request yourself |
| `where is <task>?`, in the session of a task in its landing | the session tells you the state of the task, if something blocks it, the next step and who does it, and when the server looked last. It reads only the record of the task, with `lem land next <task> --record`: no fetch, no git and no call to GitHub |
| `/lem drop [task]` | you stop a task that you do not want |
| `/lem resume [task]` | you go back to a task that you dropped |
| `/lem hold-merge [task]`, or "I review this one" | you merge that task after the merge review, also when Lem merges the other tasks |
| `/lem serve tailscale` | your phone gets the board |
| `/lem learn` | Lem puts your correction into the file that owns the step |

Plain words that say the same work too. Other work has no command. Tell Lem in your own words,
for example:

- "make it careful" makes the task [careful](flow.md#careful) until its merge.
- "take the standard track" gives a task of the fast track an interview and the
  [standard track](flow.md#the-standard-track).

To see one task, open it on [the board](board.md#open-it). To set a seat, edit the file that
[Change a setting](settings.md#change-a-setting) names.

In the session of a task, an order on a task that names no task acts on that task: "drop it" drops
it. A new request there is a new task. When your words can mean two things, Lem asks one question
in one line, with its guess first.

After a `/lem` in a session, plain words also start a
skill. "Let's brainstorm this" starts the [brainstorm](flow.md#the-brainstorm). "Interview me"
starts `interview-me`. "Argue both sides" starts `dialectic`.

| You type | When you use it |
| --- | --- |
| `/lem brainstorm the export` | you want to see the ways to a result before you choose one |
| `/lem root-cause the import stops at row 5000` | a defect comes back after two fixes |
| `/lem ask-expert` | you want expert models to answer a question |
| `/lem panel docs/backlog/export-drops-custom-columns.md` | you want the personas to read a text |

Lem needs your yes at setup to schedule [`/lem retro` or `/lem night`](night.md).
[`/lem scan`](scan.md) reads the task sessions of all the repositories on this computer, and runs
only when you start it.

Lem has the [MIT License](https://github.com/pySilver/lem/blob/main/LICENSE).
