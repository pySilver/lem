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

The cut is one rule, the list of permitted files (`src/lem/model/retention/permitted.py`, task 1), applied in one place, the hourly prune (task 2), which already walks every ended task's folder, takes its lock, refuses links and records what it skipped and what failed. The layers of `[tool.importlinter]` in `pyproject.toml` decide where each part sits: `model` imports `store` and not `app`, and `store` imports neither. So the rule is in `model`, the cut that applies it is in `app` (`src/lem/app/retention/`), with `store/retention/files.Removal`, the task lock and the record recheck of `store/retention/old.py` as its tools, and the board's prune duty (`src/lem/board/duties/prune.py`) and `lem prune` (`src/lem/cli/prune/command.py`) call it after `store.retention.run.pruned`. The same prune, at `state.keep_days`, still folds an old task to its small record as today: the two cuts stack, and the later one removes more.

The cut does not run inside `lem land clean`. The board's server ends a cleanup before the task's session takes its own part of it (`skills/lem/stages/land.md`, step 9), and that session, its compaction hook (`hooks/precompact.py` reads `session.md`) and a late agent still read and write files of the folder. So the prune cuts a task only when its landing ended and the folder had no activity for one hour (a guess, the prune's own period): no journal entry, no session start or act, and no file written in the folder in that hour. The cost is that a landed task keeps its files for one to two hours, and no wait comes on the merge path.

The cut writes nothing into `task.json`: the record stays as the landing left it, so criterion 8 needs no change of a form, and a cited file that is gone is a missing link where the board reads it (`src/lem/board/views/checks/commands.py`, `output`, checks `seen.files`). A second run finds nothing to remove and says nothing.

## Tasks

1. **The list of permitted files**, a pure rule in `src/lem/model/retention/permitted.py` (a new package beside the existing model packages; import-linter's layers hold it in `model`): given the task's record (its status, its landing's check outcomes from the journal's `check-end` entries and `landing.checked`, its investigation's report path, its breaker documents) and the folder's file list with the texts of the documents that name proof, it returns the set of paths to keep. Each pattern is a constant with a one-line comment that names its reader with a path, so that the list is the place that names each reader. Start from part D1 of `research/astra-3.md` in the task directory (the common list; landed: the reviews' result files, the failed check logs by command outcome, the explainer pages by `rules.kept` of today, the owner's pictures by `media.paired(files, media.BOARD)` and the request's named pictures, the proof named in `merge-review.md`, `report.md` and the investigation report) and D3 (dropped: the common list plus what `app/tasks/carry.py` reads, `NOTES`, `BREAKERS`, the approval pages of `app/tasks/explainers.pages_of`, `media/` whole and `brief.md`; answered: the report and each path it names, a named folder taken whole). `model` cannot import `app`, so move the names and the page rule that a resume reads down into `model` (or `records`), and let `carry.py` import them from there: the resume and the list read one source and cannot part. Astra's table is a pair-settled claim: check each reader it cites in the code before a pattern goes in, and drop a pattern whose reader you do not find, with the reason in your report. The common list keeps `session.md` too (the owner's yes to the criteria took card 6a, 2026-12-13): a session that wakes after the cut still finds its task's text. `brief.md` of a landed task carries no later reader and goes once the task is quiet. Serves criteria 1, 2, 4, 5. Tests first: a red case of the rule on a record and a file list says what to make.
2. **The cut in the hourly prune**, in `src/lem/app/retention/`, called by `board/duties/prune.py` and `cli/prune/command.py` after `run.pruned`: a task whose status is `landed`, `answered` or `dropped`, whose landing ended (`model.landing.phases.settled` gives `clean` only after the cleanup; check that a dropped or answered task with no landing qualifies, as Astra's D3 warns that five drops and one answer still read `clean`), that is not old by `state.keep_days` (the old fold takes those), and that had no activity in the last hour (`activity.active` with a cutoff one hour back, and no file under the folder newer than that hour by `trees.newest_write`) is cut to task 1's set, under the task's lock, with the record read again at the same revision before any file goes, as `old.keep` does today. The prune's output counts the cut tasks, files and bytes in a new key beside the old keys of `answer.Pruned`, none renamed (the two-release rule); the server's log line (`said.logged`, or its app-side twin) gives them; `lem prune --dry-run` shows the cut and removes nothing. A task that has not ended, a link, and a folder whose record does not read stay, as today. Serves criteria 6, 7, 8. Tests after: where the cut sits in the run decides its cases.
3. **The board with a gone log**: check that the tab Checks and review, the Timeline's check events and the Artifacts list show a cut task with no error and no dead link; repair what does not (`src/lem/board/views/checks/commands.py` omits the link already; read the Timeline's check rows and the explainer list for a path that is gone). Open the board of this worktree on a copy of a cut task and look at the two tabs. Serves criterion 3. Tests after.
4. **The documents** (the writer): `docs/settings.md`, the part on `[state]`, says that a task that landed, was answered or was dropped keeps only its permitted files one hour after its cleanup, with what each kind keeps, and what still happens at `state.keep_days`; `docs/when-lem-needs-you.md` (the explainer pages "also after `state.keep_days`", and `/lem resume` after a drop) is checked against it; `docs/board.md` where it says what Artifacts lists; the docstrings of `src/lem/store/retention/rules.py` and `run.py`. `docs/rulings/rulings.md` gets the owner's ruling of 2026-12-13 as one bullet under "The settings, the seats and the tracker", beside the bullet on the Done column: **A task's folder keeps a file only when a later step of Lem reads it.** with his words "Artifacts in general should be thinner unless its proven value for other Agents and processes" (2026-12-13).

## The decisions of the plan

- **The cut runs in the hourly prune, not in `lem land clean`** (by lead): the server ends a cleanup before the session's own part, and the session and late agents still use the folder; the prune already holds the lock, the link refusals and the record recheck. It rests on `skills/lem/stages/land.md`, step 9, and `hooks/precompact.py`. The cost is one to two hours before a landed task is thin.
- **One hour of quiet** (by lead, a guess): the prune's own period, so a cut is at most two hours late; activity is the journal, the session acts and starts, and any file written in the folder.
- **No change of the record's form** (by lead): the cut removes files and writes nothing into `task.json`; a reader of a cited file that is gone already shows no link (`commands.output`).
- **The dropped task's list is the resume's own functions** (by lead): `carry.read_whole` and `brief_of` read `NOTES`, `BREAKERS`, `pages_of`, `media/` and `brief.md`; the list imports those names, so a later change of what a resume reads changes what a drop keeps.
- **Out of scope: the full wipe at `state.keep_days`** (by lem, decision 2): the old fold stays as it is.

## What it will not verify

- The byte share of 92.5% and the 20 files of the example task come from Astra's simulation; the builder of task 2 runs `lem prune --dry-run` of this worktree's code on the main checkout's state (read only) and puts its totals in the report, and those numbers replace Astra's.
- That no reader exists outside Lem's own code (a developer's own script that reads `.lem/state/tasks/*/checks/`): the state folder is Lem's, and git does not see it.
