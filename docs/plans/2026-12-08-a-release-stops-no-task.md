# An open task runs on when a new release of Lem comes

careful: yes, because the change decides how a task's record is read across releases and adds the one way a session writes a record that a command cannot read, which is the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria, which nothing rebuilds and the pull request reads", and it replaces a part of a ruling bullet, the topic "A change bends a ruling of the owner".

## Acceptance criteria

Size: full, because the change removes the release stop from about 30 commands, adds a refusal to the record's read and a command that repairs a record, and changes the rulings, the skill and the docs.

1. A task begun two or more releases back runs on: its commands read its record, and nothing stops it for its release.
   1. The task export-notes opened on Lem 0.4.25, and its status is `building`.
   2. Lem 0.4.28 runs `lem task move export-notes ready --line "the report is written"`.
   3. The task is `ready`, and its record gets no hold `release`.
2. A task that an earlier Lem stopped for its release runs on at its next command, and a task the owner dropped stays dropped.
   1. The task gift-note is `building` and holds `release`, which Lem 0.4.27 put on it.
   2. Lem 0.4.28 runs `lem task move gift-note ready --line "the report is written"`.
   3. The task is `ready` with no hold, and its journal has the line "the release stop is gone: the task runs on".
   4. The task card-titles was dropped under that stop; it stays dropped, and `/lem resume card-titles` still starts a new request from its notes and its branch.
3. A command that cannot read a task's record refuses with what it could not read and the way on, and changes nothing.
   1. The record of export-notes holds `"mode": "together"`, a value that Lem 0.4.28 does not know.
   2. `lem task show export-notes` exits 1 with the code `record-unread`.
   3. Its why names the file, the release the task began on, and the place and the value: "Invalid enum value 'together' - at `$.task.mode`".
   4. Its fix names `lem task repair export-notes --file FILE --why WHY`.
4. The task's session brings a record that does not read to the current form with one command only when no value of it needs a guess about the owner's choices; the command keeps the old file in the task's folder, which git ignores, and logs what it changed, in plain words, as a decision that the pull request lists.
   1. The record of export-notes is at revision 7 and does not read: its landing holds `"tip": "57b1fc8"`, an abbreviated commit, and this Lem reads only a full commit id.
   2. The session reads the full id with `git rev-parse 57b1fc8` and writes `repair.json` with it, the release the task began on, and revision 7.
   3. `lem task repair export-notes --file repair.json --why "the landing's tip was an abbreviated commit; it is now the full id of the same commit"` writes revision 8.
   4. The old file is `task.json.unread-7` in the task's folder, and `lem decisions list export-notes` shows the repair with its why.
   5. The command refuses a file that does not read, one that names another task, another release or another revision, and a record that reads already; each refusal writes nothing.
5. When the session cannot bring the record to the current form without a guess about the owner's choices, it writes what it could read and rebuilds what the branch still holds (the plan's criteria), holds the task blocked with a line that names what is lost, and the owner sees it among the tasks that wait for him; he confirms or helps in the task's session, or drops it.
   1. The record of export-notes ends after its third decision: the rest of the file is gone.
   2. The session writes the record with what it could read, takes the criteria's text from the plan on the task's branch, and runs `lem task repair export-notes --file repair.json --why "the file ends after decision 3" --blocked "decisions after 3 and the approval of the criteria are gone; the criteria's text is rebuilt from the plan"`.
   3. The task is held `blocked` with that line, and "Waits for you" shows it with the fix "the owner confirms or helps in the task's session, or drops it".
6. The rulings list holds the owner's ruling of 2026-12-08, "The task runs on", with his words, in place of the part of the old bullet that stopped a task; no text of Lem says that a task begun two releases back stops; and the docs page on updates says that open tasks keep going after an update, and what the owner sees when Lem cannot read a task.

## How it works

```mermaid
flowchart TD
  A["A command of Lem reads the task's record"] --> B{"Does the record read?"}
  B -->|"yes"| C{"Does it hold the release stop, and is the task open?"}
  C -->|"yes"| D["The hold goes, the journal says so"]
  C -->|"no"| E["The command runs"]
  D --> E
  B -->|"no"| F["The command refuses: what it could not read, and the repair command"]
  F --> G{"Can the session bring it to the current form?"}
  G -->|"yes"| H["lem task repair writes it, keeps the old file, logs a decision"]
  H --> A
  G -->|"no"| I["lem task repair with a block: the task waits for the owner"]
```

## Tasks

1. **The stop goes.** Serves criteria 1 and 2. `src/lem/app/tasks/release.py` (`checked` reads the record and stops nothing; a record whose hold is `ReleaseHold` and whose status is not `landed`, `answered` or `dropped` loses the hold in one write, with a state entry of its status and the line `the release stop is gone: the task runs on`; `ends` goes, and the module docstring says what it does now; the callers keep calling it, since one name for the read of a command keeps the diff small); `src/lem/model/task/release.py` (`stops`, `held`, `refusal`, `guard`, `say` and `BEFORE` go when nothing reads them; what the clearing needs stays; the module docstring); `src/lem/app/sessions/queued.py` (the refusal `release` goes); `src/lem/app/landing/step_release.py` and `src/lem/app/landing/frame.py` (the `ends` argument). What stays: `ReleaseHold` in `src/lem/records/holds.py`, since a record of the release before may hold it (the two-release rule of `AGENTS.md`), the resume of a dropped task that holds it (`src/lem/app/tasks/resume.py`, `goes_on.as_request`), and the board's and the session's reads of it for such a dropped task. Tests: a unit case of a record from two releases back whose command runs; a unit case of a not-ended `ReleaseHold` record whose command clears the hold and writes the journal line; a unit case of a dropped `ReleaseHold` record that keeps its hold.
2. **The refusal of a record that does not read, and the repair.** Serves criteria 3, 4 and 5. `src/lem/store/task_file.py` (`read`: a body that does not decode as a `Record` is the refusal `record-unread`, with the path, the release the body names when its JSON parses, msgspec's words, and the fix of criterion 3; `required` keeps its code `unread-task-record` for a scan and its fix names the same repair); each caller that catches only `Fault` around a record's read (`src/lem/app/tasks/parts.py`, `src/lem/app/tasks/pictures_saved.py`, `src/lem/board/replaced.py`, `src/lem/board/acts/going.py`, `src/lem/addons/inbox/busy_retry.py`) is read and catches the refusal where it caught the fault; a new `lem task repair SLUG --file FILE --why WHY [--blocked LINE]` (`src/lem/app/tasks/repair.py`, its Click command beside the other `task` verbs): under the task lock it refuses a record that reads, reads FILE as a `Record` of this release, refuses a slug, a `release` or a `revision` other than the old body's, copies the old body to `task.json.unread-REVISION` in the task's folder, writes FILE's record at the next revision, and adds a decision `Taken` with `by` `lem`, `what` "the record of SLUG was brought to the form of Lem RUNNING" and `why` WHY; with `--blocked` it also sets the hold `Blocked` with LINE as its why and the fix of criterion 5, in the form of the landing's repair limit (`src/lem/model/landing/repair_limit.py`, `blocked`: "on the owner's word, lem task move SLUG STATUS --line \"go on\" clears the hold"), and logs its decision `unsettled`. Like every hold but a park and a failed seat, that block is cleared by any move (`model/task/holds.py`, `left`), so the stage text keeps the session waiting; the unsettled decision makes the request not green (`model/landing/green_words.py`) and its merge the owner's, also when a later move cleared the block (question 1). The refusal's fix says that the task's own session takes the repair, so a teammate who meets it knows it is not his step; its why names the release only when the body still shows it, and otherwise msgspec's own words, since msgspec gives no place or value for a cut-off body or a missing key (decision 9). No new key and no new kind of record or journal entry, so that the release before still reads what it writes. Tests: a unit case of the refusal's code and words for the `mode` case; unit cases for the repair's write, its kept file, its decision, its `--blocked` hold, and each of its five refusals, with the record's bytes unchanged after each refusal.
3. **The texts.** Serves criterion 6. `docs/rulings/rulings.md` (in the bullet "No word of a Lem before is kept", the part "a release reads the records of the release just before it, and no older ones" and "a task begun two releases back stops, and its message names the way on" give way to his ruling, in its own bold sentence, with his words "The task runs on" and "No stop. When a command cannot read a record, the task's own session repairs it and goes on." and "(2026-12-08)"; the rest of the bullet stays); `AGENTS.md` ("A release": the step and the sentence about `BEFORE` when task 1 removes it; the two-release rule keeps its meaning, with "the release before" where it named `BEFORE`); `skills/lem/SKILL.md` (the hold table's row `release` says it is the stop of an older Lem that a dropped task may still hold; the row of `park`, `resume`); a new `skills/lem/stages/record.md`, read only after a refusal `record-unread`: what the session reads, how it writes `repair.json` from the old body and the current form, that it repairs only a value no choice of the owner's decides (a value it can read from git or from the record itself), that it uses `--blocked` for every other loss and takes the criteria's text from the plan on the task's branch, a read that commits nothing and rewrites nothing; that rebuilt criteria carry no approval, so the request is not green for them (`model/landing/green_owner.py`, `approval`: "nobody approved the criteria"), and the owner's one step is his yes in the task's session, which the session records with `lem criteria approve SLUG --file FILE`, then lifts the block with the move its fix names; that the repair's `--why` names each decision and approval that is lost, so that the pull request, which lists the decisions, says so; that the `--blocked` line says he approves the rebuilt criteria again or drops the task; and that it never edits `task.json` by hand; one line in `skills/lem/prompts/session.md` that names it; `skills/lem/stages/park.md`, `correct.md`, `status.md`, `new.md` and `start.md` (each "the release stop" says a dropped task of an older Lem); `docs/update.md` ("A task of an older release": open tasks keep going after an update, and what the owner sees when Lem cannot read a task: the task waits for him only when its session cannot repair the record). No test: the texts' guide tests (`tests/unit/guides/`) hold their form.

## Decisions

- **The hold of an older stop is cleared on a not-ended task, and kept on a dropped one.** Without the clearing, a task that an older Lem held stays blocked on the board after the stop is gone. Without the kept hold, `/lem resume` of the seven dropped tasks of this repository that hold it (a scan of `.lem/state/tasks/*/task.json`, 2026-12-08: 7 dropped, 4 landed, none open) has no way on. The type stays by the two-release rule; the release after this one may remove the type and the resume path together.
- **The repair is one command of `lem`, never a hand edit**, because the record is written whole and only through `lem` (`prompts/session.md`), under the task lock, at the next revision: a hand edit skips the lock and the revision, and leaves no trace for the pull request. The old body stays in the task's folder, so nothing the session could not read is lost.
- **A record that cannot be repaired waits for the owner as `blocked`, not as a breaker.** `lem decisions breaker` and `lem ask put` both read the record first, so neither can run on a record that does not read; the breaker's two causes do not fit either. `Blocked` already means "a failure of the machinery and no choice", which the board shows with its fix.
- **No coordinator agent**: his pick, "No new role".

## What it will not verify

- A real record of an older Lem that does not read: none exists on this Mac (every record here reads, by the scan above). The unit cases build one.
- The session's judgment in a real repair: `stages/record.md` is a stage text, whose test is a real task.
