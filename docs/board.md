# The board

The board shows your tasks in agterm, a browser and [your phone](phone.md), and
[updates by itself](#the-server).

## Open it

- Type `/lem`. Lem opens the board in agterm, beside your sessions.
- Type `/lem status <task>` to open one task.
- In a browser on the same computer, open `http://127.0.0.1:4536/`.

The first page lists the repositories that use Lem, each with what waits for you. The address
`/laptop/shop/tasks/gift-note` names the computer, the repository and the task.

A `lem` command in a repository of yours adds it to this list. A repository whose folder is gone
leaves the board, and a `lem` command in it adds it again. `lem serve remove <folder>` removes one.

## The server

A new Claude Code session in a repository that uses Lem, or the first `lem` command of any
session, starts the board server. The server shows the board, merges each
[safe change](merge.md#the-merge-review), and wakes a task whose pull request conflicts. It also
records a merge on GitHub while a task runs a new round. After a merge, it removes the worktree
and the branch of the task. It does not remove a worktree with
changes that are not committed, or one in use. The task then waits for you in "Waits for you",
with the reason and the path of the worktree. The server tries again by itself every few minutes,
and the row goes when the cleanup ends. A step of an open pull request, or of a cleanup, can be
due while the task's session does no work. After 45 minutes, the task waits for you with
the name of the step. This needs a live session whose work Lem can read. Each other row of the
task comes first. Lem sends the session no wake for it. With the Inbox on, the row goes there as
a note.
It never types into a session. `/lem serve stop` stops it.

The server watches the tasks, their branches and sessions, and sends each open tab only what
changes. A hidden tab gets no changes, and shows "Loading ..." when you show it again. A card in
**Building** or **Checks and review** shows the newest commit of its branch and its age:
`a1b2c3d · 2m 05s ago`.

## The views

- **Tasks** (`T`): who acts next? One column for each actor. A line under the name of a column
  tells what its tasks do now, as "1 at work · 3 queued". A pull request in "Checks and review"
  that is not green shows in amber on that line. When its merge waits for you, its card shows in
  "Waits for you" with the chip "not green".
- **Waits for you** (`W`): what must I do?
  [What waits for you](when-lem-needs-you.md#what-waits-for-you), one row for each task.
- **Backlog** (`B`): what waits for later? The [reviewer's items](#the-reviewers-items), then the
  backlog in groups by worth, each item with the day it was added when it names one.
- **Activity** (`A`): where did the time go? A chart of each task, and every event.

The footer shows one sign: a green "live", or amber or red words when something is wrong, as
"GitHub not checked for 12m". Hover over it, or tap it, to see when the board read the state and
looked at GitHub. The sign turns amber when the board did not look at an open pull request for two
of its look intervals. With no pull request open, the board asks GitHub nothing.

**Search** (`Cmd-K`, or `Ctrl-K` off a Mac) finds a task or backlog item by title.

`J`, `K`, `↑` and `↓` move a mark in a column, and on **Tasks** `H`, `L`, `←` and `→` move it to
the next column. `Enter` opens the marked task, the session where you answer its row, or a stack.

A task opens in a panel, or as a page on a phone, and its card shows "Loading ..." until then.
The keys `1` to `5` open its tabs: **Overview**, **Criteria and decisions**, **Checks and
review**, **Timeline** and **Artifacts**. The **Overview** gives the next step, and green or not
green with each reason. `Escape` closes the panel.

## Where you answer

The board only shows your tasks. It has no form and no button that answers, starts or merges.
Each row of "Waits for you" says where you answer it:

- **At the Mac**, click the row, a card or the task's header. Lem goes to the task's session in
  agterm. When no session runs the task, Lem opens one first, and then goes to it. Answer there.
- **On your phone**, the row links to the task's thread in
  [your Inbox](phone.md#answer-from-the-inbox). Answer there. A row of a task with no session has
  **Open a session at the Mac**.

A card of a task's session shows on the board to read, with its question and its options. Its row
says what waits for your answer: a part of the work, or the whole task. You answer it in the
session or in the Inbox. A card with more questions, or with values to set, goes
to the Inbox as a note. The board then says to answer it in the session.
When the criteria wait for your yes, the row of the criteria is the row of their card. The card
gets its own row only while the session works.

The board shows the copy lines of a backlog item: `/lem new <item>` starts a task from it in a
session. For a reviewer's item, `lem proposals drop <item>` drops it.

## The reviewer's items

A reviewer agent writes these items from the proposals of the night and the retro. **Backlog**
shows the items that passed first, and the refuted items under "Decided against".
[The night and the retro](night.md#the-retro) says how Lem counts these items, how a
task holds one and how you drop one.
