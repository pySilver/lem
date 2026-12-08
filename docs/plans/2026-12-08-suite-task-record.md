# The task's record and the store have their tests

careful: yes, because each new test of this plan can be one that cannot fail, which is the topic "A pull request says green when it should not: ... the bar went lower", and two tasks change the store and the prune, which is the topic "A task's record is lost or wrong".

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each rule of the task record has a test: when two writers write the record of task export-notes at once, the store refuses the older write and the file keeps its contents.
2. No command can move a finished task (landed, answered or dropped) back to an earlier state, so a write of export-notes from `landed` to `building` is refused, and the file stays unchanged.
3. `lem prune` deletes nothing of a task that has not ended: task export-notes in building keeps all its dated folders after `lem prune`.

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

The approval counts about 159 new test functions for the whole feature, and a landing's six fast levels may take 1 to 2 minutes more (the list's unmeasured estimate). This part adds about 8 of those functions (unmeasured estimate: the four table tests and the tests of their own, C087, C088 and X062, with the guard's case), all at the unit level, each on a state folder in the test's own temporary folder, with file times set by the test and no sleep, so that none waits on the clock. The full run of the feature's last criterion measures the time.

## Where the rows go

This part writes the rows C073 to C091 and X062 of the merged list, with the inputs X021, X022 and X024 as rows of their tests. Each row's behavior, failure and level are in the list's part 2, "5 Task record", and part 3; the four designs' rows it names (`O R01`, `F REC-02`) are in `opus-report.md`, `fable-report.md`, `sol-report.md` and `astra-report.md` beside it. A row whose "One test" column names a key (`moves`, `store`, `release-pair`, `prune`) is one row of that table test; a row with `-` is a test of its own. An old case of the same rule may be read at commit `2b0b24b0c`, the commit before the old suite went; it is a source to read, not a file to restore.

| Task | Rows | Criterion |
| --- | --- | --- |
| 1 | C073, C074 with X021, C075, C076 | 2 |
| 2 | C077 to C083, C088 | 1 |
| 3 | C084 with X024, C085, C086, C087 with X022 | 1 |
| 4 | C089, C090, C091, X062 | 3 |

## Tasks

1. **The moves, and the store's guard of an ended task.** The table test `moves`: the move table of `src/lem/model/task/table.py` equals a literal matrix of state pairs (C073); every move out of `landed`, `answered` and `dropped` is refused as `ended`, with and without `--start-over`, and one row (X021) finds each copy of the ended set in `src/lem` (`grep` the frozensets and tuples of the three statuses: `model/task/table.py`, `model/task/claim.py`, `store/retention/rules.py`, `app/sessions/phase.py` and the board's views hold copies today) and checks that each equals the table's; a move into `landing`, `open` or `landed` outside `lem land` is refused (C075). Then C076, which fails today: `store/tasks.py:update_held` writes any change, so a command that skips the table can reopen an ended task. Add one guard in the store: a change that gives an ended task another status is refused with the code `ended`, and the file keeps its bytes; a write that keeps the status (the prune's fold, a journal entry of a landed task) still goes. The guard lives in the store layer and takes the ended set from a module the layers of `[tool.importlinter]` let the store import. Serves criterion 2. Files: `src/lem/store/tasks.py`, a new `tests/unit/task/test_moves.py` (or `tests/unit/store/`, where the test layout puts store cases), and the ended set's home when it moves.
2. **The store.** The table test `store`, on a state folder in the test's own temporary folder: a stale revision is refused as `stale` and the file keeps its bytes, shown with two writers that read revision N of export-notes (C077). Two calls one after the other pass also when `update` loses its record lock, so the row has one more case: while the first writer's `update` reads the record (the case puts a spy on `store/tasks.py:read` for that call) and again inside its change, which `update` runs after its check of the revision, `kernel/locks.py:tried` on `tasks/export-notes/task.lock` gets nothing, which shows that the read, the check and the write sit under one hold of the lock; then the second writer with revision N is refused as `stale`. The case needs no thread and no wait: `flock` refuses a second open of the lock file in the same thread; a second create of one slug is refused and the first stays whole (C078); a failed replace keeps the old bytes, and a folder with only a lock and a temporary file is no task (C079); an artifact publish keeps the first bytes, and the same bytes again pass (C080); a corrupt record is a fault for its task, and `every` refuses with `unread-task-record` instead of a short set (C081); a naive time or a short commit id is a fault and nothing is written (C082); a record of a newer release or another schema is refused for writes and keeps its bytes (C083). And the lock test of its own (C088): with `kernel/locks.py:held` taken by one thread, `tried` in another gets nothing; a holder that ended reads as free; the test waits on an event, never a sleep. Serves criterion 1. Files: new tests under `tests/unit/store/`.
3. **The release pair.** The table test `release-pair`: a rich record of `BEFORE` (a fixture file of the release `src/lem/model/task/release.py` names, with a landing, holds, decisions, a journal of each kind) decodes, and a write keeps each key path of the fixture (C084); one more fixture row holds the keys of the features that leave now, `mode: "alone"`, a `Parked` hold and `went_on` (X024); a snapshot of the record types at `BEFORE` (tags, literal values, defaults, from `msgspec.json.schema` or the types' own fields) has no removed or changed key, tag or default (C085). The snapshot is `BEFORE`'s, not its author's: its file names the release it was taken at, and the test fails when that name is not `BEFORE`, so the snapshot is taken again only when a release moves `BEFORE`. A tag that the record types have and the snapshot lacks fails too, since `BEFORE`'s reader refuses a tag it does not know (a closed union of `msgspec`, `records/journal/entry.py:Entry`), unless the test's own list of tags read now and written from the next release names it, with the line of the change that reads it. That list is the one way through for a new tag between two releases: the diff shows each line of it, and the review judges it by the rule of two releases in `AGENTS.md`. Each tag of the list must be absent from the snapshot, so the list empties when `BEFORE` moves past it; a record two releases back stops once with the code `release`, writes its hold once, and a command that ends the task goes on (C086). And the test of its own C087: `BEFORE` is the release just before the version of `.claude-plugin/plugin.json`, compared as numbers, with no number in the test, and one row (X022) shows that `0.4.10` sorts after `0.4.9`. Numeric order alone cannot fail on the row's failure, "a release forgets to move `BEFORE`": with the manifest at `0.4.28` and `BEFORE` left at `0.4.26`, `0.4.26` is still older. So the release before comes from the release tags of the checkout (`git tag --list 'v*'`, sorted by `kernel/release.py:numbers`): `BEFORE` must equal the greatest tag below the manifest's version. Between two releases the manifest names the newest tag and `BEFORE` the one before it; in the release's own commit the new tag may not exist yet, and the greatest tag below the new version is still the old release. A checkout with no release tag below the manifest's version fails with a message that names `git fetch --tags`, never a skip. A worktree shares the main checkout's tags; the unit job of `.github/workflows/ci.yml`, started by hand, checks out with no tags, so its `actions/checkout` step takes `fetch-depth: 0`. The list says C087 runs before a release only; when `tests/levels.py` has no mark for that, it runs at the unit level on each change, as Opus's design has it. Where the running release is cached for the process (`kernel/release.py:running`), the test passes the release in and changes no product code for it unless no other way reaches it; such a change is the smallest one, logged as a decision. Serves criterion 1. Files: new tests under `tests/unit/store/` or `tests/unit/task/`, fixture files under `tests/fixtures/records/`, and `.github/workflows/ci.yml`.
4. **The prune.** The table test `prune`, on a state folder in the test's temporary folder, with the file times set by the test and no wait: the prune keeps a live task's files, folds an old ended task's journal to its small record, and a second run changes nothing (C089); it refuses a state folder that is a link and a path outside the state folder, and a link's target stays (C090); a live task's `experts/` and its other dated folders stay (C091). C091 fails today for the panel folder: `lem cast run-dir SLUG` names it `panels/DAY-SLUG` with the task's slug, and `store/retention/folders.py` removes it by its date alone, also while the task builds. Add the rule of the chart above: an old dated folder of `panels/` whose name after its day is the slug of a task that has not ended, or that slug and a suffix after `-`, stays. A task has ended only when its record reads and says so: the rule takes each folder name under `tasks/` and removes from it only the records that read, that this Lem may write, and that are `landed`, `answered` or `dropped`. A task folder whose record does not read, or that `old.py:read` skips (a record of a newer release, another schema, a slug that does not match), counts as not ended, so its panels stay; the rule never takes its set from `old.py:records_of`, which leaves those tasks out. One more row of the `prune` table shows it: export-notes in `building`, written by a newer release, keeps `panels/2026-10-01-export-notes` after `lem prune`. The task's own `tasks/SLUG/experts/` stays already, since the prune touches no file of an open task; its row shows it. And X062, a test of its own: `--days` with no dry run is refused, and `keep_days` comes from the local file before the team's (`app/retention_days.py:kept`), which guards the ruling of 2026-12-05 that one machine sets its own number in its local file. Serves criterion 3. Files: `src/lem/store/retention/folders.py`, and new tests under `tests/unit/store/`.

## Decisions of the plan

- **Two fixes of product code go into a part that writes tests.** C076 and C091 fail today, and criteria 2 and 3 say what Lem does, not only that a test exists. The guard of task 1 and the rule of task 4 are the smallest changes that make their rows hold; the list's source for both is Opus's "Hard to test", item 9, and its row R21.
- **The prune's panel rule counts a task as ended only from a record that reads as ended** (question 1 of the plan talk). It rests on criterion 3: a task whose record this Lem cannot read or may not write may be live, and its panels stay until a Lem that reads it says it ended.
- **C085's snapshot belongs to `BEFORE`, and a new tag passes only through a list in the test** (question 2 of the plan talk). It rests on the rule of two releases in `AGENTS.md` ("writes one that `BEFORE` still reads"): a tag that `BEFORE` cannot read may be read now and written from the next release, and the list makes that step a line the review reads.
- **The ended set gets no new single home in this part beyond what the store guard needs.** Opus's item 7 proposes one module for every copy; X021 holds the copies equal instead, and a move of the copies is a refactor outside these rows.
- **Criterion 1's tests pass on the base commit.** They hold behavior that exists today, so the landing's check of the criteria does not see them fail on the base, and the pull request is not green for criterion 1 with the reason "not seen to fail on the base". This is the honest result of a task that writes tests of existing rules; no test is bent to fail on the base. Criteria 2 and 3 fail on the base, through C076 and C091.
- **Where a builder finds that a row's rule does not hold in the code**, as with C076 and C091, it writes the test, makes the smallest fix in the code that holds the rule, and its report names the row; a fix larger than one function is a decision of the build for the lead.

## What it will not verify

- The time of the levels: the feature's last criterion measures it in a full run. This part runs only its own files at the unit level, and the landing runs its levels once.
- A real process that dies while it holds a lock: C088 shows a holder that ended through a closed file in the same process, which is how `flock` frees a lock; a second process is a contract case that the list does not ask for here.
