---
title: Overview
description: Type a request in plain words, and get a pull request that says green or not green.
---

# Overview

Type the change you want in plain words. Lem builds it, runs your checks and opens a pull
request on GitHub.

## How a task goes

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

If you already use Lem, [see what waits for you](when-lem-needs-you.md#what-waits-for-you).

Lem needs [agterm](https://agterm.com) and a repository on GitHub.
[Install Lem](install.md) for Claude Code or [Codex](codex.md).

## What you type

In Codex, type `$lem` in place of `/lem`.

| You type | What happens |
| --- | --- |
| `/lem <request>` | You choose a session. Lem names the [track](flow.md). |
| `/lem new ABC-12` | Lem starts from a [Linear ticket](tickets.md#linear). |
| `/lem <request>, plan only` | Lem waits for [your answer](when-lem-needs-you.md#a-plan-to-read) after the plan. |
| `/lem new <request> --auto` | Start an [autonomous task](when-lem-needs-you.md#an-autonomous-task). By default, you review it at the merge. |
| `/lem` | You see what waits for you and where to answer. |
| `/lem hold-merge <task>` | You reserve the merge for yourself. |
| `/lem land <task>` | You merge an open pull request. |
| `/lem drop <task>` | You stop the task. |
| `/lem resume <task>` | You return to a task you dropped. |
| `/lem again <task>` | You [start the task again](when-lem-needs-you.md#the-circuit-breaker) from the base. Lem uses what it learned. |
| `where is <task>?` | During the landing, the task’s session tells you what waits and who acts next. |
| `/lem serve tailscale` | You get [the board on your phone](phone.md). |
| `/lem learn` | Lem puts your correction in the file for that step. |

Plain words work too. Say “make it careful” or “take the standard track.”

| You type | When you use it |
| --- | --- |
| `/lem brainstorm the export` | You want to compare ways to get a result. |
| `/lem root-cause <defect>` | A defect returns after two fixes. |
| `/lem ask-expert` | You want expert models to answer a question. |
| `/lem panel <file>` | You want personas to read a text. |

## What you can rely on

- Before a merge, your tests pass and an agent who did not build the change reviews it.
- After an interview with you, Lem waits for your yes to the criteria before it builds.
- Every reviewer reads a [careful change](flow.md#careful).
- A step that nobody can undo stops the task for your decision.
- Lem never pushes over a commit it did not push.
- [Agents of a task](flow.md#what-the-agents-of-a-task-can-do) never push or merge on GitHub.
  Lem needs your approval to merge in your name.

## Who merges

The [pull request](pull-request.md) says **green** or **not green** and gives each reason for “not green.”

Lem merges a safe green change when your [settings](settings.md#branch) permit it.
When Lem calls you, [read the review](merge.md#the-merge-review) before you merge.

## The board

Each task has its own session and Git worktree. You can follow several tasks at once on
[the board](board.md), even [on your phone](phone.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/board-dark.png">
  <img src="assets/screens/board-light.png" alt="The board groups tasks by who acts next. The sidebar lists what waits for you." width="1440" height="900">
</picture>

*The board shows demo data.*

Lem has the [MIT License](https://github.com/pySilver/lem/blob/main/LICENSE).
