# Fewer commands; the first interview packet asks with a prediction

careful: yes, because it reaches four topics of `flow.topics`: a task's record lost or wrong (a
record can hold the `parked` hold and a breaker question with the option "park", which must still
read when `park` goes), Lem reading a project's settings wrong (`[handoff]` goes from the code, and a
`machine.toml` that holds it must still load), a change that bends a ruling (it changes bullets of
`docs/rulings/rulings.md` and takes lines out of `docs/rulings/history.md`, from his words in the
approved plan), and a decision that is the owner's taken without him (the first packet puts Lem's
prediction on careful, the track and the stop after the plan, which are his).

Part 2 of `.claude/reviews/2026-12-07/plan-one-contract.md`, which the owner approved on 2026-12-07
about 14:25 CET; the inventory of what goes is `.claude/reviews/2026-12-07/contract-inventory.md`
(main at 62120d6f5), read again on main at 1cdc1ce84 for this plan. His words: "we have to many
commands ... Little QA session is more natural than remembering the commands." "This careful can be
asked in initial interview with prediction." "just ask this with prediction in initial interview if
thing is detected as `fast track`". "we can early ask a developer if he wants to stop after plan is
done or go ahead with implementation which is default."

## Acceptance criteria

Size: full, because it removes nine commands and words of the owner with their code, their texts and their rulings, adds questions with a prediction to the start of a task, and changes what a bare `/lem` does.

1. A bare `/lem` answers at once with what waits for the person at this computer: one line for each thing, with the task, what waits and the session or Inbox thread where he answers it, and the session writes no summary of its own.
   1. Two tasks wait on this computer: the criteria of gift-note-in-export wait for his yes, and the merge of export-dates is his.
   2. The owner types `/lem`.
   3. He reads two lines, each with the task, what waits, and the session or Inbox thread where he answers it.
   4. With nothing that waits, he reads "Nothing waits for you."
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_waiting_say.py::test_two_tasks_that_wait_are_two_lines_with_the_task_what_waits_and_where tests/unit/owner/test_waiting_say.py::test_with_nothing_that_waits_he_reads_that_nothing_waits tests/unit/owner/test_waiting_say.py::test_a_breaker_and_a_fact_go_to_the_inbox_thread_and_an_interview_to_the_session tests/unit/owner/test_waiting_say.py::test_the_command_says_the_lines` in `tests/unit/owner/test_waiting_say.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_1_a_bare_lem_says_the_lines_of_lem_waiting_and_none_of_its_own tests/unit/owner/test_fewer_commands_texts.py::test_criterion_1_the_fast_tracks_one_line_waits_on_record_so_a_bare_lem_lists_it` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_1_a_bare_lem_is_one_line_for_each_thing_that_waits` in `tests/unit/guides/test_fewer_commands_docs.py`
2. The first questions of an interview are careful, which means a talk on the plan before any code and the full review before the merge, and the stop after the plan for his read, each with Lem's guess shown, which one answer keeps; build is the default, and the pull request says his two answers.
   1. The owner types `/lem the export keeps the gift notes in their order`.
   2. Lem reads it as the standard track, not careful.
   3. The first questions he sees are "Careful (a talk on the plan before any code, and the full review before the merge)? Lem's guess: no" and "Stop after the plan for your read, or build? Lem's guess: build", before the questions on what the thing is.
   4. He answers careful, and keeps build.
   5. The task is careful until its merge, and its plan is built with no stop.
   6. The pull request says both answers, and that he gave them.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_2_the_interview_asks_careful_and_the_stop_first_with_lems_guess` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_read_stop.py::test_the_read_records_his_answer_to_the_stop_after_the_plan tests/unit/task/test_read_stop.py::test_the_command_takes_plan_only_or_build` in `tests/unit/task/test_read_stop.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_2_the_interview_asks_careful_and_the_stop_first_with_lems_guess` in `tests/unit/guides/test_fewer_commands_docs.py`
3. When the owner answers "not careful", Lem stops treating his request as careful, but the plan and the review of the change can still make the task careful when they find that it reaches one of the project's topics of what must never go wrong, and the pull request then says his answer and why the task became careful.
   1. Lem reads `/lem the invoice shows the refund` as careful: it could reach how a customer is charged.
   2. The owner answers "not careful", and the task's read names no careful topic.
   3. The plan finds that a task changes the refund total, and calls the plan careful.
   4. The change gets the full review.
   5. The pull request says his "not careful", and that the plan made the task careful for the topic of how a customer is charged.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_3_his_not_careful_takes_the_topics_off_and_the_plan_and_review_still_call` in `tests/unit/owner/test_fewer_commands_texts.py`
4. A request that Lem reads as one plain change asks one line before its builder starts, with the fast track and not careful as Lem's prediction, and the owner may also answer "careful", which keeps the one builder, gives the change the full review and makes its pull request not green, so its merge is his; the pull request says the fast track and his answer.
   1. The owner types `/lem the README says receive, not recieve`.
   2. Lem says "I read this as one plain change, not careful: the fast track. Go? (y / n / careful)".
   3. His "y" starts the one builder.
   4. His "n" takes the standard track, with an interview whose first questions ask careful and the stop after the plan.
   5. His "careful" starts the one builder; the change gets the full review, and its pull request is not green, so its merge is his.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_4_a_fast_read_asks_its_one_line_before_its_builder_starts` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_first_words.py::test_the_fast_line_with_the_owner_says_that_its_one_question_comes_before_the_builder` in `tests/unit/task/test_first_words.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_4_the_fast_track_asks_its_one_line_before_the_builder` in `tests/unit/guides/test_fewer_commands_docs.py`
5. An autonomous task asks none of these questions: it takes Lem's prediction for each, and logs each as a decision of Lem's that the pull request lists. A task opened with `/lem new the export keeps the gift notes in their order --auto` runs not careful and builds after its plan, and its pull request names both decisions.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_5_an_autonomous_task_takes_each_guess_and_logs_it_as_lems` in `tests/unit/owner/test_fewer_commands_texts.py`
6. The first line of a task names no command and says that the owner's own words correct the read; in the session of gift-note-in-export, his "make it careful" makes the task careful until its merge, the session says so in one line, and the pull request says that he made it careful.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_6_the_first_line_names_no_command_and_his_words_make_it_careful` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_first_words.py::test_the_first_line_names_no_command_and_says_his_words_correct_it` in `tests/unit/task/test_first_words.py`
7. The owner has fewer commands to learn: `/lem status <task>`, `/lem park`, `/lem be-careful`, `/lem standard-track`, the chord of the task picker, and the words to see a ticket, to set a seat, to list the joined computers and to stop the board's server are gone from Lem's texts and docs, and `lem help` lists no `picker`, no `serve peers`, no `serve stop` and no `task park`. One task is seen on the board, a task he does not want is dropped with `/lem drop`, and a seat is set in the file that `docs/settings.md` names.
   1. The owner presses the chord of the task picker that he added to agterm's keymap before.
   2. agterm runs `lem picker`, and the app says that it has no such command.
   3. He removes the line from `~/.config/agterm/keymap.conf`, and opens the board to see the tasks.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_tree.py::test_criterion_7_the_picker_park_peers_and_the_servers_stop_are_no_commands tests/unit/cli/test_tree.py::test_criterion_7_lem_help_lists_no_picker_no_park_no_peers_and_no_servers_stop` in `tests/unit/cli/test_tree.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_7_no_text_for_agents_names_a_command_he_no_longer_learns` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_7_no_page_a_visitor_reads_names_a_command_that_went` in `tests/unit/guides/test_fewer_commands_docs.py`
8. A task that the owner parked with a release before this one still reads, and `/lem resume` brings it back; when Lem stops a task for him with a document (its circuit breaker), it offers two answers: help it go on, or drop the task.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_parked_record.py::test_criterion_8_the_breaker_that_comes_back_asks_help_or_drop tests/unit/task/test_parked_record.py::test_criterion_8_no_line_of_a_breaker_offers_the_park` in `tests/unit/task/test_parked_record.py`, `tests/unit/task/old/task-of-lem-0.4.27-parked.json`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_8_a_parked_task_resumes_and_a_breaker_offers_help_and_drop` in `tests/unit/owner/test_fewer_commands_texts.py`
9. Lem sets no number for a session's compaction: a task's session starts with no `CLAUDE_CODE_AUTO_COMPACT_WINDOW` on its launch line, and Claude Code compacts it at its own number. A `~/.config/lem/machine.toml` that still holds `[handoff]` loads, and `lem doctor` names that table as one that does nothing.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_harness.py::test_the_launch_line_holds_no_compaction_word_whatever_the_machine_says` in `tests/contract/test_harness.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_parked_tables.py::test_a_machine_file_with_handoff_under_the_old_floor_loads_and_doctor_names_it` in `tests/unit/settings/test_parked_tables.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_9_no_page_sets_a_compaction_number` in `tests/unit/guides/test_fewer_commands_docs.py`
10. `lem doctor` has no row for agdoc.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_tools.py::test_criterion_10_no_row_for_agdoc_nor_the_task_picker_on_a_machine_that_has_both` in `tests/unit/settings/doctor/test_tools.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_10_agdoc_is_no_tool_that_lem_doctor_checks` in `tests/unit/guides/test_fewer_commands_docs.py`
11. The word that keeps one task's merge for the owner to do himself is `/lem hold-merge`, a name nobody reads as "merge it now"; his plain words "I review this one" still reach it; `/lem i-review` still works for this release and names the new word when he uses it; a merge mark that an older release wrote still reads as his.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_fewer_commands_texts.py::test_criterion_11_hold_merge_is_the_word_and_i_review_still_reaches_it` in `tests/unit/owner/test_fewer_commands_texts.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_fewer_commands_docs.py::test_criterion_11_hold_merge_keeps_a_merge_his_and_i_review_is_its_old_name` in `tests/unit/guides/test_fewer_commands_docs.py`
12. The rulings say the new rules in the owner's words from the approved plan, and `docs/rulings/history.md` names no test and no place that no longer holds its rule.
   - no test: the words of the owner's rulings, which no test can hold; `tests/unit/guides/test_rulings.py` checks that each history line names a test or a place that exists

## Tasks

Each code task carries its mark of the tests, with its reason. The build runs on the stages of the
installed Lem 0.4.27, whose `stages/plan.md` and `stages/build.md` hold no tester (no line says
"tests first" in either), so each task's builder writes its tests itself, in the order its mark
says; a tester of a later release takes the marks as they are.

1. **The commands that go from the app.** Serves criteria 7, 8 and 10. Tests first: the tree
   without the four commands and the doctor rows can be written now, and each is red until its
   code goes; the case of a parked record of 0.4.27 that reads and resumes is the two-release
   rule's guard, green before and after the change (decision 17, question 9 of the talk). `lem task park`, the task
   picker (`lem picker`, `src/lem/addons/picker/`, `Terminal.picker` and `PickRow` of
   `src/lem/ports/terminal.py`, the agterm adapter's `picker` and `picked`, the `task picker` row
   of `lem doctor`), `lem serve peers` with `src/lem/addons/peers/report.py`, `lem serve stop`, and
   the agdoc row of `lem doctor` go. What stays: `stable_lem` moves from
   `src/lem/cli/doctor/picker.py` to the board-server row's module; `src/lem/board/stopping.py`
   stays for the uninstall and the restart; `lem board --task` stays (the guard of
   `docs/rulings/history.md` "An address for each workspace and task" uses it). Each fix line that
   names `lem serve stop` (`board/claim.py`, `board/own.py`, `board/vacant.py`,
   `cli/doctor/board_rows.py`, `cli/uninstall/computer.py`, `board/facts.py`) and each that names
   `lem serve peers` (`addons/peers/peer_said.py`, `addons/peers/table.py`,
   `cli/doctor/peer_rows.py`) names a way that exists. For the uninstall while another install
   serves (`src/lem/cli/uninstall/computer.py:stopped`, the refusal `uninstall-board`), that way is
   the end of that server's process: the fix names the pid and the install that
   `src/lem/board/stopping.py:left` already gives (`said.pid`, the release and its package), "the
   owner ends the board server of release X from PATH (`kill PID`), then runs lem uninstall
   again"; the server's own stop is "the same SIGTERM a `kill` sends"
   (`src/lem/board/server.py`, its docstring), and `src/lem/board/halt.py:stopped` already gives
   the fix "end it with kill PID". In
   `tests/journeys/test_server_slice.py` the two-install case keeps its check that a server of
   another install is left as it is, through that refusal: `lem uninstall` of the first install
   while the newer one serves is refused with `uninstall-board`, its fix names the newer pid, and
   the newer server still listens. A record of the release before reads:
   `Parked` stays a member of `Hold` in `src/lem/records/holds.py`, a breaker question that holds
   the option "park" reads, and `lem task resume` still brings a parked task back; the board still
   shows a parked task. Every text of the app that offers park, to a breaker or as a command,
   offers help and drop only, found by a sweep of `src/lem` for "park" (not by this list alone),
   which holds at least: the options of `src/lem/model/task/breaker_question.py:OPTIONS`; the
   board's breaker lines (`board/views/panel/lines.py`, `answer.py`, `breaker_ways.py`) and the
   line `NOW` of `board/views/panel/now.py`; the fix of `src/lem/model/landing/propose_gates.py:waiting`;
   the Inbox's breaker texts (`src/lem/addons/inbox/body.py`, `breaker_ask.py`); the refusal lines
   of `src/lem/model/task/holds.py` ("park it once it stops"); and the typed line of
   `src/lem/board/inputs/ways.py`. `skills/lem/templates/breaker.md`'s callout offers help and
   drop (task 4). A breaker document written by the release before keeps its words: it is that
   breaker's record, and `src/lem/addons/inbox/breaker_parts.py:opening` copies its callout as
   it is (decision 20, question 6 of the talk). The Inbox question under it offers the document's
   options and Drop (`src/lem/addons/inbox/breaker_ask.py:question`; Help and Drop only for a
   document with no options, `body.py`), and his "park" to such a breaker gets one line in the
   task's session that the answers are the options and drop (`stages/breaker.md`, task 4). A parked task with a breaker that `lem task resume` brings back
   (`src/lem/app/tasks/park.py:brought_back` gives back the `held` breaker) shows that breaker
   with the new texts. `tests/unit/cli/tree.json` follows. Tests: a parked record of 0.4.27 reads and
   resumes; a breaker question that holds "park" reads; the tree lists none of the four commands;
   the doctor rows hold no agdoc and no task picker; each test of the list of the agent's
   inventory that calls a removed command (`tests/journeys/test_server_slice.py` calls `serve
   stop` four times, `tests/unit/settings/doctor/test_tools.py`,
   `tests/unit/board/views/test_review_stop_words.py`) changes to the way that stays.
2. **No compaction number.** Serves criterion 9. Tests first: the launch line on a machine whose
   file sets `[handoff] tokens`, and the load of such a `machine.toml`, are red today and tell the
   builder what to make. The launch line of a task's session
   (`src/lem/adapters/claude_launch.py`, `src/lem/adapters/harness_claude.py`) carries no
   `CLAUDE_CODE_AUTO_COMPACT_WINDOW` and reads no number. `Handoff` of
   `src/lem/settings/machine.py` stays readable for one release in the form 1cdc1ce84 gave `[ask]`
   and `[auto_pick]`: the class stays, `("handoff", MACHINE_ONLY)` stays in
   `src/lem/settings/places.py:TABLES` so the file loads, and nothing reads its value. The floor
   check goes (`checked.handoff` in `src/lem/settings/reading.py:check`, with `HANDOFF_FLOOR`), so
   no value of a table that does nothing stops a load. The doctor's note reads the file that holds
   the table: `src/lem/cli/doctor/old_settings.py:parked_rows` reads each table in its own file,
   `[ask]` and `[auto_pick]` in the home `settings.toml` and `[handoff]` in `machine.toml`
   (`places.MACHINE`), and names `handoff` among its tables that do nothing, with "0.4.29 or
   later may drop them". `src/lem/hooks/machine_yes.py` keeps `handoff` in `MACHINE_TABLES`. The
   `handoff tokens` row of `lem doctor` (`src/lem/cli/doctor/machine_rows.py:handoff_row`,
   `HANDOFF_LINE`) goes, and no text names `lem settings set handoff.tokens`: the description of
   `Handoff.tokens` loses it. A `lem settings set handoff.tokens N --machine` typed from habit
   still writes the key, as `ask.*` and `auto_pick.*` do after 1cdc1ce84, and the doctor's note
   then names the table: no refusal is added, since a key that does nothing harms nothing.
   Tests: the launch line holds no compaction word on a machine whose file sets `[handoff]
   tokens`; a `machine.toml` with `[handoff] tokens = 5` (under the old floor) loads, and the
   doctor's note names `[handoff]` in that file; `tests/contract/test_harness.py`,
   `tests/unit/settings/test_load.py` and `tests/unit/settings/test_set.py` drop their cases of
   the number, and `test_with_no_file_every_value_is_lems_default`, the guard of "`branch.history`
   is `"squash"` by default", stays.
3. **The asks of the start, in the app.** Serves criteria 1, 3, 5, 6 and 11. Tests first: the
   `say` of `lem waiting`, the read's `--plan-only` and `--build`, and the first line are rules on
   facts, unit cases that are red before the code. `lem waiting`
   prints a `say`: one line for each thing that waits, in the board's order, the task's name, what
   waits (the thing's `verb` as `src/lem/app/owner/stacks.py:thing_of` gives it, unchanged, so
   "Check the pull request on GitHub" of `src/lem/model/owner/verbs.py:merge_verb` stays as it
   is), and where he acts, by the thing's `kind` and the rule of `SKILL.md` that each question
   has one place: `criteria` and an interview in the task's session, named by the task; a `held` row by its hold,
   the hold `owner: fact` (and any other question past his yes) in the task's Inbox thread and the
   holds of the shape (interview, request, order) in the task's session (decision 18, question 5
   of the talk);
   `breaker` and `plan` in the task's Inbox thread, by the link of
   `src/lem/model/owner/inbox_line.py` (`BOARD/inbox/SLUG`, or "the thread of SLUG" with no
   board's address); `review` and `merge` at the pull request's address; `session` and `stopped`
   by the command of its entry (`lem session open SLUG --why dead` or `--why stopped`), and
   `after_dropped` and `blocked` by the words their entries carry today. The list says when it is
   not whole: the line of each task record that does not read, the line of `sessions.said` when
   `sessions.known` is false, and the line of `forge.said` when it is there, each after the rows. "Nothing waits for you." is the `say` only
   when `count` is 0, both facts are known and every task record reads; with `count` 0 and either
   one unknown or a record that does not read, the `say` is "Nothing that Lem can see waits for
   you." and those lines. The read of the
   request records his answer to the stop after the plan: `lem task read` takes `--plan-only` or
   `--build`, one Click flag pair (refused for an autonomous task, as `lem task open` refuses
   `--plan-only`). `--plan-only` sets `plan_only`; `--build` clears `plan_only` and
   `plan_only_word`, as `lem task build` does; a read with neither keeps the record's stop as it is,
   so a read again for another reason does not clear a stop he chose. The packet's prediction for
   the stop is "stop" when the record already holds `plan_only` (the open's "plan only" of his
   ask), else "build"; his answer passes the flag of his choice. The flag pair answers question 2
   of the talk: without `--build` his "build" after a "plan only" ask cannot clear the open's
   stop, and `stages/plan.md`, step 3, stops at the plan he said to build. It sits on this task's
   decision that the read records the stop, which rests on criterion 2 ("build is the default").
   And a read again with no
   `--careful` takes the careful topics off, as today. The first line of a task
   (`src/lem/model/task/first_words.py`, `correction`) names no command: "Wrong read? Say so
   here." in the task's own session, and the task's name with it in another. The criteria's board
   line `STANDARD` (`src/lem/board/views/criteria/approved.py`) names no command. The texts of the
   code that say `/lem i-review` say `/lem hold-merge`; the decision's words `who merges the task`
   and `the owner` (`src/lem/model/decisions/marks.py`) stay, so an old mark reads. Tests: the
   `say` of `lem waiting` for two tasks and for none; a read with `--plan-only` sets the stop and
   an autonomous one is refused; a read again with no `--careful` leaves no topic; the first line
   names no command; `tests/unit/task/test_auto_open.py` takes the new first line.
4. **The stage texts.** Serves criteria 1 to 8 and 11. No mark: it changes texts, not code;
   `tests/unit/owner/test_texts.py` stays green. `skills/lem/stages/interview.md` step 2:
   the first ask of the interview holds careful and the stop after the plan, each a question with
   Lem's prediction as its `Recommended:` line, before the questions on what the thing is, and the
   answers go into the read (`--careful`, `--plan-only`) and each into `lem decisions log --by
   owner`: careful as `careful until its merge`, "not careful" with a `--chose` that does not start
   with "careful" (`src/lem/model/decisions/marks.py` sets the careful mark for a choice that
   starts with that word), and the stop or build. When the record already holds his careful word
   (`owner_careful` in `lem task show SLUG`: his words in the ask, step 6 of "The request" in
   `stages/new.md`, or his "make it careful" after the first line), the packet asks no careful
   question: it says in one line that the task is careful by his word, and logs nothing new, since
   `src/lem/model/decisions/marks.py:marked` never clears a mark and a "not careful" against it
   would be a pull-request line that did not take effect. "Without him" takes each prediction and logs it
   with `--by lem`.
   The fast track's one line has one place, `skills/lem/stages/start.md`, step 4, "The fast
   track", just before `spawn-builder`: every fast-track builder starts there (from step 8 of
   "The request" through "The fast track", step 2; from a queued task by `prompts/session.md`,
   "A queued task", step 3; from an investigation by `stages/investigate.md`, step 4, which goes on
   with "The fast track"), so each path asks it once. It waits on record as the hold `owner:
   request` of a read again with `--wait request`, while the task is still `shaping` or `queued`,
   so that a bare `/lem` lists it and the guard of a stopped session does not watch it; a read
   again with no `--wait` after his answer lifts it, and the move to `building` follows. It asks "I read this as one plain change,
   not careful: the fast track. Go? (y / n / careful)", unless the record already holds his
   answer to it (a decision of his on `whether the task is careful` in `lem decisions list
   SLUG`). With his careful word on record (his "make it careful" before the turn), the line is not
   asked: the session says one line, "SLUG: careful by your word. One agent, the full review, then
   your merge.", and the builder starts (decision 19, question 1 of the talk). Each answer is logged with `lem decisions log --by owner`, so the pull request's fold of
   his decisions (`src/lem/app/landing/pr_folds.py:blocks`, `found.by == "owner"`) lists it: "y"
   as the track `fast track` and careful `not careful`; "careful" as `careful until its merge`
   (the one builder stays); "n" takes the standard track as `/lem standard-track` does today,
   whose interview asks careful and the stop. For a ticket or an item somebody else wrote, the
   criterion's approval line of "The fast track", step 1, takes the same answers in the same line
   ("Approve the criterion of SLUG, fast track, not careful? (y / n / careful)"), and step 4 then
   asks nothing. An autonomous task asks nothing there: it takes `fast track` and `not careful`
   and logs each with `--by lem`. `skills/lem/stages/new.md`: step 8's fast-track line and "The
   fast track" point to that one place; "a clear read asks nothing" holds for the standard track
   only, and the first line's examples change. `skills/lem/SKILL.md`: the table and "What his plain words reach" lose
   the rows and paragraphs of criterion 7, `i-review` becomes `hold-merge`, the compaction line
   goes, and its description's "and, by default, a person's merge" goes (a careful topic alone
   does not call him: `docs/rulings/rulings.md`, "A fresh merge agent reads every proposed
   task"). `skills/lem/stages/status.md`: a bare `/lem` runs `lem waiting` and says its `say`, and
   nothing more; the part of one task's status goes. `skills/lem/stages/correct.md`: the
   sections `be-careful` and `standard-track` go and his plain words reach the same acts, each
   said back in one line; the section `i-review` becomes the section `hold-merge`, which says that
   `i-review` still works for this release and names `hold-merge` when he uses it, so the section
   outlives the old word. Every reference to the old section and word in `skills/` and `src/lem`
   names `hold-merge`, found by a sweep for "i-review" (not by this list alone), which holds at
   least `skills/lem/stages/land-owner.md`, step 7 ("`stages/correct.md`, \"i-review\""), the rows
   and lines of `skills/lem/SKILL.md` (the table, "When his words could mean two things", "One
   merge"), and the docstrings of `src/lem/model/decisions/marks.py` and
   `src/lem/model/task/merge_mark.py`. `skills/lem/stages/park.md`
   keeps the resume of a dropped task, the resume after the release stop and the resume of a task
   parked before this release. The breaker's texts (`stages/breaker.md`, `templates/breaker.md`)
   offer help and drop. `stages/init.md` and `harness/claude-code/owner-steps.md` lose the task
   picker; `harness/claude-code/task-session.md` loses the compaction number;
   `prompts/session.md`, `prompts/lead.md`, `harness/claude-code/ask-owner.md`,
   `skills/lem-github/SKILL.md` and `skills/lem-linear/SKILL.md` lose each line of a removed
   command. `tests/unit/owner/test_texts.py` and `tests/unit/texts/word_limits.toml` follow.
5. **The rulings.** Serves criterion 12. No mark: it changes the rulings, not code;
   `tests/unit/guides/test_rulings.py` stays green. In `docs/rulings/rulings.md`: "The first line is where he
   corrects Lem's read of a request" (a fast read asks its one line, the first questions of an
   interview ask careful and the stop); "The rows `plan`, `build`, `read`, `set`, `serve peers`
   and `serve stop` leave his table" (with the rows of criterion 7 and "Little QA session is more
   natural than remembering the commands"); agdoc leaves "agterm, the mailbox chat, revmux,
   Plannotator ..." ("I cant see it in lem usage now"); "A session that Lem opens never takes the
   focus" names no picker; "`branch.land` stays the switch" names `hold-merge` only if it names a
   command. A new bullet: Lem sets no compaction number ("Lets not be smarter than model providers
   here"). In `docs/rulings/history.md`: the lines "The commands of a task are `/lem be-careful
   [task]` ...", "A chord opens a list of the tasks" and "Inside a phase a session compacts itself
   at his number" go, since their places and their test go on his word in the approved plan; "What
   waits for the owner is one list" keeps its places. `tests/unit/guides/test_rulings.py` stays
   green.
6. **The docs**, last. Serves criteria 1, 2, 4, 7, 9, 10 and 11. `docs/index.md` ("What you
   type"), `docs/flow.md`, `docs/board.md`, `docs/merge.md`, `docs/settings.md` (the seats: which
   file to edit; `[handoff]` and `handoff.tokens` go; `/lem i-review` becomes `/lem hold-merge`),
   `docs/install.md` (the task picker and agdoc), `docs/tickets.md`, `docs/when-lem-needs-you.md`
   (park; the first questions of an interview and the fast track's line), `docs/phone.md`, and
   `AGENTS.md` (agdoc in the list of tools `lem doctor` checks). Each changed page is looked at on
   the built site at 375, 390 and 430, a tablet and a desktop.

## Decisions of the plan

- **Careful is a question with a prediction, and his "not careful" takes the read's topics off.**
  It rests on the rulings "an agent says whether a task is careful" and "in doubt the answer is
  careful" (`skills/lem/SKILL.md`, "What must not go wrong takes the careful flow"): his word
  replaces the first of the three reads, and the plan's call and the review's call stay. The other
  answer, that a careful prediction is a fact he cannot answer, would keep a question he cannot
  change.
- **The track question is the fast track's one line, not a question of the interview.** A read
  that is not fast has an interview, and an interview is the standard track; his words "if thing is
  detected as `fast track`" ask it only for a fast read, and a fast read has no interview.
- **A complete request (no interview) asks nothing new.** Its first line still says the read, and
  his words correct it. The plan names no question for it.
- **`lem waiting` composes the lines of the bare `/lem`**, so the session says them as they are and
  takes no minute to write them (the plan: "the summary that took 1m10s goes").
- **`/lem hold-merge` is the new name of `i-review`.** His words on it: "useful if one want to
  prevent merge as dropping the task is waste of time", and "`i-merge` (bad naming for command)".
  The newcomer read the first pick, `my-merge`, as "merge it now"; the dialectic found no break in
  a name that holds the merge, and its thesis named `hold-merge`.
- **The ladder settled the eight flagged criteria.** The dialectic for 1, 4, 6, 8 and 11; the
  experts of two families for 2 (careful names the plan talk too), 3 (the topics stay the test)
  and 7 (no old command word, by the ruling). `lem decisions list` holds each.
- **A chord the owner added for the task picker is left to him.** He added the line to agterm's
  keymap himself (`skills/lem/harness/claude-code/owner-steps.md`), and Lem keeps no old command
  word (the ruling "No word of a Lem before is kept"): the chord meets Click's error, and the docs
  name the board.
- **The words to see a ticket go from the texts only.** The tracker's read stays, since `/lem new`
  takes a ticket through it.

## What this plan does not verify

- The interview's first questions and the fast track's line in a live task: a stage text has no
  test, and its test is a real task after the release.
- A keymap that still calls `lem picker` on the owner's Mac: Lem does not read agterm's keymap.

## Plan talk

**Who argued the plan.** The reviewer: codex, gpt-6.2-sol at high (its pane's status line: "GPT 6.2
Sol high"), the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; one reviewer sat, with no
stand-in. The defender: claude, Opus 5.5 at high (its pane's status line: "Opus 5.5 high"). Two
families. The talk took 7 turns (the bound for 10 questions is 42); its turns are in the task
directory's `talk-turns.md`.

**The list**, numbered as the reviewer gave it:

1. *Can every fast-track task get the owner's answer before its builder starts?* (a queued fast
   task and an investigation's fast path skip step 8; where the plain "y" enters the pull
   request). Repaired in 71f2afa07: one place for the line, `stages/start.md` step 4, logged with
   `--by owner`, which the owner's fold of the pull request lists. The reviewer: holds, at the
   cause, since the repair skips the line when his careful word is on record. The defender
   refuted with criterion 4, case step 5 ("careful" is one of the line's three answers and keeps
   the one builder). The reviewer: holds a second time, since `be-careful` sets the review mark
   only and also applies to a standard-track task, so it does not answer the track. **A design
   choice**: the kept decision (his careful word on record answers the line, and the line is
   skipped) against the reversed one (the line is asked anyway, with his careful word shown as
   its prediction). `stages/plan.md`, step 5, takes it; see "The ladder's picks" below.
2. *How does Build override an earlier plan-only request?* Repaired in 0b6c9ef1f: `lem task read`
   takes `--plan-only` or `--build`, and neither keeps the stop. Settled, closed as a layer over
   task 3's decision that the read records the stop, which cites criterion 2. Settled by the two,
   not checked by the review.
3. *Which answer governs when the owner already said "make it careful"?* Repaired in ec4dacdd4:
   with `owner_careful` on record the packet asks no careful question
   (`src/lem/model/decisions/marks.py:marked` never clears a mark). Settled by the two, not
   checked by the review.
4. *Where does a complete autonomous request log its answers?* Refuted: the plan's decision "A
   complete request (no interview) asks nothing new", and criteria 2 and 4 put the questions in an
   interview and a fast read. Settled by the two, not checked by the review.
5. *How does the bare command report a wait it cannot locate?* Repaired in f99b69066: the `say`
   keeps each thing's verb, names where he acts by the thing's kind, and says when the list is
   not whole. The reviewer: holds, since a `held` row can be `owner: fact`
   (`skills/lem/stages/investigate.md` step 4, "not reproduced", puts it in the Inbox;
   `src/lem/model/owner/held.py:kind_of`), and the repair sends every `held` row to the session.
   The defender had no refutation. **A design choice**: the kept map by kind (`held` to the
   session) against a map that takes a `held` row's place from its hold (`fact` to the Inbox
   thread, the shape's holds to the session). See "The ladder's picks" below.
6. *Which breaker views stop offering Park?* Repaired in af357a61d: a sweep of `src/lem` for
   "park" with a floor list; an old breaker document keeps its words. The reviewer: holds, since
   `src/lem/addons/inbox/breaker_ask.py:asked` puts an old document's callout ("/lem park") above
   the current question in a new Inbox message of a resumed breaker. The defender refuted with
   `SKILL.md`, "What his plain words reach" (an old command typed from habit reads as plain words).
   The reviewer: holds a second time, since the point is the new message. **A design choice**: the
   kept decision (an old document's callout is copied as it is) against the reversed one (the new
   message leaves out a removed command of an old callout). See "The ladder's picks" below.
7. *How will `[handoff]` load without remaining a setting the owner can write?* Repaired in
   d562e01ae: the doctor reads `[handoff]` in `machine.toml`, the floor check goes, no text names
   the set command. The reviewer: holds, at the cause (`tokens = -1` still fails by
   `Meta(ge=0)`); the defender refuted with the two-release rule (0.4.27 refused it too); closed.
   Settled by the two, not checked by the review.
8. *What recovery does Task 1 name when another install owns the board server?* Repaired in
   e65279763: the uninstall's refusal names the other server's pid to end. The reviewer: holds
   (the outer refusal is `uninstall-incomplete`); the defender refuted (`uninstall-board` is the
   failed step in the result, `src/lem/cli/uninstall/report.py:ended`); closed. Settled by the
   two, not checked by the review.
9. *Which code tasks get tests first?* Repaired in fa97d7782: marks on tasks 1 to 3 with
   reasons. The reviewer: holds, since task 1's reason calls the parked-record case red, and it is
   green on the base by design. The defender refuted (the mark is the task's; that case is the
   two-release guard). The reviewer: holds a second time. **A design choice**: the kept reason as
   written against a reason that names the parked-record case as a guard that passes before and
   after. See "The ladder's picks" below.
10. *Where does the landing stage find the renamed owner-merge rule?* Repaired in d487fe82b: the
    section of `stages/correct.md` becomes `hold-merge`, and a sweep for "i-review" with
    `land-owner.md` step 7 in its floor list. Settled by the two, not checked by the review.

**Mechanisms the repairs added.** Question 2: the flag `--build` beside `--plan-only`, a layer over
task 3's decision that the read records the stop, which cites criterion 2 (the reviewer: closed,
layer over that decision). Question 1: the one place of the fast track's line, at the cause (the
reviewer's word). Question 7: the floor check goes, at the cause (the reviewer's word).

**Raised, not argued**: none. **Additions refused as unpriced**: none; the defender priced and
declined a refusal of `lem settings set handoff.tokens` (question 7), and the reviewer closed it.

**What changed in the plan, by task.** Task 1: the sweep for "park" and its floor list, an old
breaker document's words, the uninstall's fix with the pid and its journey case, its mark of the
tests. Task 2: `[handoff]` stays in `places.TABLES`, the floor check goes, the doctor reads
`machine.toml`, no text names the set command, its mark. Task 3: `--plan-only` or `--build`, the
`say` of `lem waiting` with its places and the lines of what Lem cannot see, its mark. Task 4:
the fast track's one line in `stages/start.md` step 4, the careful word on record, the
`hold-merge` section and the sweep for "i-review", no mark. Task 5: no mark.

Agreement carries no authority: the review before the pull request reads each settled position
as a claim, not as a fact.

### The ladder's picks

Each design choice of the talk climbed the ladder after the talk (`stages/plan.md`, step 5), with
the plan as the talk left it as the pick of level 1. `lem decisions list` holds each, with each
level's answer.

- **Question 9, decision 17, by the gate (checkable).** Reversed: task 1's mark names the tree and
  doctor cases as the red ones, and the parked-record case as the two-release guard, green before
  and after (`src/lem/app/tasks/resume.py:resumed`, `src/lem/app/tasks/park.py:brought_back`
  already resume it on the base). Written into task 1.
- **Question 5, decision 18, by the gate (checkable).** Reversed: a `held` row of `lem waiting`
  takes its place from its hold, `owner: fact` (and any question past his yes) in the task's Inbox
  thread, the shape's holds in the task's session (`docs/rulings/rulings.md`, "The board and the
  pages for him": "A question of a task has one place, and the moment decides it."). Written into
  task 3.
- **Question 1, decision 19, by the personas** (developer and newcomer on Opus, both A, sure).
  Kept: his careful word on record answers the fast track's line, which is not asked; the session
  says one line, "SLUG: careful by your word. One agent, the full review, then your merge." The
  gate's judge added option C (his word takes the standard track), which both personas put last.
  Written into task 4.
- **Question 6, decision 20, unsettled: the lead's pick stands.** Kept: a resumed 0.4.27 breaker's
  new Inbox message copies the old document's first paragraph as written, `/lem park` in it. The
  personas chose D (the paragraph and a line that says `/lem park` is gone); the dialectic found two
  confirmed breaks of D (criterion 7, and the ruling "No word of a Lem before is kept"); the
  experts split, Fable A and Astra C. The pull request is not green for this decision. Task 1's
  line on the Inbox question is corrected with it: the question offers the document's options and
  Drop.

Found by the ladder's brief checks, for the review before the pull request, not argued in the
talk: `/lem park SLUG` typed from habit in a session that is not the task's matches no row of
`SKILL.md`'s table after the change, and its row "anything else" reads it as a new request
(`skills/lem/SKILL.md`, the table's last row); and a task that began two releases back and was
parked meets the release stop on `/lem resume`, not its breaker (`src/lem/model/task/release.py`).
