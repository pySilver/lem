# The board's backlog shows and counts only docs/backlog

careful: yes. Since the owner's correction of breaker 4 the landing removes a file from `docs/backlog` of the main checkout after a merge (criterion 4, decision 6), which reaches the topic "Lem changes a developer's repository without his word"; the plan was recorded as careful: no before that, so the landing's full review reads the code that exists, with no talk (stages/plan.md, a task that becomes careful after its plan).

## Acceptance criteria

Size: full, because the change removes a group, its counts and its marks from several parts of the board's backlog page, and the guides that describe that group.

1. The backlog page lists, counts and searches only the items in `docs/backlog`: its top line and chips match that folder, and a search for a title that exists only in Lem's own state folder, `.lem/state/backlog`, finds nothing. The owner's Keep in a review writes its item into `docs/backlog`.
   1. `docs/backlog` holds 39 items, and `.lem/state/backlog` holds 31 old proposal files of the night, the retro and the scan.
   2. The owner opens the board's backlog page.
   3. The line at the top says "39 items in docs/backlog".
   4. The chip All says 39, and the chips Worth doing, Later, No verdict in the item and Decided against add up to 39.
   5. A search for the title of an old file that no item of `docs/backlog` has finds nothing.
   6. The owner answers Keep on a finding of the next review in his Inbox: a new file is in `docs/backlog`, the page shows it under Later, and the chip All says 40.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_keep.py::test_his_keep_writes_one_item_for_that_finding_alone_and_starts_no_task` in `tests/unit/addons/flow/test_review_keep.py`
   - no test: caught by test_the_release_before_reads_the_home_folder_and_the_scans_of_the_home_review in `tests/contract/test_review_read_by_release.py`, run with `.venv/bin/python -I -B tests --level contract tests/contract/test_review_read_by_release.py::test_the_release_before_reads_the_home_folder_and_the_scans_of_the_home_review`
2. The backlog page shows only the groups Worth doing, Later, No verdict in the item and Decided against: each item sits in the group that its own file names, or in No verdict in the item when its file names none, and no group or mark is left for the old proposals.
   - no test: the groups of the board's backlog page, no topic; the pictures `media/backlog-before.png` and `media/backlog-after.png` of the task's folder show them
3. The change deletes, moves and edits none of the 31 old files in `.lem/state/backlog`, so all 31 are still there after it and the owner does nothing for them; their removal is a later change of its own.
   - no test: the board only stops its read of the old files, and the change adds no write or removal of them; they are files of Lem's own state folder, no file of the developer's, so the change reaches no topic, and the one removal it adds there, of a kept item's copy, is criterion 4's
4. When a task that holds an item the owner's Keep wrote lands, Lem removes that item from `docs/backlog` of the main checkout, and no other file there: an item that git tracks, or that the base holds, stays.
   1. The owner keeps a finding, and `docs/backlog` has a new file that git does not track.
   2. The owner starts a task from that item, and the task lands.
   3. The file is gone from `docs/backlog`, and the backlog page counts one item less.
   4. An item of the same task that git tracks in the main checkout, or that the base holds, is still there.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_landing_git.py::test_after_the_merge_only_the_kept_item_git_does_not_track_leaves` in `tests/contract/test_landing_git.py`

## Tasks

1. **The board reads only the backlog folder.** Serves criteria 1, 2, 3 and 4. Tests after: the change removes code, and the cases it makes false are the board's existing cases of the reviewer's group, which the tester corrects after the code.
   - `src/lem/board/views/backlog/read.py`: `read` reads `place.backlog` alone; `REVIEWER` and the `reviewer` argument go.
   - `src/lem/board/views/backlog_read.py`: `Entry.reviewer` and `Shelved.reviewer` go, with every reader of them: `groups.py` (`REVIEWER`, `refuted`, `reviewer_entries`, `undecided`, and the reviewer's part of `worth_entries`), `view.py` (`reviewer_shelf`, the `REVIEWER` title, the reviewer's words in `NONE`), `summary.py` (the reviewer's part of `holding`), `search.py` (`reviewer_said` and the reviewer's rows), `tags.py` (the mark `undecided`), `holds.py` (the drop line and `HELD_REVIEWER`), `added.py` (the line of who added it, which only a reviewer's item has), `entry.py`, `kept.py` (the reviewer's folder in the stamp and in `Shelved`) and `counts.py` (its docstring).
   - `src/lem/board/inputs/backlog.py`: the docstrings that name the reviewer's items, `Holds.drop` and `Added` when nothing fills them any more.
   - `src/lem/board/prefs.py`: the key `reviewer` of `SHELVES` goes only when a fold cookie that still names it reads as before (the cookie of the release before); else it stays, with one line of why.
   - The template of the backlog page under `src/lem/board/`, where it draws the drop line, the added line or the reviewer's group.
   - After breaker 4 and the owner's correction (decision 11): the owner's Keep (`src/lem/addons/proposals/review_keep.py:kept`) writes its item into the project's backlog folder, `docs/backlog` of the main checkout, at the path the review's record names for it, and the board reads nothing of `.lem/state/backlog`. The read of kept items that commit `8cf346577` added goes again.
   - For one release the Keep also writes the same item into `.lem/state/backlog` by its name, which this release reads nowhere, so the release before still reads a kept cause as there (decision 5).
   - After the merge of a task that holds a kept item, the landing removes the item from `docs/backlog` of the main checkout when git does not track it there and the base does not hold it, with its copy in `.lem/state/backlog`, as `merge_item.py` does for an item of that folder; the notes of a told thread find a kept item in `docs/backlog` too (decision 6).
   - Beside the Keep, it changes nothing under `src/lem/addons/proposals/`, `src/lem/store/reviewer_items.py`, `src/lem/app/tasks/named_item.py` or `src/lem/store/workspace.py`: those commands keep the old files' use for one release (decision 2).
   - Proved by: the board's backlog page on demo data (`tests/fixtures/board/beside.py`) and the unit cases of `tests/unit/board/views/test_backlog_view.py`, which the tester corrects.
2. **The documents.** The writer's task, last. Each document that the change makes false, at least:
   - `docs/board.md`: the key `B` line ("See the reviewer's items") and the part `## The reviewer's items`.
   - `docs/night.md`, line 13: the link to the reviewer's items on the board.
   - `skills/lem/stages/status.md`, lines 89, 123 and 127: the board's "Backlog" with the reviewer's items in a group of their own, and the owner's drop of an item there.
   - Any other guide, stage or prompt text that says the board shows the reviewer's items (a search for "reviewer's item", "state/backlog" and "undecided").

## Decisions

1. **The removal of the 31 old files, and of the code that still reads them, is the work of the release after this one.** The owner's ask: "the old files stay on disk for one release, by the two-release rule, and the release after removes them". This task removes no file; its report names the follow-up task, which the maintaining session opens after the next release: remove `.lem/state/backlog`, `lem proposals drop`, a task's hold of a reviewer's item (`src/lem/app/tasks/named_item.py`, `src/lem/store/workspace.py`) and `src/lem/store/reviewer_items.py` where nothing else needs it.
2. **The commands that read the old folder stay in this release.** `lem proposals drop` and `lem task open` of a reviewer's item still work, so a task that holds such an item lands and cleans up as before. Only the board stops reading the folder. It rests on the two-release rule of `AGENTS.md`: a task that the release before opened with a reviewer's item still lands in this one.
3. **A task that holds an old reviewer's item keeps it.** The task's panel shows its item's path as before; the backlog page no longer lists the item. A verdict writes no new reviewer's item since b8e9af98e (`src/lem/addons/proposals/verdicting.py`: "A pass writes no item"), but the owner's Keep did (`src/lem/addons/proposals/review_keep.py:kept`, into `.lem/state/backlog`): breaker 4 found it in the build, and decision 4 moves it to `docs/backlog`.
4. **The owner's Keep writes its item into `docs/backlog` (breaker 4, decisions 5, 10 and 11 of the record).** His pick A of breaker 4 (read the kept items of `.lem/state/backlog` beside `docs/backlog`) was built in `8cf346577`; his reply in the Inbox then corrected it: "The results of the night run or retro goes into my Inbox - I validate entries from there and if I decide that something is worth doing now or later it goes to `docs/backlog` and affects counter." So the page counts the files of `docs/backlog` alone, and the Keep writes its item there, untracked in the main checkout until a commit or a task takes it (a builder's item, by contrast, is committed on its branch). The Keep is on `main` and in no release yet (b8e9af98e, after 0.4.33), and no release writes a kept item; the release before still reads one by its old place, which decision 5 keeps. A kept item is an ordinary item: `worth: later` puts it in its group. Criterion 1 changed with its record (change 10).
5. **The Keep writes a copy for one release (decision 12 of the record).** The release before reads a kept item by its name in `.lem/state/backlog` (`notes_listed.passed_one` of the release before, held by `test_the_release_before_reads_the_home_folder_and_the_scans_of_the_home_review`); with no copy, a return to it after a Keep files that cause again and asks it again in the Inbox. The copy is no item of this release: its board, its scan and its notes read the item in `docs/backlog`. The follow-up task of decision 1 removes the copy with the 31 old files. Decision 4 first said that the two-release rule asked nothing here; that was wrong, because a released reader reads a kept item at its old place.
6. **A kept item leaves with its task's work (decision 13 of the record).** The kept item is untracked in the main checkout, so no branch removes it, and before this change `merge_item.py` removed a kept item of `.lem/state/backlog` after the merge. The landing now removes the task's own item from `docs/backlog` after the merge when git does not track it and the base does not hold it, and the notes of a told thread reach it there.

## What it will not verify

- The removal of the files in the release after: it is no part of this change.
- The owner's own board on his state: the demo data of the browser case and the unit cases stand for it.
