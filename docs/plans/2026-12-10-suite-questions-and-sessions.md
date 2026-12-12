# The questions to the owner and the sessions have their tests

careful: yes, because each new test of this plan can be one that cannot fail, which is the topic "A pull request says green when it should not: ... the bar went lower"; the rows guard three of the owner's rulings ("A question of a task has one place", "A session that Lem opens never takes the focus", and the server "never ... selects one without his click, closes one"), which is the topic "A change bends a ruling of the owner"; and task 3 changes how Lem reads agterm's list of sessions before a close.

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 11 (C170 to C185, with the inputs X033 and X100, and X079 and X081) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a question of task export-notes put while its interview runs with the owner waits in its session and is never sent to his Inbox, and that test goes red when the ask sends it.
   - no test: the change of this criterion is the tests themselves, of rules that hold today, so no test can fail before it, and it keeps behavior; the landing's unit level runs them, and the full level runs the three night rows: `tests/unit/asks/test_questions.py` (C170, C171 with X033, C172, C176, C177, X081), `tests/unit/asks/test_inbox_wakes.py` (C173, C174, C175), `tests/unit/sessions/test_sessions.py` (C180, C181, C182, C184 with X100, X079), `tests/unit/board/duties/test_guard_newest.py` (C185) and `tests/journeys/test_real_inbox_and_terminal.py` (C178, C179, C183); each builder broke each row once in a throwaway edit and saw its case fail
2. When agterm's tree gives a session no `active` key, Lem does not take that session as unselected: a guarded close of the session of task export-notes closes nothing (the half of Fable's JNT-01 that fails on main today); X100 stays an input of criterion 11, as a rule main keeps.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/sessions/test_sessions.py::test_sessions[C2-task]" "tests/unit/sessions/test_sessions.py::test_sessions[C2-job]"` in `tests/unit/sessions/test_sessions.py`, `tests/fakes/terminal.py`

## How it works

Criterion 2, a close that waits until the owner leaves the session (`--when-unselected`), as task 3 makes it:

```mermaid
flowchart TD
  A["Lem closes the session of export-notes when he is not in it"] --> L{"Does agterm's list read?"}
  L -->|"no"| C["Refused: Lem cannot read the list, and the session stays open"]
  L -->|"yes"| B{"Does that session have a selected mark?"}
  B -->|"no"| M["Refused: agterm gave no selected mark, and the session stays open"]
  B -->|"yes"| D{"Is the owner in that session?"}
  D -->|"yes"| E["The close waits: the session stays open"]
  D -->|"no"| F["The session closes"]
```

Each row of area 11 ends with one red run, as the part `suite-merge` does it. A red run is a
temporary edit of the source line that holds the row's rule (a condition made false, a call
removed, a key left out), one run of the one case that holds the row, by its node id
(`FILE::TEST`, and a table test's row by its id, `FILE::TEST[ROW]`), and `git -C WORKTREE checkout
-- FILE` after it. No such edit is committed. The builder's report gives, for each row, the source
line it broke, the node id, pytest's `FAILED` line for that node and its `E` line. A run of a whole
file is no proof: the same edit can turn another case red.

## Where the rows go

This part writes the rows of the merged list's part 2, "11 Questions and sessions", with the inputs
X033 and X100 as rows of their tests, and the singles X079 and X081 of part 3. X094 is the server's
(decision 1 of the task's record). Each row's behavior, failure and level are in the list; the
designs' rows it names (`F ASK-02`, `O T11`, `S D17`, `A N01`) are in `fable-report.md`,
`opus-report.md`, `sol-report.md` and `astra-report.md` beside it. A row whose "One test" column
names a key (`questions`, `inbox`, `sessions`, `plannotator-real`) is one row of that table test; a
row with `-` is a test of its own. An old case of the same rule may be read at commit `2b0b24b0c`,
the commit before the old suite went (`git show 2b0b24b0c:tests/unit/asks/test_place.py`); it is a
source to read, not a file to restore.

| Task | Rows | Criterion |
| --- | --- | --- |
| 1 | C170, C171 with X033, C172, C176, C177, X081 | 1 |
| 2 | C173, C174, C175, C185 | 1 |
| 3 | C180, C181, C182, C184 with X100, X079, and the repair of criterion 2 | 1, 2 |
| 4 | C178, C179, C183 | 1 |

## How it holds the load

The approval counts about 159 new test functions for the whole feature, and a landing's six fast
levels may take 1 to 2 minutes more (the list's unmeasured estimate); the full run of the feature's
last criterion measures the time.
This part adds about 12 of them (unmeasured estimate: four table tests, five tests of their own and
three journeys). Tasks 1 to 3 are unit cases on a state folder in the test's own temporary folder,
with the fakes of `tests/fakes/` and no sleep. Task 4 is three journey cases: the full level runs
them each night and before a release, and a landing runs them only when its diff changes their
file (`tests/levels.py`, `case_files`).

## Tasks

1. **Where a question goes, once, and what reads as his answer.** The table test `questions` in
   `tests/unit/asks/test_questions.py`, on the world of `tests/unit/asks/world.py` (`put_ask`,
   `show_asks`, `answer`, `feedback`) and `tests/fakes/plannotator.py` (`FakePlannotator`):
   - C170: the place of a question by the task and the machine's word, as
     `model/asks/place.py:placed` gives it (session in a talk, the Inbox otherwise, Lem's pick for a
     task that goes alone), and one put per place, each with its sends counted (C171) and its
     positive result: a session question sends nothing and is on record in the session's place,
     where `show_asks` of that session gives it as waiting; an Inbox question sends one message;
     a question of a task that goes alone sends nothing, and `app/asks/put.py:put` returns a
     `put_alone.Took` with the recommended option on record as Lem's pick. `world.put_ask` asserts
     a `put.Put`, so the alone row calls `put.put` itself, or a helper beside `put_ask` that takes
     either result.
   - C171: an Inbox question is sent once with its key `lem-SLUG-ID` (`model/asks/made.py`).
     `FakePlannotator.send` gives back the first receipt for a second send of the same key, so
     `messages` cannot tell a send from a message: the fake counts each call of `send` (a list
     of the calls beside `messages`), and a second `show_asks` makes no call. A session question
     is never sent by any path: put and show leave a session ask out before
     `app/asks/send.py:sent`, so one row calls `send.sent` with a session ask itself and checks
     the refusal of `model/asks/place.py:sendable` and no call. Row X033: his answer typed in the
     session (`app/asks/took_typed.py:took`) withdraws the Inbox question: an ask of two questions,
     his typed answer to question 1, and one more message whose `supersedes` is
     `MESSAGE/KEY` of question 1 alone (`model/asks/owed.py:supersedes_of`), not the bare message
     id, which would withdraw question 2 too; question 2 stays open.
   - C172: an answered question keeps its first answer and its source; a later reply from the Inbox
     records nothing (`model/asks/answering.py:answered_one`).
   Tests of their own in the same file: C176, a stopped Inbox gives a refusal before any command
   that could start it: with the stand-in `tests/unit/plannotator/stand_in.py`, its `calls.jsonl`
   holds `inbox status` and no `inbox call`, and `lem ask put` with `FakePlannotator(inbox_runs=False)`
   writes nothing; C177, a note, a dismissed page and a page Lem cannot read are never a Yes
   (`model/asks/criteria_rule.py:reading`, `app/asks/criteria_read.py`), and one Inbox case with
   two replies, a note (`FakePlannotator.owner_reply`) then a sent Yes on the criteria's question
   (`FakePlannotator.owner_answers`, whose question is then `sent` with its answer, as
   `app/asks/inbox_read.py:sent` reads it), approves nothing and keeps the note. A control row
   with the sent Yes alone approves, so the note is what stops the first; the old
   `test_a_scope_note_in_one_reply_is_read_before_a_yes_in_a_later_one_can_approve` of
   `tests/unit/asks/test_criteria_answer.py` at `2b0b24b0c` pairs them this way. The row says
   "partial": when the second half does not hold today, the builder says so in its report and the
   lead takes it as a choice of the build. X081, a page opened again with only the open questions
   maps "Q1" to that question's own key: an ask of two questions, an answer to question 1, then a
   page opened again through `model/asks/page_open.py:made`, which records the keys of the
   questions that wait; its feedback "Q1" with question 2's prompt, read through
   `app/asks/page_took.py:questions`, answers question 2. The test gives no key to
   `model/asks/page_read.py:question_at` itself, so a page writer that records both keys turns it
   red. A prompt that is not that question's is unread. Serves criterion 1. Files: `tests/unit/asks/test_questions.py`
   (new), and helpers in `tests/unit/asks/world.py` when a case needs one.
2. **His reply, the wakes and the guard.** The table test `inbox` in
   `tests/unit/asks/test_inbox_wakes.py`:
   - C173: a send whose receipt is lost keeps the ask, its payload and its key, and the next look
     sends again: a subclass of `FakePlannotator` that posts the message and then raises, then
     `show_asks` again. Its calls of `send` (counted as in C171) are two, with the same key and
     the same payload; the Inbox holds one message; and the ask has its receipt after the second
     look (`app/asks/show.py:sent_now`). One more row holds the server's own entries
     (`addons/inbox/delivery.py:Delivery.send`) with `tests/fakes/inbox.py`, whose handler counts
     each `send_message` call: the first call fails, the entry keeps its payload and key, and the
     next run of the delivery (`addons/inbox/effects.py:ordered`, its retry) makes one more call
     with the same key and payload and keeps the receipt.
   - C174: his reply wakes only the task of its question, once, in its newest live session. Two
     paths, one row each:
     - the task's ask (`app/asks/woken.py:woken`): two tasks, two sessions of the task, two looks;
       `FakeTerminal.told` holds one line, to the newest session of that task;
     - the server's own entries (`addons/inbox/replies.py:reply` through `Delivery.run`, as
       decision 4 says): two tasks, a sent entry of the first whose question went as one Claude
       Code session, and its newest live session, whose Claude Code id (`addons/inbox/live.py:claude_of`,
       a hook record after the newest open) is another one; the thread holds one reply of the
       owner after the question. Two runs: `FakeTerminal.told` holds one `lem: SLUG inbox` line,
       to that task's newest session. A second case of the row gives the live session the
       question's own Claude Code id, and nothing is told, so `claude_of` decides whether the
       wake is due.
   - C175: a wake with no live session opens one, but an Inbox wake opens none and leaves the
     reply for the next session (`app/sessions/waking.py:stays`). Two rows, both through
     `app/sessions/waking.py:wake`, since `addons/inbox/asks.py:one` never wakes a task with no
     live session: an ordinary wake (`status`) of a task with no live session gives one entry in
     `FakeTerminal.openings`; an Inbox wake (`inbox`) of the same task gives none, and the reply
     is still unread by Lem after it.
   And C185, a test of its own in `tests/unit/board/duties/test_guard_newest.py`, on
   `tests/unit/board/duties/world.py`: the guard's step looks again under the task's lock and acts
   only on the newest session (`app/sessions/guard_steps.py:stepped`, `guard_acts.py:refusal`).
   The case wraps the lock that `stepped` takes (`locks.held` on the task's `opening.LOCK`) so that
   it writes a newer open of the task just after the lock is taken, and keeps the order of
   events: the lock taken, the step's look, its act, the lock let go. The step refuses as `gone`,
   and nothing is told or opened; a look moved before the lock misses that open and acts, which
   turns the case red. A second case, with no newer open, checks that the step's look and its
   `tell` come between the lock's take and its release. The row says "partial", as C177. Serves criterion 1. Files: the
   two new test files, and helpers beside them.
3. **The sessions: the hand-over, one session, no focus, no close of his session.** The table test
   `sessions` in `tests/unit/sessions/test_sessions.py`, on `tests/unit/sessions/world.py`
   (`here_of`) and `tests/fakes/terminal.py`:
   - C180: a hand-over refuses a file that is stale, of the wrong phase, of the same phase or of
     another task (`app/sessions/handoff.py:checked`, `first_of`, `app/sessions/handing.py:ending`),
     each with its code (`handoff-old`, `handoff-phase`, `same-phase`, `handoff-form`).
   - C181: two opens give one session while it lives (`app/sessions/opening.py:already`), and the
     board's act opens one only when none carries the task (`board/acts/going.py:gone_to`).
   - C182: Lem opens each session with no focus, and the server never selects or closes one. The
     fake records each call of `select` and of `close` as it comes, before any check of the pane:
     add both lists to `FakeTerminal`, whose `closed` holds only the panes a close removed, so a
     close of a selected pane with `when_unselected=True` leaves `closed` empty. One tick of the
     server's duties over a task that waits, that is woken and that is guarded, with one of its
     sessions selected, leaves both lists of calls empty. The flag itself is the adapter's: one case runs
     `adapters/terminal_agterm.py:open` against the stand-in `tests/contract/agterm_standin.py` and
     finds `--no-select` in its call.
   - C184: a close of a session that Lem did not open for the task is refused as `not-the-tasks`
     (`app/sessions/closing.py:chosen`), and a selected session is never closed (`closing.py:once`,
     `adapters/agterm_sessions.py:close`). Row X100: a tree with no `result` is "cannot read", never
     "no sessions" (`adapters/agterm_tree.py:nodes_of`). And one more row, criterion 2, which fails
     today: `Node.active` has the default `False` (`agterm_tree.py:37`), so an entry with no
     `active` key reads as "not selected" and the guarded close would close it. The default becomes
     `None`, and both closes refuse an unknown mark with the code `terminal` before any record and
     any close (decision 3). The case of criterion 2 runs the agterm adapter against the stand-in
     `tests/contract/agterm_standin.py`, whose `session new` writes no `active`, so the decode is
     the one Lem runs: the task export-notes has that session on record, and a guarded close
     (`--when-unselected`) of it is refused. It checks that no `session close` reached the
     stand-in, that the session is still listed, that no `Close` is on record, and that the
     refusal's why says agterm gave no selected mark for that session, which is what the owner
     reads. One more row: the same tree under `app/sessions/closing_job.py:closed` refuses the same
     way.
   A test of its own: X079, the copied talk writes only `talk.md` in the state folder, whose
   ignore file holds `*` (`app/sessions/talking.py:written`, `store/guard.py:writable`). The
   world's setup makes the ignore file (`store/places.py:state_of`), so the case removes it before
   the write, as Fable's SES-08 names: after the write, the ignore file is there again with `*`,
   and the state folder holds no new file but `talk.md` and that ignore file. Serves
   criteria 1 and 2. Files: `src/lem/adapters/agterm_tree.py`, `src/lem/ports/terminal.py`
   (`Pane.selected`), `src/lem/app/sessions/seen.py`, `closing.py`, `closing_job.py`,
   `src/lem/adapters/agterm_sessions.py`, `tests/fakes/terminal.py`,
   `tests/unit/sessions/test_sessions.py` (new), and helpers beside it.
4. **The real Inbox and the real terminal, each night.** Three journey cases in
   `tests/journeys/test_real_inbox_and_terminal.py` (decision 2):
   - C178, the installed Plannotator (`tests/contract/plannotator_program.py`, its
     `Program.inbox`) returns the thread and the reply fields that
     `adapters/plannotator_inbox.py:InboxCalls.thread` decodes into `ports/plannotator_threads.py`.
     The case sends a message with one question block to the case's own Inbox, then answers that
     question as the owner does on the Inbox's page: the HTTP call that page makes to pick an
     answer and send it, read in Plannotator's source at the tested release, to the address of
     the case's own Inbox. Then it reads the thread through Lem's adapter and checks the question's
     `state` is `sent`, its `answer` holds the pick, and its `sent_reply_id` names the owner's reply
     in the same thread; and `app/asks/inbox_read.py:read_one` gives that pick for Lem's question.
     The check of the outbound request alone
     (`InboxContract.test_a_reply_names_its_thread_and_the_message_it_answers`) is not this row.
     When the tested release gives no way to send an answer but its browser page, the builder says
     so in its report, and the lead takes C178's reply half as a choice of the build.
   - C179, two sends with one key give one message.
   - C183, a real `agtermctl` open (`adapters/terminal_agterm.py:open`) returns its id and leaves
     the selected session selected. `tests/conftest.py:isolate` clears the `AGTERM_` variables, so
     the adapter calls the real `agtermctl` with no `--socket` and no `--window`: agterm's default
     socket and the window agterm takes for a call with no window. The case does not use
     `TerminalContract`, whose terminal starts with no session: the owner's agterm never does.
     It reads the tree through Lem's adapter before the open and takes its one selected session
     (none selected is a fault of the machine, as the fixtures give it), opens one session of its
     own, reads the tree again, and checks that the same session is selected and its own is not.
     Its cleanup, in a `finally`, closes only the session it opened, with
     `when_unselected=False`, since the guarded close keeps a session that a red run selected; and
     only while the case's own session is the selected one, it first selects the one selected
     before (decision 5). So the builder's red run, an open with no `--no-select`, takes the
     owner's focus for that one case and gives it back, and a session he clicked himself during
     the case stays his pick.

   C178 and C179 reuse `tests/contract/suites/plannotator.py` (`InboxContract`,
   `SessionInboxContract`) where they fit; no test imports that suite today, and its docstrings
   name test files that went, which the builder corrects where it uses them. A machine with no Plannotator or no agterm is a fault
   of the machine, as the fixtures of the journeys give it, never a skip. Serves criterion 1.
   Files: `tests/journeys/test_real_inbox_and_terminal.py` (new), and the docstrings of the suite
   it uses.

## Plan talk

**Who argued the plan.** The reviewer: codex, GPT 6.2 Sol, effort high (its pane's status line),
the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; one reviewer sat, with no stand-in. The
defender: claude, Opus 5.5, effort high (its pane's status line). Two model families. Seven turns,
in `talk-turns.md` of the task's folder; the bound is 62.

**The list**, numbered as the reviewer gave it:

1. The night journeys run in this task's own landing, against decision 1. Settled by a repair
   (e7b29b865): decision 1 and "What it does not verify" say which landings run the journey file
   (`tests/levels.py:chosen`, `case_files`). Settled by the two, not checked by the review.
2. Where C183 gets its selected session, and what the red run does to his focus. A design choice.
   The repair (e7b29b865) reads the selected session before the open, closes only the case's own
   session with `when_unselected=False`, and selects back the session selected before when the
   selection changed. Held a second time: the select back overrides his own click when he selects
   another session during the case (`docs/rulings/rulings.md`, "A session that Lem opens never
   takes the focus"; `adapters/terminal_agterm.py:AgtermTerminal.select`), and a failed decode in
   `made_id` leaves the new session open with the case red. The defender refuted the second half
   only. The two positions: the select back after any change (the plan as repaired), against a
   select back only while the case's own session is the selected one. The ladder takes it after
   the talk; decision 5 below is its pick.
3. Why decision 3 refused the whole tree for every reader. Settled by a repair at the cause
   (2627fcd74, `root`): decision 3 changed to a mark that may be unknown, which only the two closes
   refuse. The reviewer's hold on the changed decision (the job close returns `closed=True` when
   the adapter skips the close) was refuted: no realistic input reaches that race, and the
   select-between-reads case is on `main` since 8cc7e5143 and 6381f086d, a defect outside this
   task that the builder lists by rule 6 of `agents/lem-builder.md`. Closed, at the cause. Settled
   by the two, not checked by the review.
4. Which read Task 3's refusal covers (the adapter's second read faulted). Settled by the same
   repair (2627fcd74, `root`): the adapter closes nothing while the mark is not `False`, and the
   next look refuses. Closed, at the cause. Settled by the two, not checked by the review.
5. C178 checked only the outbound request. Settled by a repair (e7b29b865): a real answer in the
   case's own Inbox, read back with its `sent` state, answer and `sent_reply_id`. Settled by the
   two, not checked by the review.
6. C174 had no row for the server's own entries. Settled by a repair (fe6dd1ff7). Settled by the
   two, not checked by the review.
7. C171 could not tell a send from a message; the session refusal was not reached; X033's target.
   Settled by a repair (fe6dd1ff7). Settled by the two, not checked by the review.
8. C173 did not prove the retry. Settled by a repair (fe6dd1ff7). Settled by the two, not checked
   by the review.
9. C185 did not prove the look is inside the lock. Settled by a repair (fe6dd1ff7). Settled by the
   two, not checked by the review.
10. C182 counted removals, not close calls. Settled by a repair (fe6dd1ff7). Settled by the two,
    not checked by the review.
11. C175 had no ordinary wake that opens a session. Settled by a repair (fe6dd1ff7); the
    reviewer's hold (`status` is the guard's wake) was refuted: the row's target is
    `app/sessions/waking.py:stays`, which returns False for `status`. Settled by the two, not
    checked by the review.
12. C177's later Yes was text only. Settled by a repair (fe6dd1ff7). Settled by the two, not
    checked by the review.
13. C170 had no positive result, and `put_ask` refuses the alone result. Settled by a repair
    (fe6dd1ff7). Settled by the two, not checked by the review.
14. X081 could take its keys from the test. Settled by a repair (fe6dd1ff7). Settled by the two,
    not checked by the review.
15. X079 started with the ignore file there. Settled by a repair (fe6dd1ff7). Settled by the two,
    not checked by the review.

**Mechanisms a repair added.** The refusal of an unknown selected mark in the job's close
(`app/sessions/closing_job.py:closed`), beside the task's close that criterion 2 names: it sits on
decision 3 as changed by question 3, which rests on criterion 2; the reviewer's word: closed, at
the cause.

**Raised, not argued.** C182's server tick cannot reach the guard on a task with an owner hold:
`board/duties/guard.py:tick` leaves out every held task before it calls the guard (place: task 3,
C182).

**Refused as unpriced.** None.

**What changed in the plan.** Task 1: C170, C171 with X033, C177 and X081 (questions 7, 12, 13,
14). Task 2: C173, C174, C175 and C185 (questions 6, 8, 9, 11). Task 3: C182, C184 with criterion
2's case, X079, and its files (questions 3, 4, 10, 15). Task 4: C178 and C183 (questions 2, 5).
The chart of "How it works" (questions 3, 4). Decision 1 and "What it does not verify" (question
1). Decision 3 (questions 3, 4). Decision 5 (question 2, the ladder's pick).

## Decisions

1. **The night rows are journeys.** C178, C179 and C183 say `night`. The contract level is one of
   the six fast levels, which every landing runs, and `tests/levels.py` has no mark for a contract
   case that runs at night only. The parts `suite-green-and-proof` (C022) and `suite-merge` (C037)
   put such rows in the journeys folder, which the full level runs each night and before a
   release. This part does the same. A journey file runs in a landing only when the landing's
   diff changes or adds it (`tests/levels.py:chosen`, `case_files`;
   `tests/unit/core/test_landing_own_cases.py`): this task's own landing adds
   `tests/journeys/test_real_inbox_and_terminal.py`, so it runs the three cases once, on the
   owner's Mac, and so does each later landing that changes that file. Every other landing runs
   none of them. The one real session they open, C183's, opens with no focus and closes in the
   case (task 4).
2. **One file for the three journeys**, since they share the home of a real program and a landing
   runs a journey file only when its diff changes it.
3. **An agterm entry with no `active` key has no selected mark, and each close refuses it.**
   `Node.active` becomes `bool | None` with the default `None`, and the port's `Pane.selected`
   becomes `bool | None`: `None` says that agterm gave no mark. The two closes that read the mark
   refuse it, before any record and any close, with the code `terminal` and a why that says agterm
   gave no selected mark for that session (a refusal of `app/sessions/seen.py`, beside
   `Unlisted`): `app/sessions/closing.py:once`, the close of a task's session, and
   `app/sessions/closing_job.py:closed`, the close of a job's session, which shares the cause, a
   `selected` that reads an unknown mark as `False`. `adapters/agterm_sessions.py:AgtermSessions.close`
   closes nothing with `when_unselected` while the mark is not `False`, so a mark that goes
   between the two reads of `once` leaves the session open; then `once` finds it still listed,
   and the next look refuses. That race leaves a `Close` on record for a session that stays open,
   as a close does today when he selects the session between the two reads; an agterm that lacks
   the mark lacks it in every read, so the race is not a realistic input. Every other reader of
   the tree (`tell`, `mark`, the pages, `everywhere`, the remote attach, and the listing's
   `selected`, which shows `None` as not selected) reads such a tree as it does today. Rests on
   criterion 2 and the owner's default "Correct by construction where possible; otherwise fail
   loudly". The whole tree is not refused: `tests/contract/agterm_standin.py` writes no `active`
   on `session new` and on a remote companion, so a refusal of the whole tree would turn those
   inputs into faults of every read, `tell` too. Today's agterm gave `active` on 70 of 70
   sessions (`agtermctl tree --json`, read 2026-12-10), so the change refuses nothing today. A
   Node and a Pane are no record of Lem's on disk, so the rule of two releases does not apply.
   The job's close is the one addition, priced: it prevents the end of a scheduled job closing the
   session he looks at; the input is an entry with no `active`, not seen today; without it, the
   job's close keeps the defect criterion 2 repairs for a task's close.
4. **C173 and C174 test the task's ask and the server's own entries.** Both send to his phone by
   two paths (`app/asks/send.py` and `addons/inbox/delivery.py`); a row on one path alone leaves
   the other free to send twice.

5. **C183's cleanup gives back only a focus the case took.** It selects the session selected
   before the open only while the case's own session is the selected one, never over a session
   the owner clicked during the case. The plan talk's question 2 closed as a design choice
   between this and a select back after any change of the selection; the question gate settled
   it by `docs/rulings/rulings.md`, "A task's session, and whether he is there": "A session that
   Lem opens never takes the focus, also when it asks him a question." Its lines after say "Only
   his own act selects a session", which the select back after any change would override.

## What it does not verify

- The real Plannotator and the real agterm in the landing of another task: only this task's own
  landing, a landing that changes the journey file, and the full level, each night and before a
  release, run them (decision 1).
- The two halves of ruling 5 of the list's part 5 (c), "types" into a session and "decides": the
  list gives them no test, and this part adds none.
