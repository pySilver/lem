# An untracked backlog item leaves with the task that landed

careful: yes — "Lem writes over something of the developer's: a file in his home or his repository that was there": task 2 removes a file of the owner's main checkout that git does not track, so git cannot give it back when the rule is wrong.

## Acceptance criteria

Size: full, because the cleanup removes a file of the owner's checkout that git cannot give back, and three cases must keep the file.

1. When a task that started from a backlog file nobody committed is merged, Lem deletes that file from the working copy of the person who ran the task, and the pull request shows no change for it.
   1. `docs/backlog/slow-release-tests.md` is in the main checkout, and git does not track it.
   2. The owner types `/lem new docs/backlog/slow-release-tests.md`, and the task opens with that item.
   3. The task lands, and its cleanup runs, by its session or by the board's server.
   4. `docs/backlog/slow-release-tests.md` is gone, and the board's Backlog page no longer shows it.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_item_leaves.py::test_the_cleanup_of_a_landed_task_removes_its_unchanged_untracked_item` in `tests/contract/test_item_leaves.py`
2. An item that the owner changed after the task opened stays after the cleanup, with his change.
   1. The task of criterion 1 opens from `docs/backlog/slow-release-tests.md`.
   2. While the task runs, the owner adds the line "Also the journey tests." to the item.
   3. The task lands, and its cleanup runs.
   4. `docs/backlog/slow-release-tests.md` is still there, with his line.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_item_leaves.py::test_an_item_the_owner_changed_after_the_open_stays_with_his_change` in `tests/contract/test_item_leaves.py`
3. When the owner has committed the item before the task lands, the cleanup leaves it in place, because it removes no file that git tracks.
   1. The task of criterion 1 opens from the untracked `docs/backlog/slow-release-tests.md`.
   2. While the task runs, the owner commits that file to `main`.
   3. The task lands, and its cleanup runs.
   4. The cleanup does not remove `docs/backlog/slow-release-tests.md`.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_item_leaves.py::test_an_item_the_owner_committed_stays_after_the_cleanup` in `tests/contract/test_item_leaves.py`
4. When a task is dropped, or ends without a merge, Lem leaves its uncommitted backlog file exactly as it was.
   1. The task of criterion 1 opens from `docs/backlog/slow-release-tests.md`.
   2. The owner types `/lem drop` for it, and its cleanup runs.
   3. `docs/backlog/slow-release-tests.md` is still there, as it was.
   - test: `.venv/bin/python -I -B tests --level model tests/model/test_item_leaves.py::test_a_task_that_did_not_land_keeps_its_untracked_item` in `tests/model/test_item_leaves.py`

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

1. **The open keeps the item's bytes.** When `lem task open` takes an item of `docs/backlog/` that git does not track in the main checkout, it writes a copy of the item's bytes into the task directory, as `item-at-open.md`. An item that git tracks, a reviewer's item under `.lem/state/backlog/`, an item whose path does not resolve to itself inside the checkout (a link on its way: `docs/backlog` or the file itself a symbolic link, the check of task 2), and a task with no item get no copy. The open reads the bytes in `open.py:created`, under the claim lock, and writes the copy after `workspace.published` wrote the record, only on the call that made the record, with an exclusive create (`open(..., "xb")`): a retry that finds the task made (`open_again.done`, `open_again.existing`), a resumed task and a task opened again write no copy, and a stop between the record and the copy leaves a task with no copy, whose item stays (question 3 of the talk: a file in a task folder before its record makes `store/task_file.py:published` read a task with no record). `item-at-open.md` gets no place in `COMMON` of `model/retention/permitted.py`: the young cut of an ended task waits for the cleanup's end (`app/retention/chosen.py:due`), so the cleanup always finds the copy, and after the cleanup no step reads it, so it goes with the young cut (question 7, the gate's pick). No key of `task.json` changes. Serves criteria 1 to 4. Files: `src/lem/app/tasks/opening.py` or the module of the open that makes the task directory (`src/lem/app/tasks/open.py`), a small module of its own for the copy, and the git read of "is this path tracked" through the existing read-only port (`src/lem/ports/git.py`, `src/lem/adapters/git_cli_reads.py` lists `ls-files` as a read). Tests after: the tester's cases go where the builder puts the copy.
2. **The cleanup of a landed task removes the unchanged untracked item.** In `src/lem/app/landing/clean.py:act`, after `swept` succeeded and before the record ends, a landed task (status `landed`, never `dropped` or `answered`) whose task directory holds `item-at-open.md` removes the file `record.task.backlog_item` names in the main checkout only when all hold: the path is in `docs/backlog/` and resolves to itself inside the checkout (`(checkout / path).resolve()` equals `checkout.resolve() / path`, and the file is no symbolic link: a `docs/backlog` that links to a shared folder outside the checkout keeps its files; question 2), the file is there, git does not track it in the main checkout, its bytes equal the copy's bytes, and no other task that has not ended holds the item (every record other than this task's whose status is not in `model/task/claim.ENDED`, its `backlog_item` compared with this task's by `os.path.normpath` of both, so that `./docs/backlog/a.md` and `docs/backlog/a.md` are one item: a second task opened from the same item after this one landed and before its cleanup keeps its source; question 5, the gate's pick B; `claim.item_holder` and the open stay as they are). The decision is one pure function of those facts in `src/lem/model/landing/` (a new module), and the act is a module of `src/lem/app/landing/`. The git read "is this path tracked in the main checkout's index" is the one task 1 adds: a new read method of the `Git` port (`src/lem/ports/git.py` has none today), as `git ls-files --error-unmatch -- PATH`, which `adapters/git_cli_reads.READS` already counts as a read, with its fake in the tests' git double. The removal never deletes bytes it did not compare (question 4, the gate's pick B, on criterion 2): it first renames the item to a name beside it in the same folder, `docs/backlog/.NAME.removing` (one rename on one disk, a name the board's Backlog does not list), then compares the bytes of that file with the copy, and deletes it only when they are equal. When they differ (the owner saved an edit before the rename), it links the file back to its path, `os.link`, which fails when a new file is at the path; a save after the rename makes a new file at the path, which stays. A restore that fails leaves `.NAME.removing` where it is, and the journal line names it, with the owner's edit in it. The facts of the decision function are read before the rename, and the bytes after it. An item that stays is not an error: the cleanup goes on and ends as today. A removal that the file system refuses (`OSError`, at the rename, the delete or the link) is no refusal of the cleanup either: the cleanup ends, the item stays, and the journal line says why. What the step did goes into the record as one journal line, a `StateNoted` with the task's status `landed` and its `line` ("the backlog item PATH is removed", or "the backlog item PATH stays: REASON"), written in the same `context.write` that ends the landing, as `app/landing/front_end.py` writes a `StateNoted` of the same status; so the session's run, the server's run (`board/duties/clean.py:ran`, which keeps only the record) and a later `lem land clean` that gets the stored result (`app/landing/clean_done.py:stored`) all find it in the task's journal, which the board draws (question 6). `StateNoted` is an entry type both releases read, so no form changes. The printed result of `lem land clean` from the session's own run (`model/landing/clean_items.Outcome`, output only, not the record's `Cleaned`) also names the removed item, or the item that stayed with its reason, as its `say`. A task whose item stays for no reason worth telling (no copy, no item, a task that did not land) writes no line. The cleanup runs through `act` for both the session (`lem land clean`) and the board's server (`clean_server.py`), so one place serves both. Serves criteria 1 to 4. Tests first: each criterion's case is a fact the tester can set up before the code exists, and a red test tells the builder what to make.
3. **The documentation.** `docs/merge.md`, line 92, says "After a merge, Lem updates the ticket and removes the worktree and both copies of the branch." After the change it also removes the untracked backlog item the task started from, when nobody changed it; the sentence leaves that out. `docs/board.md`, "The reviewer's items", says that **Copy start command** starts a task from an item and does not say where the item goes when the task lands. The writer adds that fact to the page where a developer looks for it, in ASD-STE100, and keeps each page's word line in `tests/unit/texts/word_limits.toml`.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its pane's status line; seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`, another family than the defender); the defender, Claude Code, Opus 5.5 at high (its pane's status line). Six turns, within the bound of 4 × 7 + 2 = 30. The say-back agreed with the criteria and the code, so there is no question 1.

The list, as the reviewer gave it:

2. **A `docs/backlog` that links outside the checkout.** A check of the parent's name alone lets the cleanup delete a shared file (`app/tasks/named_item.py:alone`, `in_backlog`). Settled: tasks 1 and 2 take only an item whose path resolves to itself inside the checkout and is no link, as `store/reviewer_items.checkout_path` does (6881362da). Settled by the two, not checked by the review.
3. **An open cut off around the copy.** A file in a task folder before its record makes `store/task_file.py:published` read a task with no record, and a copy written on a retry could hold the owner's later edit. Settled: the copy is written after the record, only by the call that made it, with an exclusive create; a stop before it leaves no copy, and the item stays (6881362da). The reviewer's later case of a partial copy that a later edit matches was refuted as no realistic input and withdrawn. Settled by the two, not checked by the review.
4. **An edit saved between the compare and the unlink.** Design choice. The plan: the cleanup compares the bytes and then removes the file in one function, with nothing between; the window is one `unlink` (the defender's position). The reviewer: the process can be suspended after the read, an editor can save and close meanwhile, and the next unlink removes the saved edit; the window's length is unmeasured; the smallest option is a move aside, a compare, and a restore. Decision 4 of the log, by the gate (checkable on criterion 2, which has no exception for timing): the move aside, the compare and the restore; task 2 now says so.
5. **An old task removes the item a new task holds.** The claim lets a new task take the item once the first task landed (`model/task/claim.item_holder`, `ENDED`), which can be before the first cleanup. Repaired with the guard "keep the item while another task that has not ended holds it" (6881362da). Design choice after the second hold: the reviewer showed that an owner can type `/lem new ./docs/backlog/a.md`, that `named_item.item_of` keeps that spelling, and that `item_holder` compares strings, so the guard misses the second task, and `app/tasks/first_line.py:gathered` then reads a path that is gone. The defender's position: today's claim misses that spelling in the same way, and no path Lem gives uses it. Decision 5 of the log, by the gate (cheap): the cleanup's guard compares the normalized paths; task 2 and the decision "The item a live task holds stays" now say so.
6. **The reason an item stayed is lost when the server cleans up.** `board/duties/clean.py:ran` drops the printed result, and `app/landing/clean_done.py:stored` prints `given(cleaned, None)`. Settled: the step writes a `StateNoted` journal line in the write that ends the landing, as `app/landing/front_end.py` does (6881362da). Settled by the two, not checked by the review.
7. **The copy outlives nothing that reads it.** The repair put `item-at-open.md` into `COMMON` of `model/retention/permitted.py`. The reviewer: `app/retention/chosen.due` already waits for the cleanup's end, so the entry guards nothing before the cleanup, and the promise of recovery for `state.keep_days` has no cite against the ruling "A task's folder keeps a file only when a later step of Lem reads it" (2026-12-13). Design choice, the defender agreeing that the promise has no cite: keep the copy and the promise, or drop both. Decision 3 of the log, by the gate: drop both, on the ruling "A task's folder keeps a file only when a later step of Lem reads it" (The settings, the seats and the tracker, 2026-12-13); task 1 and the first decision now say so.
8. **A committed item does not always leave through the branch.** A commit only on the owner's local base passes `own_item`, since `propose_seen.gathered` reads the task's tip. Settled: the decision now says what the gate covers, and the cleanup leaves a tracked item as criterion 3 says (6881362da). Settled by the two, not checked by the review.

Mechanisms a repair added:

- the check that the item resolves to itself inside the checkout and is no link (question 2), at the cause, on `store/reviewer_items.checkout_path`;
- the copy after the record, by the making call only (question 3), at the cause;
- the keep of an item another live task holds (question 5), a layer over the claim's release at `landed` (`model/task/claim.ENDED`, existing code); the reviewer held it, and the gate's pick compares normalized paths;
- the move aside, the compare and the restore of the removal (question 4, the gate's pick);
- the `StateNoted` journal line of the step (question 6), at the cause;
- `item-at-open.md` in `COMMON` (question 7), a layer over the planner's promise of recovery, which has no cite; the reviewer held it, and the gate's pick removed it.

Raised, not argued: `git ls-files --error-unmatch -- PATH` reads PATH as a pathspec, so a `?` or `*` in an item's name can match a tracked file and make an untracked item read as tracked, which then stays (task 2's tracked read). The review before the pull request checks it as a claim.

Refused as unpriced: none.

What changed in the plan: task 1 (the link check, the copy's place and time, `COMMON`), task 2 (the link check, the keep for a live holder, the tracked read named as a new port method, the journal line), and the decisions "A task with no copy keeps its item", "The item a live task holds stays", "An item behind a link stays" and "A committed item stays with the cleanup; the gate is unchanged".

## Decisions of the plan

- **The bytes of the open live as a copy in the task directory, not as a key of the record.** The ask asks for "the bytes the task opened with"; a copy compares the bytes themselves, needs no new key in `task.json`, and so does not reach the two-release rule. The task directory is not removed with the worktree, and the young cut waits for the cleanup's end (`app/retention/chosen.py:due`), so the cleanup finds the copy; after it, no step reads the copy, and it goes with the young cut. Rests on: `prompts/session.md`, "a file that a later step needs goes there"; the ruling "A task's folder keeps a file only when a later step of Lem reads it" (2026-12-13), which took question 7 of the talk.
- **Only `landed` removes.** The ask names a landed task and a dropped one. An answered task (a question, or a bug that is none) did not build the item's work, so it keeps the item like a dropped one. Rests on: the ask's words, "When Lem cleans up a landed task".
- **"Tracked" is read at the cleanup, in the main checkout's index.** An item that the owner committed while the task ran is tracked at the cleanup, and the cleanup leaves it: the branch's own removal of a tracked item is the way such an item leaves (`model/landing/propose_gates.own_item`). Rests on: the ask, "an item that ... git tracks, stays as today".
- **A committed item stays with the cleanup; the gate is unchanged.** When the owner commits the item while the task runs, the cleanup leaves it, since git tracks it (criterion 3). The propose gate `own_item` asks the branch to delete the item only when the task's tip holds it (`app/landing/propose_seen.py:gathered` builds `in_tip` from the tip): a commit on origin's base that the branch's rebase takes in. A commit on the owner's local base that the task's tip does not hold passes the gate; the pull request shows no deletion, and the item stays tracked on his base, for him to remove (question 8). The owner's yes to the criteria took card 3a, which keeps this rule; this task does not change the gate.
- **A task with no copy keeps its item.** A task opened before this change, a task resumed or opened again from another task (`model/task/resumes.py`, `model/task/again_task.py` copy `backlog_item` but no task directory file), and a task whose item was tracked at the open have no `item-at-open.md`, so the cleanup removes nothing for them; so does a task whose open stopped between its record and its copy. The failure runs toward a file that stays, never toward a file that goes.
- **The item a live task holds stays.** The claim lets a new task take the item as soon as the first task landed (`model/task/claim.item_holder` skips `ENDED`; `tests/unit/task/test_open.py:test_a_backlog_item_an_ended_task_started_from_is_claimed_by_the_new_task`), which can be before the first task's cleanup ran. The cleanup reads every record and keeps the item while another task that has not ended holds it, by any spelling of its path (`os.path.normpath` of both). Rests on: existing code, the claim's release at `landed`, which this task does not change (question 5).
- **An item behind a link stays.** The open copies, and the cleanup removes, only an item whose path resolves to itself inside the main checkout. Rests on: `store/reviewer_items.checkout_path`, which refuses a link outside the reviewer's folder for the same reason (question 2).
- **`lem task keep-item` keeps the item.** It sets `backlog_item` to none (`model/task/item_kept.py`), so the cleanup names no item to remove, and the copy stays unused.

## What it will not verify

- The board's Backlog page after the removal: the page reads the files of `docs/backlog/` at each load (`board/views/backlog/`), so a file that is gone is not shown; no browser case is added for it.
- The board server's own cleanup path end to end: it calls the same `act` (`app/landing/clean_server.py`), and the tests drive `act` or `lem land clean`.
