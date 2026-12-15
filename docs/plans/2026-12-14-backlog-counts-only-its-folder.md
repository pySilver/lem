# The board's backlog shows and counts only docs/backlog

careful: yes. The plan was recorded as careful: no, and became careful when criterion 4 made the landing remove a file from `docs/backlog` of the main checkout after a merge, which reached the topic "Lem changes a developer's repository without his word". The owner's Repair took criterion 4 and that removal out of this task (decision 15 of the record, change 16), so the change removes no file of `docs/backlog`, and its Keep writes there only on the owner's own pick. The call stays careful, so that the fresh review after the Repair reads the change with the same set as the rounds before it, with no talk (stages/plan.md, a task that becomes careful after its plan).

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
2. The backlog page shows only the groups Worth doing, Later, No verdict in the item and Decided against: each item sits in the group that its own file names, or in No verdict in the item when its file names none, and no group or mark is left for the old proposals.
   - no test: the groups of the board's backlog page, no topic; the pictures `media/backlog-before.png` and `media/backlog-after.png` of the task's folder show them
3. The change deletes, moves and edits none of the 31 old files in `.lem/state/backlog`, so all 31 are still there after it and the owner does nothing for them; their removal is a later change of its own.
   - no test: the board only stops its read of the old files, and the change adds no write or removal of them; they are files of Lem's own state folder, no file of the developer's, so the change reaches no topic; the Keep's copy of a kept item that it adds there stays until the release after removes the old folder's files (decision 6)

## Tasks

1. **The board reads only the backlog folder.** Serves criteria 1, 2 and 3. Tests after: the change removes code, and the cases it makes false are the board's existing cases of the reviewer's group, which the tester corrects after the code.
   - `src/lem/board/views/backlog/read.py`: `read` reads `place.backlog` alone; `REVIEWER` and the `reviewer` argument go.
   - `src/lem/board/views/backlog_read.py`: `Entry.reviewer` and `Shelved.reviewer` go, with every reader of them: `groups.py` (`REVIEWER`, `refuted`, `reviewer_entries`, `undecided`, and the reviewer's part of `worth_entries`), `view.py` (`reviewer_shelf`, the `REVIEWER` title, the reviewer's words in `NONE`), `summary.py` (the reviewer's part of `holding`), `search.py` (`reviewer_said` and the reviewer's rows), `tags.py` (the mark `undecided`), `holds.py` (the drop line and `HELD_REVIEWER`), `added.py` (the line of who added it, which only a reviewer's item has), `entry.py`, `kept.py` (the reviewer's folder in the stamp and in `Shelved`) and `counts.py` (its docstring).
   - `src/lem/board/inputs/backlog.py`: the docstrings that name the reviewer's items, `Holds.drop` and `Added` when nothing fills them any more.
   - `src/lem/board/prefs.py`: the key `reviewer` of `SHELVES` goes only when a fold cookie that still names it reads as before (the cookie of the release before); else it stays, with one line of why.
   - The template of the backlog page under `src/lem/board/`, where it draws the drop line, the added line or the reviewer's group.
   - After breaker 4 and the owner's correction (decision 11): the owner's Keep (`src/lem/addons/proposals/review_keep.py:kept`) writes its item into the project's backlog folder, `docs/backlog` of the main checkout, at the path the review's record names for it, and the board reads nothing of `.lem/state/backlog`. The read of kept items that commit `8cf346577` added goes again.
   - For one release the Keep also writes the same item into `.lem/state/backlog` by its name, which this release reads nowhere, so the release before still reads a kept cause as there (decision 5).
   - After the merge of a task that holds a kept item, this change removes nothing of `docs/backlog`: the cleanup of the task untracked-item-leaves-with-its-task removes the item when nobody changed it (decision 6). Its copy in `.lem/state/backlog` stays; `merge_item.py` removes a reviewer's item of `.lem/state/backlog` as on the base. The notes of a told thread find a kept item in `docs/backlog` too (decision 6).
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
4. **The owner's Keep writes its item into `docs/backlog` (breaker 4, decisions 5, 10 and 11 of the record).** His pick A of breaker 4 (read the kept items of `.lem/state/backlog` beside `docs/backlog`) was built in `8cf346577`; his reply in the Inbox then corrected it: "The results of the night run or retro goes into my Inbox - I validate entries from there and if I decide that something is worth doing now or later it goes to `docs/backlog` and affects counter." So the page counts the files of `docs/backlog` alone, and the Keep writes its item there, untracked in the main checkout until a commit or a task takes it (a builder's item, by contrast, is committed on its branch). The Keep was on `main` and in no release (b8e9af98e, after 0.4.33) when this was decided; release 0.4.34 then shipped it, and decision 7 moves what its Keep wrote. The release before still reads a kept item by its old place, which decision 5 keeps. A kept item is an ordinary item: `worth: later` puts it in its group. Criterion 1 changed with its record (change 10).
5. **The Keep writes a copy for one release (decision 12 of the record).** The release before reads a kept item by its name in `.lem/state/backlog` (`notes_listed.passed_one` of the release before, held by `test_the_release_before_reads_the_home_folder_and_the_scans_of_the_home_review`); with no copy, a return to it after a Keep files that cause again and asks it again in the Inbox. The copy is no item of this release: its board, its scan and its notes read the item in `docs/backlog`. The follow-up task of decision 1 removes the copy with the 31 old files. Its break, kept as `breaks/criterion-1.patch` in the task directory, fails that unchanged contract case, run with `.venv/bin/python -I -B tests --level contract tests/contract/test_review_read_by_release.py`. Decision 4 first said that the two-release rule asked nothing here; that was wrong, because a released reader reads a kept item at its old place.
6. **This change removes no kept item of `docs/backlog` after its task lands (decision 15 of the record).** The kept item is untracked in the main checkout, so no branch removes it, and on the base `merge_item.py` removed a kept item of `.lem/state/backlog` after the merge. This task first removed the task's own item from `docs/backlog` after the merge (decision 13 of the record, criterion 4); the owner's Repair took that removal out (decision 15, change 16), since the task untracked-item-leaves-with-its-task builds it with a safer rule: the open keeps the item's bytes, and the cleanup removes the file only when its bytes are unchanged and git does not track it. So this change removes no file of `docs/backlog`. That task landed first (`b2dc92a2b`), and this branch is rebased on it: the cleanup after the merge of a task from a kept item removes the item when its bytes are those of the task's open, git does not track it and no other open task holds it (`app/landing/item_leaves.py`); else it stays, and the owner may delete it himself. The Keep's copy in `.lem/state/backlog` stays too, harmless until the release after removes the old folder's files (decision 1). The notes of a told thread find a kept item in `docs/backlog`, and leave its copy out (`noted_items.py`).

7. **The board's look moves a kept item that release 0.4.34 wrote into `docs/backlog`, once (the owner's fourth repair list, after the merge agent's read of `bc9c37774`).** The owner released 0.4.34 (`ad3117617`) while this task waited, and its Keep writes the kept item into `.lem/state/backlog/NAME` alone, with its finding in `review/findings.json` naming it there. After this change the board and the night do not read that folder, while the judge still reads the item there and counts the finding as kept, so a finding kept on 0.4.34 would show nowhere. The two-release rule asks this release to read what 0.4.34 writes. So the first step of each look of the board server at the Inbox (`addons/inbox/kept_moves.py`, before the owner's notes and picks) writes the bytes of such an item unchanged at `docs/backlog/NAME`, never over a file that is there, then names that path in the finding, as this release's Keep writes it (`addons/proposals/kept_moved.py`). A finding of `findings.json` that is kept, with its item in `.lem/state/backlog`, chooses the item: an old proposal file of that folder has no such finding, whatever its head names, so it never moves. The file in `.lem/state/backlog` stays, which the release before reads by its name and this release reads as the Keep's copy (decision 5). The move leaves out an item whose file there is gone, a link or no item of its finding (the guard of the Keep, as `kept_moved.own` reads it), and an item that a task which has not ended holds at its old path: that task's landing removes the file (`merge_item.py`), as on 0.4.34. An item whose name in `docs/backlog` holds another file stays, and the server's log says why. The pass's day record keeps its old path, since no record is rewritten (`record.py`). A pass that this release records names `.lem/state/backlog/NAME` too, as on 0.4.34 (`planning.passed_items`): so a Keep on 0.4.34 of a finding that a build of this change passed writes its item there and records that path in the finding, and the move takes it (review 1, must-fix 2). This release's Keep still writes the item at `docs/backlog/NAME` (`item_files.kept_path`).

## The readers of a kept item

A kept item is an item whose head names its `proposals`: the owner's Keep wrote it. On the base it
lived in `.lem/state/backlog`; now it lives in `docs/backlog`, beside the items a builder files,
untracked in the main checkout. Each reader of either folder, what it did with a kept item on the
base, and what it does now (the repair of review 1's must-fix 1, the owner's Repair after round 3):

1. **The night** (`skills/lem/stages/night.md` step 2 and its report; `docs/night.md`; the `night`
   row of `skills/lem/commands.md`; "A reviewer's item" of `skills/lem/stages/status.md`). Base: it
   never took an item of the state folder, which waited for the owner's start. At round 3 it took a
   kept item like any other `worth: later` item. Now: restored. It leaves out an item whose head
   names its `proposals`, its report names it as kept by his Keep, and it still takes a builder's
   `worth: later` item (the ruling on Lem's agreed paths).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_night_texts.py` in
     `tests/unit/texts/test_night_texts.py`. No code chooses the night's candidates, so the case
     reads step 2's text and the builders' item format.
2. **The retro, the night's proposals and the scan, and the reviewer's dedupe of a new finding**
   (`prompts/proposals.md` rule 1, `stages/learn.md`, `stages/scan.md`, `planning.py`,
   `judging.item_there`, `item_files.item_file`). Base: a pass whose kept item was there was
   refuted as kept; one whose item was gone came back. Now: the same, with the item read in
   `docs/backlog`. Two sentences that said the landing removes the item are corrected.
3. **The review's message** (`review_message.py`: "which the owner starts as a task"). Base: true.
   Now: true again, with the night restored. Its line of a finding that came back
   (`review_again.line_of`) says the work landed; on the base only a landing removed a kept item,
   and now the cleanup after a task's merge removes it, or the owner deletes it. The line is false
   when he deleted it: the item
   `docs/backlog/a-kept-finding-the-owner-deleted-comes-back-as-work-that-landed.md` holds it.
4. **The notes of his Inbox** (`notes_open.py`, `note_writes.py`, `noted_items.py`,
   `notes_listed.py`). Base: a note on a kept proposal went into its item. Now: the same, into the
   item in `docs/backlog`, never its copy.
5. **The board's backlog page, its count and "Copy start command"** (`board/views/backlog/`,
   `frame/backlogged.py`). Base: the reviewer's group, counted on the key B while undecided, with
   start and drop buttons. Now: an item under Later, counted with the folder, with the start
   button. Changed by the owner's words (criterion 1, decision 4).
6. **`lem proposals drop`** (`drop_checks.py`, `dropping.py`). Base: it dropped a kept item and
   kept his no in the day's record. Now: it refuses a kept item in `docs/backlog`. The copy's
   path drops the copy and keeps his no, since the pass's record names that path for the release
   before (decision 7), and the item in `docs/backlog` stays; `stages/status.md` tells the session
   never to use the copy's path. Not restored: by decision 6, the cleanup after a task's merge
   removes the file, or the owner deletes it himself, and a removal of a file of `docs/backlog` is
   the work his Repair moved to the task untracked-item-leaves-with-its-task.
7. **`lem task open`** (`named_item.py`, `workspace.published`). Base: it held a kept item of the
   state folder. Now: it holds the kept item of `docs/backlog`, which is there, tracked or not.
   The owner's start works the same.
8. **The landing after the merge** (`merge_item.py`). Base: it removed the task's kept item. Now:
   it removes only a reviewer's item of `.lem/state/backlog`, and the cleanup of the task
   untracked-item-leaves-with-its-task removes the kept item of `docs/backlog` when nobody changed
   it (decision 6, the owner's Repair).
9. **The polish pass, the removal of the task's item, the `own-item` step and the fast track's
   builder** (`polish_brief.tracked`, `landing-polish.md` step 6, `landing-item.md`,
   `propose_gates.py`, `prompts/small.md` step 6, the `item:` line of `stages/new.md`). Base: no
   `item` for a kept item. Now: `item` names it, and the branch does not hold an untracked item, so
   no branch removes it; the cleanup after the merge does (decision 6).
10. **The search for an open item before a filing** (rule 6 of `agents/lem-builder.md`, the polish
    pass, the review, `lem land alike`, `file` and `propose`: `app/landing/backlog.py`,
    `backlog_elsewhere.py`, `filing_commits.py`, `filing_fixed.py`, `clean_items.py`). They read
    the backlog folder through git, at the base or a branch. An untracked kept item is no file
    there, as an item of the state folder was not. The same.
11. **The question gate's judge** (`skills/lem-gate/references/judge.md`). Base: it did not read
    the state folder. Now: it reads a kept item in `docs/backlog` as a place where a question is
    framed. Not restored: the judge only reads, a kept item records the owner's own Keep, and only
    a ruling makes a verdict `decided`.

### A kept item that release 0.4.34 wrote

Before the board's look moves it (decision 7), such an item is in `.lem/state/backlog` alone, and
each reader reads it as 0.4.34 does, or not at all. After the move, each reader above reads it as an
item this release's Keep wrote, with one difference: its day record names the old path. Reader by
reader, what the move changes:

1. **The night**: before, it does not see the item, as on 0.4.34. After, it reads the item in
   `docs/backlog`, leaves it out by the `proposals` of its head, and names it in its report.
2. **The retro, the night's proposals, the scan and the reviewer's dedupe** (`judging.item_there`,
   `notes_listed.passed_one`): before, they read the item in `.lem/state/backlog` by the path of its
   finding, so the finding stays kept. After, they read it in `docs/backlog`; when the owner deletes
   it there, the finding comes back, whatever the copy holds.
3. **The review's message and `review_again.line_of`**: they read the item by its file name, which
   the move keeps. Unchanged.
4. **The notes of his Inbox** (`noted_items.py`): before, a note goes into the item in
   `.lem/state/backlog`, which no kept finding names in `docs/backlog` yet. After, it goes into the
   item in `docs/backlog`, and the file in `.lem/state/backlog` is the copy, left out.
5. **The board's backlog page and its count**: before, the item is not on the page. After, it is
   under Later, counted with the folder, with the start button.
6. **`lem proposals drop`**: before, the drop of `.lem/state/backlog/NAME` drops the item and keeps
   his no, as on 0.4.34. After, it refuses the path in `docs/backlog`, as for every kept item; the
   copy's path still drops the copy and keeps his no, since the day record names that path, and the
   item in `docs/backlog` stays. `stages/status.md` tells the session never to use the copy's path.
7. **`lem task open`**: a task opened on 0.4.34 from `.lem/state/backlog/NAME` holds that path, and
   the move leaves the item out while the task has not ended. After the move, a new task holds the
   item in `docs/backlog`.
8. **The landing after the merge** (`merge_item.py`): a task that holds the old path removes the
   file there, so the move never takes it. A moved item goes at the cleanup of the task
   untracked-item-leaves-with-its-task, as every kept item of `docs/backlog`.
9. **The polish pass, the removal of the task's item, the `own-item` step and the fast track's
   builder**: after the move, as for every kept item of `docs/backlog`.
10. **The search for an open item before a filing**: through git, where an untracked item is no
    file. Unchanged.
11. **The question gate's judge**: after the move, it reads the item in `docs/backlog`.

- test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_kept_moves.py::test_an_item_kept_on_the_release_before_moves_into_the_backlog_once`
  and `::test_an_old_proposal_file_of_the_reviewers_folder_stays_where_it_is` in
  `tests/unit/addons/flow/test_kept_moves.py`.

## The readers of an item that does not read

Since this change, Lem's code reads the head of every item of `docs/backlog`, and a person writes
items there too. One item may not read: a day that does not exist (`added: 2026-02-30`, a
`ValueError` of YAML) or bytes that are not UTF-8 (a `UnicodeDecodeError`, a `ValueError` too).
The repair of the merge agent's finding (the filed item, removed with the fix) makes such an item
an empty head in `heads.read`, with one warning of the log that names the file and why, once in a
process; `heads.head_of` gives the empty head for a head that does not read. Each reader, what
one such item did to it at tip `3fa2adc1b`, and what it does now:

1. **The Inbox look's notes** (`inbox/notes.step`, `notes_open.undecided`,
   `noted_items.item_heads`), which read every head while a told send of a thread of its own is
   there. Then: the `ValueError` went past the step, which catches a fault, a refusal and an
   `OSError` only, and `workspace.tick` stopped before his Keep and Drop picks (`picks.step`).
   Now: the item names no proposal, the log names it, and the look goes on to his picks.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_review_picks.py::test_an_item_that_does_not_read_stops_no_look_and_the_log_names_it`
     in `tests/unit/addons/flow/test_review_picks.py`.
2. **The writes of his notes** (`note_writes.shelf_of`, through `noted_items.item_heads`). Then:
   the same stop. Now: a note on the proposal of such an item is written nowhere, one line of the
   server's log, as for an item that is gone.
3. **The reads of one kept item by its path**: the judge (`judging.item_there`), `lem proposals
   list` (`notes_listed.passed_one`) and the Keep (`review_keep.own`). Then: a fault of the
   command, or of the picks' step, which stopped the look the same way. Now: the judge and the
   list read the item as not there, the Keep writes over no byte of it and refuses with why, and
   the log names it.
4. **The reads of the state folder's items** (`planning.planned`, `told_plan.refuted_paths`,
   `notes_listed.refuted_items`, `noted_items.reviewers`): files Lem writes, through the same
   `heads.read`, so the same. `lem proposals drop` reads one item of the state folder by
   `drop_checks.present`, which this change does not touch.
5. **The board's backlog page and its count** (`board/views/backlog/read.py` and `head.py`), its
   own read, as on the base: a head that does not read is an item that says "This item cannot be
   read" with why, counted with the folder; bytes that are not UTF-8 read with each bad byte
   replaced. Unchanged.
6. **The night**: no code of Lem reads the heads for it, and `lem task open --item` reads no head;
   its agent reads each file. Unchanged.
7. **The landing's reads of the backlog folder** (`app/landing/backlog.py`, `propose_items.py`):
   through git at the base or a branch, which this change does not point anywhere new. Unchanged.

## What it will not verify

- The removal of the files in the release after: it is no part of this change.
- The owner's own board on his state: the demo data of the browser case and the unit cases stand for it.
- A real Keep on 0.4.34 that the board's look moves on a machine: the unit cases of decision 7 make its record by this release's Keep, put in the form of 0.4.34.
