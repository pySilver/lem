# An older release keeps the newer fields of a task's record

careful: yes, because the change reaches the topic "A task's record is lost or wrong": every write of every task record goes through the form guard that task 1 changes, so a defect there loses a field or refuses a write that should pass.

## Acceptance criteria

Size: full, because the change is to the write of every task record and to what an older release may write, and the keys of four merged changes need it today.

1. When a task's record holds a field that an older Lem does not know and must not lose, that older Lem refuses to change the task's record with `record-form`, whose fix says to update Lem, and the record stays exactly as the newer Lem wrote it.
   1. Task `board-sidebar-wider` runs on the release with this change.
   2. The merge agent proposes a fix, and Lem saves that fix in the task's record.
   3. A board server that still runs Lem 0.4.35 tries to change the task's hold.
   4. 0.4.35 refuses with `record-form`, and the refusal's fix says to update Lem.
   5. The task's record is exactly as it was before step 3, with the proposed fix.
2. The older release still shows such a task: on 0.4.35, `lem task show board-sidebar-wider` shows the task, and `lem task list` lists it.
3. A task whose record holds none of those fields, and never held one, is still changed by the older release with no refusal, as today: on Lem 0.4.35, the move of task `export-notes`, begun on 0.4.35, from `shaping` to `building` goes through.
4. On this release and every later one, a task whose record holds one of those fields goes on through its landing as usual, to its pull request and its merge, and Lem never asks the owner to repair that record.
5. A change that adds a field to a task's record fails the unit tests until it says whether the release before must not lose that field, or may lose it and why; the failure names the field and the two places for the choice (for example `landing.example: new since 0.4.34; name it in src/lem/store/forms.py if the release before must not lose it, or in tests/unit/store/test_release_pair.py with the reason if it may`).

## How it works

```mermaid
flowchart TD
  A["A command of Lem writes a task's record"] --> B{"Does the record hold a field that the release before does not know?"}
  B -->|"no"| C["The record keeps its form, and the release before may write it"]
  B -->|"yes"| D["The record takes the newer form"]
  D --> E{"Which release writes it next?"}
  E -->|"this release or a later one"| F["The write goes through"]
  E -->|"a release out today"| G["Refused with record-form, and the record keeps its bytes"]
```

## Why the form, and not the release the task began on

Both releases out today, 0.4.34 and 0.4.35, hold the same guard in `store/forms.py:refusal` (read at both tags): they refuse to write a record whose `schema` is not 1, and one whose `release` is newer than they are. Only those two values can make them refuse.

- **`release`, raised to the running release at the first write of such a field**, fails a Mac that goes back from `main` to the release (`lem use release`): on `main` the running release is still the last release's number (`kernel/release.py:running` reads the plugin manifest, which only a release changes), so a field added on `main` after 0.4.35 would raise `release` to 0.4.35, and 0.4.35 would write the record and drop the field. It also changes the meaning of `release`, which `store/night_form.py:carried_open` reads as the release the task began on.
- **The form, raised to 2 at the first write of such a field**, is refused by every release out today (`schema != SCHEMA`) and by a release of a Mac that went back from `main`. Its cost: a release that knows a key of the table also refuses a record that holds it, once the record is of form 2. That release names the update of Lem as the fix, as for any record of a newer form.

The form it is. The record's default form stays 1 (C085 of `tests/unit/store/test_release_pair.py` holds each default of the release before), so a record with no such field is written as today and stays writable by the releases out today.

The refusal's words on 0.4.34 and 0.4.35 are those releases' own, and this change cannot change them; nor can it make those releases say that they show a task without a field they do not know. A persona of the old task's read asked for both.

## Rules and their places

- **Each write of a task's record gives it the highest form that a key it holds with a value other than its default needs, and never lowers the form.** The search: `schema`, `SCHEMA` and `forms.` in `src/lem` (`store/forms.py`, `store/tasks.py`, `store/unread.py`, `app/tasks/repair_reads.py`, `records/record.py`), and the writers one layer up, each caller of `tasks.create`, `tasks.update`, `tasks.applied` and `tasks.update_held` (`app/tasks/repair.py:held`, `app/tasks/feature.py:added`, `app/tasks/setup_mark.py:written`), and each `write_whole` of a `task_file.RECORD` path (none outside `store/tasks.py`). Every write passes `store/tasks.py:create` or `store/tasks.py:update_held`, so the rule has one place: `store/tasks.py`, with the table and the forms in `store/forms.py`. Task 1 owns both.
- **This release writes a record of each form it knows by name, 1 and 2, and refuses every other form.** Its place is `store/forms.py:refusal`, which `store/tasks.py:writable` and `app/tasks/repair_reads.py:prepared` call. Task 1 owns it.

## Tasks

1. **The store marks the form, and the guard takes each form it knows.** Serves criteria 1, 3 and 4. Tests first: a contract case that runs the code of the tag `BEFORE` names on a record this branch wrote is red on the base, and tells the builder what to make.
   - `src/lem/store/forms.py`: the table of key paths that the release before must not drop, in the syntax of `tests/unit/store/release_shape.py` (a path covers the paths under it), each with the form it needs, 2; a function that gives the form a record needs (the highest form of a key of the table that holds a value other than its default in the record, else 1); and `refusal`, which takes the forms it knows by name, 1 and 2, and refuses every other value with `record-form` as today: 0 and each form above 2 (`Record.schema` is an int, so a rule of "above the newest" alone would let 0 through; the maintainers' correction from Astra's read, 2026-12-19). The table of forms in the store's test gets a row for 0 beside the rows for 1, 2 and 3. A key holds a value when it is not its default: an empty `OtherNotes()` holds one (Lem 0.4.34 dropped that key on create and on update, Astra's replay). The table holds each key path new since `BEFORE` today: `landing.review_limited`, `landing.scope_ends`, `landing.answers[].ended`, `landing.answers[].note`, `landing.repairs[].fix`, `landing.repairs[].note`, `landing.reads[].offer`, `landing.reviews[]` and `landing.archived[]` findings' and must-fixes' `fix`, `risk` and `changes_criterion`, their `proof[].output_evidence`, the same keys under `journal[]<kind=merge-read>` and `journal[]<kind=review-round>`, `task.criteria.red.tests[].branch_digest` and `branch_whole`, and `task.questions[].answer.context` and `other_notes`. Each changes what Lem does or shows when it goes (a Repair with no fix, a review with no reviewer required, a second builder span, a green proof of other output, the owner's notes on his No), so none may be dropped.
   - `src/lem/store/tasks.py`: `create` and `update_held` write the record with the higher of its form and the form it needs, so the first write of such a field marks it and no write lowers it. `encode` and `writable` stay as they are.
   - `src/lem/records/record.py`: `SCHEMA` keeps its value and its meaning as the default form. The newest form gets a name of its own in `store/forms.py`, so that C085 sees no change of a default.
   - Check `store/unread.py` (its pattern of the head of a body takes any form) and `app/tasks/repair_reads.py` (a repair of a record of form 2) against the new guard.
   - The cases that prove it: the tester's contract case of criteria 1 to 3 and the store's rows of criterion 4.
2. **The suite sorts each new key of the record.** Serves criterion 5. Tests after: the row reads the table of task 1, whose name and form the builder of task 1 sets.
   - `tests/unit/store/test_release_pair.py`: a list beside `READ_NOW` of the key paths that the release before may drop, each with its reason (empty today), and one row of `ROWS`, no new test function: each key path of the current `Record`'s shape that `records/before-shape.json` does not hold is covered by the table of `store/forms.py` or by that list, else the row fails with the line of criterion 5; each entry of the list is new since `BEFORE`, as the row of `READ_NOW` checks its own, so that the list empties when `BEFORE` moves past it. The same row fails a key of the table whose form the release before would write: each key new since `BEFORE` needs a form above the newest form `BEFORE` writes (1 for 0.4.34 and 0.4.35), so that a key added after this release, when the release before writes form 2, takes form 3 (the second antithesis of the criteria's dialectic found that a test of the name alone lets such a key be lost). The newest form of `BEFORE` is read from its tag, as `move_before.py` reads its records, or kept beside `before-shape.json` by that script. The tester writes this row.
3. **The documentation.** `AGENTS.md`, "A change of the form of a record, an event or a state takes two releases": today it says what the release before reads, and not what it writes. Add that a new key the release before must not drop goes into the table of `store/forms.py`, which raises the record's form at its first write so that the release before refuses the write, and that a key it may drop goes into the list of task 2 with its reason. The writer takes it.

## Decisions of the plan

- The form, not the release the task began on, marks the record (above). It rests on `kernel/release.py:running`, `store/forms.py:refusal` at the tags `v0.4.34` and `v0.4.35`, and the case of a Mac that goes back from `main`.
- Every key path new since `BEFORE` today goes into the table, none into the list of keys that may be dropped: the loss of each changes what Lem does or shows (task 1). It assumes that a record of form 2 that a release out today cannot write costs less than a silent loss; the refusal names its fix.
- The fix gets tests: its bug was silent (0.4.34 dropped `landing.review_limited` with no error) and broke the topic of a task's record and the two-release rule of `AGENTS.md`.

## What it will not verify

- A real 0.4.35 board server: the contract case runs the code of the tag `BEFORE` names, 0.4.34, whose `store/forms.py:refusal` is the same as 0.4.35's.
- The events and the state files beside the task's record: out of scope.
- What a release out today shows when it reads a record of form 2: it reads it as it reads it today, with no word about the fields it cannot show (the teammate persona's point on criterion 2; decision 6 keeps criterion 2 as written, since a released program cannot change). A later release could say so when it reads a form above the newest it knows. Should 8 of PR 437's review (0.4.35 reads an ended Repair at the stop as active) is a read of that release, which this change cannot change; it can only keep 0.4.35 from writing on that read.

## Evidence

Astra's replays on copies of real records (agent evidence, relayed by the maintainers on 2026-12-19): on copies of PR 422, 30 new field locations, 8 of them in the journal, all lost by 0.4.35's `tasks.create` and `tasks.applied`; on a copy of PR 309, a no-op `tasks.applied` of 0.4.35 on form 1 dropped `branch_digest` and `output_evidence`, and the next step became the explainer, a wrong step with no error; with form 2 the old code read and listed the task, refused the write with `record-form`, and left the read due. The contract case of task 1 replays the second case.
