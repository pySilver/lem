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
[safe change](merge.md#the-merge-review), and wakes a task whose pull request conflicts. It never
types into a session. `/lem serve stop` stops it.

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
  backlog in groups by worth, each item with who added it and when.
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

## Act from the board

Buttons on "Waits for you" and the task pages do what Lem does on your words:

- **New task** (`+` or `N`): type a request, and paste, drop or add images (PNG, JPEG, GIF or
  WebP). Lem opens the task's session, with the images in `.lem/state/tasks/<task>/media/`.
  **Start a task** does the same for a backlog item.
- **Merge…**: a page shows green or not green, the pull request and the commit first. The panel
  offers it only for a commit that Lem read at your click. **Approve** authorizes Lem to merge
  the commit you see. The approval can carry to a new commit after a rebase under
  [the merge rules](merge.md#merge-it). You cannot undo a merge. On a phone, read to the end of
  the page to enable **Approve**.
- **Open a session**: starts an agent for a task with no running session.
- **Seen** on "Read what merged": removes the row, as `/lem seen <task>` does.

You also answer a task's questions here, each with one field for a note:

- **A card**, the question page of a task's session in agterm: **Answer the card** opens
  it. Your answer closes it there and on each board.
- **A plan** that waits for you to read it: **Build** or **Drop**.
- **A breaker**: **Help**, **Park** or **Drop**. Help needs a note for the task's agent.
- **Skip the persona read?** of an interview: **Yes** or **No**.
- **Approve this criterion?** of a small change that another person asked for, and **Approve the
  criteria?** of the standard track: **Yes** or **No**. No needs a note: what to change. On
  **Waits for you**, the row has **Read and approve…**, which opens the card.

**Park** and **Drop** ask you to confirm first. The board takes an answer with a note, never a
conversation. Only the first answer counts.

## The reviewer's items

A reviewer agent writes these items from the proposals of the night and the retro. **Backlog**
shows the items that passed first, and the refuted items under "Decided against".
[The night and the retro](away.md#the-night-and-the-retro) says how Lem counts these items, how a
task holds one and how you drop one.
