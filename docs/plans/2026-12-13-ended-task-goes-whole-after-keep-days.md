# An ended task goes whole after keep_days

careful: yes, because the wipe deletes a task's record, its decisions and its approved criteria, and a wrong check of what a live step needs loses a record that nothing rebuilds ("A task's record is lost or wrong"); and task 4 changes which session may give the owner's typed word for a merge ("A decision that is the owner's is taken without him").

## Acceptance criteria

Size: full, because the hourly prune gets a new rule that deletes whole task folders and lines of two workspace logs, with a check of five live readers, a lock shared with the writers of a queue and a red-base hold, and a change of the proof of the owner's word.

1. An ended task with no activity for `state.keep_days` days, which no live step needs, is deleted whole by the hourly prune: its folder, and its lines in `settled.jsonl` and `merge-line.jsonl`.
   1. Task `old-fix` landed 31 days ago, and `state.keep_days` is 30.
   2. Its folder holds `task.json`, `task.md`, `criteria.md`, its locks and two explainer pages, and `settled.jsonl` and `merge-line.jsonl` each hold one line whose task is `old-fix`.
   3. The hourly prune runs.
   4. `.lem/state/tasks/old-fix` is gone, neither log holds a line whose task is `old-fix`, and the board and `lem task list --ended` do not show `old-fix`.
2. The prune keeps the whole folder of an ended task past `state.keep_days` while a live step still needs it, and deletes it at the first run after that need ends. A live step needs the task in five cases:
   1. It is a part of a feature that has not ended: part `part-a` of feature `big-feat` landed 31 days ago, `big-feat` still builds, and `part-a` stays.
   2. A task that has not ended names it as the task it waits for: queued task `next-step` waits for `old-fix`, and `old-fix` stays.
   3. A task that has not ended waits for it as the repair of a red base: task `slow-page` is blocked with "the base is red" after `fix-base`, and `fix-base` stays.
   4. It is a dropped task in the line of a resumed task that has not ended: `gift-note` was dropped, `gift-note-2` goes on from it and still builds, and `gift-note` stays. A dropped task that nobody resumed is deleted at `state.keep_days`, as no resume can start it after that day today.
   5. Its worktree is still on the machine: landed task `odd-branch` keeps its worktree because the worktree has changes of its own, and `odd-branch` stays.
3. The last check of what a live step needs and the removal run under the workspace lock, which the writers of a queue, a feature's part and a red-base hold take too, and the folder leaves `tasks/` in one rename, so that a removal stopped half way leaves no task that reads as damaged.
   1. The prune finds `old-fix` past `state.keep_days`, with no live step.
   2. At the same moment `lem task read next-step --after old-fix` runs.
   3. Either the read writes first, and the prune sees `next-step` wait for `old-fix` and keeps it; or the prune moves `old-fix` out first, and the read is refused because no task `old-fix` exists.
   4. A prune stopped after the rename and before the delete leaves `tasks/` with no `old-fix` folder, nothing lists `old-fix` as a task whose record does not read, and the next prune deletes the files that stayed.
4. When the owner types "Merge it." in an old session of a deleted task, Lem doesn't take it as his approval to merge a different task, because the session belongs to the deleted task.
   1. The folder of `old-fix` is gone, and the owner opens its old agterm session again, where `LEM_TASK` is not set.
   2. He types "Merge it." there.
   3. A command in that session runs `lem land merge other-task --by owner --typed "Merge it."`.
   4. Lem refuses it, because the session's launch line names the task `old-fix`, and his words in it prove no act of `other-task`.
5. `docs/rulings/rulings.md` holds the owner's two rulings of 2026-12-13: an ended task goes whole after `state.keep_days`, and a task's folder keeps a file only when a later step of Lem reads it.

## How it works

The prune's run for one ended task past `state.keep_days`:

```mermaid
flowchart TD
  A["An ended task with no activity for keep_days"] --> B{"Does a live step need it?"}
  B -->|"yes"| C["The whole folder stays until the next run"]
  B -->|"no"| D["Under the workspace lock: check again"]
  D -->|"a live step needs it now"| C
  D -->|"still no"| E["Rename the folder out of tasks"]
  E --> F["Delete the moved folder"]
  F --> G["Remove the task's lines from the two logs"]
  H["A prune stopped after the rename"] --> I["The next run deletes what stayed"]
```

## Tasks

1. **The rule of a live step** (criterion 2), tests first: the five cases are facts in, a reason out, and a red case tells the builder what to make. A pure function in the model layer, for example `src/lem/model/retention/needed.py`, takes one ended record, every record of the read, and whether the task's worktree folder exists, and gives why a live step needs the task, or None. It reads the four cases from the records with the rules that exist: `model/task/feature_parts.py` (`part_of` and a feature that has not ended), `model/task/red_base.py` (`after_of`, which gives a queued task's `after` and a red-base hold's repair, for each task that has not ended), and `model/task/resumes.py` (`resumed_from`, walked to each dropped task of the line of a task that has not ended). The case: a unit file with one case for each of the five, and one case of each with its need ended (the feature landed, the queued task started, the successor ended), where the rule gives None.
2. **The whole wipe in the prune** (criteria 1 and 3), tests after: where the lock and the rename sit decides where the cases belong. In `src/lem/store/retention/` and `src/lem/app/retention/run.py`, the fold of an old task (`old.py`, `rules.KEPT`, the fold writer of `fold.py`) gives its place to the wipe: for each task the run calls `old`, under the workspace lock (`store/workspace.py`, `LOCK`) and then the task's lock, read the record again, check it is at the run's revision, still `old` by `activity.call_of`, and needed by no live step (task 1, with every record read again under that lock); then rename `tasks/SLUG` to a folder of the state folder outside `tasks/` on the same file system, and leave the locks. Delete the moved folder after the locks, never following a link inside it (unlink the link). Each run first deletes what a run before left in that folder. Then remove each line whose `task` is a deleted slug from `settled.jsonl` (`store/count.py`) and `merge-line.jsonl` (`app/landing/merge_line.py`): write the kept lines to a new file and rename it over the old one, under one short lock per file that the appenders of each file take too. The run's answer (`store/retention/answer.py`) names each deleted task, beside its keys of today, which stay. The readers of a journal folded by a release before (`Summary`, `board/views/panel/pruned.py`, `store/retention/fold.py`'s readers) stay. The case: a store case with a real state folder in a temporary folder: `old-fix` deleted with its log lines, a needed task kept, and a run stopped after the rename (the delete raises) that leaves `tasks/` clean and a second run that finishes.
3. **The writers of a dependency under the workspace lock** (criterion 3), tests after: the shape of the lock call decides what a case can see. `lem task read` with `--after` (`app/tasks/shape.py`, its check in `app/tasks/read_checks.py` and its write) and the red-base hold (`app/tasks/red_base.py`) take the workspace lock around the read of the named task and the write that names it. Check that the open of a resumed task and of a feature's part already publish through `store/workspace.claimed`, and put the one that does not under it. The shared rule with task 2: the workspace lock comes before a task's lock, and nothing takes the workspace lock while it holds a task's lock (cite the call order of `workspace.claimed` and `tasks.update_held` in the report). The case: a read whose named task is moved out under the lock is refused with no task.
4. **The session of a deleted task** (criterion 4), tests first: the refusal is a fact in, a refusal out. In `src/lem/app/owner/word_typed.py`, `held` also gives the task that the session's own launch line names, the brief path `.../tasks/SLUG/session.md` in Lem's launch line, which `adapters/claude_typed.py` reads in a Claude Code transcript and `adapters/codex_talk.py` in a Codex rollout as Lem's text, and which stays in the transcript after the task's folder is gone. No record of a deleted task is kept for it. The case: a transcript whose launch line names `old-fix`, no `LEM_TASK`, no folder of `old-fix`, and a typed merge of `other-task` refused with `owner-word-other-task`; a session with no launch line still gives the standing word as today.
5. **The documents** (criterion 5), the writer's task. `docs/rulings/rulings.md`: one bullet under "The settings, the seats and the tracker", beside the bullet of 2026-12-13 that the predecessor wrote, for the whole wipe after `state.keep_days` with the five live readers in a few words, and a check that the thin-artifacts bullet is there. `docs/settings.md`, `[state]`: the paragraph of the small record becomes the wipe, the five cases, and the two logs. `docs/when-lem-needs-you.md`, `skills/lem/stages/investigate.md`, `skills/lem/stages/learn.md`, `skills/lem/stages/park.md` and `skills/lem-ask-expert/SKILL.md`: each sentence that promises the small record, a summary event, or `/lem resume` after `state.keep_days`. The docstrings of the changed modules are the builders'.

## Decisions

- **"A drop that can resume" is a dropped task in the line of a resumed task that has not ended.** A dropped task nobody resumed goes at `state.keep_days`. It rests on the code: today's fold already makes `/lem resume` refuse a dropped task past `state.keep_days` (`app/tasks/resume.py`, `model/task/ending.py`; `docs/settings.md`, `[state]`), and the criteria reader of a resumed task reads every task of its line (`app/criteria/where.py`). Keeping every unresumed drop would keep it for ever, against "We will wipe whole tasks history after `state.keep_days`".
- **A worktree on the machine is a fifth live step.** The act it prevents: a landed task whose cleanup left its worktree (changes of its own) loses its record, `lem land clean SLUG` answers no task, and the worktree and branch stay with no row in "Waits for you". The cost on a small task: one folder check in the hourly prune, no touch of the developer.
- **A line of `merge-line.jsonl` is about the task its `task` names.** The `behind` list of another task's line counts the tasks that waited at that merge and stays; removing a slug from it would change another merge's count.
- **The appenders of the two logs take a short lock.** The act it prevents: a line appended between the prune's read and its rename is lost. The cost: one lock around one `os.write` in a record's write; a failure to take it is one line in `lem.log`, as the count's other failures (`store/count.py`).
- **The session of a deleted task is known by its launch line, and nothing is kept.** The owner's ruling keeps nothing of a task; the transcript holds the launch line, which names the task, for as long as the transcript exists. A session the owner's `here` put on record is his own, has no launch line, and after the wipe reads as his session with no task, as before the shape.
- **The fold writer goes, its readers stay.** A record that a release before folded still reads (the two-release rule), and a folded task a live step still needs stays as it is.

## What it will not verify

- A real race of two processes on the workspace lock: the cases show the order of the two sides, not a timed race.
- The retro, scan, night and digest after the wipe: out of scope by Lem's decision 2; they lose what is past `state.keep_days` by the owner's ruling.
- A Codex task session on this machine: task 4's Codex part is a unit case on a rollout file.
