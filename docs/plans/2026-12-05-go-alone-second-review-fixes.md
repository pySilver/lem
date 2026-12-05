# The second fixes of the review of go alone

careful: yes, because task 1 decides whether a night's task that went on after its breaker takes a question's option for the owner by his "go alone" or sends it to his Inbox ("A decision that is the owner's is taken without him"), and it changes how a record of the release before is read ("A task's record is lost or wrong").

The merge review of pull request 218 (`docs/plans/2026-12-05-go-alone-review-fixes.md`, squash
commit `de100cbea`) confirmed two must-fix of its review 2 at tip `7fc4a2b8a`. This plan fixes
those two and nothing else of that review.

## Acceptance criteria

Size: full, because the two fixes reach two rules of pull request 218: how a night's go-on of the release before is read, and when the owner's "busy" wakes a task's session.

1. A night's task that the owner sent on with "go alone", and that goes on after its breaker, goes alone by his word, also when it began on Lem 0.4.24: its next question takes its recommended option, and `--alone` approves its criteria without him. A night's task that went on after its breaker under Lem 0.4.24 itself, with no word of his on it, keeps the night's path.
   1. The night opens task tidy-export-names at 02:00, on Lem 0.4.24.
   2. The owner updates Lem.
   3. At 09:00 he says "go alone" on tidy-export-names.
   4. At 11:00 its breaker trips, and the task goes on in tidy-export-names-2, which still names the release 0.4.24 it began on.
   5. The next question of tidy-export-names-2 takes its recommended option, is logged as a decision of Lem's, and does not reach his Inbox.
   6. `lem criteria approve tidy-export-names-2 --alone` approves its criteria without him.
   7. Another night's task, tidy-order-dates, went on after its breaker while Lem 0.4.24 still ran, with no word of his: its next question goes to his Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_alone_rule.py` in `tests/unit/owner/test_alone_rule.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_alone_criteria.py` in `tests/unit/owner/test_alone_criteria.py`
2. The owner's typed `lem owner busy` wakes the live session of each task that goes alone by it with `lem: SLUG owner`, also a task with no question that waits, and also when he types it a second time. The same "busy" that a joined machine sends again wakes no session of a task that owes him nothing.
   1. Task export-notes-in-order is building, its session is live, and no question of it waits.
   2. At 08:00 the owner types `lem owner busy` in another session.
   3. The session of export-notes-in-order gets `lem: export-notes-in-order owner`.
   4. A first `lem owner busy` stops after its write and before its wake; the owner types `lem owner busy` again, and the session gets `lem: export-notes-in-order owner`.
   5. The MacBook and the Mac mini hold the same "busy" of 08:00, and export-notes-in-order runs on the mini and owes him no question and no effect.
   6. At the next look of the two machines, the mini takes the same "busy" again, and the session of export-notes-in-order gets no line.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy.py` in `tests/unit/owner/test_busy.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_busy_peers.py` in `tests/unit/addons/outside/test_busy_peers.py`

## How it works

When the owner's "busy" wakes a task's session, after this plan:

```mermaid
flowchart TD
  A["A busy reaches the machine"] --> B{"Which busy"}
  B -->|"typed, or newer than the machine's"| C["Each task that goes alone by it is swept"]
  C --> W["Its live session gets the line lem SLUG owner"]
  B -->|"the same busy, heard again"| D{"The task owes him a question or an effect"}
  D -->|"yes"| E["It is swept, and its session gets the line"]
  D -->|"no"| F["Nothing is written, and no session gets a line"]
```

## Tasks

1. **A go-on of this release is no go-on of Lem 0.4.24.** Criterion 1.
   `src/lem/store/night_form.py` `carried_open` reads a record whose `release` is 0.4.24 or older as
   a go-on that Lem 0.4.24 wrote. But `src/lem/app/tasks/goes_on.py` `carried_record` copies
   `release=record.release` into every go-on, since the release stop reads the release the task
   began on. So a go-on that this release writes after the owner's "go alone" (its `mode_since`
   is his word's moment, before its `opened`) has the old form's facts, and `read` moves its
   `mode_since` to its `opened`: `alone()` then gives `by="night"`.
   Mark the go-on this release writes with a new key that the go-on does not copy from the
   record it goes on from: `Record.went_on`, the release that wrote the go-on
   (`release.running()` in `carried_record`), `None` by default and on every other record.
   `carried_open` is true only for a record with no `went_on`. The release of the record stays as
   it is. A record of Lem 0.4.24 has no such key and reads as before; Lem 0.4.24 reads a record
   with the key, since `Frozen` forbids no unknown field (`src/lem/records/base.py`), and the
   case below checks it.
   Tests in `tests/unit/owner/test_alone_rule.py`: the run of criterion 1 with a record that the
   real go-on writes (`goes_on.carried_record` over `resumes.breaker_task`) from a record of
   release `"0.4.24"`, read back through `tasks.read`, gives `by="word"` and `takes_options`
   true; on `de100cbea` it gives `by="night"` and fails. The present case
   `test_a_nights_go_on_that_lem_0_4_24_wrote_keeps_the_nights_path` holds step 7 of criterion 1. A
   case for the record's form: a record written with `went_on` decodes as the 0.4.24 `Record`
   would (each old key is there), and a record of the old form with no `went_on` decodes.
   Step 6 of criterion 1, the approval, takes another route (`model/criteria/approvers.py`
   `by_alone` and `no_on_record`, by `alone.night_path`), so it gets a case of its own in
   `tests/unit/owner/test_alone_criteria.py` (question 4 of the plan talk), in the form of
   `test_go_alone_after_with_me_and_his_no_on_a_nights_task_approves_without_him`: the go-on
   record above, with his No on its criteria's wait, the sheet and the personas' read on record,
   and `lem criteria approve SLUG --alone --file FILE` through `approve_command.run`, approves by
   `alone`; on `de100cbea` it is refused `said-no` on the night's path.
   Correct the docstrings of `night_form.py` and `goes_on.py` `carried_record`.
   Files: `src/lem/records/record.py`, `src/lem/app/tasks/goes_on.py`,
   `src/lem/store/night_form.py`, `tests/unit/owner/test_alone_rule.py`,
   `tests/unit/owner/test_alone_criteria.py`.
2. **A typed or newer "busy" wakes; only the same "busy" heard again stays silent.** Criterion 2. `src/lem/model/task/alone_word.py` `went` gives the picks `None` when the record does
   not change, and `src/lem/app/tasks/alone_one.py` `gone` then returns before `woken`. A sweep of
   "busy" writes no word, and the marks are written before the sweep (`app/owner/busy.py`
   `busied`), so on a task with no question that waits the record never changes, and no session
   wakes. The base before pull request 218 sent `lem: SLUG owner` there.
   The sweep of a "busy" that `busy.said` wrote (decision 2: the owner's `lem owner busy`, and a
   joined machine's newer "busy" through `addons/peers/busy_take.py` `taken`) wakes the live
   session of each task it sweeps, changed or not, and says so in `Went.woke`. A sweep of a
   "busy" that `said` did not write (a take of the same word that lost the race of decision 2) and
   the sweep of the same "busy" heard again (`busy_task.one_owed`, through `busy_repos.owed`)
   wake only when the write changed the record. `busied` gives `written` to
   `busy_task.sweeping`, and the typed command's sweep wakes as one after a write whatever
   `written` says (decision 2, the gate's pick on question 2); a case in
   `tests/unit/owner/test_busy.py` runs two typed `lem owner busy` with `clock.now` held in one
   whole second, the first stopped after its write and before its wake, and the second wakes. "Changed or not" covers only a word that holds; the outcome of one
   task's sweep decides its wake (question 3 of the plan talk):
   - the word no longer holds on the machine (`alone_one.while_held`: a "back" said while the
     sweep read his Inbox): no write and no wake;
   - the word is not newer than the task's own (`alone_word.newer`: a "with me" said after the
     "busy"): no write and no wake;
   - the word holds, is newer, and changes the record: the write and the wake, as now;
   - the word holds, is newer, and leaves the record as it was (a task with no question that
     waits, or a run after one that wrote and stopped before its wake): no write, and the wake
     only after a write of `said`, or for the typed command.
   `went` gives the picks `()` in the last case, so that `None` keeps one meaning, a word that
   does not hold or is not newer, and `making` writes nothing for `()` with the record unchanged.
   The cases `test_a_back_said_while_the_sweep_reads_his_inbox_leaves_the_question_open` and
   `test_a_with_me_written_during_the_busy_sweep_keeps_the_tasks_questions` of
   `tests/unit/owner/test_busy.py` assert no wake too, each with a live task session open in its
   world, and the "with me" case runs the sweep through `busied`, not a direct call of
   `one_swept`: `alone_acts.woken` returns before any wake when no session is open, so a no-wake
   assert in a world with none cannot fail (the gate's pick on question 3 of the plan talk;
   `docs/rulings/history.md`, "The tests are chosen by what can fail, and a task is quick").
   The same "busy" heard again on a task that owes only an effect (`busy_task.one_owed`, the run
   of `alone_acts.ran` with no sweep) wakes the live session when the run cleared an effect,
   which `app/asks/due.py` `ran` writes on the record: fewer effects due after the run than
   before (question 5 of the plan talk). That is the chart's "It is swept, and its session gets
   the line" for an effect, and it reaches the session that a first sweep wrote and stopped
   before its withdrawal and its wake. An effect that fails again writes nothing and wakes
   nothing, so a look of the joined machines every 5 seconds (`addons/peers/look.py`
   `LIST_FRESH`) does not wake the session every 5 seconds while his Inbox does not answer. The
   case `test_a_withdrawal_the_sweep_could_not_send_goes_at_the_next_take_of_the_same_busy` of
   `tests/unit/addons/outside/test_busy_peers.py` asserts the one wake when the withdrawal goes,
   and a case beside it asserts no wake for a withdrawal that fails again. "go alone" and "with me" keep their rule: a word that is not newer than the task's
   word writes nothing and wakes nothing. How the sweep tells `gone` to wake is the builder's
   choice; the gates (wemake's counts of members and arguments) may decide the place.
   Tests in `tests/unit/owner/test_busy.py`: a typed `lem owner busy` on a task with a live
   session and no question wakes it once; a second typed `lem owner busy`, after a first one whose
   wake did not run, wakes it; each fails on `de100cbea`. In
   `tests/unit/addons/outside/test_busy_peers.py`: the same "busy" taken again on a task that owes
   nothing wakes no session; a second take of a newer "busy" that enters `busied` after the first
   take wrote the file (`said` gives `written` false) wakes no session of a task that owes
   nothing, while the first take woke it once.
   Correct what the change makes false: the docstrings of `alone_one.py` ("A word that changes
   nothing on the record writes nothing and wakes no session"), `alone_word.py`, `busy.py`,
   `busy_task.py` and `busy_repos.py`. `skills/lem/stages/correct.md` already says that "busy"
   wakes the live session of each task that goes alone by it, which the change makes true again.
   Files: `src/lem/app/tasks/alone_one.py`, `src/lem/app/owner/busy_task.py`,
   `src/lem/app/owner/busy_repos.py`, `src/lem/app/owner/busy.py`,
   `src/lem/model/task/alone_word.py`,
   `tests/unit/owner/test_busy.py`, `tests/unit/addons/outside/test_busy_peers.py`.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high, as its pane's status line showed (the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`); it sat alone, with no stand-in. Another family
  than the defender's.
- The defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

Seven turns, under the bound of 22 (4 × 5 questions + 2). Agreement carries no authority: the
review before the pull request reads each settled position as a claim.

The list, as the reviewer numbered it:

1. **Can a write from Lem 0.4.24 erase `went_on` during the update?** The old board's Inbox look
   can clear a withdrawal carried due into a go-on that the new app published, and the whole-record
   write of 0.4.24 (`store/tasks.py`, `update_held`) drops the key; `night_form.carried_open` then
   gives the night's path back. Design choice. The defender refuted it twice: the old writer lives
   only until the hand-over (`board/handover.py`, `LOOK` 5 seconds, then `lem serve ensure` stops
   it, `board/ensure.py`), no mark survives a write of the release before (decision 1), the same
   window stands for every key under the two-release rule of `AGENTS.md`, and the loss lands on the
   safe side, his Inbox. The reviewer held it twice: `Handover.ended` may leave the old board
   serving, so nothing bounds its last write. Goes to `stages/plan.md`, step 5.
2. **Can two copies of the same peer word both get the wake for a newer word?** Two takes of one
   joined word both pass the first read of `busy_take.taken` and both enter `busied`, so the place
   of the sweep cannot say "heard again". Design choice. Repaired first (`8516e047e`): decision 2
   changed, a "busy" that `busy.said` wrote under its lock is the typed or newer one. The reviewer
   held it at the cause: a second typed `lem owner busy` in the same whole second as the first
   (`kernel/clock.py`, `now`, drops fractions) gets `written` false and wakes nothing. The defender
   refuted it (no person types again inside that second after a stop; the same moment is the same
   "busy" by the ask's words); the reviewer held it again. Goes to `stages/plan.md`, step 5.
3. **Does a full sweep wake a session after a newer word stops it?** "Changed or not" would wake
   after a "back" during the Inbox read (`alone_one.while_held`) or a newer "with me"
   (`alone_word.newer`), which give the same `(None, None)` as a valid sweep with no change.
   Design choice. Repaired first (`7c9c748fa`): task 2 names the four outcomes of one task's sweep,
   and `went` gives the picks `()` for a word that holds and changes nothing. The reviewer agreed
   with the four outcomes and held the tests: the no-wake asserts pass with no live session, and the
   "with me" case calls `one_swept` directly, past the full rule of `busied`. The defender refuted
   it (the new live-session case of the same file needs the session in `shop`; `one_swept` goes
   through `gone`); the reviewer held it again. Goes to `stages/plan.md`, step 5.
4. **How does task 1 prove the approval in criterion 1, step 6?** The case checks
   `takes_options`, while the approval takes `approvers.by_alone` and `no_on_record`. Settled:
   repaired (`431cfae64`), a case in `tests/unit/owner/test_alone_criteria.py` approves the go-on
   record with his No, the file and the read on record; the reviewer: closed. Settled by the two,
   not checked by the review.
5. **What does an equal peer word do when only an effect is due?** The chart wakes, task 2 woke
   only on a change, and `one_owed` runs the effect with no sweep. Design choice. Repaired first
   (`2e8791165`): the effect path wakes when fewer effects are due after the run than before, and
   one that fails again wakes nothing. The reviewer held it, a layer over task 2's run of due
   effects on the same "busy": the count falls also when the session's own `settled` cleared the
   effect, and the effect path has no `while_held`, so a wake may follow a "back". The defender
   refuted it (at most one extra line, on which the session reads its record,
   `skills/lem/stages/correct.md`); the reviewer held it again. Goes to `stages/plan.md`, step 5.

The mechanisms the repairs added:

- The `written` of `busy.said` as the sign of a typed or newer "busy" (question 2): a change of
  decision 2, at the cause (the reviewer's word); a design choice.
- The picks `()` of `went` for a word that holds and changes nothing (question 3): a change of
  task 2's wake rule, at its cause; a design choice on its tests.
- The wake of `one_owed`'s effect path on a cleared effect (question 5): a layer over the run of due
  effects on the same "busy", code of pull request 218 (`busy_task.one_owed`) and node E of the
  chart in the approved criteria's "how" (the reviewer's word); a design choice.

The design choices, after the talk, by `stages/plan.md`, step 5 (the decisions log of the task):

- Question 1, decision 1, by the personas (developer and a maintainer of Lem written for the
  question, two of two, one family; the gate held it): the plan as it stands, the mark `went_on`,
  with the gap accepted. A go-on that the old 0.4.24 board server saves in the seconds of an
  update's hand-over loses the mark and asks the owner in his Inbox until his next word on it; the
  same gap stands already for `went_alone`, `held_withdrawal` and `after_yes`, which 0.4.24 does
  not know either. Not taken: the comparison with the first task of the line (a read of other
  records in the path of every record read), a go-on that names the new release (a change of the
  release stop), and no continuation while an old server serves (a wait with no end).
- Question 2, decision 2, by the gate (checkable, approved criterion 2: "also when he types it a
  second time"): reversed in part. The typed command takes the full wake whatever `written` says;
  an Inbox reply and a joined machine's take go by `written` (decision 2, task 2).
- Question 3, task 2's tests, by the gate (checkable: `alone_acts.woken` returns with no open
  session; `docs/rulings/history.md`, "The tests are chosen by what can fail, and a task is
  quick"): reversed. Each no-wake case has a live task session, and the "with me" case runs
  through `busied` (task 2).
- Question 5, task 2's effect path, by the gate (cheap: at most one extra line, on which the
  session reads its record, and a small edit to change it): the plan as it stands, the wake when
  fewer effects are due after the run than before.

Task 2's wake rule was named by questions 2, 3 and 5. No question was raised after the list, and
no addition was refused as unpriced.

What changed in the plan: task 1 has a case for the approval of criterion 1, step 6 (question 4);
task 2 tells a typed or newer "busy" by the `written` of `busy.said` (question 2, decision 2),
names the four outcomes of one task's sweep and the picks `()` (question 3), and wakes on an effect
that the same "busy" cleared (question 5).

## Decisions

- **The mark of a go-on of this release is a new key of the record, `went_on`.** It rests on
  two reads of the code: `carried_record` must keep the release the task began on, which the
  release stop reads (`store/tasks.py`, `model/task/release.py`), so the release cannot tell the
  two go-ons apart; and no value of the task tells them apart either, since a go-on of this
  release after his "go alone" and a go-on of Lem 0.4.24 both keep a `mode_since` before
  `opened`. The other way, to compare `mode_since` with the first open of the line read from the
  dropped task's record, reads a second record that retention may fold. The new key goes beside
  the old ones, as the rule for a change of a record's form says; the release after the next may
  drop it with the read of `night_form.py`. A whole-record save by the old 0.4.24 board server in
  the seconds of an update's hand-over drops the key, and that go-on then asks the owner in his
  Inbox until his next word on it: a gap the personas accepted (question 1 of the plan talk), which
  stands already for the keys of the ask that 0.4.24 does not know.
- **"Typed or newer" is a "busy" that `store/busy.py` `said` wrote; "heard again" is one it did
  not write** (question 2 of the plan talk). `said` writes the file only for a word newer than
  the file's, under `busy.lock`, and gives `written`. The owner's typed `lem owner busy` carries
  the moment he typed it, newer than the file's, so its `said` writes, a second typed one too; a
  joined machine's newer word writes too. The same word heard again writes nothing, also when two
  takes of it pass the first read of `addons/peers/busy_take.py` `taken` at once and both enter
  `busied` (the peer route and the look each take in a worker thread, `busy_route.heard`,
  `busy_word.exchanged`): the lock lets one write, and the other's `written` is false. The place
  of the sweep cannot say that, since both takes reach `busied`. So `busied` gives `written` to
  its sweep (`busy_task.sweeping`), and task 2 wakes a task the record of which stays as it was
  only after a write. No new fact goes on the record, and no new lock: the one of `said` decides.
  The typed command is the one exception, by the gate's pick on question 2 of the plan talk
  (approved criterion 2: "also when he types it a second time", with no limit of time): `lem owner
  busy` (`cli/owner/busy.py` `run`) tells `busied` that it is typed, and its sweep wakes a task
  that stays as it was whatever `written` says, so a second typed command in the same whole second
  as the first (`kernel/clock.py` `now` drops fractions, and `said` gives `written` false on an
  equal moment) still wakes. A reply "busy" in his Inbox (`busy_heard.on_machine`) and a joined
  machine's take (`busy_take.taken`) go by `written`.

## What it will not verify

- A real update from Lem 0.4.24 to this release on the owner's Mac: the cases write a record of
  release `"0.4.24"` and read it with this release's code, which is the read the update meets.
- A live agterm session that gets the line: the cases use the fake of the session's wake that
  `tests/unit/owner/test_busy.py` uses now.
