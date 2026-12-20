# status

A bare `/lem` and `/lem status`, in any session, a task's too. Nothing here starts a task's work:
what merged on GitHub, a conflict and the queue are the board's server's, and the status only
reads. One task is seen on the board ("The board"), and its session is where he answers it.

## A bare `/lem`

```bash
lem waiting
```

Say its `say` as it is, and nothing more: no line of your own before or after it, no summary and
no board. It is the one list of what waits for the owner, the board's own entries of "Waits for
you" in the board's order. First comes one line for each line of an open that waits before its
task exists, oldest first, with its request, its short words and the session that asks it
("plan-limit-chip-fits-the-card: here or new? In session shop-notes at the Mac."); then one line
for each thing of a task, with the task, what waits (the board's words for it) and where he
answers it: the task's session, its thread in his Inbox, the pull request's address, or the
command that opens a session for a task with none. After the rows come a line
when the tasks' sessions are not known (`sessions.said`) and a line when the forge facts are not
(`forge.said`). With nothing that waits it says "Nothing waits for you.", or "Nothing that Lem
can see waits for you." with the line of what it cannot see. The app writes the list in less than
a second, where the summary a session wrote took about 1 minute 10 seconds (the owner's plan of
2026-12-07, part 2: "the summary that took 1m10s goes"). A question that a task's session asks
him after his yes has no row: it goes to his Inbox, its one place, and his Inbox shows it. Each
line's words are the app's: a word of the list that is wrong is a defect of `lem waiting`, never
a line to write around.

## `/lem status`

The same `say` first, as it is. Then, each in one line and only when it holds something:

- **The personas.** Every project of Lem has personas, and a project without them has an
  onboarding that is not finished. The machine check (`lem doctor`), run in the repository, has a
  `project personas` row that says how many the panel finds, from the checkout or the default
  branch: with none, say so and name the step, `/lem init`, which asks who a decision here
  affects and writes them without touching the settings that exist; with one, say that a panel
  needs a second person who would notice other things. A `correction hook` row is there only
  when a settings file also names the hook, beside the plugin: say each file and the entry its
  `without_it` says to delete by hand, and ask nothing.
- **The tasks parked with a release before this one** (`parked` in the output of `lem waiting`).
  They wait for nobody and are not counted: name them, with `/lem resume SLUG`, which brings one
  back.
- **What builds**, and what each other task waits on, from `lem task list`.
- **What ended today.** From `lem task list --ended`, say what landed today and what was answered
  today, by `status` and `since` in the owner's clock. For each answered task, read
  `investigation.md` in the folder that `lem task dir SLUG` prints. If the report is gone, read
  `task.json` in that folder. Use `task.investigation.line` or, if it is absent, the newest
  state's `line` in the journal (the summary's `last_state.line` in a record that an earlier
  release of Lem folded). Give the answer in one line. Only an answered task's choice can wait
  after it ends: in his Inbox.
- **A ticket's step still due.** For an ended task, `ticket.owed` in the output of `lem task show
  SLUG` lists the tracker steps still due; a task that holds a ticket holds it alone until it
  ends. Say which step the tracker needs, by its kind (`settings.tracker.kind` in `lem settings
  show`). For `github` it is one line that any session, or the owner in a terminal, runs: `lem
  issue STEP SLUG`, STEP being the owed step's tracker step (`land` for `landed` or `commented`,
  `drop` for `dropped`, `answer` for `answered`, and for `unassigned` the `drop` or `answer` of the
  task's status). For `linear` it is the `lem-linear` skill's step of that name, run from a session
  (`load-skill`). A dropped or answered task whose newest line in its record says where its ticket
  stays (an issue stays open): say that line, since the session that wrote it may have closed
  before he saw it.
- **The night.** When `night_report` in the output of `lem waiting` is not null, say from its
  `file` which items became which pull request, which the night left out and why, and which task
  it left held for him; no record of a status shown is kept.

## The board

```bash
lem board             # the board of all tasks
lem board --task SLUG # the board of one task
```

The board is the machine's board server, `lem serve`, which keeps each workspace's board in memory,
reads the state folder, the branches and the sessions again by a watch of its own, and pushes an
open page only the parts that changed, so it updates by itself; a click on a card reads that task's
branch at the click. `lem board` makes sure the server runs and opens the board's address,
`http://127.0.0.1:PORT/HOST/WORKSPACE/` (a task's is `.../tasks/SLUG`), as a page beside the
session that opened it. When the server does not run, the board does not load, and `lem board`,
`lem serve ensure` or a new session starts it.

A task opens on the board in its panel, also by `lem board --task SLUG`: its criteria, as the top
of its plan has them, each with the tests that hold it and what the last check of those tests gave
(`lem criteria show SLUG` prints the same), and for a task the merge agent read, its review on
the Overview, first when it calls the owner and else after the card of the task's explainer pages.

It has four views (keys T, W, B and A): "Tasks", each task in the column of who acts on it; "Waits
for you", one row for each thing the owner does, the lines of an open first, as `lem waiting`
gives them above; "Backlog", the items by worth; and "Activity".

"Backlog" lists, counts and searches only the `.md` files in `docs/backlog/` of the main
checkout. An item's `worth` gives its group. A missing or unknown `worth` puts it in "No verdict
in the item". Each group stays folded or open as the owner left it on that device. "All" counts
every item. The key and the count at the top leave out "Decided against". Each item gives its
path, the button that copies `/lem new PATH` and the task that holds it when one does.

The board shows: it takes no answer, starts no task
and merges nothing (the owner, 2026-12-01); its one button installs a newer release of Lem on his
confirm (2026-12-13).

Each row that waits says where he answers: at the Mac a click on the row, a card or the task's
header goes to the task's session in agterm, and opens one first when none carries it; on the
phone the row links to the task's thread in his Inbox, and a row of a task with no session has
"Open a session at the Mac". A line of an open has its row in "Waits for you" and the sidebar,
in no column: at the Mac its click brings up the session that asks it, in any window of the Mac,
and opens nothing; on the phone it has no link and reads "Waits in session NAME at the Mac". A
task opens in a panel beside the view, with its tabs "Overview",
"Criteria and decisions", "Checks and review", "Timeline" and "Artifacts", and "Open the session"
in its header. With the tailnet door on (`/lem serve tailscale`, docs/board.md), the owner opens
the same board on his phone at the address `lem board --no-open` prints as `tailnet_url`.

## The board's server

`/lem serve` and its words run one `lem serve` command each (the table in `commands.md`), and you say what its JSON says in one line: the board's address
(`url`), and the phone's (`tailscale`) when the door is open. `lem serve door on` refuses with the step that is missing (Tailscale not installed,
not signed in, HTTPS off in the admin console): say that step as it is, and nothing else. The
door's setting stays on across restarts, since the machine's settings keep it. A server that starts
while Tailscale cannot open the door (no CLI, not connected, a tagged Mac, no HTTPS certificates)
serves this Mac alone and writes why into `serve.log` of Lem's home folder, once; each `lem serve
ensure` keeps it while the door stays shut, and once Tailscale is connected, the next `lem serve
ensure` (a session's start) or `lem serve door on` replaces it with a server that opens the door.
A command the owner types in a
terminal with no agent (a remote login) is the app's `lem` by the path an update keeps: the `board
server` row of `lem doctor` gives that line for this computer.

## A reviewer's item

A proposal that the reviewer passes gets no item at the verdict: it waits for his Keep or Drop in
his Inbox, in the repository's review or the scan's. His Keep writes an item with `worth: later`
in `docs/backlog/` of the main checkout and starts no task. The item shows under "Later".
He starts it with `/lem new PATH`, or deletes the file himself. When a task from it lands, the
cleanup removes the file unless he changed it (`app/landing/item_leaves.py`). The night never
takes it.
His Drop writes his no in the day's record (`dropped`), so no review asks that finding again.
With neither pick the finding stays open. The board's server reads his answers at each look
at his Inbox, and `lem proposals review` reads them before its choice. The server's log names
each answer not taken, with why.

An old reviewer's item has its path in `.lem/state/backlog/`. The board's backlog leaves that
folder out. His Keep also leaves a copy there for the release before. Use the path that
`lem proposals list` gives as `item` in `docs/backlog/`, never the copy's.

On his word to drop an old reviewer's item, run `lem proposals drop PATH`. On success say in
one line that the item is gone and which proposals keep the drop (`proposals`). On a refusal
say its `why`. The command refuses an item of `docs/backlog/`, one a task holds and one decided
against. His word to start a task from the old item is `/lem new PATH` (`stages/new.md`).
