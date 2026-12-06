# status

A bare `/lem`, `/lem status` and `/lem status <task>`, in any session. Open the board first
(this file, "The board"). In a task's session, say first where its own task stands, in one line
from its record (`lem task show SLUG`: its status, its hold and its line). Nothing here starts a
task's work: what merged on GitHub, a conflict and the queue are the board's server's, and the
status only reads.

A task's own board also shows its criteria, as the top of its plan has them: each with the tests
that hold it and what the last check of those tests gave. `lem criteria show SLUG` prints the
same. The criteria are what the owner reads of a task; the rest of the plan is the agents'. For a
status of one task, say its criteria in his words before anything else. Then, for a task that was
proposed and read by the merge agent, say the first line of its `merge-review.md` in the task
directory, its verdict; the board shows the whole review first on the task's Overview.

Every project of Lem has personas, and a project without them has an onboarding that is not
finished. The machine check (`lem doctor`), run in the repository, has a `project personas` row
that says how many the panel finds, from the checkout or the default branch. Look at it with the
status: with none, say so and name the step, `/lem init`, which asks who a decision here affects
and writes them without touching the settings that exist; with one, say that a panel needs a
second person who would notice other things. A `correction hook` row is there only when a
settings file also names the hook, beside the plugin: say each file and the entry its
`without_it` says to delete by hand, in one line, and ask nothing. Each message is still judged
once, so it waits for no answer.

Then say what waits for him, as one list in one order, the same at every bare `/lem`:

```bash
lem waiting
```

It gives the board's own entries of "Waits for you", in the board's order
(`tasks`): one for each task, with each of its things in its order (`things`, each with its
`key`, its `kind` and its `verb`, the board's words for it). You say them so, in plain names and
never in task codes. A task of one thing is one line, as the board's plain row. A task of two or
more is one line with the task's name, as the board's stack, and under it one line for each of
its things, in its words: "Refund line on receipt", then "Read the merge review" and "Merge the
pull request #44". Each thing's line carries the facts of its kind, from the entry of the same
task in the group of that kind (`breaker` in `breakers`, `session` in `no_session`, `plan` in
`plans`, `review` in `reviews`, `merge` in `pull_requests`, and every other kind in the group of
its own name), as the list below gives them. A question that a task's session asks him after his
yes has no row: it goes to his Inbox, its one place, and his Inbox shows it.

1. `breakers`: each breaker of a task that waits for him, as `lem decisions pending` gives it:
   the task and the document's title;
2. `no_session`: each task whose session is gone (`need: gone`) or does not answer a wake-up
   (`need: deaf`); a click on its row on the board, or `lem session open SLUG --why dead`, opens
   one;
3. `stopped`: each task whose live session showed no sign of work after the board server's status
   message and its one restart, or, for a session Lem cannot read, no event of the task after the
   status message alone, the stop the server logged; when its `unread` is true, you say that Lem
   sees no work of the task and cannot read its session, not that the session stopped, and that
   the owner looks at that session in agterm first, as it may still work; a click on its row on
   the board, or its `open`, `lem session open SLUG --why stopped`, opens a fresh one beside it;
4. `criteria`: each task whose acceptance criteria wait for his yes;
5. `held`: each task that waits for a step of his or one more fact, with its `line`;
6. `after_dropped`: each task queued after a task that was dropped, with its words as they are:
   the list of its dropped dependencies (`after`), "start SLUG now" (`start`), which lifts the
   queue and starts it, and `/lem drop SLUG` (`drop`), which ends it. He can type either one in
   any Lem session of this repository, since no session runs the task;
7. `blocked`: each task its session stopped on something it cannot settle alone, with its `line`
   and its `fix`, or the release stop's message as its `line`; he answers in the task's session or
   with `/lem drop SLUG`;
8. `plans`: each plan that waits for him to read it;
9. `reviews`: each merge review that calls him, "Read the merge review" with its `why`;
10. `pull_requests`: each open pull request whose merge waits for him, its address
    (`pull_request`), and green or each reason it is not (`not_green`). Say "Check the pull request
    on GitHub" when that is its verb. The owner checks GitHub before he asks Lem to retry the
    merge. A request the merge agent still reads, or that the board's server merges after a
    `merge` verdict, is not in the list. When
    `conflict` is true, GitHub calls it conflicting, and the board's server wakes its session; when
    `merge_refused` holds GitHub's or Lem's refusal, say its `line`; a task with a `night` says "of
    the night".

When `sessions.known` is false, say in one line that the tasks' sessions are not known, with
`sessions.said`: no task with no session can show then.

When `forge.said` is present, say why the forge facts are unknown, in one line.

When `count` is 0, say "nothing waits for you" in one line. The tasks in `parked` wait for nobody
and are not counted: name them in one line after the list. Then what builds and what each other
task waits on, from `lem task list`. From `lem task list --ended`, say what landed today and
what was answered today, by `status` and `since` in the owner's clock. For each answered task,
read `investigation.md` in the folder that `lem task dir SLUG` prints. If the report is gone,
read `task.json` in that folder. Use `task.investigation.line` or, if it is absent, the newest
state's `line` in the journal (the summary's `last_state.line` after retention). Give the
answer in one line.

**Where he answers.** A breaker, criteria, a held step and an interview are answered in the task's
own session: name it for each, from `lem session list`. Its newest session must have both `live`
and `agent` true. One with no live session gets "no session" on the board ("The board").
`/lem status SLUG` opens the task's session when something of it waits for him and none runs,
`lem session open SLUG --why owner`, and says its `say`. A pull request he reads on GitHub.

A dropped, landed or answered task has no choice that waits. For an ended task, `ticket.owed` in
the output of `lem task show SLUG` lists the tracker steps still due; a task that holds a ticket
holds it alone until it ends. Say which step the tracker
needs, by its kind (`settings.tracker.kind` in `lem settings show`). For
`github` it is one line that any session, or the owner in a terminal, runs: `lem issue STEP SLUG`,
STEP being the owed step's tracker step (`land` for `landed` or `commented`, `drop` for `dropped`,
`answer` for `answered`, and for `unassigned` the `drop` or `answer` of the task's status). For
`linear` it is the `lem-linear` skill's step of that name, run from a session (`load-skill`). A
dropped or answered task whose newest line in its record says where its ticket stays (an issue
stays open): say that line, since the session that wrote it may have closed before he saw it. When
`night_report` is not null, say after the list, from its `file`, which items became which pull
request, which the night left out and why, and which task it left held for him; no record of a
status shown is kept.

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

It has four views (keys T, W, B and A): "Tasks", each task in the column of who acts on it; "Waits
for you", one row for each thing the owner does, as `lem waiting` gives them above; "Backlog", the
reviewer's items of `.lem/state/backlog/` in a group of their own, each undecided or held by a task
(a proposal it refuted is a `worth: no` item there, under "Decided against" with no act and not
counted), then the items of the backlog path by their own `worth`, each group folded or open as
the owner left it on that device (at first the reviewer's items and "Worth doing" open, the
others folded), each item with its path and the button "Copy start command" that copies `/lem
new PATH` (a held one too, whose line Lem refuses while its task holds it), and on an undecided
reviewer's item "Copy drop command" that copies `lem proposals drop PATH`, with the count of the
undecided ones on its key; and "Activity". The board only shows: it
takes no answer, starts no task and merges nothing (the owner, 2026-12-01).

Each row that waits says where he answers: at the Mac a click on the row, a card or the task's
header goes to the task's session in agterm, and opens one first when none carries it; on the
phone the row links to the task's thread in his Inbox, and a row of a task with no session has
"Open a session at the Mac". A task opens in a panel beside the view, with its tabs "Overview",
"Criteria and decisions", "Checks and review", "Timeline" and "Artifacts", and "Open the session"
in its header. With the tailnet door on (`/lem serve tailscale`, docs/board.md), the owner opens
the same board on his phone at the address `lem board --no-open` prints as `tailnet_url`.

## The board's server

`/lem serve` and its words run one `lem serve` command each (the table in `SKILL.md`, and "What his
plain words reach" after it), and you say what its JSON says in one line: the board's address
(`url`), and the phone's (`tailscale`) when the door is open. His words on the joined computers
run `lem serve peers`: say each computer of `peers` by its `name`, with whether it answers
(`reachable`), and its `said` when it does not; with no computer joined, say that none is. His
words to stop the server run `lem serve stop`: say whether it stopped (`stopped`), and its `said`
when it did not (no server runs, or another install's server holds the port). `lem serve door on` refuses with the step that is missing (Tailscale not installed,
not signed in, HTTPS off in the admin console): say that step as it is, and nothing else. The door
stays open across restarts, since the machine's settings keep it. A command the owner types in a
terminal with no agent (a remote login) is the app's `lem` by the path an update keeps: the `board
server` row of `lem doctor` gives that line for this computer.

## A reviewer's item

His word to drop an item the reviewer of the proposals filed (`.lem/state/backlog/NAME.md`, whose
button "Copy drop command" on the board copies the line `lem proposals drop PATH`): run `lem proposals drop PATH`, and
say in one line that the item is gone and which proposals keep the drop (`proposals`); it refuses
an item of the backlog folder and one a task holds, and you say the refusal's `why`. His word to start a task from an item is `/lem new PATH` (`stages/new.md`).
