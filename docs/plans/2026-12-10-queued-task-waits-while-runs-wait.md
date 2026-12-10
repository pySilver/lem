# A queued task waits while runs wait in the load line

careful: yes, because it holds the start of a task, next to the rule that no count of tasks stops a start (the read of the request named this topic; the plan keeps it).

This change is a finding and a request of lem-coord (2026-12-09), not a ruling of the owner. It adds
no bullet to `docs/rulings/rulings.md`, and the pull request says so.

## Acceptance criteria

Size: full, because the board server's turn of a queued task gets a second condition, the task's panel says why it waits, and a document says when a queued task starts.

1. When the task a queued task waits for has landed, Lem starts the queued task one time, and only when none of the checks or test runs that Lem started on this Mac is still in line for a place or for the load; until then, the queued task's panel says that it starts when none of them waits.
   1. Task gift-note-in-export lands; export-notes-in-order is queued after it and has no session.
   2. The checks of another task wait on this Mac for a free place.
   3. Lem opens no session of export-notes-in-order, and its panel says "It starts when no checks or test runs wait on this Mac".
   4. The checks of the other task start.
   5. Lem then opens the session of export-notes-in-order, and it opens no second one later.
2. If the queued task already has an open session that waits, Lem gives that session the start signal under the same rule: one time, and only when none of the checks or test runs that Lem started on this Mac is still in line.
3. If a check or test run stopped because its process crashed, Lem ignores it and starts the queued task at its next check of the queue; a run that still has a live process keeps the queued task waiting with no time limit, and the task's panel says so.

## How it works

```mermaid
flowchart TD
  A["Lem looks at a queued task"] --> B{"Each task before it landed or was answered?"}
  B -->|"no"| W["Its panel: it starts after that task ends"]
  B -->|"yes"| C{"Checks or test runs wait on this Mac?"}
  C -->|"yes"| N["No start now; its panel: it starts when no checks or test runs wait on this Mac"]
  C -->|"no"| D{"Told or opened since it was queued?"}
  D -->|"yes"| E["Nothing more"]
  D -->|"no"| F["Its open session is told to start, or a session opens"]
```

## Tasks

1. **The turn waits for an empty load line.** The queue duty reads the live entries of the
   machine's load line (Lem's home folder, `duty.here.home`, its `load.line/`) under the hold of
   `load.lock`, which it waits for up to 5 seconds (Decisions, the read under `load.lock`), and
   gives no queued task its
   turn (no open, no wake) while one entry is live, of any repository and of either kind (a
   landing's checks or a test run). It reads the line again just before each open or wake it is
   about to give (in `given`, after the check that the wait got no turn yet), never once for the
   whole tick: an open of a session takes seconds, and a run that joined the line during the open
   of one queued task holds the turn of the next. A live entry ends the tick's turns, and the next
   tick reads again. A file whose process ended is no entry, as for each look of
   the gate (`checks_queue.held`). The read lists `load.line/*.json` first: with no file there, or
   no folder, the line is empty, and it takes no lock and makes no folder; only a file in the line
   makes it take `load.lock` and look at each file. The lock guards the look at a file (a look
   takes the file's lock for a moment, and a run that joins at that moment is refused), so a list
   with no file needs none: a run that joins just after it is the same as one that joins just
   after a read under the lock. The test world (`here_of`) names a home folder it does not make,
   so the cases of today with no line stay on this path unchanged. The read goes beside the line's own code
   (`src/lem/app/landing/checks_queue.py`; `LINE` and `LOCK` are in `checks_gate.py`) and the duty
   calls it (`src/lem/board/duties/queue.py`, `tick`). `turn` takes the one queue rule of
   `lem.model.task.behind.waited`, which the panel reads too (Task 2): today it checks each name
   of `after` against `STARTED` and passes over no part that went on in a resumed part
   (`feature_parts.went_on`, `app/tasks/feature.py`, `rejoined`), so a feature whose dropped part
   was resumed and landed never gets its turn while `waited` says it waits for nothing. With one
   rule, the panel's new words are true whenever the line is the one wait left. `turn` keeps its
   other conditions (queued, no hold, a non-empty `after`), and the sync duty (`sync.py`, `waits`)
   keeps calling it: a feature whose turn came is not synced. A unit case: a feature queued after
   a dropped part and the part resumed from it gets its turn once the resumed part landed. The
   docstring of `queue.py` says the new
   condition. Unit cases in `tests/unit/board/duties/test_wakes.py`, on the world of that file
   (`here.home` is Lem's home folder of the test): an open held while a live entry waits and given
   once on the tick after it leaves (criterion 1), a live session's wake held and sent once the
   same way (criterion 2), and for criterion 3 two inputs in one case: a file in the line whose lock
   no process holds, which holds no turn, and a live entry whose `since` is a day before the tick's
   moment, whose lock the test holds, which still holds the turn (an age limit fails it). One more
   case for the bound on the wait: with a file in the line and `load.lock` held by the test, the
   tick gives no turn and shows the problem `queue-line`; once the test lets the lock go, the next
   tick gives the turn and clears it. The bound and the pause are values the case passes in, so
   it does not wait 5 seconds. Serves criteria 1, 2 and 3.
2. **The panel says why a queued task waits.** On a queued task's panel, the line that says what
   it waits for (`src/lem/board/views/panel/waiting.py`, today "It starts after “TITLE” ends" for
   every queued task with an `after`) says "It starts when no checks or test runs wait on this
   Mac" once each task before it landed or was answered (`lem.model.task.behind.waited`, as
   `panel/opening.py` reads it), and keeps its words while one has not. A unit case of each of the
   two words, at the level the board's views already test them.

   The panel reaches that line only when the task has no row of the owner's
   (`waiting.waits_for` takes the rows first). Today a queued task whose tasks before it ended,
   with no live session, two minutes after its open, gets the row "No session runs this task"
   (`model/owner/need.py`, `needs_agent`, its `queued` branch; `GRACE` counts from `Task.opened`
   for a queued task), in "Waits for you" and on its panel, for as long as the server has not
   opened its session: today one tick of 20 seconds, after this change the whole load wait. So
   the `queued` branch of `needs_agent` changes its rule: a queued task needs its session once
   the server gave it its turn, a `queue` open or wake of its session at `Task.since` or after
   (the acts `board/duties/wakes.since` reads with `TURN`). Before that the step is the
   server's, not a session's, as for a cleanup the server takes (`due.actor_of`). The owner's
   look (`model/owner/looks.py`, `Look`) gets that fact as a field, which
   `app/owner/looking.py`, `look_of`, fills from the task's session acts that it already reads
   for the guard's stop (`sessions.stop_of`); a `Look` is built at each read and never written,
   which the builder confirms before it adds the field. A unit case of `need`: no row while the
   turn is not given, and the row `gone` once a `queue` open is on record and the session is
   gone past `GRACE`. Serves criterion 1.
3. **The documents say when a queued task starts.** `skills/lem/SKILL.md`: the paragraph of the
   board's server ("opens the session of a queued task when the task it waited for landed or was
   answered") and the row `queued` of the table of states, which say the turn comes when the task
   before it landed or was answered; both add that no checks or test runs wait on the machine.
   `docs/flow.md`, "Many tasks at once": one short paragraph in ASD-STE100 that says a queued task
   starts only when no checks or test runs that Lem started wait in the line, of any project on
   the Mac, and that its panel says so. It names each wait of the line that the section already
   tells: for a place, for the load, and, for a landing, for the 60 seconds after the last landing
   start (`checks_spacing.turned`), so a reader who sees a free place and a low load still knows
   why a queued task waits. Serves no criterion.

## Decisions

- **The open and the wake of a live session both wait.** The ask left this to the design. The
  wake starts the same work as an open: a queued task's session, woken or opened, makes its
  worktree (`uv sync --locked` and `npm ci` here) and starts a lead and builders. The session
  alone, idle, costs little next to that. One check in `given`, just before each turn is given (Task
  1), holds both, so the code has one rule. Undo: give `given` the check only where no session lives.
- **Every live entry counts, of every repository and of both kinds.** The line is one for the
  machine (`model/landing/checks_line.py`), and the ask names its live entries. An entry is in
  the line only while its run waits: behind the first of its kind, for a place, for the load, or,
  for a landing, for the gap after the last landing start.
- **The server reads the line under `load.lock`, and waits for it up to 5 seconds.** A look takes
  the lock of an entry's file for a moment (`checks_queue.held`); a run that joins the line at that
  moment is refused (`checks_queue.joined`, the refusal `line`). Each look of the gate holds
  `load.lock` for that reason, and so does the server's read. Each holder holds it for one look or
  one free of a place (`checks_gate.Gate.looked`, `Gate.freed`, `checks_place.inside`), so the
  wait is short, and each tick reads the line. The plan first took the lock only when free; the
  dialectic of criterion 3 found that a tick could then miss the start it promises.
  The wait has a bound (plan talk, question 1): a look of the gate reads the records of each
  repository in the line under the lock (`checks_wanted.wanted`), and the duties of every
  workspace run one after another in one loop (`board/duties/runner.py`, `ticked`), so a wait
  with no bound in workspace A would wait on a read of workspace B and hold back each duty and
  workspace after it. The read tries the lock (`locks.tried`) again every 0.1 seconds for up to
  5 seconds (an unmeasured estimate: several looks of the gate, which each read records of a few
  repositories). At the bound it gives no turn on that tick and shows the board's problem
  `queue-line` (`duty.show`, one line in the server's log), which the next read that gets the
  lock clears, as `wakes.known` does for the sessions. The tick after it reads again, so a
  crashed run's file still leaves at the first read that gets the lock (criterion 3).
- **The panel says why the task waits; the board shows nothing else new, and drops one row.** The
  row "No session runs this task" of a queued task waits for the server's turn (Task 2), since
  before it the step is the server's. A file whose process
  ended leaves the line at the next look, so the wait ends when the runs that wait start. One check
  run takes 273 to 427 seconds (the ask's numbers, 2026-12-09). The panel's line is the one place
  that said what the task waits for, and it would say a task it waits for that already ended
  (criterion 1, the dialectic's pick).
- **The harm without it, and its cost on a small task** (the lessons file, `interview:`). Without
  it, the server opened two sessions with their worktree setups at 23:59 UTC on 2026-12-08 while
  the load of the Mac was above 40 and 17 runs waited (the ask's numbers; that these setups
  caused the load is lem-coord's reasoning, not a measurement). With it, a queued task starts
  later by the wait of the runs before it in the line: with `load.slots = 1`, one landing that
  waits for the place adds up to one check run. A task that is not queued waits for nothing new.
- **The owner's own start does not wait.** "start SLUG now" (`lem task start`, which takes any
  queued task, `src/lem/app/tasks/start.py`, then `lem session wake --why owner`) does not pass
  through the queue duty, and this plan does not touch it.
- **No time limit for a run that lives.** A run holds its place and its entry by the life of its
  process, with no age (`checks_place.py`, `checks_queue.py`), and no case on record names the
  harm a limit would prevent (criterion 3, the dialectic's pick).

## What it will not verify

- The load of the Mac after the change: no run of many tasks at once is part of the task.
- That the worktree setups caused the load of 2026-12-08: that is lem-coord's reasoning, not
  measured.
- A line that stays full for hours, which keeps a queued task from its turn for as long: no
  case makes it, and the plan adds no limit for it; the panel says why the task waits, and the
  owner's "start SLUG now" starts it.
