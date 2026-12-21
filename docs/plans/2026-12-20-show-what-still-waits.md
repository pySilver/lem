# Show what still waits

careful: no. No topic of `flow.topics` is in reach: the change reads records and changes only what the board, its task panel and `lem waiting` show, and which rows the board's server sends to the Inbox. It writes no record, no landing step and no merge.

## Acceptance criteria

Size: full, because three rows of the board change, one of them a new kind of wait that the board, `lem waiting` and the Inbox's sender read.

1. When a task that ended with an answer leaves the owner a choice in his Inbox, the board's "Waits for you" and `lem waiting` both list that task as "Pick an option in your Inbox" and count it, and no second message about that row reaches his Inbox.
   1. Task `inbox-link-opens-on-phone` finds no bug and ends; its session puts the choice "Which fix?" in the task's Inbox thread.
   2. The owner opens the board: "Waits for you" shows the task with the words "Pick an option in your Inbox", and the sidebar counts 1.
   3. `lem waiting` lists the task, and its count is 1.
   4. His Inbox holds the message with the choice, and no second message about it.
   - no test: it reaches no topic of `flow.topics` and not the two-release rule (decision 8); a miss shows on the board, where the owner looks.
2. The "Pick an option in your Inbox" row stays until the task's session takes in the owner's answer, a pick or his words, or Lem takes the question back, and a task that ended with no choice never gets the row. Example: he picks "Keep the door off" in his Inbox, the task's session takes his answer, and the next look at the board and at `lem waiting` shows no row for `inbox-link-opens-on-phone`.
   - no test: it reaches no topic of `flow.topics` and not the two-release rule (decision 8); a miss shows on the board, where the owner looks.
3. When the "Waits for you" column holds no task but the sidebar still counts waits, the column says "No task needs your step here", and it says "Nothing waits for you" only when the sidebar counts no wait. Example: task `export-notes` lost its terminal session while it builds, so it stays in Building with the row "No session runs this task"; the sidebar says "Waits for you 1", and the empty column reads "No task needs your step here".
   - no test: it reaches no topic of `flow.topics` and not the two-release rule (decision 8); a miss shows on the board, where the owner looks.
4. A queued task's panel names the tasks that still hold it, by the same rules as the queue that starts it, and never one that already landed or was answered.
   1. A feature waits for `part-one` and `part-two`.
   2. `part-one` landed, and `part-two` still builds.
   3. The panel says "It starts after “Part two” ends", not "Part one".
   4. When a task it waits for was dropped and the task runs with the owner, the panel says that his word starts or ends it; when the task runs alone, the panel names each task it waits for that was not dropped, whatever its state, and with none left it says what it says before this change.
   - no test: it reaches no topic of `flow.topics` and not the two-release rule (decision 8); a miss shows on the board, where the owner looks.
5. The three reported problems leave the backlog with this change: the Inbox choice with no row under "Waits for you", the empty first column that says "Nothing waits for you" beside a count of waits, and the queued task's panel that names a task that already finished.
   - no test: loud: the three files are gone from `docs/backlog/` in the branch's diff.

## How it works

The row of an answered task's choice, at each look of the board and of `lem waiting`:

```mermaid
flowchart TD
  A["The task ended answered"] --> B{"Did its session put a choice in the Inbox?"}
  B -->|"no"| N["No row"]
  B -->|"yes"| C{"Does a question of it still wait?"}
  C -->|"answered or withdrawn"| N
  C -->|"it waits"| R["A row under Waits for you, counted"]
  R --> S["The board's server sends no message for it: the choice is the one message"]
```

## Rules and their places

- **A row of the kind `choice` is a wait the Inbox already holds, so the board's server never sends a message of its own for it.** Search: `UNSENT`, `OWN_NOTE`, `HELD` and `kind ==` over `src/lem/addons/inbox/`, and one layer up, the callers of `waiting.rows` (`src/lem/addons/inbox/source.py`, `src/lem/board/views/owed.py`, `src/lem/board/counts.py`, `src/lem/app/owner/said.py`, `src/lem/app/owner/scope.py`, `src/lem/app/owner/stacks.py`, `src/lem/model/owner/stalled.py`). Places: `UNSENT` in `src/lem/addons/inbox/source.py`, task 1.
- **Each place that names the kinds of a row knows `choice`.** Search: the literal of each kind (`"after_dropped"`, `"blocked"`, `"plan"`) over `src/lem` and `skills/lem/assets`, and `Kind` of `src/lem/model/owner/looks.py`. Places: `Kind` in `src/lem/model/owner/looks.py`; `ORDER` and `rows_of` in `src/lem/model/owner/waiting.py`; `verb` in `src/lem/model/owner/verbs.py`; `YOURS` in `src/lem/board/views/standing.py`; the kinds of `src/lem/app/owner/scope.py`, `src/lem/app/owner/briefs.py`, `src/lem/board/views/panel/inbox.py`, `src/lem/board/views/where.py` and `src/lem/board/views/waits/kinds.py`. All task 1.

## Tasks

1. **The row of an answered task's choice** (criteria 1, 2, and 5 for its item). A task in `answered` gets one row of a new kind `choice` while an ask of its record that went to his Inbox (a receipt, place `inbox`) has a question in the state `open`; none when its questions are answered or withdrawn, or it has no such ask. The row's verb is "Pick an option in your Inbox", and where he answers is the task's Inbox thread. Add `choice` to each place of "Rules and their places", in the order between `blocked` and `plan`, and to `UNSENT` of the Inbox's source, so that no second message goes. Reproduce the case first with the suite's test Inbox (`tests/fakes/inbox.py`, `tests/fakes/plannotator.py`) and the board's fixture of waits (`tests/fixtures/board/waiting.py`): an answered investigation whose choice was put, on the base and then on the branch, and check the four states (open, answered, withdrawn, absent) in a throwaway script or test that is not committed; keep its output in the task directory. Remove the item of this row. Files: `src/lem/model/owner/looks.py`, `src/lem/model/owner/waiting.py`, `src/lem/model/owner/verbs.py`, `src/lem/board/views/standing.py`, `src/lem/addons/inbox/source.py`, and the kind places named above. Tests after: no criterion takes a test (below).
2. **The first column's empty line** (criteria 3, and 5 for its item). In `src/lem/board/views/tasks.py`, the empty words of the column "Waits for you" are "Nothing waits for you" only when the sidebar counts no wait, by the same count as `count_of` of `src/lem/board/counts.py` (the stacks of the rows of what waits and the lines of an open that wait, `seen.lines`); else "No task needs your step here". A parked task is no wait of that count. The phone view reads the same column: check that its empty words follow. Remove the item of this line. Tests after: no criterion takes a test.
3. **The queued task's panel** (criteria 4, and 5 for its item). In `waits_for` of `src/lem/board/views/panel/waiting.py`, name the task that still holds the queued task by the queue's own rules, `waited` and `behind` of `src/lem/model/task/behind.py` (a task that landed or was answered holds it no more, a task that went on in another is waited for in that one, and in a task that runs without the owner the tasks that still run come before a dropped one), in place of `task.after[0]`. Name each task that still holds it, in the order of `after` ("It starts after “Part two” and “Part three” end"). Remove the item of this panel. Tests after: no criterion takes a test.

Each builder looks at what it changed on the board in the state its criteria name, with `take-screenshot`, at the desktop width and at a phone width of 390, the panel too for tasks 1 and 3, and saves each picture in the task directory's `media/`, before and after.

## Decisions

- A new kind of row, `choice`, and not the kind `held`: a `held` row is a hold of a task that did not end, and the Inbox's source sends a message for each such row, which would put the choice in his Inbox twice against his ruling "No question goes to two places".
- The row is only for a task in `answered`: step 4 of `stages/investigate.md` puts a choice only there, and a dropped task's asks are closed at its drop.
- The row stands until his answer is on the task's record, which the session writes when it takes his reply; the board reads no live state of the Inbox. The session of an answered task stays open until his pick and his reply wakes it, so the gap is that session's next turn.
- No test: none of the criteria reaches a topic of `flow.topics` or the two-release rule (a row is no record, and the Inbox's record of what it sent keeps a row's kind as plain text). Each miss shows on the board where the owner looks.

## What it will not verify

- The owner's real Inbox: the reproduction runs with the suite's test Inbox, and no message goes to his.
