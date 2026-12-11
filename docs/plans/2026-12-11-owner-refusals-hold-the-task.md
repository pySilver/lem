# A refusal that only the owner clears holds the task

careful: yes, because the owner called it careful (2026-12-11), and task 1 reaches the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria": it puts a new form of a `Blocked` hold into a task's record, which Lem 0.4.29 must still read, and lifts it at the read of the record. Tasks 1 and 2 reach "The landing lets through a change that should not land" and "A decision that is the owner's is taken without him": the hold keeps the landing from going past a release, which is his word.

## Acceptance criteria

Size: full, because four refusals of the landing, the task's record, the board's "Waits for you" and the landing's next step all change.

1. A `size` refusal of `lem land propose` that only a release of Lem can clear puts a hold on the task that waits for a release after the one that refused.
   1. lem-proposes-the-split runs `lem land propose` on Lem 0.4.29.
   2. Its body has 71,732 characters, and GitHub takes 65,536.
   3. Without the notes' own `## Decisions` lines, Lem's lines alone still make the body longer than 65,536 characters.
   4. The command refuses with `size`, as today, and the task now has a hold whose line says that it waits for a release of Lem after 0.4.29.
2. A `size` refusal that the session can clear by its own notes puts no hold, as today.
   1. A task's body has 70,000 characters, and 10,000 of them are the notes' own `## Decisions` lines.
   2. Without them the body has 60,000 characters, which GitHub takes.
   3. The command refuses with `size`, as today, the task has no hold, and the session cuts its notes.
3. The merge's edit of the body that refuses with `text` because of Lem's own lines puts the same hold, which waits for a release after the one that refused. The `text` refusal that the owner's own words on GitHub cause puts no hold, as today.
4. A `review-archive` refusal and the git failure of the red run each put a hold on the task whose line names the owner's step, and his "go on" lifts it, as for `explainer_block` today: a reviews folder Lem cannot read gives the line "put the reviews folder right, then say go on".
5. "Waits for you" and `lem waiting` list a task with such a hold as the owner's turn, in the look of the review's stop, with the hold's line, and never as "since Lem stopped it". The board's server sends one message to the task's thread in his Inbox.
6. Lem's guard sends no `status` wake to the session of a task with such a hold: lem-proposes-the-split, held from 20:00 UTC, gets no wake at 20:45 or at any later look while the hold stands.
7. While such a hold stands, the landing does not go on past it: `lem land next` names the wait, not `propose` or `merge`, and `lem land start` refuses with the hold's line.
8. A newer Lem lifts a hold that waits for a release, and the task's session runs the refused step again.
   1. lem-proposes-the-split holds for a release after 0.4.29.
   2. The owner releases 0.4.30, and Lem 0.4.30 runs on his Mac.
   3. The hold is gone, and the task's session runs `lem land propose` again with no word of his.
   4. When 0.4.30 still refuses for Lem's own lines, the task gets a new hold that waits for a release after 0.4.30, and "Waits for you" lists it again.
9. Lem 0.4.29 reads a task's record that holds the new hold, and the new release reads each hold that 0.4.29 wrote: a record with a hold for a release after 0.4.29, written by the new release, opens with `lem task show` on 0.4.29.

## How it works

```mermaid
flowchart TD
  A["A landing step refuses"] --> B{"Is the fix the owner's alone?"}
  B -->|"no"| C["The session repairs it, as today"]
  B -->|"yes"| D["A hold for the owner, shown in Waits for you as his turn"]
  D --> E["No status wake, and the landing does not go on"]
  E --> F{"Does it wait for a release?"}
  F -->|"yes"| G["A newer Lem lifts it, and the session runs the step again"]
  F -->|"no"| H["The owner's go on lifts it"]
```

The hold of a release, told as one run:

1. lem-proposes-the-split runs `lem land propose` on Lem 0.4.29, and the body is over GitHub's limit with Lem's own lines alone.
2. The command writes a `Blocked` hold whose `why` opens with "waits for a release of Lem after 0.4.29:", then refuses with `size` as today.
3. The guard watches no task with a hold, `lem land next` names the wait, and "Waits for you" shows the owner's turn.
4. Lem 0.4.30 reads the record: the hold names a release older than the one that runs, so the read gives the record with no hold and one state entry, "a newer Lem runs: the hold for a release is gone".
5. The board's server sends the session `lem: SLUG lifted` once, and the session runs `lem land next`, which names `propose`. The guard watches the task again, with its clock from that wake.

The hold of the owner's step: the `why` opens with "waits for the owner's step:", the fix names his step, and his "go on" is `lem task move SLUG STATUS --line "go on"` with the status the task has, which clears it and keeps the status.

## Tasks

1. **The hold, its read and its wait** (criteria 6, 7, 8, 9; tests after: the form of the module decides where its cases belong). One model module for the two forms of the hold, `Blocked` with the old keys only, each told by the first words of its `why` as `review_stop.waiting` tells the stop's (O17a): the hold of a release (`waits for a release of Lem after VERSION: ...`) and the hold of the owner's step (`waits for the owner's step: ...`), with the one function that puts either on a record, as `explainer_block.blocked` does, and leaves a task that a hold keeps already as it is. The read of a record lifts a hold of a release when the release that runs is newer, beside `store/old_stop.py`, with one state entry at the hold's own moment so that each read gives the same record (task_file.read takes the running release from `kernel/release.running`, and the pure rule takes it as an argument). The move table refuses every move but a drop while a hold of a release stands (O2a, O12a), and lets a move to the status the task has through for a task in `landing` or `open` only to lift a hold of the owner's step (O10a). `phases` gives the step `wait` with the hold's `why` and `fix` for either form, ahead of every row of `preparing`, of an open request's steps, and of `merged` and `clean` in `phases.after` for a landing that GitHub merged (criterion 7; question 2 of the talk). The list and the board name the due step of an open request through their own rule, `model/owner/due.py::due_of`, which gives the hold's wait ahead of `opened` as it gives the stop's (`review_stop.stopped`), so `actor_of` names no merge of the owner's or the server's and `merges.merge_rows` gives no row beside the hold's (question 10 of the talk); `start_said.held` refuses with the hold's `why` in its own `why`. The board's server sends the task's live session one wake of its own after the lift (O15a), `lem: SLUG lifted`, a new value of `WakeWhy` beside the old ones (the release before skips a line it cannot decode, `app/sessions/log.read`). It is due for a task that has not ended, whose journal holds the lift's state entry, and whose session acts hold no `lifted` wake at or after that entry's moment: the act on record is what says it was sent, so the next look sends nothing more. It reaches the hold's task in any status, `open` too, which the guard does not watch (question 3 of the talk). The guard reads a `lifted` wake as an open (`app/sessions/guard_look.event_of`), so its quiet clock and its stop start again from it, and a status wake sent between the hold and the release (O14a) counts no more. The guard watches nothing else new: it watches no task with a hold today (`guard_rule.watched`), which holds criterion 6.
   Files: `src/lem/model/landing/` (a new module for the hold), `src/lem/store/task_file.py`, `src/lem/model/task/table.py`, `src/lem/model/landing/phases.py`, `src/lem/model/landing/start_said.py`, `src/lem/model/owner/due.py`, `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/guard_look.py`, a duty of the lift's wake beside `src/lem/board/duties/guard.py`.
2. **The holds of a release: `size` and `text`** (criteria 1, 2, 3, 8; tests after). `lem land propose` tells Lem's own lines from the notes': the body printed with no lines of the notes' `## Decisions` (`pr_folds.parted(notes)`) still over the limit puts the hold of the release that runs, written through the record's revision under the step lock, and then refuses with `size` as today; a body that fits without them puts no hold (O6a). The merge's edit (`merge_text.fits`) puts the same hold only when the merge's lines alone are over the limit (O7a), and the text on GitHub that the owner can cut keeps the `text` refusal with no hold. The merge's lines are every line `merge_notes.wanted` names, those already on GitHub and those the edit adds: a line the edit needs comes back after any cut, so the owner cannot cut it. `pr_size.edited` gives the two parts by that measure, the rest of the newer body as the text on GitHub, and the refusal names them so (question 7 of the talk); today it counts a needed line that GitHub already holds as the text on GitHub. The hold of `text` is written on the record that `merge_text.sent` got back from its own write of `text_waits` (`waits`), through `Context.write`, never on the record `sent` was given, whose revision that write made stale (question 8 of the talk). For `text`, the board's own retry at each look at GitHub is the step again after a newer Lem (O4a, O9a), never `lem decisions log` again (O8a), and the board's problem `text-waits` names no task that such a hold keeps, so the owner sees one row. After GitHub merged, the edit runs inside `lem land merged` (`merged.act`), whose board retry (`board/duties/forge_book.py`) goes on at its own pace and is the step again after a newer Lem; its problem `merged:SLUG` (`forge_book.failed`) names no task that such a hold keeps, as `text-waits`. A `text` refusal inside `lem land merge-review` (`mergeread.act`) comes before the read goes on record, so after a newer Lem no read covers the tip: the lift's wake (task 1) brings the session of the `open` task, `lem land next` names `merge-review` (`phases.opened`), and a fresh merge agent reads the tip again; the refused read's reply stays in its own file, which no read names. Each refusal's `fix` says that the task waits for a release of Lem, the owner's word.
   Files: `src/lem/app/landing/propose.py`, `src/lem/app/landing/pr_size.py`, `src/lem/app/landing/pr_text.py`, `src/lem/app/landing/merge_text.py`, `src/lem/app/landing/text_now.py`, `src/lem/board/duties/text.py`, `src/lem/board/duties/forge_book.py`.
3. **The holds of the owner's step: `review-archive` and the git failure** (criteria 4, 7; tests after). `review_archive.before_start` puts the hold of the owner's step with the line "put the reviews folder right, then say go on" and refuses as today. The red run's git failure gets a mark of its own beside its code `criteria` (O1a), so that only it puts the hold and the other refusals of the code stay the session's to repair. The mark lives on through each place that makes the refusal again: `checks_red_places.kept` builds a new `Refusal` from the code, the why and the fix of the one it caught, and gives it the caught one's mark too (question 5 of the talk). In the landing's checks the mark stops the run before the project's commands (O11a) and puts the hold; in the build's `lem criteria red` it puts the hold with the task's status kept (O10a).
   Files: `src/lem/app/landing/review_archive.py`, `src/lem/app/landing/checks_red_run.py`, `src/lem/app/landing/checks_red_places.py`, `src/lem/app/landing/checks_verdict.py`, `src/lem/app/landing/checks_criteria.py`, `src/lem/app/landing/checks_judge.py`, the command of `lem criteria red`.
4. **The owner's turn on the board and in his Inbox** (criterion 5; tests after). `kinds.blocked_said` gives either form the look of the review's stop ("user") with a note of its own, never "since Lem stopped it". The Inbox keeps the block's row of such a hold when the task's session is gone, as it keeps the stop's, and its one message names both the owner's step and that no session runs (O13a).
   Files: `src/lem/board/views/waits/kinds.py`, `src/lem/addons/inbox/source.py`, `src/lem/addons/inbox/stops.py`.
5. **The stage texts** (the documentation task). `skills/lem/stages/land-repair.md`, the part on `size` and `text` (about lines 186-212), tells the session to "tell the owner in one line ... and wait for his word": the command now puts the hold, and the session says the refusal's line once and waits for the wake. `skills/lem/stages/land.md` and `skills/lem/prompts/session.md`, where they name the waits of a landing and the `status` wake: a hold of a release lifts with a newer Lem and a status wake follows; a hold of the owner's step lifts with his "go on" as the fix names. Any page of `docs/` that lists the holds of a task or the waits of "Waits for you".

## Decisions

- **The form of the hold is a `Blocked` with the old keys only, told by the first words of its `why`** (the owner's O17a): Lem 0.4.29 decodes it (`records/holds.py`), and a new key would be lost when 0.4.29 writes the whole record (`store/tasks.py`).
- **The lift is a read of the store, as the old release stop's** (`store/old_stop.py`): no command and no server duty writes it, so every command and the board see the task running at once on the newer Lem, and the next write keeps that form. It rests on the ruling "The task runs on" (`docs/rulings/rulings.md`, 2026-12-08).
- **The lift has a wake of its own, sent once by the board's server** (the owner's O15a: "when a newer Lem lifts the hold, the board's server wakes the task's session at once"). The lift's state entry carries the hold's own moment (the store reads no clock, `store/old_stop.py`), so a guard's rule on that entry cannot tell a status wake sent before the release from one sent after it (question 6 of the talk); the `lifted` act on record tells it, and the guard's clock starts again from it.
- **The owner's go on for a task in `landing` or `open` is a move to the status it has.** The table refuses a move into a status of the landing today (`table.landing_refusal`); a move to the same status, only while a hold of the owner's step stands, writes the line alone and clears the hold, and adds no command.
- **A `text` hold stands also after GitHub merged the pull request**, as criterion 3 says with no exception: the server's cleanup takes no task with a hold (`board/duties/clean.py`), so the worktree stays until the newer Lem's edit, which is the edit criterion 3 waits for.
- **A race of one status wake is accepted** (the owner's O14a): a hold put between the guard's last read and its send gets that one wake, with no new lock.

## Not verified

- The four tasks that wait now, lem-proposes-the-split among them, get no hold: the hold needs the release that carries this work (the owner's O3a and O5a), and that release lifts their wait anyway.
- A real release on the owner's Mac: the lift is shown with a record whose hold names an older release than the one that runs, not with two installed releases.
