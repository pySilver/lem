# The board

Type `/lem serve` to get the board’s address. Open **Waits for you** to see where to answer.

## Open it

On the same Mac, open `http://127.0.0.1:4536/`. Choose a repository. Click a task to open its panel.
The address `/laptop/shop/tasks/gift-note` names the computer, repository and task.

Run `lem serve list` for repository paths. Run `lem serve remove <folder>` to remove a repository from the list.
You keep the files. Your next `lem` command in that repository adds it again.

The board refreshes itself. It uses agterm’s theme or, in a browser, your system’s light or dark mode.

## The views

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/board-dark.png">
  <img src="assets/screens/board-light.png" alt="The Tasks view groups cards under Waits for you, Building, Checks and review, and Done." width="1440" height="900">
</picture>

*The board shows demo data.*

- `T` **Tasks**. Check the counts, the latest commit and the **not green** marks.
- `W` **Waits for you**. Questions before a task exists come first. Open a stack for several actions.
- `B` **Backlog**. See [the reviewer’s items](#the-reviewers-items) and groups by worth.
- `A` **Activity**. See each task’s chart and events.

Search titles with `Cmd-K` (`Ctrl-K` on other systems).
Use `J`, `K`, `↑` or `↓` within a column. Use `H`, `L`, `←` or `→` between columns.
Press `Enter` to open the selection.

Press `Escape` to close the task panel. On a phone, each task has a page.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="The task panel shows Open the session above the tabs and a merge review on Overview." width="1440" height="900">
</picture>

*The task shows demo data.*

- `1` **Overview**. Check the next step, merge review and reasons for **not green**.
- `2` **Criteria and decisions**. See who approved or changed each criterion.
- `3` **Checks and review**. Check the commit, failed commands, exit codes and must-fix findings.
- `4` **Timeline**. Check time per step, holds and retries. Expand **Every other event** for the rest.
- `5` **Artifacts**. The map shows your request, criteria, report, pictures, pull request text and merge review.
  Expand **All files** for the rest.

A refused run stays red even if every command passed. Expand **Last line** for the full text.
An hour after cleanup, Lem removes the logs of checks that passed.
[The results and last lines stay](settings.md#state).

On **Overview**, **Explainers** shows the decision that needs your answer first.
The label **last proposal** marks the prior round. Expand **Earlier pages** for older copies.
Open a page for **Copy path**, **Open on its own** and **Markdown for agents**.

In **Artifacts**, a wide screen shows the merge review, the report or the request beside the map.
Small links on each file’s row open its records and pictures. For example, the report’s row links to `polish.json`.
When you follow a file link from another tab, **Artifacts** opens the file and expands **All files** if necessary.
On a phone, return to the map with **The files**. With no file for the map, you see **Nothing to read yet**.

## Where you answer

At the Mac, click the action in **Waits for you** or **Open the session** in the task header.
Lem opens a session if necessary. Answer there or on the page over it.
Before a task exists, answer where you typed `/lem new`.

On your phone, follow the [Inbox link](phone.md#answer-from-the-inbox).
After you approve the criteria, check the thread for questions that have no board row.
The Inbox sends notifications. You cannot answer, start a task or merge from the board.

## Update Lem

Look for a sidebar notice such as **Lem 0.4.33 is ready**. Click [**Update**](update.md#from-the-board).
Read the release notes and commands. Lem updates this Mac only after you confirm.
A page of a [joined computer](#two-computers) shows no notice. Run `lem update` on that computer.

## The reviewer's items

**Backlog** lists your kept items first. Items you can start come before those already in progress.
To add an item, choose **Keep** in the
[review of the night and retro](night.md#the-review) or [the scan review](scan.md#the-review-of-the-scan).
Lem adds no item for a proposal the reviewer rejects.
**Decided against** includes the reviewer’s `worth: no` items from older releases.
Click a group to collapse it. The board remembers your choice on this device.

- **Copy start command** copies `/lem new <item>`. Paste it into a session to start the task.
- **Copy drop command** copies `lem proposals drop <item>`. Run it to drop a
  [reviewer’s item](night.md#the-review). Later reviews skip that proposal.

A reviewer’s item leaves **Backlog** after the merge.
In `docs/backlog/`, [cleanup](merge.md#after-the-merge) removes the task’s file only if it stays untracked and unchanged.

## Two computers

A task runs where you start it. This illustration uses a MacBook and a Mac mini.

1. [Set up Lem](install.md), agterm, Plannotator and a clone on the Mac mini.
   Use agterm 0.42.0 or newer on the MacBook. Install `agtermctl` on both Macs.
   On the Mac mini, open **Settings** → **General** in agterm.
   Set **Restore sessions** to **Live sessions**. Restart agterm.
2. Connect from the MacBook by SSH with a key. Use the Tailscale name `mac-mini`.
   For a different name or user, set a `Host` alias in `~/.ssh/config`.
3. On the MacBook, type `agtermctl window remote open mac-mini`.
4. In that window, type `/lem the footer says Terms`.

The worktree and checks stay on the Mac mini. While the window shows the session,
interview questions stay there even if the Mac mini is idle. Other questions go to its Inbox.

### Two computers, one address

1. On each Mac, type [`/lem serve tailscale`](phone.md#set-it-up-one-time).
2. On the MacBook, type `/lem serve join HOST[:PORT]` with the other Mac’s Tailscale name.
   Use `/lem serve join mac-mini` for the same port or `/lem serve join mac-mini:4538` for port 4538.

The board now lists both Macs. Check the computer and repository in the switcher, sidebar or browser tab.
Each pair has its own `/HOST/REPOSITORY/` address.
Type `/lem serve leave HOST` to remove a computer.

### Open a session of the other computer

Open `http://127.0.0.1:4536/` on the MacBook. Click **Open the session** for a live task on the Mac mini.
Only the local address shows this button. The session and its companions open in your agterm.

## If work stops

### The server

A new or resumed Claude Code or Codex session starts the board server in a Lem repository.
Tap **live** or the warning in the footer to see when the board last checked open pull requests.
With none open, the details say `no pull request is open; the board looks at none`.
Lem can still check for a new release.
Use `/lem serve restart` to restart at the same address. If Lem names a merge, wait for it to end.

If a Mac is unavailable, dim rows show names and paths without counts.
Check when it last answered. Its rows appear only after its first answer.
Run `lem doctor` to check joined Macs.

### The plan limit

At your Claude plan limit, the task stays in its session. Its card says **waits for the plan limit**
or **next try** with a time. Lem opens no sessions automatically on that Mac until the wait ends.
You can still start a task with `/lem`. This wait has no **Waits for you** row or Inbox note.

If the card says **wake unread**, check the session in agterm. The task header names it.
To wake after a plan limit, the session needs the [StopFailure hook](install.md#the-claude-code-mailbox-hook).

### A task or cleanup waits

If a step stalls, [check the row](when-lem-needs-you.md#other-waits).
After a merge, Lem keeps a worktree still in use or with uncommitted changes.
It keeps a second worktree of the task if a program runs there or Git refuses to remove it.
The row gives the path and reason. Lem tries again.
