# One order rule for the merge line and the queue

careful: yes, because "The landing lets through a change that should not land": the rule decides which task holds the front of the merge line and which open task the server tries to merge first, so a defect in task 2 could let a task merge past the front, on checks of an older base.

## Acceptance criteria

Size: full, because the order decisions of three selectors in two layers move into one rule, and the merge line it decides is in reach of a careful topic.

1. A queued task gets its turn exactly as on main: nothing holds it (no question to the owner, breaker, block or park), and each task it waits for has landed or ended answered, with nothing to merge; in a task that runs without the owner, its session also gets the turn to decide about a task it waits for that was dropped, once nothing else it waits for still runs. When one landing frees two parts of one feature, the part whose heading comes first in the feature gets its turn first.
   1. The feature saved-items has the parts save-endpoint, ios-save-button and android-saved-list, in that order of headings.
   2. ios-save-button and android-saved-list are each queued after save-endpoint.
   3. save-endpoint lands.
   4. At its next look the board's server opens the session of ios-save-button first, then the session of android-saved-list, though android-saved-list sorts first by name.
2. While a task holds the front of the merge line, the board's server tries to merge only that task: with gift-note-in-export at the front, the open task export-notes, approved and green, is not tried.
3. With no task at the front, the server tries first each open task whose checks passed on the base as it is now, then each task that needs new checks, and inside each group the tasks keep the order of their names, as on main.
   1. export-notes and report-dates are open, in that order, and nothing holds the front.
   2. report-dates passed its checks on the current base; export-notes passed its checks on an older base.
   3. The server tries report-dates first, then export-notes.
4. The front of the merge line goes first to a task whose checks already run again on a moved base, and then to the task whose go-ahead to merge came first: the owner's approval that still stands, or the merge agent's verdict that it merges.
   1. The owner approved export-notes at 10:00 and report-dates at 10:05.
   2. The base moves, and report-dates is in its run of the checks on the moved base.
   3. report-dates holds the front until it merges or leaves the line; then export-notes holds it.
5. A landing's run of the checks that another open task waits for goes before the other landings in the machine's line of runs that wait for a place, even when it joined the line later: another task waits for it when that task is queued after it, or when it repairs a red base that task is blocked on. A test run of an agent is never a run that another task waits for.
   1. The checks of repair-red-base and of export-notes wait in the line, export-notes since 10:00 and repair-red-base since 10:02.
   2. report-dates is blocked because the base is red, and waits for repair-red-base.
   3. The run of repair-red-base starts first when a place is free.
6. One pure rule under `src/lem/model/landing/`, which reads and writes nothing and takes every fact as an argument, decides each of these orders: it takes the facts of the open tasks and returns, for each task, what it may do next and why. Whose queue turn comes, which task holds the front of the merge line, which open task the server tries to merge first and which run of the checks goes first each ask it and keep no order decision of their own, so the order a developer sees stays as it was.
7. The tests of the queue's turn, the merge line, the front and the load line that are on main stay unchanged on the branch, and each passes.

## How it works

The callers read the facts as on main and act as on main; only the decision moves.

```mermaid
flowchart LR
  Q["The queue duty reads the records"] --> R["The order rule"]
  M["The merge duty reads the records and the bases"] --> R
  F["Every reader of the front"] --> R
  C["The load gate reads the line and the waits"] --> R
  R --> T["Which queued task gets its turn, in which order"]
  R --> H["Which task holds the front"]
  R --> O["Which open task the server tries first"]
  R --> W["Which run of the checks goes first"]
```

## Tasks

1. **The rule, with the queue's turn.** Make `src/lem/model/landing/order.py`, the one rule: pure functions over facts the caller reads (records, bases, the line, the room), which return for each task its next step and its why. Move into it the decision of `src/lem/board/duties/queue.py`: which queued task's turn came (`turn`: status, hold, `after`, `behind.session_refusal`) and the order of the owed turns (`in_turn`, `placed`, `places_of`, with `feature_parts.parts_of`). `queue.turn` and `queue.in_turn` keep their names and signatures and ask the rule; the waking, the load-line read and the problems stay in `queue.py`. Serves criteria 1, 6 and 7. Proof: `tests/unit/board/duties/test_queue_order.py`, unchanged. Tests after: the case on main already holds the rule's behavior, and a refactor needs no red test to know what to make.
2. **The merge order and the front.** Move into the rule the ranking of the front (`merge_front.front`: the sort by "in its run on the moved base", then the moment of the first authority, then the slug) and the merge order (`merge_order.ordered`: the holder alone, else `merge_recheck.priority` with the existing order kept by a stable sort). `merge_front.front` and `merge_order.ordered` keep their names and signatures and ask the rule; the authority's own facts (`waits`, `holds`, `approved`, `authority`, `stopped`, `resumes`) stay in `merge_front.py`, since each says what one task's record holds, not an order of tasks. Serves criteria 2, 3, 4, 6 and 7. Proof: `tests/unit/landing/test_merge_line.py`, `tests/unit/landing/test_front_*.py`, `tests/unit/landing/test_review_stop_front.py`, `tests/unit/landing/test_merge_approval.py`, `tests/unit/board/duties/test_merge_duty.py`, `tests/unit/board/duties/test_front_duty.py` and `tests/model/test_approval.py`, unchanged. Tests after, for the same reason as task 1.
3. **The demand for checks and the line's order.** Move into the rule which landings another open task waits for (`checks_wanted.waited_for`'s union of `red_base.after_of` over the records, and the mark of `checks_wanted.wanted`: a landing, never a test run, whose task is named) and the order of the machine's line with the start of a run in it (`checks_line.order`, `ours`, `why` and `look`: wanted first, then the moment its wait began, then the task and the repository, within one kind of run; the start when a run is first of its kind and a place of its kind is free, or when no places are counted). `checks_line.py` keeps its records (`Entry`, `Room`, `Look`) and its names `order`, `ours`, `why` and `look` as thin callers of the rule, and `checks_wanted.seen` asks the rule. The reading of each repository's records (`survey.records`, `places.workspace`), the refusal of the run's own repository that does not read and the `Seen` record stay in `checks_wanted.py`. Serves criteria 5, 6 and 7. Proof: `tests/unit/landing/test_two_counts.py`, `tests/unit/landing/test_lent_place.py`, `tests/unit/landing/test_polish_run.py` and `tests/journeys/landing/test_checks.py`, unchanged. Tests after, for the same reason as task 1.

The three tasks share one rule: `order.py` is pure. It imports only `lem.model`, `lem.records` and the standard library, reads no file, clock or process, and takes each fact as an argument, so that import-linter's layers hold (the board and the app call down into the model, never the reverse). The thin callers in the model (`merge_front.py`, `checks_line.py`) import `order.py`, so `order.py` never imports them at run time: it takes their facts as arguments (each task's authority with its moments, each line entry) and names their records only under `TYPE_CHECKING`, so no import cycle forms. Each task builds on the module the task before it left, so they run one after another.

## Decisions

- **The public names stay.** `queue.turn`, `queue.in_turn`, `merge_order.ordered`, `merge_front.front`, `checks_wanted.wanted` and `checks_wanted.waited_for` keep their names and signatures, as thin callers of the rule. The answer it assumes: the tests on main import them, and criterion 7 forbids an edit of those tests. A caller that only asks the rule keeps no order decision of its own (criterion 6).
- **The authority predicates stay in `merge_front.py`.** Whether one task's authority waits, holds or resumes is a fact of that task's record; the rule takes those facts and decides the order. Moving them too would move about 150 lines that decide no order, against "a refactor moves what the ask names".
- **The machine's line order moves into the rule too.** `checks_line.order` ranks the runs of every repository on the machine, across repositories; criterion 6 says the place that decides which run of the checks goes first keeps no order decision of its own, so its sort and its look move into the rule, and `checks_line.py` keeps its records and its names as thin callers. The ask's "free places" is the `Room` the rule takes as a fact. (The first draft of this plan kept the sort in `checks_line.py`; the expert Fable pointed out that criterion 6 as approved does not allow that.)
- **The server's run at the front (9116e8942) keeps its code.** `board/duties/front.py` and the `front_*` modules read `merge_front.front`, which asks the rule after task 2; nothing else of them is an order decision.

## What it will not verify

- No new test: each criterion keeps behavior, and the tests on main hold it; the tester checks, by rule 2 of its standing rules, whether a break of the careful order of task 2 passes every test on the base, and writes a test only then.
- No timing: the rule runs inside a look of the server and of the gate, as the code before it did.
- A gap the experts found: no test on main holds the turn of criterion 1 that a task running without the owner gets to decide about a dropped task (`behind.session_refusal`, `src/lem/model/task/behind.py:63-69`): `tests/unit/board/duties/test_queue_order.py` has no dropped task. Task 1's builder keeps the rule calling `behind.session_refusal`, never `behind.behind`, and the tester reads this gap by rule 2 of its standing rules.
