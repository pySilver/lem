# The new suite from the merged list: the end of the feature

careful: yes, because the end may delete old tests (criterion 21) and move a guard of `docs/rulings/history.md` to a new test, which reaches topic 1 ("A pull request says green when it should not: ... the bar went lower"), topic 6 ("A change bends a ruling of the owner") and topic 8 ("A criterion's test is taken as its proof when it is not").

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

### suite-green-and-proof: the green verdict and the proof of the criteria have their tests, rows C001 to C026 and X014 of the list with the inputs X011 and X013 (independent)

1. Each rule of the green verdict has a test that fails when the rule breaks: a task whose unit check failed never reads green, and the test goes red when the verdict skips the checks.
   - no test: the change is the tests themselves, and the base commit already holds the rules they test, so each new test passes on the base too and `lem criteria red` cannot show it; each builder shows instead that each new test fails when its rule breaks (a one-line break of the rule in the code, the test's run, the code put back), with each command and the exact last line of its output in its report

### suite-criteria-and-decisions: the approval of the criteria, the breaker and the decisions have their tests, rows C092 to C110 (without the two-votes input of C106), X004, X063, X064 and X065 of the list

2. Each rule of the criteria approval and the decisions has a test: when the criteria text changed after my page showed it, my Yes approves nothing, and the test goes red when the approval does not compare the text.
   - no test: every new test passes on the base, which holds the rules already, so `lem criteria red` cannot show it; the tester broke the rule of each case in the code (77 breaks), ran that one case by its node id, saw it red on its own assertion and put the code back, each listed in its reports (tests-first.md and tests-after.md of the task)

### suite-command-line: the command line and the texts have their tests

3. Each kept row of area 13 (C202 to C205, and X038) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `lem version` prints JSON with no envelope, and that test goes red when it prints `{"ok": true, ...}`.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/cli/test_commands.py::test_cli[C203-returned-refusal]" "tests/unit/cli/test_commands.py::test_cli[C203-returned-fault]" "tests/unit/cli/test_commands.py::test_cli[C203-returned-not-ok]"` in `tests/unit/cli/test_commands.py`

### suite-merge: the merge's authority and evidence have their tests (independent)

4. Each kept row of area 2 (C027 to C046, with the input of C034, and X002) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: with `branch.land = "owner"` in `.lem/settings.local.toml`, the merge agent's merge of task export-notes is refused and no call reaches GitHub, and that test goes red when the merge reads only the team's file.
   - no test: every test of this part checks behavior the base commit has already, so each passes on the base too (decision 1); the proof of each row is a mutation run of one node that goes red when the row's rule breaks, named in the five builders' reports and in the task's report, with the C028 control case `tests/unit/landing/test_merge_authority.py` in the suite

### suite-git-acts-and-cleanup: the acts on git and the cleanup have their tests

5. Each kept row of area 3 (C047 to C062, and X057) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a real push with a lease is refused when origin moved, and origin keeps the other commit, and that test goes red when the push drops its lease.
   - no test: most tests of this part check behavior the base commit has already, so they pass on the base too (decision 1); the proof of each row is a mutation run of one node that goes red when the row's rule breaks, named in the builders' reports and in the task's report
6. Every push of Lem, including the push of a feature sync and of a feature split, obeys the protected-branch list, and a push to a protected branch pushes nothing and says why.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push` in `tests/contract/test_protected_feature_push.py`

### suite-task-start: the start of a task has its tests

7. Each kept row of area 4 (C063 to C072, without C068, and X020) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a task whose branch would be `main` is refused at its open and leaves no record, and that test goes red when the open skips the check of the base.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_open.py::test_a_branch_that_is_the_base_or_protected_is_refused_at_the_open_with_no_record` in `tests/unit/task/test_open.py`

### suite-task-record: the task's record and the store have their tests, rows C073 to C091 and X062 of the list with the inputs X021, X022 and X024 (independent)

8. Each rule of the task record has a test: when two writers write the record of task export-notes at once, the store refuses the older write and the file keeps its contents.
   - no test: the change of this criterion is the tests themselves, of rules that hold today, so no test can fail before it, and it keeps behavior; the landing's unit level runs them: `tests/unit/store/test_store.py` (C077 to C083), `tests/unit/store/test_locks.py` (C088), `tests/unit/store/test_release_pair.py` (C084, X024, C085), `tests/unit/store/test_release_before.py` (C087, X022) and `tests/unit/task/test_moves.py` (C073, C074, X021, C075); each builder broke each row once in a throwaway copy and saw it fail (decision 18)
9. No command can move a finished task (landed, answered or dropped) back to an earlier state, so a write of export-notes from `landed` to `building` is refused, and the file stays unchanged.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_ended_write.py` in `tests/unit/store/test_ended_write.py`
10. `lem prune` deletes nothing of a task that has not ended: task export-notes in building keeps all its dated folders after `lem prune`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_prune.py` in `tests/unit/store/test_prune.py`

### suite-questions-and-sessions: the questions to the owner and the sessions have their tests

11. Each kept row of area 11 (C170 to C185, with the inputs X033 and X100, and X079 and X081) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a question of task export-notes put while its interview runs with the owner waits in its session and is never sent to his Inbox, and that test goes red when the ask sends it.
   - no test: the change of this criterion is the tests themselves, of rules that hold today, so no test can fail before it, and it keeps behavior; the landing's unit level runs them, and the full level runs the three night rows: `tests/unit/asks/test_questions.py` (C170, C171 with X033, C172, C176, C177, X081), `tests/unit/asks/test_inbox_wakes.py` (C173, C174, C175), `tests/unit/sessions/test_sessions.py` (C180, C181, C182, C184 with X100, X079), `tests/unit/board/duties/test_guard_newest.py` (C185) and `tests/journeys/test_real_inbox_and_terminal.py` (C178, C179, C183); each builder broke each row once in a throwaway edit and saw its case fail
12. When agterm's tree gives a session no `active` key, Lem does not take that session as unselected: a guarded close of the session of task export-notes closes nothing (the half of Fable's JNT-01 that fails on main today); X100 stays an input of criterion 11, as a rule main keeps.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/sessions/test_sessions.py::test_sessions[C2-task]" "tests/unit/sessions/test_sessions.py::test_sessions[C2-job]"` in `tests/unit/sessions/test_sessions.py`, `tests/fakes/terminal.py`

### suite-board-and-server: the board's door, routes and duties have their tests

13. Each kept row of area 12 (C186 to C201 without C194 and C195, with the input X086, and X091 with its input X093, and X094) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a request to the board with the Host `evil.example` gets 403 before any page, and that test goes red when the door skips the Host.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[pages-resumed]" "tests/unit/board/duties/test_server_contract.py::test_duties[X086-runtimeerror]" "tests/unit/board/duties/test_server_contract.py::test_duties[X086-oserror]"` in `tests/unit/board/service/test_read_contract.py`, `tests/unit/board/service/given.py`, `tests/unit/board/duties/test_server_contract.py`, `tests/unit/board/duties/world.py`

### suite-board-in-the-browser: the ten main screens of the board have their browser tests

14. Each of the ten screens BR1 to BR10 of the list (the workspaces index, the board with its columns, the Waits, Backlog, Activity and Done views, the task panel's Overview tab, its Criteria tab, its Checks and Timeline tabs, and its Artifacts tab with one file; with C194, C195, X035 and X097) has one browser test that checks its main parts by their role or data attribute, never by a sentence or a size: a record write moves task export-notes from its column to the next with no reload, and its open panel stays on it.
   - no test: the ten screens' tests are `tests/browser/test_board_screens.py` (BR1 to BR6) and `tests/browser/test_panel_screens.py` (BR7 to BR10); they hold behavior the base has already, so each passes on the base commit too (decision 1), and their proof is the 28 red runs of the tester's run 2, each a temporary edit of the one place that draws one part, restored at once, and each failing at that part's assertion.

### suite-settings-source: the source of the settings has its tests (independent)

15. Each kept row of area 7 (C111 to C125 without C120, and X027) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a branch that adds a topic to `flow.topics` in its `.lem/settings.toml` does not change the topics its landing reads, and that test goes red when the landing reads the branch's file.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_settings_source.py::test_a_read_of_the_bases_file_that_git_cannot_answer_is_refused` in `tests/contract/test_settings_source.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read` in `tests/contract/test_settings_source.py`

### suite-owners-files: the owner's files have their tests

16. Each kept row of area 8 (C126 to C139, with the input X029, and X047) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `lem settings set seats.reviewer codex/gpt-6.2-sol:high --local` keeps the owner's comments and his other keys in `.lem/settings.local.toml`, and that test goes red when the set writes the file anew.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home` in `tests/unit/cli/test_uninstall_guards.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_names.py::test_a_backlog_folder_that_leads_out_of_the_worktree_gets_no_item` in `tests/unit/landing/test_filing_names.py`
17. When `.lem/settings.local.toml` is a link to `~/dotfiles/lem.toml`, a `lem settings set` call changes `~/dotfiles/lem.toml` and keeps the link.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_set.py::test_a_set_through_a_linked_local_file_writes_its_target_and_keeps_the_link` in `tests/unit/settings/test_set.py`

### suite-hooks-and-load-fence: the correction hook and the load fence have their tests, rows C140 to C158 of the list with the input X072

18. Each rule of the correction hook and the load fence has a test that fails when the rule breaks: only `collect = true`, the boolean, in `machine.toml` lets Lem collect the owner's typed words; `collect = "yes"` collects none, and the test goes red when a value that is not the boolean true counts as his yes.
   - no test: the change of this criterion is the tests themselves, of rules that hold on the base, so no test of them can fail before it; the landing's unit and hooks levels run them. The collect rule is the `collect = "yes"` assert of `tests/unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem`, which went red (`assert True is False`) when the tester broke `corrections.machine_says_yes` to take the text "yes" for a yes; each other row's case went red on its own one-line break (28 breaks, in the tester's report `.lem/state/tasks/suite-hooks-and-load-fence/reports/tests-first.md`). The one code change, the load fence on a `load` that is no table (d9b3659aa), is a rule of the load fence, not of collect: `tests/hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[load-no-table]` holds it, and it is red on the base

### suite-plugin-and-versions: the plugin and its versions have their tests

19. Each kept row of area 10 (C159 to C169, with the input X105) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `hooks.json` registers each selector of the app once, on its event, and that test goes red when one selector is registered twice.
   - no test: the change of this criterion is the tests themselves, of rules that hold on the base, so no test of them can fail before it; the landing's levels run them. The doubled selector is the new assert of `tests/hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags`, red when the tester registered the `session-start` group twice in `hooks/hooks.json` and when it added a selector to `lem.hooks.main.SELECTORS` alone; each other row's case went red on its own one-line break of the code (27 breaks, B01 to B27, in the tester's report `.lem/state/tasks/suite-plugin-and-versions/reports/tests-first.md`), and C166 stays held by the kept `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` and `::test_the_package_and_the_running_release_are_the_plugins_version`. The task changes no code of the app.

### The whole feature

20. Each of the thirteen review topics has at least one test that the task showed red once on a deliberate break of its rule, for example the `collect` test, red when `"yes"` counted as true.
21. An old test that guards none of the kept rules is deleted, and each guard test that the rulings history names still exists or is replaced in the same commit, so `tests/unit/guides/test_rulings.py` passes on the branch.
22. No new test waits a fixed time, or pins a sentence, a layout detail or a version number: the test of C087 compares `BEFORE` with the plugin's version and holds no number such as `0.4.27`.
23. The six fast levels of a landing and one full run pass on the feature branch before its merge, and the fast levels take at most 2 minutes longer than on main today.

## How it holds the load

The load is about 159 new test functions for 258 behaviors, and the six fast levels of a landing within 1 to 2 minutes of main (the list's unmeasured estimates). The fourteen parts wrote those tests; the end adds a test only for a topic of criterion 20 that has none, and it deletes the old tests that criterion 21 names, so the count can only stay or fall. Criterion 23 bounds the time, and it is measured, never estimated, on the tip the owner merges: the branch after the landing's `base` merge, not the branch as task 1 leaves it. The branch has nine files in conflict with origin/main (`git merge-tree --write-tree --name-only HEAD origin/main` at a46b792c1, 2026-12-11: seven of `src/lem/`, `tests/fakes/terminal.py`, `tests/unit/criteria/world.py`), and main changes journeys that the landing's diff will not name after that merge (`tests/journeys/test_peers.py`), so a run before `base` is no evidence for the merged tip.

1. The lead runs no full run and no time measure in the build. Its report and the `## Next step` of its `handoff.md` name the two steps below as criterion 23's evidence, still due, for the landing's session (`prompts/session.md`, step 4, reads that file).
2. The landing's `base` merges origin's base into the branch, with the builder of a conflict with the base (`stages/feature.md`, "The end"), and its checks run the landing level on the merged tip.
3. After those checks pass and before `propose`, the landing's session runs `.venv/bin/python -I -B tests --level full` once on the merged tip, and `.venv/bin/python -I -B tests --level landing` once on origin's base tip, in a throwaway clone in the task directory (`main-tip/`, made with `uv sync --locked` and `npm ci`, removed after), one after the other on the same machine.
4. The pull request gives each level line of those runs and of the landing's checks as printed, with the two tips they ran on.
5. The bound of criterion 23 is the sum of the seconds of the six fast levels only (gates, unit, model, histories, contract, hooks), each as its level line prints it, on the merged tip (the full run of step 3, whose level lines the landing's session reads in its own output; the record of the checks keeps only their last line) against origin's base tip (`main-tip/`). Main's `tests/levels.py` prints those seconds since a46b792c1, and the `base` merge brings it in; the branch's own at 09f933c2d prints counts only. The slow case files that the branch's landing adds from its diff (`tests/browser/test_board_screens.py` and the others) stay out of the sum, since the clone of the base has no diff and runs none.

## Tasks

1. **The whole feature's criteria 20, 21 and 22 hold on the branch.** Tests first: these criteria are about the suite itself, so the tester's run 1 does the work; a builder starts only for a test that the run shows red on the branch because code is missing, and writes code only.
   - Criterion 20: for each of the thirteen topics of `flow.topics` (`lem --repo WORKTREE settings show`), the tester names one test of the branch that holds it, breaks that topic's rule once in the code by hand, shows the test red with its node id and the exact last line, and puts the code back. The report gives, for each break, its diff, the node id, and pytest's lines of the failure: the test's own `assert` line and the `E` lines with the values it compared. A red that ends in another exception (an `ImportError`, a `TypeError` that the break raised in the code) proves nothing: the tester makes a break that keeps the code running and gives the wrong value, and runs again. A topic with no such test gets one, which fails on its break. The breaks are shown on the tests as the criterion 22 audit leaves them: the tester shows them after its criterion 22 edits, or shows again the break of each witness test that an edit changed (decision 1).
   - Criterion 21: the tester reads each test function of the 45 old test modules that no part changed: the `test_*.py` files of `tests/` at 57b1fc8cc that `git diff --name-only 9b4791661 HEAD -- tests` does not list (counted 2026-12-11 at 09f933c2d). The parts' own changes are measured from their fork, 9b4791661, so a file main changed between the deletion and that fork (`afe82e11b` changed `tests/unit/guides/test_guides.py`) is still read. A test module main added after 57b1fc8cc is no old test: its own task wrote it under the new rules, and it stays out. The tester reads each such function against the kept rows of `merged-list.md` (parts 2 to 5) and the guards that `docs/rulings/history.md` names. A function that holds none of them is deleted, with a line under `## The bar`. A guard that moves to a new test has its history line changed in the same commit, and the tester makes that commit (the old case's removal and the line of `docs/rulings/history.md` together) by rule 8 of `agents/lem-tester.md` ("the list names the replacement in the same commit"). That line is the one document the tester changes in this task, as an exception to that file's "no document", and the plan names it here so that the review reads it as given. `tests/unit/guides/test_rulings.py` passes on the branch.
   - Criterion 22: the tester reads each line the fourteen parts added under `tests/` (the `+` lines of `git diff 9b4791661 HEAD -- tests`, each read in the case it belongs to: a new file, a new function, or a new row or assertion of an old function, such as the rows C124 added to `tests/unit/settings/test_load.py::test_a_value_its_type_takes_and_a_rule_does_not_is_refused`) for a fixed wait (`time.sleep`, `wait_for_timeout`, a timer with no poll of a value), a pinned sentence, a layout detail (a size, a pixel, a color) and a version number. Each one is repaired to poll for the value, or to check a role, a data attribute or a key; the test of C087 compares `BEFORE` with the plugin's version.
   - Serves criteria 20, 21 and 22. Files: the test files the audit names under `tests/`, and `docs/rulings/history.md` only where a guard moves.

## Decisions of the plan

1. **The proof of criterion 20 is a break made again on the branch**, not a copy of the parts' reports: each part's reports are files of another task, and a break made now proves the test as the branch has it after every later part. It rests on decision 11 of this task (break and show).
2. **The deletion of criterion 21 covers the 45 old test modules that no part changed since its fork, 9b4791661.** Each part already decided its own area (decision 12, counts or goes). The owner's lens ("a test only for a break worth catching") is not applied here: he queued `suite-tests-read-by-the-lens` after this feature for that read (his pick of 2026-12-11 01:58 UTC, in that task's ask).
3. **Main's newer commits come in at the landing's `base` step**, not before: a lead merges no branch, and `lem task sync` runs only while the feature waits `queued`. So the full run and the time measure of criterion 23 run in the landing, on the merged tip ("How it holds the load"), and the build runs neither. A part's test line can then pass on the new base, since main repaired some of the same rules since 9b4791661 (`5a5637d4d` the settings' source, criterion 15; `f3bf096b7` the write through a settings link, criterion 17). The landing's proof takes its base from the merge-base with origin's base (`src/lem/app/landing/checks_criteria.py::inputs`) and refuses a line that passes there, and its repair builder can write no test that fails without a change the base already has. So the lead settles these lines in the build, after task 1: in a throwaway clone of origin/main's tip in the task directory (`base-tip/`, made with `uv sync --locked`, removed after), it lays the files of each `- test:` line of criteria 3 to 19 over the clone and runs that line's command. A line that passes there becomes `- no test:` in the plan, naming the main commit that holds the rule and the part's recorded red run: `task.criteria.red` of the part's own record, with its `inputs.base` and `inputs.tip` (for `suite-owners-files` base 57d56e288, for `suite-settings-source` base 776b700f6); a line that fails or does not start stays, and the report names each. A line that main's later commits make pass by the landing is the same case, and the landing's session changes it by this decision.
4. **The test lines of criteria 1 to 19 are the parts' own**, copied from each part's plan on the branch (`stages/feature.md`, "The end").

## What it will not verify

- The night's mutation run, which this task left out (decision 9).
- Each part's own proof again: each part's landing checked its criteria; the end runs their test lines once more in `lem criteria red`, and the full run on the merged tip runs every test.
- The journeys on another machine: the full run is on this Mac only.
- The parts' break counts (77, 28, 27 and the others in criteria 2, 18 and 19): they stay the parts' records, and the end shows one break for each topic.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model gpt-6.2-sol, effort high, as its pane's status line showed them ("GPT 6.2 Sol high"); the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. One reviewer sat; no stand-in.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The reviewer's list, as it gave it, and how each question ended:

1. **Which feature tip must pass the full run for criterion 23?** Settled, at the cause: the build runs no full run and no time measure; the landing's session runs `--level full` on the tip after the `base` merge ("How it holds the load", steps 1 to 3). Cite: `git merge-tree --write-tree --name-only HEAD origin/main` at a46b792c1 gives nine files in conflict; `prompts/session.md` step 4 has the landing's session read `handoff.md`. Repair 188153e0e changed decision 3. Settled by the two, not checked by the review.
2. **How does criterion 21 reach old cases in files the parts did not audit?** Settled, at the cause: the set is the 45 `test_*.py` modules at 57b1fc8cc that `git diff --name-only 9b4791661 HEAD -- tests` does not list (repair 2af3ae0cb; decision 2 and task 1 changed). Settled by the two, not checked by the review.
3. **Which numbers will decide the two-minute bound for criterion 23?** A design choice. The plan (step 5, repair 8a118798f): the sum of the six fast levels' seconds, on the merged tip from "the landing's checks". The reviewer: the record of the checks keeps only the last line (`src/lem/app/landing/checks_run.py::outcome_of`), which at a46b792c1 names a level's time only over budget (`tests/levels.py::total_line`), and `stages/land.md` step 4 says not to read the checks' output file; the full run of step 3 prints every level's time (`tests/levels.py::level_line`). Step 5 of `stages/plan.md` took it to the gate, which found it checkable: decision 27, `--by gate`, the full run of step 3; step 5 of "How it holds the load" now names it.
4. **How will the end record a criterion whose test passes after main takes the same fix?** A design choice. The plan (decision 3, repair ed2d46d3c): the lead settles each such line in the build in a throwaway clone of main's tip, and a line that passes there becomes `- no test:` citing "the part's red run on 9b4791661". The reviewer: the parts' recorded red runs are on 57d56e288 (`suite-owners-files`, `task.criteria.red.inputs.base`) and 776b700f6 (`suite-settings-source`), not on 9b4791661. The gate found it checkable: decision 28, `--by gate`, the part's recorded red run (`task.criteria.red` with its base and tip); decision 3 now cites it.
5. **How does criterion 22 reach new cases inside old functions?** Settled, at the cause: the audit reads every `+` line of `git diff 9b4791661 HEAD -- tests` in its case, the C124 rows of `tests/unit/settings/test_load.py` named (repair 2fdaf7b9c). Settled by the two, not checked by the review.
6. **What shows that each deliberate break made its own rule fail?** A design choice. The plan (repair 21be8b489): each break's diff, node id, the test's failed `assert` line and its `E` lines; a red by another exception proves nothing. The reviewer: task 1 does not order criterion 20's breaks after criterion 22's edits, so a witness test whose assertion the audit changes (a C124 row, a topic 6 witness in the merged list) leaves evidence of an assertion the branch no longer has. The gate found it checkable: decision 29, `--by gate`, by decision 1 of this plan: the breaks are shown on the tests as the criterion 22 audit leaves them; task 1's criterion 20 bullet now says so.
7. **Who commits a guard move under criterion 21?** Settled, at the cause: the tester, by rule 8 of `agents/lem-tester.md` ("the list names the replacement in the same commit"), the one document it changes in this task (repair 51e8295e5). Settled by the two, not checked by the review.

Each mechanism a repair added:

- The landing's full run and time measure on the merged tip (question 1): it changed decision 3 itself; the reviewer: at the cause.
- The throwaway clone of main's tip in the build, where the lead runs each part's `- test:` line (question 4): a layer over decision 3 (main comes in only at the landing's `base`), which rests on existing rules and code: `agents/lem-builder.md` ("Never push, merge or land") and `src/lem/model/task/sync.py::refused` (a feature takes a sync only while it waits `queued`). The reviewer: holds, layer over decision 3; it closed as a design choice.

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan: "How it holds the load" (questions 1 and 3), decision 3 (questions 1 and 4), task 1's criterion 21 bullet and decision 2 (questions 2 and 7), task 1's criterion 22 bullet (question 5), task 1's criterion 20 bullet (question 6). After the talk, the gate's picks changed step 5 of "How it holds the load" (decision 27), decision 3 (decision 28) and task 1's criterion 20 bullet (decision 29).
