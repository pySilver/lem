# A refusal that only the owner clears holds the task

careful: yes, because the owner called it careful (2026-12-11), and task 1 reaches the topic "A task's record is lost or wrong: its state, its decisions and its approved criteria": it puts a new form of a `Blocked` hold into a task's record, which Lem 0.4.29 must still read, and lifts it at the read of the record. Tasks 1 and 2 reach "The landing lets through a change that should not land" and "A decision that is the owner's is taken without him": the hold keeps the landing from going past a release, which is his word.

## Acceptance criteria

Size: full, because four refusals of the landing, the task's record, the board's "Waits for you" and the landing's next step all change.

1. A `size` refusal of `lem land propose` that only a release of Lem can clear puts a hold on the task that waits for a release after the one that refused.
   1. lem-proposes-the-split runs `lem land propose` on Lem 0.4.29.
   2. Its body has 71,732 characters, and GitHub takes 65,536.
   3. Without the notes' own `## Decisions` lines, Lem's lines alone still make the body longer than 65,536 characters.
   4. The command refuses with `size`, as today, and the task now has a hold whose line says that it waits for a release of Lem after 0.4.29.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_body_size.py::test_a_body_over_the_limit_is_refused_before_the_push_and_the_send` in `tests/unit/landing/test_body_size.py`
2. A `size` refusal that the session can clear by its own notes puts no hold, as today.
   1. A task's body has 70,000 characters, and 10,000 of them are the notes' own `## Decisions` lines.
   2. Without them the body has 60,000 characters, which GitHub takes.
   3. The command refuses with `size`, as today, the task has no hold, and the session cuts its notes.
   - no test: it reaches "A task's record is lost or wrong" (a hold where none belongs), but it keeps the base's behavior, which puts no hold on any `size` refusal, so a test of it passes on the base; the line between it and criterion 1, the body without the notes' decisions, is held by criterion 1's case, whose decisions are the record's
3. The merge's edit of the body that refuses with `text` because of Lem's own lines puts the same hold, which waits for a release after the one that refused. The `text` refusal that the owner's own words on GitHub cause puts no hold, as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_body_size.py::test_the_merge_s_edit_over_the_limit_by_lem_s_own_lines_holds_the_task_for_a_release` in `tests/unit/landing/test_body_size.py`
4. A `review-archive` refusal and the git failure of the red run each put a hold on the task whose line names the owner's step, and his "go on" lifts it, as for `explainer_block` today: a reviews folder Lem cannot read gives the line "put the reviews folder right, then say go on".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_step_hold.py` in `tests/unit/landing/test_owner_step_hold.py`
5. "Waits for you" and `lem waiting` list a task with such a hold as the owner's turn, in the look of the review's stop, with the hold's line, and never as "since Lem stopped it". The board's server sends one message to the task's thread in his Inbox.
   - no test: a view of the board, `lem waiting` and one note to the owner's Inbox, which reach no topic; the pictures media/waits-hold-release-before.png, media/waits-hold-release-after.png, media/waits-hold-step-before.png and media/waits-hold-step-after.png prove it
6. Lem's guard sends no `status` wake to the session of a task with such a hold: lem-proposes-the-split, held from 20:00 UTC, gets no wake at 20:45 or at any later look while the hold stands.
   - no test: the change keeps behavior, since the guard of the base already watches no task with a hold (`guard_rule.watched`: `task.hold is None`); that these refusals put the hold is the test of criteria 1, 3 and 4
7. While such a hold stands, the landing does not go on past it: `lem land next` names the wait, not `propose` or `merge`, and `lem land start` refuses with the hold's line.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_held_landing.py` in `tests/unit/landing/test_held_landing.py`
8. A newer Lem lifts a hold that waits for a release, and the task's session runs the refused step again.
   1. lem-proposes-the-split holds for a release after 0.4.29.
   2. The owner releases 0.4.30, and Lem 0.4.30 runs on his Mac.
   3. The hold is gone, and the task's session runs `lem land propose` again with no word of his.
   4. When 0.4.30 still refuses for Lem's own lines, the task gets a new hold that waits for a release after 0.4.30, and "Waits for you" lists it again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_wakes.py::test_a_newer_lem_lifts_the_hold_of_a_release_and_the_session_is_woken_once` in `tests/unit/board/duties/test_wakes.py`
9. Lem 0.4.29 reads a task's record that holds the new hold, and the new release reads each hold that 0.4.29 wrote: a record with a hold for a release after 0.4.29, written by the new release, opens with `lem task show` on 0.4.29.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_hold_old_reader.py` in `tests/unit/landing/test_hold_old_reader.py`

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

1. **The hold, its read and its wait** (criteria 6, 7, 8, 9; tests after: the form of the module decides where its cases belong). One model module for the two forms of the hold, `Blocked` with the old keys only, each told by the first words of its `why` as `review_stop.waiting` tells the stop's (O17a): the hold of a release (`waits for a release of Lem after VERSION: ...`) and the hold of the owner's step (`waits for the owner's step: ...`), with the one function that puts either on a record, as `explainer_block.blocked` does, and leaves a task that a hold keeps already as it is. The read of a record lifts a hold of a release when the release that runs is newer, beside `store/old_stop.py`, with one state entry at the hold's own moment so that each read gives the same record (task_file.read takes the running release from `kernel/release.running`, and the pure rule takes it as an argument). The move table refuses every move but a drop while a hold of a release stands (O2a, O12a), and lets a move to the status the task has through for a task in `landing` or `open` only to lift a hold of the owner's step (O10a). `phases` gives the step `wait` with the hold's `why` and `fix` for either form, ahead of every row of `preparing`, of an open request's steps, and of `merged` and `clean` in `phases.after` for a landing that GitHub merged (criterion 7; question 2 of the talk). The list and the board name the due step of an open request through their own rule, `model/owner/due.py::due_of`, which gives the hold's wait ahead of `opened` as it gives the stop's (`review_stop.stopped`), so `actor_of` names no merge of the owner's or the server's and `merges.merge_rows` gives no row beside the hold's (question 10 of the talk); `start_said.held` refuses with the hold's `why` in its own `why`. The board's server sends the task's live session one wake of its own after the lift (O15a), `lem: SLUG lifted`, a new value of `WakeWhy` beside the old ones (the release before skips a line it cannot decode, `app/sessions/log.read`). It is due for a task that has not ended, whose journal holds the lift's state entry, and whose session acts hold no `lifted` wake after that entry's moment (strictly after: a lift's own wake comes after the release, so after its entry's moment, and a wake that shares the second of the next hold counts for that hold no more; decision 11, the ladder's pick of question 6): the act on record is what says it was sent, so the next look sends nothing more. It reaches the hold's task in any status, `open` too, which the guard does not watch (question 3 of the talk). The guard reads a `lifted` wake as an open (`app/sessions/guard_look.event_of`), so its quiet clock and its stop start again from it, and a status wake sent between the hold and the release (O14a) counts no more. The guard watches nothing else new: it watches no task with a hold today (`guard_rule.watched`), which holds criterion 6.
   Files: `src/lem/model/landing/` (a new module for the hold), `src/lem/store/task_file.py`, `src/lem/model/task/table.py`, `src/lem/model/landing/phases.py`, `src/lem/model/landing/start_said.py`, `src/lem/model/owner/due.py`, `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/guard_look.py`, a duty of the lift's wake beside `src/lem/board/duties/guard.py`.
2. **The holds of a release: `size` and `text`** (criteria 1, 2, 3, 8; tests after). `lem land propose` tells Lem's own lines from the notes': the body printed with no lines of the notes' `## Decisions` (`pr_folds.parted(notes)`) still over the limit puts the hold of the release that runs, written through the record's revision under the step lock, and then refuses with `size` as today; a body that fits without them puts no hold (O6a). The merge's edit (`merge_text.fits`) puts the same hold only when the merge's lines alone are over the limit (O7a), and the text on GitHub that the owner can cut keeps the `text` refusal with no hold. The merge's lines are every line `merge_notes.wanted` names, those already on GitHub and those the edit adds, each with the line break it needs in the body (decision 10, the ladder's pick of question 7): a line the edit needs comes back after any cut, so the owner cannot cut it. `pr_size.edited` gives the two parts by that measure, the rest of the newer body as the text on GitHub, and the refusal names them so (question 7 of the talk); today it counts a needed line that GitHub already holds as the text on GitHub. The hold of `text` is written on the record that `merge_text.sent` got back from its own write of `text_waits` (`waits`), through `Context.write`, never on the record `sent` was given, whose revision that write made stale (question 8 of the talk). For `text`, the board's own retry at each look at GitHub is the step again after a newer Lem (O4a, O9a), never `lem decisions log` again (O8a), and the board's problem `text-waits` names no task that such a hold keeps, so the owner sees one row. After GitHub merged, the edit runs inside `lem land merged` (`merged.act`), whose board retry (`board/duties/forge_book.py`) goes on at its own pace and is the step again after a newer Lem; its problem `merged:SLUG` (`forge_book.failed`) names no task that such a hold keeps, as `text-waits`. A `text` refusal inside `lem land merge-review` (`mergeread.act`) comes before the read goes on record, so after a newer Lem no read covers the tip: the lift's wake (task 1) brings the session of the `open` task, `lem land next` names `merge-review` (`phases.opened`), and a fresh merge agent reads the tip again; the refused read's reply stays in its own file, which no read names. Each refusal's `fix` says that the task waits for a release of Lem, the owner's word.
   Files: `src/lem/app/landing/propose.py`, `src/lem/app/landing/pr_size.py`, `src/lem/app/landing/pr_text.py`, `src/lem/app/landing/merge_text.py`, `src/lem/app/landing/text_now.py`, `src/lem/board/duties/text.py`, `src/lem/board/duties/forge_book.py`.
3. **The holds of the owner's step: `review-archive` and the git failure** (criteria 4, 7; tests after). `review_archive.before_start` puts the hold of the owner's step with the line "put the reviews folder right, then say go on" and refuses as today. The red run's git failure gets a mark of its own beside its code `criteria` (O1a), so that only it puts the hold and the other refusals of the code stay the session's to repair. The mark lives on through each place that makes the refusal again: `checks_red_places.kept` builds a new `Refusal` from the code, the why and the fix of the one it caught, and gives it the caught one's mark too (question 5 of the talk). In the landing's checks the mark stops the run before the project's commands (O11a) and puts the hold. When the preflight gives no result (it gives up on any refusal, another run's `red.lock` among them, `checks_verdict.Judgment.preflight`), no git failure is known before the commands, so they run; the marked failure that the final check of `judged` meets then puts the same hold, and the run ends refused as today (question 9 of the talk); in the build's `lem criteria red` it puts the hold with the task's status kept (O10a).
   Files: `src/lem/app/landing/review_archive.py`, `src/lem/app/landing/checks_red_run.py`, `src/lem/app/landing/checks_red_places.py`, `src/lem/app/landing/checks_verdict.py`, `src/lem/app/landing/checks_criteria.py`, `src/lem/app/landing/checks_judge.py`, the command of `lem criteria red`.
4. **The owner's turn on the board and in his Inbox** (criterion 5; tests after). `kinds.blocked_said` gives either form the look of the review's stop ("user") with a note of its own, never "since Lem stopped it". The row's words come from `model/owner/verbs.py::verb`, which the board's row (`rows.verb_of`) and the terminal's line (`app/owner/said.py::line_of`) both read: for either form it gives the hold's `why` and then its `fix` as the owner's step, as it gives the stop's own words (`REVIEW_STOP`), never "Its session stopped: tell it what to do" (question 11 of the talk). The Inbox keeps the block's row of such a hold when the task's session is gone, as it keeps the stop's, and its one message names both the owner's step and that no session runs (O13a). With no live session that message is a note, not a question (`source.wait_of`), so its words come from the note's path (`payload.words_of`, `note.note`), which reads the row's `why` or its verb (`body.common`), never `stops.block`: `source.eligible_rows` keeps the hold's row and drops the missing session's note for that task, as it does for the stop's, and the note says the hold's `why`, its `fix`, and that no session of the task runs (question 12 of the talk).
   Files: `src/lem/board/views/waits/kinds.py`, `src/lem/model/owner/verbs.py`, `src/lem/addons/inbox/source.py`, `src/lem/addons/inbox/payload.py`, `src/lem/addons/inbox/note.py`.
5. **The stage texts** (the documentation task). `skills/lem/stages/land-repair.md`, the part on `size` and `text` (about lines 186-212), tells the session to "tell the owner in one line ... and wait for his word": the command now puts the hold, and the session says the refusal's line once and waits for the wake. `skills/lem/stages/land.md` and `skills/lem/prompts/session.md`, where they name the waits of a landing and the wakes (`prompts/session.md`, "A wake-up", gets an entry for the line `lem: SLUG lifted`: run `lem land next` and take its step): a hold of a release lifts with a newer Lem and the board's server sends `lem: SLUG lifted` (decision 11); a hold of the owner's step lifts with his "go on" as the fix names. Any page of `docs/` that lists the holds of a task or the waits of "Waits for you".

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

## Plan talk

Who argued the plan:

- The reviewer: Codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its pane's status line showed GPT 6.2 Sol, high. Another family than the defender's. It sat once, with no stand-in.
- The defender: Claude Code; its pane's status line showed Opus 5.5, high.

Seven turns, twelve questions in the reviewer's first list, one raised after it. The turns are in the task directory's `talk-turns.md`.

The list, as the reviewer numbered it:

1. **Can the release before clear a release hold?** (0.4.29 reads the new hold as any `Blocked`, and its move clears it.) Settled, refuted: no step of Lem runs an older release over a record a newer one wrote (AGENTS.md, "A release"), and criterion 9 and O17a ask only that 0.4.29 reads the record. Settled by the two, not checked by the review.
2. **Where does the hold after GitHub's merge stop the landing and the board's retry?** Settled, repaired (63237361a): the hold's wait comes ahead of `merged` and `clean` in `phases.after`, and `forge_book.failed` shows no `merged:SLUG` problem for a task such a hold keeps. Settled by the two, not checked by the review.
3. **What finishes a merge read that a `text` refusal cut off?** Settled, repaired (1abe56faa): the lift's own wake reaches an `open` task, and `lem land next` names `merge-review` again (`phases.opened`). Settled by the two, not checked by the review.
4. **Which moves keep the hold of the owner's step?** Settled, refuted: criterion 4 says "as for `explainer_block` today", whose hold every move clears (`holds.left`), and O2a and O12a refuse moves for the hold of a release only. Settled by the two, not checked by the review.
5. **How does the git failure's mark reach the writer of the hold?** Settled, repaired (620d3c93d): `checks_red_places.kept` gives the refusal it makes again the caught one's mark. Settled by the two, not checked by the review.
6. **What tells the guard that the lift's wake was sent?** A design choice. Repaired once (80077fe0b): the board's server sends one `lem: SLUG lifted` wake, due while no `lifted` act is at or after the lift's entry, and the guard reads it as an open. It held a second time: the lift's entry carries the hold's moment in whole seconds (`kernel/clock.now`), and the board's `text` retry can put the next hold in the same pass as the wake, so the next lift can find the old wake "at or after" it; and task 5 still names a status wake. The two positions: the kept decision, the server's `lifted` wake (O15a, `store/old_stop.py`); the reversed one, the guard's status wake at its first look after the lift, whose race wake before the release leads `guard_due.after_wake` to a restart or a logged stop, and which never reaches an `open` task (`guard_rule.GUARDED`). The decision is below, under "The ladder's picks".
7. **What does the `text` measure count as Lem's own lines?** A design choice. Repaired once (2aeaf621c): the merge's lines are every line `merge_notes.wanted` names, on GitHub or due. It held a second time: the line breaks between those lines count as the text on GitHub, so needed lines of 65,536 characters make a body of 65,537 with no hold, and `pr_size.OURS` asks the session to wait with no hold. The two positions: the strings of `merge_notes.wanted`; or those strings with the line breaks they need. The decision is below, under "The ladder's picks".
8. **Which revision does the `text` hold's write use?** Settled, repaired (32b9ce90f): the record `waits` that `merge_text.sent` wrote. Settled by the two, not checked by the review.
9. **Can the landing run the project's commands after a preflight that gave no result?** Settled: first refuted, then repaired (635080188): when the preflight gives no result, the marked failure that `judged` meets puts the same hold. Settled by the two, not checked by the review.
10. **Can an open pull request show two of the owner's acts while the hold stands?** Settled, repaired (477921a8d): `owner/due.py::due_of` gives the hold's wait ahead of `opened`. Settled by the two, not checked by the review.
11. **Where do the board and the terminal get the hold's line?** Settled, repaired (f9f9d3920): `owner/verbs.py::verb` gives the hold's `why` and `fix`. Settled by the two, not checked by the review.
12. **Where does the Inbox get both facts when no session runs?** Settled, repaired (26086df75), then a hold refuted: `source.eligible_rows` keeps the hold's row and the note path says the `why`, the `fix` and that no session runs; a question sent before the session ended stays as sent, as the stop's (`source.wait_of`). Settled by the two, not checked by the review.

The mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- The filter of `forge_book.failed` (question 2): a layer over the hold after GitHub's merge, which rests on criterion 3 and on the decision "A `text` hold stands also after GitHub merged".
- The mark kept by `checks_red_places.kept` (question 5): a layer over the git failure's mark, the owner's O1a.
- The hold's wait in `owner/due.py::due_of` (question 10): a layer over the hold's due step, criterion 7.
- The Inbox's hold row with no session (question 12): a layer over the Inbox's hold row, the owner's O13a.
- The board's `lifted` wake (question 6): it changed the decision "The guard's status wake after the lift is due at once"; the question closed as a design choice.

Raised, not argued: task 2 takes held tasks out of `text-waits`, but `board/duties/text.py::waiting_of` still gives them to the retry unless the retry reads the hold, and `merge_text.sent` writes a new revision of the record at each try, before the size check. The review before the pull request checks it as a claim.

No addition was refused as unpriced.

What changed in the plan, by task:

- Task 1: the lift's own wake and its files (questions 3, 6); the hold's wait in `phases.after` (question 2) and in `owner/due.py::due_of` (question 10).
- Task 2: the board's retry and problem after GitHub's merge (question 2); the merge read after the lift (question 3); the measure of the merge's lines (question 7); the revision of the `text` hold (question 8).
- Task 3: the mark through `checks_red_places.kept` (question 5); the hold from `judged` after a preflight with no result (question 9).
- Task 4: the row's words from `verbs.verb` (question 11); the Inbox's note with no session (question 12).
- Decisions: "The lift has a wake of its own" replaced "The guard's status wake after the lift is due at once" (question 6).

Agreement carries no authority: the review before the pull request reads each settled position as a claim, not as a fact.

### The ladder's picks

- **Question 6, decision 11, by the gate (checkable):** A, the board's server's own `lem: SLUG lifted` wake. The owner's O15a chose the server's wake at once over the guard's next status wake (O15b, which B is), and `guard_rule.GUARDED` has no `open`, so B fails criterion 8 for a `text` hold on an open task. Written into the plan: the wake is due while no `lifted` wake is strictly after the lift's entry (task 1), and task 5 names the line in `prompts/session.md`, "A wake-up", in place of a status wake.
- **Question 7, decision 10, by the gate (checkable):** B, the needed lines with the line break each needs. Criterion 3 asks the hold for a `text` refusal because of Lem's own lines, and A leaves a body of needed lines over the limit by their line breaks with no hold. Written into task 2.
