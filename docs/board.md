# The board

The board shows your tasks in agterm, a browser and [your phone](phone.md), and
[updates by itself](#the-server).

In agterm, the board shows the colors of your agterm theme. In a browser and on your phone, it
shows Lem's own colors, light or dark as your system is set.

## Open it

- Type `/lem serve`. Lem gives the address of the board.
- In a browser on the same computer, open `http://127.0.0.1:4536/`.
- Click a task on the board to open it.

The first page lists the repositories that use Lem, each with what waits for you. The address
`/laptop/shop/tasks/gift-note` names the computer, the repository and the task.

A `lem` command in a repository of yours adds it to this list. A repository whose folder is gone
leaves the board, and a `lem` command in it adds it again. `lem serve list` shows the path of each
repository on the board. To remove a repository from the list, give its path from `lem serve list`
to `lem serve remove <folder>`. This command changes only the list, not the files of the
repository. The next `lem` command in that repository adds it to the list again.

## The server

A Claude Code or Codex session that starts or resumes in a repository that uses Lem starts the
board server. `/lem serve`
starts it when it does not run. The server shows the board, merges
each [safe change](merge.md#the-merge-review), takes the first task of the
[merge line](merge.md#one-merge-at-a-time) through a moved base, and wakes a task whose pull
request conflicts. It
also records a merge on GitHub while a task runs a new round. After a merge, it removes the
worktree and the branch of a task with no ticket that is not in a [feature](features.md). The task
must also be free of a block and of a question to you. The session of each other task does this
cleanup. The server does not remove a worktree with
changes that are not committed, or one in use. It also does not remove a
[probe](settings.md#other-files-of-lem) of the task in which a program runs, or one that git does
not remove. The task then waits for you in "Waits for you", with the reason and the path of the
worktree. For a probe, the reason names the probe and what keeps it: each program in it, by its
process ID and its name, or the words of git. The server tries again by itself every few minutes,
and the row goes when the cleanup ends.

A step of an open pull request can be due for the task's session, for example the merge agent's
read of a new commit. When that step is free to run, the server sends the session
the message `lem: <task> refused`. It sends it one time for a step, a commit of the pull request
and a commit of the base, also after a restart of the server. For the checks again after your
approval, only the messages since your approval count. A step is free to run only when the task has no hold, no builder, merge
agent or merge of the server works on it, and Lem sees no work of the session at that time. The
server rebases a branch and runs the checks only for the first task of the merge line on a moved
base, in a process of its own, and wakes the session one time when that run stops. The session
does each other rebase and run of the checks. While its checks run, the session sets no timer. It
waits for the end of the checks and for the message of the server.

A step of an open pull request, or of a cleanup, can stay due while the task's session does no
work, also after the message. After 45 minutes, the task waits for you with the name of the step.
This needs a live session whose work Lem can read. The task gets this row only when it has no
other row. With the Inbox on, the row goes there as a note.

The server never types into a session. `/lem serve restart` stops it and starts it again at the same
address. While the server runs a merge, Lem refuses the restart and names the merge. Run it again
when the merge ends.

The server watches the tasks, their branches and sessions, and sends each open tab only what
changes. A hidden tab gets no changes, and shows "Loading ..." when you show it again. A card in
**Building** or **Checks and review** shows the newest commit of its branch and its age:
`a1b2c3d · 2m 05s ago`.

### The plan limit

When a task session stops at the usage limit of your Claude plan, the task stays in that session.
The card of the task shows "next try 15:25". The header of the task and the hover of the card's
chip show the whole line: "waits for the plan limit since 15:10, next try 15:25". When the
next try is not known yet, the card shows "waits for the plan limit". This is not a row of
"Waits for you", and the Inbox gets no note.

While a session waits, Lem opens no session by itself, for a task of any repository on your Mac.
A queued task, a wake of a task with no session, a fresh session after a stop and the night wait
too. A task that you open with `/lem` opens as usual.

Every 15 minutes, the server sends the message `lem: <task> limit` to one waiting session. When
another Claude Code session on your Mac gets a reply from the same model, the server sends the
message at once. When the turn after the message ends with no error, the server sends the
message to each other session that waits for that model. Each task then continues in its own
session. The message wakes a session only with the `StopFailure` hook of the
[mailbox chat](install.md#the-claude-code-mailbox-hook).

While a message waits unread in the mailbox of a session, the server sends that session no second
message. The card of the task then shows "wake unread" in place of the next try. The header and
the hover of the card's chip show "waits for the plan limit since 15:10, wake unread in session
gift-note". Look at the session gift-note in agterm. The session can be in any agterm window of
your Mac. The task gets no row in "Waits for you" and no note in the Inbox for this, on purpose,
also when the message stays unread for hours. When the message leaves the mailbox, the card and the header
show the next try again.

## The views

- **Tasks** (`T`): who acts next? One column for each actor. A line under the name of a column
  tells what its tasks do now, as "1 at work · 3 queued". A pull request in "Checks and review"
  that is not green is marked for you on that line. When its merge waits for you, its card shows
  in "Waits for you" with the chip "not green".
- **Waits for you** (`W`): what must I do?
  [What waits for you](when-lem-needs-you.md#what-waits-for-you), one row for each task. A
  [line of `/lem new`](when-lem-needs-you.md#before-the-task-exists) that waits for your answer
  has a row too, before the rows of the tasks. It is not a task, so it has no card and no
  column on **Tasks**. The count of "Waits for you" in the sidebar, the title of the page and the
  top bar of your phone counts these rows too.
- **Backlog** (`B`): what waits for later? The [reviewer's items](#the-reviewers-items), then the
  backlog in groups by worth, each item with the day it was added when it names one. Click the
  name of a group to fold or open it. At first, the reviewer's items and "Worth doing" are open,
  and the other groups are folded. The board keeps your folds on that computer or phone. A search,
  a filter, a link or the keys `J` and `K` open the group of an item they find. They do not
  change your folds.
- **Activity** (`A`): where did the time go? A chart of each task, and every event.

The footer shows one sign on its left. The sign is "live", or a warning or an error in words when
something is wrong, as "GitHub not checked for 12m". Hover over the sign, or tap it, to see when the board
read the state and looked at GitHub. On its right, the footer shows the release of Lem that serves
the board, as "Lem 0.4.25". The sign shows a warning when the board did not look at an open pull request
for two of its look intervals. With no pull request open, the details of the sign say "no pull
request is open; the board looks at none". The server also asks GitHub for the releases of Lem,
one time in an hour at most ([Update from the board](update.md#from-the-board)).

**Search** (`Cmd-K`, or `Ctrl-K` off a Mac) finds a task or backlog item by title.

`J`, `K`, `↑` and `↓` move a mark in a column, and on **Tasks** `H`, `L`, `←` and `→` move it to
the next column. `Enter` opens the marked task, the session where you answer its row, or a stack.

A task opens in a panel, or as a page on a phone, and its card shows "Loading ..." until then.
The keys `1` to `5` open its tabs: **Overview**, **Criteria and decisions**, **Checks and
review**, **Timeline** and **Artifacts**. The **Overview** gives the next step, and green or not
green with each reason. `Escape` closes the panel.

**Criteria and decisions**, **Checks and review** and **Timeline** each start with an overview.
The board makes it from the files of the task when it shows the tab, and no agent runs for it.
The overview of a task that runs changes when the task changes. An overview has a verdict line, a
strip of steps, the exceptions, and a closed fold with the details:

- **Criteria and decisions**: a decision that waits for you comes first. With none, the verdict
  says who approved the criteria, and how many changed after that and by whom, as "You approved 5
  criteria; 1 changed after, by the agent". The exceptions name each important decision with its
  reason in a few words and a link to its row, as "Decision 6: makes the pull request not green".
  The fold holds the personas' read, the approval and each change. Each decision row stays closed
  until you click it.
- **Checks and review**: the verdict gives the result of the newest run of the checks, its commit
  and its length, as "The checks passed on `d43245714` in 233 s". The strip gives the checks, the
  newest round of the review, and who merged the change or who merges it. The exceptions give the
  reason of a refused run or each command that failed, with its exit, the must-fix findings of the
  newest round, and a pull request that is not green. The fold holds each round
  of the review and the proposal. Under the overview, each command shows its result and the time
  when its run started, as "passed" and "at 07:52".
- **Timeline**: the verdict gives the state of the task and its time, as "Landed after 7h 28m",
  and the strip gives the time of each part of the task. Under the chart, only the events that
  explain it show: your decisions and questions, the holds and their end, the changes of a
  criterion, the runs of the checks that failed or refused the change, the newest run, each new
  run of the checks with its cause, and the end of the task. The fold "Every other event" holds
  the other events, with their count.

The last line of a command is in a closed fold, on **Checks and review** and on **Timeline**, as
"Last line, 3,729 characters". Click it to see the whole line, with no cut. The result of the
newest run sets the green mark of the checks: the overview, the checks tag of the panel and the
value **Checks** on the **Overview** show the same result. A run that refused the change is not green, also when
each of its commands passed.

The card **Explainers** is the first card of the Overview. Only a merge review that calls you and
a [safety stop](when-lem-needs-you.md#the-circuit-breaker) that waits for you are above it. The
card shows one [explainer page](when-lem-needs-you.md#the-explainer-page) of the task, the first
of these that the task has:

1. The page of a decision that waits for you. It can be the criteria, a changed criterion, a
   safety stop, a plan to read or
   [a merge that is yours](when-lem-needs-you.md#a-merge-that-is-yours). When more than one
   decision waits, the newest of their pages shows.
2. The page of the commit that merged, after the merge of the task.
3. The page of the round before, with the label "last proposal", while a new round of the pull
   request has no page yet.
4. The newest page.

The other pages of the task are in the closed fold **Earlier pages**, as "Earlier pages (2)", the
newest first. Each row shows the title of the page, what it is for and when Lem made it. What a
page is for is one of interview, criteria, changed criterion, question, safety stop, plan and
merge. The row of a merge page
also shows its round, as "round 3", and its commit. Click a row to show the page over
the whole board. Its bar has the way back to the task, **Copy path**, which copies the full path of
the file, and **Open on its own**. Under the story of the page, the closed fold **Markdown for
agents** holds the text of the page in Markdown, in a large box.

The tab **Artifacts** opens on the page of the task. The board makes this page from the files of
the task, and no agent runs for it. From top to bottom, the page shows:

1. The verdict of the [merge review](merge.md#the-merge-review), its results, and the link
   **The whole merge review**.
2. The request: your words, and the outcome from `task.md`.
3. The approved criteria, each with its case. A criterion that a change added or changed after
   your yes has a mark.
4. The explainer pages of the task. Of the pages of the pull request, only the newest shows.
   Click a page to show it over the whole board.
5. The link **All N files**, as "All 153 files", which opens the list of all the files of the
   task.

One hour after the cleanup of an ended task, the task keeps only the files that a later step of Lem
reads ([`[state]`](settings.md#state)), and the list shows only those files. The log of a check
that passed goes. The tab **Checks and review** then shows that check with its result and its
last line, and with no link.

A part that the task does not have yet is one line, as "No merge review yet". Before your yes,
the text of `criteria.md` shows under "No criteria yet", with the mark "not approved". When the
board cannot read the parts of a file, the page shows the full text of the file and its name.

In the list, click a file to open it. **The task’s page**, at the top of the list, goes back to
the page. When the file hides the list, as on a phone, **The files** goes back to the list.

## Where you answer

The board shows your tasks and what waits for you. It has no form and no button that answers,
starts or merges. It takes two acts: it goes to the session of a task, and it updates Lem on this
Mac after your confirm. The board sends no notifications: the
[Plannotator Inbox](phone.md#answer-from-the-inbox) sends them to your phone.
Each row of "Waits for you" says where you answer it. Each question has one place
([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). In a talk, a line or the
criteria wait in the task's session at the Mac, until they move to your Inbox
[when you leave the Mac](when-lem-needs-you.md#when-you-leave-the-mac). A page of questions of a
talk is the task's thread in your Inbox, which shows over the session. Else it is the task's
thread in your Inbox.

- **At the Mac**, click the row, a card or the task's header. Lem goes to the task's session in
  agterm. When no session runs the task, Lem opens one first, and then goes to it. Answer there a
  question of a talk, or its page over the session. You can also type there your answer to a
  question of the Inbox.
- **On your phone**, the row links to the task's thread in
  [your Inbox](phone.md#answer-from-the-inbox) when the board server sent the question of the row
  there, when the task sent a page of its talk there, or when its talk moved there. Answer there
  a question of the Inbox. A row of a talk with only a line or the criteria, which did not move,
  has no link. A row of a task with no session has **Open a session at the
  Mac**.
- **The row of a line of `/lem new`** names the session that asks the line, as "Waits in session
  shop-notes at the Mac". At the Mac, click the row: Lem goes to that session in agterm, in any
  agterm window of your Mac, and opens nothing. Type your answer there. On your phone, the row has
  no link.

A question that a task asks after your yes to its criteria has no row. It is only in the task's
thread in the Inbox, and the task's session shows one line with the link to the thread.

When a newer release of Lem is out, the sidebar shows a notice, such as "Lem 0.4.33 is ready",
with the button **Update** ([Update from the board](update.md#from-the-board)). The notice is only
on the board of this Mac, and a page of a joined computer shows none.

Each backlog item shows its path, and the button **Copy start command**, which copies
`/lem new <item>`. Paste that line into a session to start a task from the item. A reviewer's
item that waits for you also has **Copy drop command**, which copies `lem proposals drop <item>`.
Run that line to drop the item. The buttons only copy, and run nothing.

## The reviewer's items

These items come from the proposals of the night, the retro and [the scan](scan.md). A reviewer
agent writes no item for a proposal that it refutes. A proposal that passes gets no item from
the reviewer: a pass of the night or the retro waits as a finding of
[the review](night.md#the-review), and a pass of the scan as a finding of
[the review of the scan](scan.md#the-review-of-the-scan). When you keep a finding there, Lem
writes its item. **Backlog** shows the items that you kept first. A reviewer's item with
`worth: no` from an older release of Lem shows under "Decided against".
[The night and the retro](night.md#the-retro) says how Lem counts these items, how a
task holds one and how you drop one.
