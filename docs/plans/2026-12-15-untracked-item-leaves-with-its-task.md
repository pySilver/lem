# An untracked backlog item leaves with the task that landed

careful: yes — "Lem writes over something of the developer's: a file in his home or his repository that was there": task 2 removes a file of the owner's main checkout that git does not track, so git cannot give it back when the rule is wrong.

## Acceptance criteria

Size: full, because the cleanup removes a file of the owner's checkout that git cannot give back, and three cases must keep the file.

1. When a task that started from a backlog file nobody committed is merged, Lem deletes that file from the working copy of the person who ran the task, and the pull request shows no change for it.
   1. `docs/backlog/slow-release-tests.md` is in the main checkout, and git does not track it.
   2. The owner types `/lem new docs/backlog/slow-release-tests.md`, and the task opens with that item.
   3. The task lands, and its cleanup runs, by its session or by the board's server.
   4. `docs/backlog/slow-release-tests.md` is gone, and the board's Backlog page no longer shows it.
2. An item that the owner changed after the task opened stays after the cleanup, with his change.
   1. The task of criterion 1 opens from `docs/backlog/slow-release-tests.md`.
   2. While the task runs, the owner adds the line "Also the journey tests." to the item.
   3. The task lands, and its cleanup runs.
   4. `docs/backlog/slow-release-tests.md` is still there, with his line.
3. When the owner has committed the item before the task lands, the cleanup leaves it in place, because it removes no file that git tracks.
   1. The task of criterion 1 opens from the untracked `docs/backlog/slow-release-tests.md`.
   2. While the task runs, the owner commits that file to `main`.
   3. The task lands, and its cleanup runs.
   4. The cleanup does not remove `docs/backlog/slow-release-tests.md`.
4. When a task is dropped, or ends without a merge, Lem leaves its uncommitted backlog file exactly as it was.
   1. The task of criterion 1 opens from `docs/backlog/slow-release-tests.md`.
   2. The owner types `/lem drop` for it, and its cleanup runs.
   3. `docs/backlog/slow-release-tests.md` is still there, as it was.

## How it works

```mermaid
flowchart TD
  A["The cleanup of a task runs"] --> B{"Did the task land?"}
  B -->|"no: dropped or answered"| K["The item stays"]
  B -->|"yes"| C{"Did the open keep a copy of an untracked item?"}
  C -->|"no"| K
  C -->|"yes"| D{"Is the item still in the main checkout?"}
  D -->|"no"| N["Nothing to remove"]
  D -->|"yes"| E{"Does git track it now?"}
  E -->|"yes"| K
  E -->|"no"| F{"Are its bytes the bytes of the copy?"}
  F -->|"no"| K
  F -->|"yes"| R["The cleanup removes the item"]
```

## Tasks

1. **The open keeps the item's bytes.** When `lem task open` takes an item of `docs/backlog/` that git does not track in the main checkout, it writes a copy of the item's bytes into the task directory, as `item-at-open.md`. An item that git tracks, a reviewer's item under `.lem/state/backlog/`, and a task with no item get no copy. No key of `task.json` changes. Serves criteria 1 to 4. Files: `src/lem/app/tasks/opening.py` or the module of the open that makes the task directory (`src/lem/app/tasks/open.py`), a small module of its own for the copy, and the git read of "is this path tracked" through the existing read-only port (`src/lem/ports/git.py`, `src/lem/adapters/git_cli_reads.py` lists `ls-files` as a read). Tests after: the tester's cases go where the builder puts the copy.
2. **The cleanup of a landed task removes the unchanged untracked item.** In `src/lem/app/landing/clean.py:act`, after `swept` succeeded and before the record ends, a landed task (status `landed`, never `dropped` or `answered`) whose task directory holds `item-at-open.md` removes the file `record.task.backlog_item` names in the main checkout only when all hold: the path is in `docs/backlog/`, the file is there, git does not track it in the main checkout, and its bytes equal the copy's bytes. The decision is one pure function of those facts in `src/lem/model/landing/` (a new module), and the act is a module of `src/lem/app/landing/`. An item that stays is not an error: the cleanup goes on and ends as today. A removal that the file system refuses (`OSError`) is no refusal of the cleanup either: the cleanup ends, and its printed result says that the item stayed and why. The printed result of `lem land clean` (`model/landing/clean_items.Outcome`, output only, not the record's `Cleaned`) names the removed item, or the item that stayed with its reason. The cleanup runs through `act` for both the session (`lem land clean`) and the board's server (`clean_server.py`), so one place serves both. Serves criteria 1 to 4. Tests first: each criterion's case is a fact the tester can set up before the code exists, and a red test tells the builder what to make.
3. **The documentation.** `docs/merge.md`, line 92, says "After a merge, Lem updates the ticket and removes the worktree and both copies of the branch." After the change it also removes the untracked backlog item the task started from, when nobody changed it; the sentence leaves that out. `docs/board.md`, "The reviewer's items", says that **Copy start command** starts a task from an item and does not say where the item goes when the task lands. The writer adds that fact to the page where a developer looks for it, in ASD-STE100, and keeps each page's word line in `tests/unit/texts/word_limits.toml`.

## Decisions of the plan

- **The bytes of the open live as a copy in the task directory, not as a key of the record.** The ask asks for "the bytes the task opened with"; a copy compares the bytes themselves, needs no new key in `task.json`, and so does not reach the two-release rule. The task directory is not removed with the worktree and keeps the file for `state.keep_days` (30 days by default), so the owner can still read the item's text after the cleanup removed it. Rests on: `prompts/session.md`, "a file that a later step needs goes there"; `lem settings show` gives `state.keep_days: 30`.
- **Only `landed` removes.** The ask names a landed task and a dropped one. An answered task (a question, or a bug that is none) did not build the item's work, so it keeps the item like a dropped one. Rests on: the ask's words, "When Lem cleans up a landed task".
- **"Tracked" is read at the cleanup, in the main checkout's index.** An item that the owner committed while the task ran is tracked at the cleanup, and the cleanup leaves it: the branch's own removal of a tracked item is the way such an item leaves (`model/landing/propose_gates.own_item`). Rests on: the ask, "an item that ... git tracks, stays as today".
- **A committed item still leaves through the branch, as today.** When the owner commits the item to the base while the task runs, the propose gate `own_item` asks the branch to delete it in a commit of its own, so the diff shows the deletion and the merge takes it off the base. The owner's yes to the criteria took card 3a, which keeps this rule; this task does not change the gate.
- **A task with no copy keeps its item.** A task opened before this change, a task resumed or opened again from another task (`model/task/resumes.py`, `model/task/again_task.py` copy `backlog_item` but no task directory file), and a task whose item was tracked at the open have no `item-at-open.md`, so the cleanup removes nothing for them. The failure runs toward a file that stays, never toward a file that goes.
- **`lem task keep-item` keeps the item.** It sets `backlog_item` to none (`model/task/item_kept.py`), so the cleanup names no item to remove, and the copy stays unused.

## What it will not verify

- The board's Backlog page after the removal: the page reads the files of `docs/backlog/` at each load (`board/views/backlog/`), so a file that is gone is not shown; no browser case is added for it.
- The board server's own cleanup path end to end: it calls the same `act` (`app/landing/clean_server.py`), and the tests drive `act` or `lem land clean`.
