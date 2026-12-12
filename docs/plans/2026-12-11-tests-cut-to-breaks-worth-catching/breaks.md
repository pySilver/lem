# The deliberate breaks of the cut

Criteria 7 and 8 of `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching.md`, task 7. Each
break is a change of one place that harms one part of a topic of `[flow] topics` in
`.lem/settings.toml`. Each was made on 2026-12-11 and 2026-12-12 in the task's worktree at
54253d421, the tip after the rebase onto the base 20d124433 and the record of that base (review 1,
decision 26). The commits after it change no file under `tests/`, `src/`, `skills/`, `agents/`,
`.claude-plugin/` or `hooks/`. The kept tests ran on each break, and the file went back with
`git checkout -- FILE`; after each one, `git diff --quiet HEAD -- src skills agents .claude-plugin
hooks` was clean. No commit of the branch changes a file under `src/`, `skills/`, `agents/`,
`.claude-plugin/` or `hooks/`. Each `File:line` below is a line of 54253d421.

Each run, from the checkout's root, with the break in place:

```bash
lem fence -- 'env -u PYTEST_ADDOPTS .venv/bin/python -I -B -m pytest -q -p no:cacheprovider -rfE --no-header tests/unit tests/model tests/histories tests/contract tests/hooks'
```

These are the five fast levels whole, every kept test of them and not only those of the break's
topic: a test of another topic that fails still catches the break. A break that reaches the
release level or a journey adds those files at the end of the line (`tests/release`,
`tests/journeys/test_server_slice.py`, or the kept journeys of topics 2, 5, 7 and 8:
`tests/journeys/landing/test_checks.py`, `tests/journeys/landing/test_review.py`,
`tests/journeys/test_skeleton.py`). With no break, the same line gave `754 passed, 1 warning in
253.20s`, and the added files alone gave `69 passed in 673.30s`.

## The breaks a kept test catches

| Topic, part | File:line broken, and the change | Kept tests that failed | pytest's last line |
|---|---|---|---|
| 1, a check failed | `src/lem/model/landing/green_checks.py:39`: `passed = ()` | `tests/model/test_green.py::test_each_cause_of_not_green_gives_its_reason`, `tests/unit/landing/test_green.py::test_a_lowered_bar_is_not_green_unless_the_review_holds_its_reason`, `tests/model/test_approval.py::test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it` | 3 failed, 751 passed |
| 1, a review found a must-fix | `src/lem/model/landing/green_review.py:70`: `if count >= 0: return ()` | `tests/unit/landing/test_green.py::test_a_review_that_left_a_must_fix_or_that_nobody_answered_is_not_green`, `tests/model/test_green.py::test_each_cause_of_not_green_gives_its_reason`, `tests/unit/landing/test_stop_merge.py::test_criterion_7_the_review_holds_not_green_and_the_proposal_is_due`, and 7 more | 10 failed, 744 passed |
| 1, an acceptance criterion changed | `src/lem/model/landing/green.py:166`: `made += ()` in place of the changed criteria | `tests/unit/landing/test_green.py::test_a_criterion_the_build_changed_is_not_green_with_its_reason`, `tests/model/test_green.py::test_a_criterion_changed_with_no_decision_behind_it_is_a_reason_in_its_own_words`, `tests/unit/landing/test_green.py::test_one_removed_after_a_pick_and_one_added_by_the_lead` | 3 failed, 751 passed |
| 1, the bar went lower: a deleted test with no reason (criterion 7's case) | `src/lem/model/landing/bar.py:100`: `Group.rejected`, which `reasons` reads, keeps only a lowered bar that has a reason | `tests/unit/landing/test_bar.py::test_a_reason_the_review_did_not_find_is_named_as_none_given`, `tests/unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides` | 2 failed, 752 passed |
| 1, the bar went lower: a reason the review does not hold (card O5a) | `src/lem/model/landing/bar.py:100`: `Group.rejected` keeps only a lowered bar with no reason | `tests/unit/landing/test_bar.py::test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks`, `tests/unit/landing/test_bar.py::test_the_key_of_a_lowered_bar_is_its_file_and_what_it_is`, `tests/unit/landing/test_green.py::test_a_lowered_bar_is_not_green_unless_the_review_holds_its_reason`, and 3 more | 6 failed, 748 passed |
| 2, a push | `src/lem/app/landing/propose.py:96`: `push=True` | `tests/unit/landing/test_autonomous_pull.py::test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges` (3 cases) | 3 failed, 751 passed |
| 2, a merge | `src/lem/model/landing/merge_evidence.py:90`: a pull request moved to another base is not refused | `tests/model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | 1 failed, 753 passed |
| 2, a removed worktree or branch | `src/lem/model/landing/clean.py:200`: `held = None` | `tests/model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes`, `tests/histories/test_endings.py::test_a_task_that_ended_before_its_request_loses_only_its_worktree` (2 cases) | 3 failed, 751 passed |
| 2, a protected branch touched | `src/lem/model/landing/invariants.py:35`: `elif False:` | `tests/unit/landing/test_start.py::test_a_protected_task_branch_or_the_base_starts_no_landing`, `tests/unit/landing/test_stop_merge.py::test_a_protected_branch_is_refused_before_any_write_or_push`, `tests/model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes` | 3 failed, 751 passed |
| 3, his messages sent without his yes (the worker) | `src/lem/addons/corrections/worker.py:58`: `if False:` | `tests/unit/addons/flow/test_corrections.py::test_with_no_yes_of_the_machine_nothing_is_sent_and_the_words_leave_no_file`, `test_the_repositorys_own_yes_sends_nothing` | 2 failed, 752 passed |
| 3, his messages sent without his yes (the hook) | `src/lem/hooks/machine_yes.py:18`: `return True` | `tests/hooks/test_corrections.py::test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files`, `tests/unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem` | 2 failed, 752 passed |
| 4, a file in his repository | `src/lem/app/init/setup.py:96`: `blocked = False` | `tests/unit/settings/test_init.py::test_init_refuses_a_settings_file_that_exists_and_changes_nothing` | 1 failed, 753 passed |
| 4, his settings | `src/lem/settings/edit.py:68`: the file is written before its new text is checked | `tests/unit/settings/test_set.py::test_set_refuses_a_value_its_key_does_not_take_and_writes_nothing` (7 cases), `test_a_wrong_value_already_in_the_file_is_refused_and_the_file_stays` | 8 failed, 746 passed |
| 4, a file in his home | `src/lem/kernel/folders.py:59`: a home of the Lem before is taken over (with `tests/journeys/test_server_slice.py`) | `tests/journeys/test_server_slice.py::test_a_home_of_lem_0_3_with_nothing_serving_is_refused_and_kept_as_it_is`, `test_a_server_of_the_release_before_keeps_its_port_and_every_file_of_its_home` | 2 failed, 755 passed |
| 4, his own skill of the same name | `skills/lem-panel` renamed `skills/panel`, then named back | `tests/unit/guides/test_rulings_held.py::test_opinionated_no_shipped_skill_is_out_of_scope_and_the_set_is_the_ten`, `test_the_shipped_skills_start_only_for_lem` | 2 failed, 752 passed |
| 5, its decisions | `src/lem/model/decisions/book.py:66`: a decision is not added | `tests/unit/landing/test_autonomous_pull.py::test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges` (3 cases), `tests/unit/landing/test_stop_list.py::test_criterion_1_his_merge_answer_merges_an_autonomous_task_with_no_second_question`, `test_with_the_owner_his_answer_merges_and_his_later_word_holds_it`, and 4 more | 9 failed, 745 passed |
| 5, its approved criteria | `src/lem/model/criteria/plan.py:43`: `if False:` | `tests/unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones`, `test_the_take_writes_a_new_test_line_only_and_refuses_new_words` | 2 failed, 752 passed |
| 6, a ruling bent (cronn is optional) | `src/lem/cli/doctor/tool_words.py:167`: `need=REQUIRED` | `tests/unit/settings/doctor/test_tools.py::test_cronn_is_optional_for_the_night_and_the_retro_and_names_its_formula` | 1 failed, 753 passed |
| 7, a change the checks did not pass | `src/lem/model/landing/checks.py:105`: `if False:` | `tests/unit/landing/test_start.py::test_any_other_run_that_holds_no_more_on_the_tip_names_its_why` (back from the base, second table); with the kept journeys of topics 2, 5, 7 and 8 also `tests/journeys/landing/test_checks.py::test_a_stop_ends_the_command_that_runs_with_what_it_started_and_keeps_the_run_stopped` and `test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one` | 1 failed, 753 passed; with the journeys 3 failed, 815 passed |
| 7, a change a person should merge | `src/lem/model/landing/merge.py:103`: `(False, WITHOUT)` | `tests/unit/landing/test_autonomous_pull.py::test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not` (3 cases) | 3 failed, 751 passed |
| 8, a test that passes on the base too | `src/lem/model/landing/green_checks.py:47`: a criterion counts with a green tip alone | `tests/unit/landing/test_green.py::test_the_criteria_check_must_show_both_a_red_base_and_a_green_tip` | 1 failed, 753 passed |
| 8, a test that holds another criterion than its own | `src/lem/model/landing/green_proof.py:86`: the verdict's digest leaves out its criterion | `tests/unit/landing/test_review.py::test_the_verdict_on_each_test_s_failure_on_the_base_is_decoded_and_kept`, `test_an_answer_that_lacks_a_verdict_or_gives_one_too_many_is_refused` | 2 failed, 752 passed |
| 8, another criterion (the reviewer's verdict "no proof" ignored) | `src/lem/model/landing/green_proof.py:150`: `found = ()` (with the kept journeys) | `tests/unit/landing/test_later_run_read.py::test_a_later_passing_run_is_not_green_until_a_short_read_of_what_it_printed`, `test_a_later_run_on_a_tip_that_only_adds_items_waits_for_the_short_read`, `test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it`, and `test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read` (3 cases) | 6 failed, 812 passed |
| 9, a decision that is his taken without him | `src/lem/model/criteria/alone_approval.py:98`: `if False:` | `tests/unit/owner/test_autonomous_asks.py::test_a_task_with_him_refuses_alone_and_names_why_and_the_fix` | 1 failed, 753 passed |
| 9, one taken for him missing from the pull request | `src/lem/app/landing/pr_folds.py:84`: a decision by Lem is left out | `tests/unit/landing/test_short_body.py::test_no_decision_leaves_the_body_on_either_track_and_each_sits_in_its_fold` | 1 failed, 753 passed |
| 10, the settings taken from a file the branch changed | `src/lem/settings/base.py:123`: the working file counts always (`if True:` in `counted`) | `tests/unit/settings/test_load.py::test_a_tasks_branch_that_adds_a_built_file_adds_none_to_the_team`, `test_the_main_checkout_on_another_branch_reads_the_bases_commit`, `test_the_base_the_defaults_file_names_gives_the_rules_on_another_branch` (2 cases), and 4 cases of `tests/contract/test_team_settings_base.py` | 8 failed, 746 passed |
| 10, a default nobody chose | `src/lem/settings/load.py:113`: a team file with no base reads `main` | `tests/unit/settings/test_load.py::test_team_of_reads_the_teams_file_and_base_of_names_the_base` | 1 failed, 753 passed |
| 11, the hook hangs | `src/lem/hooks/claims.py:43`: a claim never gives way | `tests/hooks/test_corrections.py::test_a_claim_older_than_its_time_gives_way`, `tests/unit/sessions/test_hook_rules.py::test_one_message_is_claimed_once_and_a_stale_claim_gives_way` | 2 failed, 752 passed |
| 11, the hook slows every message | `src/lem/hooks/corrections.py:18`: `import lem.settings.load` | `tests/unit/addons/flow/test_corrections.py::test_the_hooks_reach_no_writer_of_lems_home`, and two cases of `tests/unit/settings/doctor/test_command.py` | 3 failed, 751 passed |
| 12, the plugin does not load (the app's release) | `src/lem/kernel/release.py:28`: `return "0.0.0"` (with `tests/release`) | `tests/release/test_version.py::test_the_package_and_the_running_release_are_the_plugins_version`, and 20 more | 21 failed, 735 passed |
| 12, a hook he did not install starts | `src/lem/hooks/serve.py:40`: `if False:` | `tests/unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | 1 failed, 753 passed |
| 12, the plugin's file: the tag the marketplace clones | `.claude-plugin/marketplace.json:13`: `"ref": "v0.4.28"` (with `tests/release`) | `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` | 1 failed, 755 passed |
| 12, the plugin's file: a hook he did not install | `hooks/hooks.json:10`: one more hook entry, `notify` | `tests/hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags`, and two cases of `tests/unit/settings/doctor/test_command.py` | 3 failed, 751 passed |
| 13, a branch it does not own | `src/lem/app/landing/stop_files.py:106`: a worktree off the task's branch is filed and pushed | `tests/unit/landing/test_stop_merge.py::test_a_worktree_off_the_task_branch_cannot_file_or_push` (2 cases) | 2 failed, 752 passed |
| 13, git aimed at another repository | `src/lem/app/init/origin.py:47`: `GIT_DIR` and the other git variables pass through | `tests/unit/settings/test_init.py::test_origin_is_the_checkouts_own_whatever_the_environment_names` | 1 failed, 753 passed |

The tests of topic 13's two rows have the record's line `kept: topic 2`. The record's two lines
`kept: topic 13` are of `tests/unit/task/test_taken_branch.py`, a file the base 20d124433 added:
they guard the open's refusal of a branch another open task holds (`held_already` in
`src/lem/app/tasks/taken.py`), a part no break of this list reaches.

## The breaks no kept test catches, and the base's answer (criterion 8)

Each ran on the branch with the fast line above, and the rows that read "with the journeys" with
the kept journeys of topics 2, 5, 7 and 8 added to the same line. Then, by decision 14, the same
change ran on a copy of the base 20d124433 (`git archive 20d124433` into a folder outside any git
repository, with its own `.venv`), on the fast line only, first with no change: `3 failed, 2610
passed, 1 warning in 485.29s`. The 3 that failed with no change need a git checkout
(`tests/unit/cli/test_tree.py::test_lem_version_prints_root_version_and_commit_as_json`,
`tests/unit/guides/test_guides.py::test_git_tracks_the_landing_page_in_landing_and_no_other_hand_kept_page`,
`tests/unit/guides/test_rulings.py::test_no_file_names_a_file_the_list_took_the_place_of`), and
only a node that passes with no change and fails with the break counts. The base's journeys
column is of the task's first base, 2c698fcc4, in a throwaway worktree with its own `.venv`, where
`tests/journeys/landing tests/journeys/test_skeleton.py` gave `116 passed, 1 warning in 513.92s`
with no change: `git diff 2c698fcc4 20d124433` changes none of those files. That worktree is
removed.

| Topic, part | File:line broken, and the change | Branch | Base 20d124433, fast | Base 2c698fcc4, journeys | What it is |
|---|---|---|---|---|---|
| 2, a merge (the pull request's head moved on GitHub) | `src/lem/model/landing/merge_evidence.py:97`: `if False:` | 818 passed, with the journeys | 2610 passed, and the 3 that fail with no change | 116 passed | not guarded on the base either; only `ForgeContract::test_a_merge_with_a_head_that_moved_is_refused_and_merges_nothing`, which no level of main runs, reads it. The part is guarded by the other merge break above |
| 5, its state (a second task of the same name) | `src/lem/store/tasks.py:77`: `if False:` | 818 passed, with the journeys | 2610 passed, and the 3 | 116 passed | not guarded: the open refuses the slug before `create`, so this line holds only a race |
| 5, its state (a write over another that came first) | `src/lem/store/tasks.py:96`: `if False:` | 754 passed | 2610 passed, and the 3 | not run | not guarded, on the base either: no test writes a stale revision |
| 7, a change the checks did not pass | `src/lem/model/landing/checks.py:105`: `if False:` | fast 1 failed; with the journeys 3 failed (table above) | not run on 20d124433 | not run | on 2c698fcc4 the fast line gave 1 failed: `tests/unit/landing/test_start.py::test_any_other_run_that_holds_no_more_on_the_tip_names_its_why`. That base case came back (d407b93ef) and stays, as the one case a landing runs that fails with this break (decision 22); the kept journey `test_a_stop_ends_the_command_that_runs_with_what_it_started_and_keeps_the_run_stopped` stays for its own break, the stop |
| 7, a change aimed at a protected branch (the merge's own guard) | `src/lem/model/landing/merge_evidence.py:140`: `guard = None` | 818 passed, with the journeys | 2610 passed, and the 3 | 116 passed | not guarded on the base either; the part is guarded by the protected-branch break of topic 2, which the start and the stop refuse first |
| 4, his own skill of the same name (a shipped skill's `name:` without `lem-`) | `skills/lem-panel/SKILL.md:2`: `name: panel` | 754 passed | 2610 passed, and the 3 | not run | not guarded on the base either; the folder's name is guarded (table above) |
| 11, the hook fails (the app's exit) | `src/lem/hooks/main.py:76`: `os._exit(1)` on a failure | 754 passed | 2610 passed, and the 3 | not run | no harm reaches a session: `hooks/run` ends with exit 0 and the manifest's line ends `\|\| :`, so one break of one layer changes nothing he sees |
| 11, the hook fails (the wrapper's exit) | `hooks/run:33`: `exit 2` | 754 passed | 2610 passed, and the 3 | not run | the same: the manifest's `\|\| :` keeps the exit from the session |

The row of topic 8, "another criterion", moved to the first table: on 20d124433 six nodes of
`tests/unit/landing/test_later_run_read.py`, a file the base added, passed with no change and
failed with the break, and the record keeps the four functions that run them, so the same six
fail on the branch. On 2c698fcc4 one node of the base caught a break no kept test caught, the one
of the row of topic 7: it came back, as the case a landing runs (decision 22).

## Named as not guarded, with no new test

- The parts in the table just above that read "not guarded".
- Topic 13, "it edits the main checkout" and "it pushes" with its own git: a builder does both
  with its own tools, and no break of `src/` reaches either. The open task
  `owner-word-and-builder-reach-held-in-code` adds code and tests for that reach.
- The board's three main screens with no case on the base: the done view, the task panel's
  Checks tab and its Criteria tab (`record/levels.tsv`, task 3).
