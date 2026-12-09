# The task's record and the store have their tests

careful: yes, because each new test of this plan can be one that cannot fail, which is the topic "A pull request says green when it should not: ... the bar went lower", and two tasks change the store and the prune, which is the topic "A task's record is lost or wrong".

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each rule of the task record has a test: when two writers write the record of task export-notes at once, the store refuses the older write and the file keeps its contents.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_store.py` in `tests/unit/store/test_store.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_locks.py` in `tests/unit/store/test_locks.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_release_pair.py` in `tests/unit/store/test_release_pair.py`, `tests/unit/store/release_shape.py`, `tests/unit/store/records/before-rich.json`, `tests/unit/store/records/before-leaving.json`, `tests/unit/store/records/before-shape.json`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_release_before.py` in `tests/unit/store/test_release_before.py`
   - test: `.venv/bin/python -I -B tests --level unit 'tests/unit/task/test_moves.py::test_moves[C073]' 'tests/unit/task/test_moves.py::test_moves[C075]'` in `tests/unit/task/test_moves.py`
2. No command can move a finished task (landed, answered or dropped) back to an earlier state, so a write of export-notes from `landed` to `building` is refused, and the file stays unchanged.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_ended_write.py` in `tests/unit/store/test_ended_write.py`
   - test: `.venv/bin/python -I -B tests --level unit 'tests/unit/task/test_moves.py::test_moves[C074]'` in `tests/unit/task/test_moves.py`
3. `lem prune` deletes nothing of a task that has not ended: task export-notes in building keeps all its dated folders after `lem prune`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_prune.py` in `tests/unit/store/test_prune.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_keep_days.py` in `tests/unit/store/test_keep_days.py`

## How it works

The store's write of a record, with the guard that task 1 adds:

```mermaid
flowchart TD
  A["A command writes the record of export-notes"] --> B{"Is the record's revision the one the command read?"}
  B -->|"no"| C["Refused as stale: the file keeps its bytes"]
  B -->|"yes"| D{"Is the task landed, answered or dropped, and does the write change its status?"}
  D -->|"yes"| E["Refused as ended: the file keeps its bytes"]
  D -->|"no"| F["The next revision is written whole"]
```

The prune's look at a dated folder, with the rule that task 4 adds:

```mermaid
flowchart TD
  A["The prune finds panels/2026-10-01-export-notes"] --> B{"Is it older than keep_days?"}
  B -->|"no"| C["It stays"]
  B -->|"yes"| D{"Does its name end in the slug of a task folder whose record does not read as ended?"}
  D -->|"yes"| C
  D -->|"no"| E["It goes whole"]
```

## How it holds the load

The approval counts about 159 new test functions for the whole feature, and a landing's six fast levels may take 1 to 2 minutes more (the list's unmeasured estimate). This part adds about 8 of those functions (unmeasured estimate: the four table tests and the tests of their own, C087, C088 and X062, with the guard's case), all at the unit level, each on a state folder in the test's own temporary folder, with file times set by the test and no sleep, so that none waits on the clock. The full run of the feature's last criterion measures the time. No file of this part is in a ground of a slow level (`tests/levels.py`: `ENTRY`, `JOURNEYS`, the browser's lists), so its landing runs the six fast levels and no slow one; the fixtures of task 3 sit beside their tests for that reason.

## Where the rows go

This part writes the rows C073 to C091 and X062 of the merged list, with the inputs X021, X022 and X024 as rows of their tests. Each row's behavior, failure and level are in the list's part 2, "5 Task record", and part 3; the four designs' rows it names (`O R01`, `F REC-02`) are in `opus-report.md`, `fable-report.md`, `sol-report.md` and `astra-report.md` beside it. A row whose "One test" column names a key (`moves`, `store`, `release-pair`, `prune`) is one row of that table test; a row with `-` is a test of its own. An old case of the same rule may be read at commit `2b0b24b0c`, the commit before the old suite went; it is a source to read, not a file to restore.

| Task | Rows | Criterion |
| --- | --- | --- |
| 1 | C073, C074 with X021, C075, C076 | 2 |
| 2 | C077 to C083, C088 | 1 |
| 3 | C084 with X024, C085, C087 with X022 (C086 left out, decision 12) | 1 |
| 4 | C089, C090, C091, X062 | 3 |

## Tasks

1. **The moves, and the store's guard of an ended task.** The table test `moves`: the move table of `src/lem/model/task/table.py` equals a literal matrix of state pairs (C073); every move out of `landed`, `answered` and `dropped` is refused as `ended`, with and without `--start-over`, and one row (X021) holds the copies of the ended set equal to the table's. A search by content loses a copy as soon as it changes (take `answered` out of `app/sessions/first_line.py:ENDED`, and a search for the three statuses no longer finds it), so the row names each copy by its module and name in a literal list (today `model/task/table.py`, `model/task/holds.py`, `model/task/claim.py`, `store/retention/rules.py`, `app/sessions/phase.py`, `app/sessions/first_line.py`, `app/sessions/seats.py`, the board's views, and the store guard's home), imports each, and checks that each equals `table.ENDED` as a set. A sweep keeps the list whole: every module-level name `ENDED` in `src/lem` whose value is a set or tuple of strings must be in the list, so a new copy fails until it joins (`propose_marks.py` and `alone.py` bind `ENDED` to a pattern and a sentence, which the sweep passes by). And the row holds the cover of `records/task.py:Status`: the keys of `MOVES` and `ENDED` together are its values, each once, so a new status with no row of the table fails; a move into `landing`, `open` or `landed` outside `lem land` is refused (C075). Then C076, which fails today: `store/tasks.py:update_held` writes any change, so a command that skips the table can reopen an ended task. Add one guard in the store: a change that gives an ended task another status is refused with the code `ended`, and the file keeps its bytes; a write that keeps the status (the prune's fold, a journal entry of a landed task) still goes. The guard lives in the store layer and takes the ended set from a module the layers of `[tool.importlinter]` let the store import. Serves criterion 2. Files: `src/lem/store/tasks.py`, a new `tests/unit/task/test_moves.py` (or `tests/unit/store/`, where the test layout puts store cases), and the ended set's home when it moves.
2. **The store.** The table test `store`, on a state folder in the test's own temporary folder: a stale revision is refused as `stale` and the file keeps its bytes, shown with two writers that read revision N of export-notes (C077). Two calls one after the other pass also when `update` loses its record lock, so the row has one more case: while the first writer's `update` reads the record (the case puts a spy on `store/tasks.py:read` for that call), again inside its change, which `update` runs after its check of the revision, and again as it writes (a spy on `kernel/files.py:write_whole` for that call; the ladder's pick on question 3 of the plan talk), `kernel/locks.py:tried` on `tasks/export-notes/task.lock` gets nothing, which shows that the read, the check and the write sit under one hold of the lock; then the second writer with revision N is refused as `stale`. The case needs no thread and no wait: `flock` refuses a second open of the lock file in the same thread; a second create of one slug is refused and the first stays whole (C078); a failed replace keeps the old bytes, and a folder with only a lock and a temporary file is no task (C079); an artifact publish keeps the first bytes, and the same bytes again pass (C080); a corrupt record is a fault for its task, and `every` refuses with `unread-task-record` instead of a short set (C081); a naive time or a short commit id is a fault and nothing is written (C082); a record of a newer release or another schema is refused for writes and keeps its bytes (C083). And the lock test of its own (C088): with `kernel/locks.py:held` taken by one thread, `tried` in another gets nothing; a holder that ended reads as free; the test waits on an event, never a sleep. Serves criterion 1. Files: new tests under `tests/unit/store/`.
3. **The release pair.** The table test `release-pair`: a rich record of `BEFORE` (a fixture file of the release `src/lem/model/task/release.py` names, with a landing, holds, decisions, a journal of each kind) decodes, and a write keeps each key path of the fixture (C084); one more fixture row holds the keys of the features that leave now, `mode: "alone"`, a `Parked` hold and `went_on` (X024); a snapshot of the record types at `BEFORE` (tags, literal values, defaults, from `msgspec.json.schema` or the types' own fields) has no removed or changed key, tag or default (C085). The snapshot is `BEFORE`'s, not its author's: its file names the release it was taken at, and the test fails when that name is not `BEFORE`, so the snapshot is taken again only when a release moves `BEFORE`. A tag that the record types have and the snapshot lacks fails too, since `BEFORE`'s reader refuses a tag it does not know (a closed union of `msgspec`, `records/journal/entry.py:Entry`), unless the test's own list of tags read now and written from the next release names it, with the line of the change that reads it. That list is the one way through for a new tag between two releases: the diff shows each line of it, and the review judges it by the rule of two releases in `AGENTS.md`. Each tag of the list must be absent from the snapshot, so the list empties when `BEFORE` moves past it. C086, the stop of a record two releases back, is left out: the owner's ruling of 2026-12-08 ("The task runs on") ends that stop, and the open task a-release-stops-no-task rewrites `model/task/release.py` and `app/tasks/release.py` for it (decision 12). And the test of its own C087: `BEFORE` is the release just before the version of `.claude-plugin/plugin.json`, compared as numbers, with no number in the test, and one row (X022) shows that `0.4.10` sorts after `0.4.9`. Numeric order alone cannot fail on the row's failure, "a release forgets to move `BEFORE`": with the manifest at `0.4.28` and `BEFORE` left at `0.4.26`, `0.4.26` is still older. So the release before comes from the release tags of the checkout (`git tag --list 'v*'`, sorted by `kernel/release.py:numbers`): `BEFORE` must equal the greatest tag below the manifest's version. Between two releases the manifest names the newest tag and `BEFORE` the one before it; in the release's own commit the new tag may not exist yet, and the greatest tag below the new version is still the old release. A checkout with no release tag below the manifest's version fails with a message that names `git fetch --tags`, never a skip. A worktree shares the main checkout's tags; the unit job of `.github/workflows/ci.yml`, started by hand, checks out with no tags, so its `actions/checkout` step takes `fetch-depth: 0`. The list says C087 runs before a release only; when `tests/levels.py` has no mark for that, it runs at the unit level on each change, as Opus's design has it. Where the running release is cached for the process (`kernel/release.py:running`), the test passes the release in and changes no product code for it unless no other way reaches it; such a change is the smallest one, logged as a decision. Serves criterion 1. Files: new tests under `tests/unit/store/` or `tests/unit/task/`, fixture files in a folder beside the test that reads them (`tests/unit/store/records/`, or the same under `tests/unit/task/`), and `.github/workflows/ci.yml`. The fixtures stay out of `tests/fixtures/`: that folder is in `tests/levels.py:ENTRY`, and a diff that touches it makes the landing run the journeys and browser levels in full, for data that only these unit cases read.
4. **The prune.** The table test `prune`, on a state folder in the test's temporary folder, with the file times set by the test and no wait: the prune keeps a live task's files, folds an old ended task's journal to its small record, and a second run changes nothing (C089); it refuses a state folder that is a link and a path outside the state folder, and a link's target stays (C090); a live task's `experts/` and its other dated folders stay (C091). C091 fails today for the panel folder: `lem cast run-dir SLUG` names it `panels/DAY-SLUG` with the task's slug, and `store/retention/folders.py` removes it by its date alone, also while the task builds. Add the rule of the chart above: an old dated folder of `panels/` whose name after its day is the slug of a task that has not ended, or that slug and a suffix after `-`, stays. A task has ended only when its record reads and says so: the rule takes each folder name under `tasks/` and removes from it only the records that read, that this Lem may write, and that are `landed`, `answered` or `dropped`. A task folder whose record does not read, or that `old.py:read` skips (a record of a newer release, another schema, a slug that does not match), counts as not ended, so its panels stay; the rule never takes its set from `old.py:records_of`, which leaves those tasks out. One more row of the `prune` table shows it: export-notes in `building`, written by a newer release, keeps `panels/2026-10-01-export-notes` after `lem prune`. The task's own `tasks/SLUG/experts/` stays already, since the prune touches no file of an open task; its row shows it. And X062, a test of its own: `--days` with no dry run is refused, and `keep_days` comes from the local file before the team's (`app/retention_days.py:kept`), which guards the ruling of 2026-12-05 that one machine sets its own number in its local file. Serves criterion 3. Files: `src/lem/store/retention/folders.py`, and new tests under `tests/unit/store/`.

5. **X024 decode-only, and the release step of the fixtures.** Added after task 3's report (decisions 15 and 16). The X024 row of `tests/unit/store/test_release_pair.py` reads the record of `BEFORE` with the leaving keys and asserts that it decodes in this release; it no longer asserts that a write keeps those keys, so that the removal of those features can land. And `AGENTS.md`, "A release", says at the step that changes the version that a release that moves `BEFORE` takes the three files of `tests/unit/store/records/` again from the new tag, as the docstring of `test_release_pair.py` says how. Serves criterion 1; the document part serves no criterion. Files: `tests/unit/store/test_release_pair.py`, `AGENTS.md`.

## Decisions of the plan

- **Two fixes of product code go into a part that writes tests.** C076 and C091 fail today, and criteria 2 and 3 say what Lem does, not only that a test exists. The guard of task 1 and the rule of task 4 are the smallest changes that make their rows hold; the list's source for both is Opus's "Hard to test", item 9, and its row R21.
- **The prune's panel rule counts a task as ended only from a record that reads as ended** (question 1 of the plan talk). It rests on criterion 3: a task whose record this Lem cannot read or may not write may be live, and its panels stay until a Lem that reads it says it ended.
- **C085's snapshot belongs to `BEFORE`, and a new tag passes only through a list in the test** (question 2 of the plan talk). It rests on the rule of two releases in `AGENTS.md` ("writes one that `BEFORE` still reads"): a tag that `BEFORE` cannot read may be read now and written from the next release, and the list makes that step a line the review reads.
- **The ended set gets no new single home in this part beyond what the store guard needs.** Opus's item 7 proposes one module for every copy; X021 holds the copies equal instead, and a move of the copies is a refactor outside these rows.
- **Criterion 1's tests pass on the base commit.** They hold behavior that exists today, so the landing's check of the criteria does not see them fail on the base, and the pull request is not green for criterion 1 with the reason "not seen to fail on the base". This is the honest result of a task that writes tests of existing rules; no test is bent to fail on the base. Criteria 2 and 3 fail on the base, through C076 and C091.
- **Each criterion's test reaches its assertion on the base too** (question 7 of the plan talk). The check of the criteria lays over the base only the files that a test line names (`app/landing/checks_red_places.py:laid`), and it counts any failure on the base as the change's absence, an import error or a missing fixture too (`model/landing/checks_red.py:problem_of`, which sets apart only the exits 126 and 127). So each test line names every file its test reads: the test file and each fixture file of task 3. A test of criteria 2 and 3 (C076, C091) imports only modules the base has (`store/tasks.py`, `store/retention/run.py`, the record types, `model/task/table.py:ENDED`), never the store guard's new home of the ended set, so that on the base it fails at its assertion: the write that reopens export-notes goes through, or the panel folder goes. A row that needs the new home (X021) sits in a file that no test line of criteria 2 and 3 names.
- **Where a builder finds that a row's rule does not hold in the code**, as with C076 and C091, it writes the test, makes the smallest fix in the code that holds the rule, and its report names the row; a fix larger than one function is a decision of the build for the lead.

## What it will not verify

- The time of the levels: the feature's last criterion measures it in a full run. This part runs only its own files at the unit level, and the landing runs its levels once.
- A real process that dies while it holds a lock: C088 shows a holder that ended through a closed file in the same process, which is how `flock` frees a lock; a second process is a contract case that the list does not ask for here.

## Plan talk

Who argued the plan:

- The reviewer: codex, GPT 6.2 Sol, effort high, as its pane's status line showed them; the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. It sat alone, with no stand-in.
- The defender: claude, Opus 5.5, effort high, as its pane's status line showed them.

The two are of different families. The talk took 7 turns over 9 questions, within the bound of 38.

The list, numbered as the reviewer gave it:

1. **Task 4, C091: which records tell the prune that a panel's task ended.** `store/retention/old.py:read` skips a record of a newer release, so a rule that took its set from `records_of` would remove a live task's panel. Settled by a repair (e83d7c4ec): a task has ended only when its record reads, this Lem may write it, and it says so; every folder name under `tasks/` counts, and one more row shows a newer release's live task. Settled by the two, not checked by the review.
2. **Task 3, C085: what ties the snapshot to the released reader.** A design choice. The plan, after its repair (cfdb0705d): the snapshot's file names `BEFORE`, and a new tag passes only through the test's list of tags read now and written from the next release, which the review reads in the diff; cite: the row C085 asks for no removed or changed key, tag or default, and whether a tag is written is a fact of the write sites. The reviewer: the label and the list cannot show that the snapshot came from `BEFORE` or that no writer emits a listed tag, and `v0.4.26`'s `records/journal/entry.py:Entry` refuses an unknown tag. The ladder's decision is below.
3. **Task 2, C077: where the two writers overlap.** A design choice. The plan, after its repair (89fa43426): a spy on `store/tasks.py:read` and the first writer's change each find the task lock held, then the second writer is refused as `stale`; cite: `store/tasks.py:update` calls `update_held`, which writes, inside its hold of the lock. The reviewer: both probes still pass when `files.write_whole` moves outside the lock. The ladder's decision is below.
4. **Task 4, C091: whether the suffix rule keeps an ended task's panel while a shorter slug is live.** Settled by a refutation: criterion 3, and `addons/cast/setup.py:run_dir`, which answers a repeat with "add a suffix to the slug", so the folder may be a live task's second panel; in doubt the rule keeps it until the shorter task ends. Settled by the two, not checked by the review.
5. **Task 3, C087: where the release before comes from.** A design choice. The plan, after its repair (0aa94413b): `BEFORE` must equal the greatest release tag below the manifest's version, and a checkout with no such tag fails; cite: `AGENTS.md`, "A release", runs the full suite before the version edit, so no test sees the edit before the tag. The reviewer: a release can still go out with a stale `BEFORE`, and the case fails only at the first run after it. The ladder's decision is below.
6. **Task 3 and the load: whether the landing takes the slow levels.** Settled by a repair (5f169fcab): the fixtures sit beside their tests, out of `tests/levels.py:ENTRY`. Settled by the two, not checked by the review.
7. **The base proof: which files let each case reach its assertion on the base.** Settled by a repair (b1dad2f97): each test line names every file its test reads, and the tests of criteria 2 and 3 import only what the base has. Settled by the two, not checked by the review.
8. **Task 1, X021: how the test keeps each copy of the ended set.** A design choice. The plan, after its repair (6e7a778d7): a literal list of the named copies, a sweep of the module-level names `ENDED`, and the cover of `Status`; cite: the row X021 is about the copies of `ENDED`, inline sets of statuses are often deliberate subsets (`app/tasks/resume.py`, `app/sessions/phase.py`), and the plan put a move of the copies outside these rows. The reviewer: `board/views/frame/notices.py:stopped` holds a whole inline copy that the sweep misses. The ladder's decision is below.
9. **Task 3, C086: whether the second command still gets `release`.** Settled by a repair (2759b13b3): two ordinary commands are both refused, and the hold is written once. Settled by the two, not checked by the review.

Mechanisms a repair added:

- The panel rule's input, the task folders less the records that read as ended (question 1). It sits on the decision "The prune's panel rule counts a task as ended only from a record that reads as ended", which rests on criterion 3. The reviewer: closed, at the cause.
- The test's list of tags read now and written from the next release (question 2). It sits on the decision "C085's snapshot belongs to `BEFORE`", which rests on the rule of two releases in `AGENTS.md`. The reviewer: holds, at the cause.

The ladder's decisions on the four design choices (`stages/plan.md`, step 5), each settled at the gate, level 0, and logged in the task's decisions:

- Question 2, decision 2: A, the plan as repaired, kept. The gate: cheap; the choice changes one unit test and its fixture, and a search of the write sites can join it later.
- Question 3, decision 3: B, a spy on the write beside the spies on the read and the change. The gate: checkable; with `files.write_whole` moved outside the lock, the probes of A still pass and a spy on the write fails. Task 2 now says so.
- Question 5, decision 4: A, the plan as repaired, kept. The gate: cheap; a step of the release that runs C087 after the version edit can join `AGENTS.md`, "A release", later, with no change of code.
- Question 8, decision 1: A, the plan as repaired, kept. The gate: cheap; today the inline copy in `board/views/frame/notices.py:stopped` equals `ENDED`, and a sweep of inline literals is a small edit of one test file later.

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan, by question and by task:

- Task 1: X021 names each copy and holds the cover of `Status` (question 8).
- Task 2: C077 shows the lock held over the read, the change and the write (question 3, its repair and the ladder's pick).
- Task 3: the snapshot belongs to `BEFORE`, with the list of new tags (question 2); C087 reads the release tags, and `.github/workflows/ci.yml` fetches them (question 5); the fixtures sit beside their tests (question 6); C086 refuses each ordinary command (question 9).
- Task 4: the panel rule counts a task as ended only from a record that reads so (question 1).
- How it holds the load: no file of this part reaches a slow level (question 6).
- Decisions of the plan: three new lines, for questions 1, 2 and 7.
