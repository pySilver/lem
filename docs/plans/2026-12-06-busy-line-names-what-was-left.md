# A "busy" that could not take one task's question says so, keeps its row and tries again

careful: yes, because task 2 makes the board's server take a question's recommended option for the owner at a later look ("A decision that is the owner's is taken without him"): a try after his "back" would take his decision without him.

Finding 1 of the review pair Opus 5.5 and Sol 6.2 of 2026-12-06
(`.claude/reviews/2026-12-06/pairs/pair2-opus.md`; Sol's answer "sharper" in
`pair2-sol-answers-opus.md`). The request came from the maintaining session, not from the owner.

## Acceptance criteria

Size: full, because the fix has three rules in three places: the command's line, the board's row and the server's look.

1. After the owner's "busy", Lem's line names each task whose question Lem could not take, with the reason. A "busy" that took every question says the line of today.
   1. export-notes-in-order is in its interview, and its question "Keep an empty cell for a missing note?" waits in the owner's Inbox.
   2. The Inbox does not run.
   3. At 08:00 the owner types `/lem busy`.
   4. Lem's line says that he is busy since 08:00, names export-notes-in-order with the reason (the Inbox does not run), and says that Lem tries that task again when the Inbox answers.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_left.py::test_criteria_1_and_2_a_busy_with_the_inbox_down_names_the_task_and_keeps_its_row` in `tests/unit/owner/test_busy_left.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_left.py::test_the_busy_line_names_each_task_it_left_with_why` in `tests/unit/owner/test_busy_left.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_left.py::test_a_read_with_no_answer_leaves_that_task_and_sweeps_the_next` in `tests/unit/owner/test_busy_left.py`
2. A task whose question Lem could not take at a "busy" keeps its row in "Waits for you" while the question waits. The row leaves when a sweep takes the question.
   1. The same task, after the "busy" of criterion 1.
   2. "Waits for you" still shows export-notes-in-order with its question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_left.py::test_criteria_1_and_2_a_busy_with_the_inbox_down_names_the_task_and_keeps_its_row` in `tests/unit/owner/test_busy_left.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_busy_left.py::test_his_turn_under_busy_holds_while_a_question_the_sweep_takes_is_open` in `tests/unit/owner/test_busy_left.py`
3. While the owner is busy, the board's server tries each such task again at each look of the Inbox, and the first try that the Inbox answers sends the task alone.
   1. The same task, after the "busy" of criterion 1.
   2. At 08:05 the Inbox runs again.
   3. At the server's next look, the question leaves the owner's Inbox with "No longer asked: you are busy", and Lem takes its recommended option.
   4. The row of export-notes-in-order leaves "Waits for you".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_busy_retry.py::test_criterion_3_the_first_look_the_inbox_answers_sends_the_task_alone` in `tests/unit/addons/outside/test_busy_retry.py`
4. After the owner's "back", the server tries no task again: a question that Lem could not take stays his.
   1. The same task, after the "busy" of criterion 1.
   2. At 08:03 the owner types `/lem back`.
   3. At 08:05 the Inbox runs again, and the server looks.
   4. The question stays in his Inbox, Lem takes no option for it, and its row stays in "Waits for you".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_busy_word_locked.py::test_a_back_written_while_the_try_again_waits_for_the_lock_takes_no_pick` in `tests/unit/task/test_busy_word_locked.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_busy_word_locked.py::test_a_word_that_holds_at_the_make_and_not_under_the_lock_writes_nothing` in `tests/unit/task/test_busy_word_locked.py`

## How it works

```mermaid
flowchart TD
  A["The owner says busy"] --> B{"Lem takes the task's question?"}
  B -->|"yes"| C["The task goes alone, and its row leaves"]
  B -->|"no, the Inbox refused a call"| D["The line names the task and the reason, and its row stays"]
  D --> E{"The owner still busy at the next look?"}
  E -->|"no, he said back"| F["The question stays his"]
  E -->|"yes"| G{"The Inbox answers?"}
  G -->|"no"| D
  G -->|"yes"| C
```

## Tasks

1. **The line and the row** (criteria 1 and 2). `line_of` in `src/lem/app/owner/busy.py`, when a
   repository's `Swept.left` holds a task, says "The owner is busy since TIME: every task of this
   machine goes alone but SLUG (WHY), ...; Lem tries each again when the Inbox answers." (question
   6 of the plan talk): it never says "every task goes alone" with no exception while one stays
   behind. A repository that is no workspace (a `left` with no `SLUG: ` prefix) is named as a
   repository. With nothing left, the line stays word for word. A task's sweep whose Inbox
   read before the record's write gives no answer, `Unanswered` of `ports/faults.py` (a call that
   timed out, or words no port reads), is a task left with its reason too: the catch of
   `Unanswered` covers only that read (`alone_acts.before` in `app/tasks/alone_one.py`, `gone`)
   and, in `effects_ran` of `src/lem/app/owner/busy_task.py`, only the run of the due effects,
   so it stops neither the sweep of the next task nor the typed command (question 3 of the plan
   talk, decision 2 by the gate). A wake that gives no answer after the write (`alone_acts.woken`,
   `waking.sent`, the terminal's `tell`) leaves the task as went: `Went` says the wake failed with
   its reason, in a field of its own, and the task is not named as left, since `owed.owes` finds
   nothing to try again. A `Fault` that is not `Unanswered` stays a fault of Lem. `goes_on` in `src/lem/model/owner/turns.py` keeps a wait of the shape his under
   "busy" while the task's record holds a question that the sweep takes
   (`model/owner/owed.py`, `asked`), so `held.hold_rows` gives the row again. A task that went
   alone by its own "go alone" is not changed. Tests: a unit case of `line_of` with one `left`
   task and with none; a unit case of `his_turn` under "busy" with an open question and with
   none; one case where the sweep's Inbox call is refused for one task (the fake Inbox of
   `tests/fakes/plannotator.py`), which shows the line and the row; one case where the first of
   two tasks' Inbox calls raises `Unanswered`, which names that task and sweeps the second.
   Files: `src/lem/app/owner/busy.py`, `src/lem/app/owner/busy_task.py`,
   `src/lem/model/owner/turns.py`, tests under `tests/unit/owner/`.
2. **The try again at the server's look** (criteria 3 and 4). A pass of the Inbox poll after the
   look of every workspace (`cycle` in `src/lem/addons/inbox/schedule.py`), in a module of its
   own, not a step before one workspace's look (question 2 of the plan talk): so the owner's
   words of every workspace's threads, a "back" among them, are read in that cycle before any
   retry takes a pick. When `busy.json` of Lem's home folder says busy, the pass runs
   `busy_repos.owed` for each workspace with that word, bound as the server binds the take of a
   joined machine's word (`alone_reach.served`). It runs only while the Inbox runs
   (`door.status().running`, as `words.step`), so a poll with the Inbox down reads nothing. Its
   fault in one workspace is reported under that workspace's name by the poll's `report`, as
   `problem_of` reports a look's, and stops neither the other workspaces nor their looks. After
   "back", `owed` sweeps nothing (`owed.owes` reads the word in force). The sweep's write reads
   `busy.json` again under the task's lock (question 1 of the plan talk): the change that
   `alone_one.gone` hands to `app/decisions/writing.py` runs its `holds` check inside
   `store/tasks.py`, `update`, and a word no longer in force there refuses the write as `stale`,
   so `committed` reads the record again and the make, whose `holds` now says no, writes nothing
   and takes no pick. This reaches every sweep: the typed "busy", a joined machine's and the
   server's. The docstrings that say only a joined machine sweeps again (`app/owner/busy.py`,
   `app/owner/busy_task.py`, `app/owner/busy_repos.py`, `model/owner/owed.py`,
   `addons/peers/busy_take.py`) say the server's poll too, and those of `app/tasks/alone_one.py`
   and `app/owner/busy_task.py` lose the gap of the record lock's wait. Tests: the case of task 1,
   then a poll with the Inbox up, which withdraws the question, takes its option and drops the
   row; the same with "back" before the poll, which leaves the question and the row; the same
   with "back" replied in a thread of a second workspace before the poll, which leaves the first
   workspace's question; a sweep whose `holds` says yes at the make and no at the locked write,
   which writes nothing and takes no pick. Files: `src/lem/addons/inbox/schedule.py`, a new
   module under `src/lem/addons/inbox/`, `src/lem/app/tasks/alone_one.py`, the docstrings named,
   tests under `tests/unit/addons/` and `tests/unit/task/`.
3. **The documents** the change makes false. `docs/when-lem-needs-you.md`, the bullet of "busy":
   a task whose question Lem could not take is named in the line, keeps its row, and goes alone
   at the server's next look after the Inbox answers. `skills/lem/stages/correct.md`, "busy,
   back": its list of the `say` lines gains the line that names the tasks left behind (question 6
   of the plan talk), and its paragraph on what "busy" does says that the board's server tries
   such a task again while he is busy.

## Plan talk

Who argued the plan:

- The reviewer: codex, GPT 6.2 Sol, effort high (its pane's status line), the task's seat
  `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. One reviewer sat; no stand-in. Another
  family than the defender's.
- The defender: claude, Opus 5.5, effort high (its pane's status line).

The list, as the reviewer gave it (six questions), and how each ended:

1. **Can the retry take a choice after "back"?** (`busy_task.still` read before the task lock.)
   Repaired in 709997113: the sweep's write reads `busy.json` under the task's lock (Task 2). It
   held, "at the cause": the check under the lock still comes before `files.write_whole`, and
   `busy.said` takes another lock, so a pick can land just after a back. The defender refuted
   (the order is the task lock's; closing the last write needs a shared lock of `busy.said` and
   every task write, refused as unpriced); it held again. **A design choice**: the read under
   the lock, against one lock shared by the word and the task writes. The gate (decision 3,
   cheap) kept the read under the lock: the gap is one local write after a check that ran before
   the back, and its bad outcome is a logged pick he can overturn.
2. **Does a "back" from another workspace reach the retry first?** (`schedule.cycle` ticks the
   workspaces one after another.) Repaired in 709997113: the retry is a pass after every
   workspace's look (Task 2, Decisions bullet 1). It held: a failed read of the second
   workspace's threads leaves its "back" unread while the pass takes a pick. The defender
   refuted (a word in a thread the poll could not read is not in force, `addons/inbox/words.py`);
   it held again. **A design choice**: the pass after every look, against a pass that runs only
   when every workspace's words were read. The gate (decision 4, cheap) kept the pass after every
   look: the gap needs a fault on the one thread that holds his back, and lasts one poll.
3. **Can a fault on one task stop each look for the other tasks?** (`one_swept` catches only
   `Refusal`; `Unanswered` is a `Fault`.) Repaired in 709997113: `one_swept` and `effects_ran`
   catch `Unanswered` (Task 1). It held, a layer over the rule that one Inbox refusal leaves one
   task: the catch wraps the wake after the write (`waking.sent`, `terminal.tell`, which raises
   `Unanswered` from `adapters/agterm_ctl.py`), so a task that went alone is named as left. The
   defender had no refutation. **A design choice**: the catch around `alone_one.gone`, against a
   catch of `Unanswered` only around the Inbox read before the write. The gate (decision 2,
   checkable) took the catch around the read: criterion 1 promises a retry, and after the write
   `owed.owes` finds none. Task 1 says so.
4. **When does the retry finish if the read succeeds and the withdrawal fails?** Refuted: `owes`
   counts `effect_due`, so the next poll sends the withdrawal. It held: after "back", `owes` drops
   the task, and an idle live session may leave the withdrawal due. The defender refuted
   (criterion 2 ends the row at the pick; the woken session's `lem ask show` runs `due.ran`); it
   held again: the "owner" wake does not require that call. **A design choice**: the withdrawal
   left to the session's next ask command and the look, against a retry of due effects that
   "back" does not end. The gate (decision 5, cheap) kept the existing paths, as
   `docs/backlog/a-second-typed-busy-after-a-stopped-first-runs-no-due-withdrawal.md` accepted
   for the same case; it named a third option, "back" itself sends what is still due.
5. **How does the row rule tell a failed sweep from an answer the owner gave?** Refuted:
   `model/owner/held.py` `hold_rows` reads the record only, so a task not under busy shows the
   same row today while its own-words answer waits for its session. Closed. Settled by the two,
   not checked by the review.
6. **Which line does the owner get when a task stays behind?** Repaired in 709997113: with a task
   left, the line names it as the exception and never says "every task goes alone" alone; Task 3
   lists the line in `skills/lem/stages/correct.md`. Closed. Settled by the two, not checked by
   the review.

The mechanisms the repairs added:

- The read of `busy.json` under the task's lock (question 1): it changes decision 4 of
  `docs/plans/2026-12-05-go-alone-review-fixes.md`, a gate pick that rested on the planner's
  choice and named this change as its reversal. The reviewer's word: at the cause; then a design
  choice.
- The retry as a pass after every workspace's look (question 2): it changes this plan's first
  decision, which rested on the planner's choice. Then a design choice.
- The catch of `Unanswered` in `one_swept` and `effects_ran` (question 3): a layer over
  `one_swept`'s catch of `Refusal` (existing code) and `ports/faults.py` ("the step or the duty
  tries again later"). The reviewer's word: layer over the rule that one Inbox refusal leaves one
  task; then a design choice.

The first decision was named by questions 2 and 3. No question was raised after the list.
Refused as unpriced: one lock shared by `busy.said` and every task write (question 1).

What changed in the plan: Task 1 names the tasks left as the line's exception (question 6) and
catches `Unanswered` per task (question 3); Task 2 runs the retry after every workspace's look
(question 2) and reads the word under the task's lock for every sweep (question 1); Task 3 adds
the new line to `correct.md` (question 6); the Decisions gain two bullets and change the first.

## Decisions

- **The retry runs in the server's Inbox poll, after every workspace's look, not in a board
  duty.** The poll reads the Inbox only while it runs, which is the one case where a try can
  succeed; a duty every 20 s would read the records with the Inbox down too. It rests on
  `addons/inbox/words.py`, `step`, which returns early when `door.status()` is not running. It
  runs after every workspace's look, not before one, so that a "back" in any workspace's thread
  is read first (question 2 of the plan talk; `addons/inbox/schedule.py`, `cycle`, looks at the
  workspaces one after another).
- **The sweep's write reads the machine's word under the task's lock.** This changes decision 4
  of `docs/plans/2026-12-05-go-alone-review-fixes.md`, the gate's pick that accepted the gap of
  the lock's wait once for each word and named this change as its reversal. The retry opens that
  gap at each poll while a task owes him (every 10 s, `schedule.INTERVAL`), and criterion 4 is
  the owner's (question 1 of the plan talk).
- **A sweep the Inbox leaves with no answer is a task left, not a fault.** `Unanswered` is what a
  port raises when "the step or the duty tries again later" (`ports/faults.py`); the retry is
  that later try (question 3 of the plan talk). Only a fault before the record's write leaves
  the task; a wake's fault after it is said on the task that went (decision 2, by the gate).
- **This changes a choice of 2026-12-05.** `docs/plans/2026-12-05-go-alone-review-fixes.md` left
  the retry on the first machine to a second typed `lem owner busy`. That was a choice of the
  maintaining session, not a ruling (no bullet of `docs/rulings/rulings.md` names it); this
  request asks for the server's retry.
- **The row comes from the record, not from the sweep's result.** The board reads whether a
  question that the sweep takes is still open in the task's record, so it needs no new record of
  what the sweep left, and a later sweep by any path (a typed "busy", a joined machine, the
  server) takes the row away. It rests on `model/owner/owed.py`, `asked`.
- **No change of a record's form.** Nothing new is written: the two-release rule is not reached.

## What it will not verify

- A real Plannotator that stops: the tests use the fake Inbox of `tests/fakes/plannotator.py`.
- A "busy" replied in the owner's Inbox while it fails for another task: the retry of task 2
  covers it, but its line goes to the server's log as today, and no case reads that log.
