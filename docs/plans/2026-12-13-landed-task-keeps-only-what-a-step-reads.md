# A landed task keeps only what a later step reads

careful: yes, because the cut removes files of a task's folder, and a list that misses a reader, or a cut that runs while the task's session still works, loses a part of a task's record that nothing rebuilds ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the cut is a new rule over every ended task's folder, run by the hourly prune, with readers in the board, the retro, the feature review, a resume and the next task of an investigation.

1. Once a task has merged and its cleanup has ended, its folder keeps only the files a later Lem step reads, each named on one list with the step that reads it, and every other file is deleted.
   1. Task `repair-page-keeps-what-did-not-change` landed, and its cleanup ended.
   2. Its folder holds about 180 files: `task.json`, `task.md`, `criteria.md`, `report.md`, `merge-review.md`, three explainer pages, two revmux rounds with their agent transcripts, five check logs, expert folders and pull request drafts.
   3. After the cut, it keeps `task.json`, `task.md`, `criteria.md`, `report.md`, `merge-review.md`, the explainer pages, the reviews' results and its one failed check log: about 20 files.
   4. The revmux agent transcripts, the passed check logs, the drafts and the expert folders are gone.
2. A check log goes when its command passed, and a check log stays with all its bytes when its command failed in any run.
   1. Run 1 of task `fewer-lem-commands` failed, and its log `checks/r1-1-1dce24037b48.log` has 7,658 lines.
   2. Run 2 passed, with its own log.
   3. After the cut, the log of run 1 is there with its 7,658 lines, and the log of run 2 is gone.
3. The board shows a check whose log is gone with its result and its last line and no link, on the tab Checks and review and on the Timeline, and the page opens with no error.
4. A dropped task keeps every file that /lem resume reads, so resuming it after the cleanup brings back the same notes, documents, pictures and brief as resuming it before.
   1. Task `gift-note-in-export` was dropped at breaker 2, with `handoff.md`, `breaker-2.md`, `brief.md` and two pictures in `media/`.
   2. The cut runs after its cleanup.
   3. `/lem resume gift-note-in-export` makes a new task with the same notes, breaker document, pictures and brief as it made before the cut.
5. When a task only answered a question, Lem keeps the written answer and every file the answer names as evidence, and deletes the rest of that task's folder.
   1. Task `load-over-forty-on-this-mac` was answered, and its `investigation.md` names the folder `load-probe/` as its measurements.
   2. After the cut, `investigation.md` and every file of `load-probe/` are there, and the other files of the folder are gone.
6. Lem cuts no file of a task while its landing has not ended, or while its session or one of its agents still works on it.
   1. Task `export-notes-in-order` lands at 10:00, and the board's server ends its cleanup at 10:02.
   2. Its session still runs its own part of the cleanup and writes `handoff.md` at 10:20.
   3. At 10:30 the hourly prune finds the task with activity in the last hour, and cuts nothing.
   4. At 11:30 the task has had no activity since 10:20, and the prune cuts it.
7. The hourly prune gives each task that ended before this change the same cut, and says what it removed; a task that has not ended loses no file.
   1. On the first hourly run after the update, 233 landed tasks are in the state folder, each quiet for more than an hour.
   2. The run cuts each one to its permitted files, and the server's log gives the count of tasks, files and bytes it removed.
   3. Task `one-order-rule-for-the-merge-line-and-the-queue`, which is `ready`, keeps every file.
   4. `lem prune --dry-run` shows the same cut and removes nothing.
8. An older release of Lem still reads the record of a task after the cut: release 0.4.32 opens its `task.json`, and the board of 0.4.32 shows the task.

## How it works

The prune decides for each ended task as this chart shows.

```mermaid
flowchart TD
  A["The hourly prune reads an ended task"] --> B{"Its landing or cleanup ended?"}
  B -->|"no"| K["Every file stays"]
  B -->|"yes"| C{"Any activity in the last hour?"}
  C -->|"yes"| K
  C -->|"no"| D{"How did it end?"}
  D -->|"landed"| E["Keep the common list, the reviews' results, the failed check logs and the explainer pages"]
  D -->|"dropped"| F["Keep the common list and what a resume reads"]
  D -->|"answered"| G["Keep the common list, the report and the proof it names"]
  E --> H["Every other file goes"]
  F --> H
  G --> H
```

The cut is one rule, the list of permitted files (`src/lem/model/retention/permitted.py`, task 1), applied in one place, the hourly prune (task 2), which today walks the folders of old ended tasks only (`run.aged_of` passes only those to `kept_of`) and takes each one's lock, refuses links and records what it skipped and what failed. The layers of `[tool.importlinter]` in `pyproject.toml` decide where each part sits: `model` imports `store` and not `app`, and `store` imports neither. So the rule is in `model`, the cut that applies it is in `app` (`src/lem/app/retention/`), with `store/retention/files.Removal`, the task lock and the record recheck of `store/retention/old.py` as its tools, and the board's prune duty (`src/lem/board/duties/prune.py`) and `lem prune` (`src/lem/cli/prune/command.py`) call it, and it takes the records that the store's run read once for the old fold too (task 2, "One read and one walk"). The same prune, at `state.keep_days`, still folds an old task to its small record as today: the two cuts stack, and the later one removes more.

The cut does not run inside `lem land clean`. The board's server ends a cleanup before the task's session takes its own part of it (`skills/lem/stages/land.md`, step 9), and that session, its compaction hook (`src/lem/hooks/precompact.py` reads `session.md`) and a late agent still read and write files of the folder. So the prune cuts a task only when its cleanup ran (the landing phase `ended`) and the folder had no activity for one hour (a guess, the prune's own period): no journal entry, no session start or act, and no file written in the folder in that hour. The cost is that a landed task keeps its files for one to two hours, and no wait comes on the merge path.

The cut writes nothing into `task.json`: the record stays as the landing left it, so criterion 8 needs no change of a form, and a cited file that is gone is a missing link where the board reads it (`src/lem/board/views/checks/commands.py`, `output`, checks `seen.files`). A second run finds nothing to remove and says nothing.

## Tasks

1. **The list of permitted files**, a pure rule in `src/lem/model/retention/permitted.py` (a new package beside the existing model packages; import-linter's layers hold it in `model`): given the task's record (its status, its landing's check outcomes from the journal's `check-end` entries and `landing.checked`, its investigation's report path, its breaker documents, its asks), the folder's file list, and the set of this folder's paths that a kept document of any task names (task 2 gathers it, below), it returns the set of paths to keep. Each pattern is a constant with a one-line comment that names its reader with a path, so that the list is the place that names each reader. Start from parts D1 and D3 of `research/astra-3.md` in the task directory. The list has two parts, and a status chooses only the second:
   - **The common list, for every ended status** (landed, dropped and answered alike): `task.json`, `sessions.jsonl`, `session-acts.jsonl`, the root locks, `task.md`, `criteria.md`, `session.md` (the owner's yes to the criteria took card 6a, 2026-12-13: a session that wakes after the cut still finds its task's text), `report.md`, the direct `reports/*.md` (the retro's step 2 counts a full task's decisions in them for every full task, dropped ones too: `skills/lem/stages/learn.md`), `notes.md`, `interview-notes.md`, `handoff.md`, the investigation's report, each breaker's document and handoff, `merge-review.md` and the exact `read.review` of a careful merge, the reviews (`reviews/review-N.md`, `reviews/landing-N/review-N.md`, and the direct result files of `reviews/` and `reviews/landing-N/` by their content, as D1 says), the check logs that a failed command names by command outcome (criterion 2 holds "in any run" of any task: a dropped task's failed log stays, `long-card-values-sit-well`), the explainer pages that `model.task.explainers.page_named` accepts (`explainer/KIND-N.html` and `explainer/TIP/explainer.html`; not `store.retention.rules.kept`, whose `.html` match keeps the copies under `explainer/looks/`, which only `app/landing/explainer_since.py` reads during a live landing), the owner's pictures by `media.paired(files, media.BOARD)` and the pictures the request or a kept document names, the files of each ask that `model.asks.kept.unsent` returns (the folder of its stored text whole, `ask/ID/` with `ask.path`, which `app/asks/stored.py` `text_of` reads, and its pictures in `ask/ID/media/`, and its `attachments`: `lem ask show SLUG` sends such an ask again in any status, through `app/asks/send.py` `message_of`, and a drop withdraws no ask), and the proof named for this folder (a named folder taken whole).
   - **What a dropped task adds**: what a resume reads, `app/tasks/carry.py`'s `NOTES`, `BREAKERS`, the approval pages of `app/tasks/explainers.pages_of`, `media/` whole, and `brief.md`. `model` cannot import `app`, so move the names and the page rule that a resume reads down into `model` (or `records`), and let `carry.py` import them from there: the resume and the list read one source and cannot part. A landed or answered task adds nothing: its report, its investigation's report and the proof they name are in the common list. `brief.md` of a landed or answered task carries no later reader and goes once the task is quiet.

   The proof is named across folders: a kept document (`report.md`, `merge-review.md`, the investigation's report) of one task may name a file in another task's folder (`question-page-ux-evaluation/investigation.md` names `unreachable-board-card-queue-count/ask/q1-20261210T215813Z/question.md` and its `page-1/answer.json`). So the rule that reads the paths a document names is a function of its own here (task-relative paths and `.lem/state/tasks/SLUG/...` paths, in backticks or link targets, with a line suffix allowed, as D1's "Proof" says), and task 2 applies it to the kept documents of every task the run reads, ended or not, before it cuts any folder. Astra's table is a pair-settled claim: check each reader it cites in the code before a pattern goes in, and drop a pattern whose reader you do not find, with the reason in your report (`explainer/TIP/explainer.json`: the defender found its readers only in a live landing, `app/landing/front_end.py` and `app/landing/explainer_files.py`; it goes unless you find a later reader). Serves criteria 1, 2, 4, 5. Tests first: a red case of the rule on a record and a file list says what to make.
2. **The cut in the hourly prune**, in `src/lem/app/retention/`, called by `board/duties/prune.py` and `cli/prune/command.py`: a task whose status is `landed`, `answered` or `dropped`, whose cleanup ran (`model.landing.phases.settled(record)` gives the step `done`, which it gives only for the landing phase `ended`, and only `app/landing/clean.py` writes that phase; while the cleanup is due it gives `clean`, and a task that gives `clean`, also a drop or an answer with no landing at all, keeps every file: Astra's D3 counts five drops and one answer in that state, and the old fold at `state.keep_days` takes them as today), that is not old by `state.keep_days` (the old fold takes those), and that had no activity in the last hour (`activity.active` with a cutoff one hour back, and no file under the folder written after that cutoff) is cut to task 1's set, under the task's lock, with the record read again at the same revision before any file goes, as `old.keep` does today.

   **One read and one walk.** The cut adds no read of a record beyond the lock's recheck, which `old.keep` already makes for an old task, and walks each folder it cuts once, as the criteria's load asks ("as the prune does today": the panel cleanup's read through `folders.old_folders`, `live.unowned` and `live.writable` stays as today; plan talk question 9, the gate's pick). Today `run.pruned` reads the records (`old.records_of`) and passes only the old ones on (`run.tasks_of`, `kept_of`), and `trees.newest_write` and `trees.files_in` would walk a folder twice. So the store's run gives the records it read, with their calls, to its caller (a function of `store/retention/run.py` that reads and calls, which `pruned` uses too, so the old fold and the cut take one read), and the cut walks each young ended folder once, under the task's lock after the record's recheck, into one listing of each file's path, size and time of its last write: the quiet test takes the newest time from that listing, task 1's rule takes its paths, and the removal its sizes. The removal takes only paths of that listing, so a file that an agent makes after the walk stays. Before it removes a file, it reads that file's time of last write again: a time after the quiet cutoff stops the cut of the whole folder, the files not yet removed stay, and the next run sees that write as activity and waits its hour (criterion 6; plan talk question 3: an early agent of `skills/lem/stages/land.md`, step 4, may still write after its span ended, and takes no task lock). What is left is the time between that read and the removal of one file. The lock's recheck reads the record again, as `old.keep` does today. A folder that the fold takes is not cut, so no folder is walked by both. The proof named across folders comes from the kept documents of the records of that one read, before any folder is cut. The prune's output counts the cut tasks, files and bytes in a new key beside the old keys of `answer.Pruned`, none renamed (the two-release rule); the server's log line (`said.logged`, or its app-side twin) gives them; `lem prune --dry-run` shows the cut and removes nothing. A task that has not ended, a link, and a folder whose record does not read stay, as today. Criterion 8 has two halves, and this task holds the first: the cut writes nothing into `task.json`, so the case of the cut checks that the bytes of `task.json` are the same before and after it, and this task changes no record type; task 3 holds the second, the board of 0.4.32. The evidence of criterion 8 is that byte check and task 3's look; `tests/unit/store/test_release_pair.py` compares with `BEFORE` (`tests/unit/store/before.py`), 0.4.31 today, until a release moves it (plan talk question 10, the gate's pick). Serves criteria 6, 7, 8. Tests after: where the cut sits in the run decides its cases.
3. **The board with a gone log**: check that the tab Checks and review, the Timeline's check events and the Artifacts list show a cut task with no error and no dead link; repair what does not (`src/lem/board/views/checks/commands.py` omits the link already; read the Timeline's check rows and the explainer list for a path that is gone). Open a copy of a cut task first on the board of release 0.4.32 (the branch's base, `0f93f72b9`, is the release commit of 0.4.32, so the board of the base before any repair of this task is that release's board), then on the board of this worktree, and look at the tabs Overview, Checks and review, Timeline and Artifacts on both. A page of 0.4.32 that errors or shows a dead link on the cut task is repaired in task 1's list (keep the file it reads), never in the board, since a change of the board does not reach 0.4.32 (criterion 8); a board repair is only for what the new board alone shows. Report both looks, with the copy's path. Serves criteria 3 and 8. Tests after.
4. **The documents** (the writer): `docs/settings.md`, the part on `[state]`, says that a task that landed, was answered or was dropped keeps only its permitted files one hour after its cleanup, with what each kind keeps, and what still happens at `state.keep_days`; `docs/when-lem-needs-you.md` (the explainer pages "also after `state.keep_days`", and `/lem resume` after a drop) is checked against it; `docs/board.md` where it says what Artifacts lists; the docstrings of `src/lem/store/retention/rules.py` and `run.py`. `docs/rulings/rulings.md` gets the owner's ruling of 2026-12-13 as one bullet under "The settings, the seats and the tracker", beside the bullet on the Done column: **A task's folder keeps a file only when a later step of Lem reads it.** with his words "Artifacts in general should be thinner unless its proven value for other Agents and processes" (2026-12-13).

## Plan talk

**Who argued the plan.** The reviewer: Codex, `gpt-6.3-astra` at `high` (the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; its status line showed "GPT 6.3 Astra high"), one reviewer, no stand-in. The defender: Claude Code, Opus 5.5 at `high` (its status line). Not the same family. Six turns, within the bound of 4 × 9 + 2 = 38. The turns are in `talk-turns.md` of the task directory.

**The say-back** agreed with the approved criteria and with the code, so there was no question 1.

**The list**, as the reviewer gave it:

2. **The cleanup test was backwards.** The plan said a drop with no landing qualifies, but `phases.ended` gives `done` only for the landing phase `ended`. Settled: the cut waits for `done` (`src/lem/model/landing/phases.py`, `ended`, `after`; `src/lem/app/landing/clean.py` writes `ended`). Settled by the two, not checked by the review.
3. **A write between the walk and the removal** (an early agent of `skills/lem/stages/land.md`, step 4, writes after its span ended, with no task lock). Design choice. The defender's position: the removal takes only the listed paths, reads each file's write time again, and stops the folder at a write after the cutoff (51006cf99). The reviewer's position: a layer over "the cut runs in the hourly prune after one quiet hour", whose gap is still more than one unlink. Its case: the walk lists an old HTML draft, the agent makes its Markdown file, the prune removes the HTML, and the agent marks an incomplete draft done (`skills/lem/prompts/landing-explainer.md`, lines 107 to 116). Plan step 5 takes it.
4. **Proof in another task's folder** (`question-page-ux-evaluation/investigation.md`, line 42, names files of `unreachable-board-card-queue-count/ask/`). Design choice. The defender's position: the proof is named across folders, gathered from every task's kept documents before any cut (82a37ebc2; criterion 5). The reviewer's position: the decision changed at the cause but brings two issues of its own. The plan's path forms miss the slug-first path and the ask-relative `page-1/answer.json`. An answer written after the citation read and before the other folder's cut loses its proof. The reviewer withdrew its third issue, a passed log that a report names, because D1's "Proof" counts Markdown only. Plan step 5 takes it.
5. **A failed log of a dropped task** (`long-card-values-sit-well`). Settled: the failed check logs are in the common list of every ended status (82a37ebc2; criterion 2, "in any run"). Settled by the two, not checked by the review.
6. **An unsent ask of a dropped task.** Settled: the common list keeps the `ask/ID/` folder and the attachments of each ask that `model.asks.kept.unsent` returns (82a37ebc2; `app/asks/show.py`, `app/asks/send.py` `message_of`). Settled by the two, not checked by the review.
7. **`reports/` of a dropped full task** (`board-status-highlights-clear`). Settled: `reports/*.md` and the retro's other reads are in the common list (82a37ebc2; `skills/lem/stages/learn.md`, step 2). Settled by the two, not checked by the review.
8. **`explainer/looks/` copies kept by `rules.kept`.** Settled: the explainer pages are those `model.task.explainers.page_named` accepts (82a37ebc2). Settled by the two, not checked by the review.
9. **One walk and one read.** Design choice. Both sides agree that one walk of each young folder under its lock meets the approved load (82a37ebc2). The open part is the plan's words. The reviewer's position: "the run reads each task's record once" and "already walks every ended task's folder" are false of the code. The lock recheck of a young task and `live.writable` of the panel cleanup read the record again, and today only old tasks reach `kept_of`. The defender's position: the approved load says "as the prune does today", and the cut adds no read beyond the lock recheck that `old.keep` already makes. Plan step 5 takes it.
10. **The evidence of criterion 8.** Design choice about the evidence alone. Both sides agree that the byte comparison of `task.json` in task 2's case and task 3's look on the board of 0.4.32 cover criterion 8 (82a37ebc2). The reviewer's position: task 2's words "`tests/unit/store/test_release_pair.py` already holds that release 0.4.32 reads a record of this form" are false, since `tests/unit/store/before.py` sets `BEFORE` to 0.4.31, and the release level does not run C084 and C085 after `move_before.py`. The defender's position: the next release moves `BEFORE` to 0.4.32 (AGENTS.md, "A release", step 2). Plan step 5 takes it.

**Mechanisms that a repair added.**
- Question 3: the removal of listed paths only, with a second read of each file's write time and a stop of the folder. It sits on the decision "The cut runs in the hourly prune, not in `lem land clean`", with one hour of quiet, which cites `skills/lem/stages/land.md`, step 9, and `src/lem/hooks/precompact.py`. The reviewer's word: holds, a layer over that decision.
- Question 4: the gather of named proof across folders before any cut. It changed the decision that the rule reads one folder at a time, which had no cite. The reviewer's word: holds, at the cause.
- Question 9: one read of the records shared by the fold and the cut, and one walk of each cut folder under its lock. The reviewer's word: holds at the cause, on the words only.

**Raised, not argued:** none. **Refused as unpriced:** none.

**What changed in the plan.**
- Task 1:
  - The list has a common part for every ended status (questions 5, 6 and 7), and a dropped task adds what a resume reads.
  - The explainer pages come from `page_named` (question 8).
  - Unsent asks are kept (question 6).
  - A separate function reads named proof across folders (question 4).
  - `explainer/TIP/explainer.json` goes unless the builder finds a later reader.
- Task 2:
  - The cut waits for the landing phase `ended` (question 2).
  - It reads once and walks once (question 9).
  - It removes listed paths only and stops a folder at a later write (question 3).
  - Criterion 8 is split between the byte check and task 3 (question 10).
- Task 3: the cut task is looked at on the board of 0.4.32 first, and a failure of 0.4.32 is repaired in the list (question 10).
- How it works and the decisions: three new decision lines (questions 2, 4 and 5 to 7).
- Outside the list: the path `hooks/precompact.py` became `src/lem/hooks/precompact.py`.

## The decisions of the plan

- **The cut runs in the hourly prune, not in `lem land clean`** (by lead): the server ends a cleanup before the session's own part, and the session and late agents still use the folder; the prune already holds the lock, the link refusals and the record recheck. It rests on `skills/lem/stages/land.md`, step 9, and `src/lem/hooks/precompact.py`. The cost is one to two hours before a landed task is thin.
- **One hour of quiet** (by lead, a guess): the prune's own period, so a cut is at most two hours late; activity is the journal, the session acts and starts, and any file written in the folder.
- **No change of the record's form** (by lead): the cut removes files and writes nothing into `task.json`; a reader of a cited file that is gone already shows no link (`commands.output`).
- **The dropped task's list is the resume's own functions** (by lead): `carry.read_whole` and `brief_of` read `NOTES`, `BREAKERS`, `pages_of`, `media/` and `brief.md`; the list imports those names, so a later change of what a resume reads changes what a drop keeps.
- **The cut waits for the cleanup** (by lead, plan talk question 2): a task qualifies only when `phases.settled` gives `done`, the landing phase `ended` that `app/landing/clean.py` writes; a drop or an answer whose cleanup never ran keeps every file, as criterion 6 asks ("while its landing has not ended").
- **One common list for every ended status** (by lead, plan talk questions 5, 6 and 7): criterion 2 holds for a failed log of any task, the retro reads `reports/` of every full task, and `lem ask show` sends an unsent ask of any task; only what a resume reads is a dropped task's own addition.
- **The proof is named across folders** (by lead, plan talk question 4): the run gathers the paths that every task's kept documents name before it cuts any folder, since an answer may cite another task's files; it replaces a rule that read one folder at a time.
- **Out of scope: the full wipe at `state.keep_days`** (by lem, decision 2): the old fold stays as it is.

## What it will not verify

- The byte share of 92.5% and the 20 files of the example task come from Astra's simulation; the builder of task 2 runs `lem prune --dry-run` of this worktree's code on the main checkout's state (read only) and puts its totals in the report, and those numbers replace Astra's.
- That no reader exists outside Lem's own code (a developer's own script that reads `.lem/state/tasks/*/checks/`): the state folder is Lem's, and git does not see it.
