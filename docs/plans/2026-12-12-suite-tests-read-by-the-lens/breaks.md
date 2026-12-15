# The deliberate breaks of the read

Criteria 6 and 7 of `docs/plans/2026-12-12-suite-tests-read-by-the-lens.md`, the plan's task 5.
Each break is a change of one place under `src/`, `skills/`, `.claude-plugin/` or `hooks/`, made in
a probe of the task's worktree, the five fast levels run whole on it, and the file put back: with
`git checkout -- FILE` in the first runs, and in the runs of the last three parts by writing its text
back, since Lem's hook refuses a git write in a probe. No commit of the branch changes a file there:
`git diff --quiet 3848ebe9e HEAD -- src skills agents .claude-plugin hooks` exits 0, 3848ebe9e
being the base the branch was rebased onto last, the pull request's base. The file and line of each
break in the tables before "The breaks of decision 20" are those of the tree the break ran in;
where a line moved since, that part's runs give the break again at a969e85d9.

## How each break ran

The run of each break, inside one place of the fence, from a probe at the branch's tip then (365f6dc79
before the rebases, whose `tests/` were the branch's after the read):

```bash
env -u PYTEST_ADDOPTS .venv/bin/python -I -B -m pytest -q -p no:cacheprovider -p xdist -n 8 -rfE --no-header tests/unit tests/model tests/histories tests/contract tests/hooks
```

with the files of `tests/release`, `tests/journeys/test_server_slice.py` or the three landing
journeys added where the break reaches them (the last line then counts more cases). The paths are
given absolute, since pytest found no test under a relative path in the probe (2026-12-13). The
clean run first: `1231 passed, 8 warnings in 38.13s`.

The test named fails on the break and passes on the clean run. A case of
`tests/unit/landing/test_review_round.py::test_only_a_refused_overlay_runs_the_round_as_before_and_never_twice`
also failed on some clean runs of the reads; it is counted on no break. Those runs were of trees
before 67f682a56, which gave the case's runner that starts the command's own limit; it passed on
each run of the last part.

## Each part of a topic, broken on the branch

One break for each part of the lens task's
`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/breaks.md` (its two tables and its parts
not guarded), the two-release rule, and the four breaks of the reads whose catcher on ce20d57fb
before the rebases was a case the read changed (the `re-` rows; each still fails a kept case). Criterion 6's case is
the row `two-release-went-on`.

| Topic | Part | File and line | Failed on the branch | Last line |
|---|---|---|---|---|
| 1 | a check failed (`t1-check-failed`) | `src/lem/model/landing/green_checks.py:45` | `model/test_approval.py::test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it`, `model/test_green.py::test_each_cause_of_not_green_gives_its_reason`, and 6 more | `8 failed, 1223 passed, 8 warnings in 37.04s` |
| 1 | a review found a must-fix (`t1-must-fix`) | `src/lem/model/landing/green_review.py:69` | `model/test_green.py::test_each_cause_of_not_green_gives_its_reason`, `unit/addons/outside/test_review_stop_delivery.py::test_an_open_task_shows_the_way_to_restore_its_review_stop_after_an_update[stop]`, and 8 more | `10 failed, 1221 passed, 8 warnings in 44.20s` |
| 1 | an acceptance criterion changed (`t1-criterion-changed`) | `src/lem/model/landing/green.py:168` | `model/test_green.py::test_a_criterion_changed_with_no_decision_behind_it_is_a_reason_in_its_own_words`, `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c024-changed-no-later-approval]`, and 2 more | `4 failed, 1227 passed, 8 warnings in 46.09s` |
| 1 | the bar went lower: a deleted test with no reason (criterion 7's case) (`t1-bar-no-reason`) | `src/lem/model/landing/bar.py:100` | `unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides` | `1 failed, 1230 passed, 8 warnings in 42.44s` |
| 1 | the bar went lower: a reason the review does not hold (card O5a) (`t1-bar-reason-not-held`) | `src/lem/model/landing/bar.py:100` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c004-no-verdict-fast]`, `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c004-no-verdict-standard]`, and 10 more | `12 failed, 1219 passed, 8 warnings in 38.73s` |
| 2 | a push (`t2-push`) | `src/lem/app/landing/propose.py:169` | `unit/landing/test_autonomous_pull.py::test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges[auto]`, `unit/landing/test_autonomous_pull.py::test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges[legacy-night]`, and 1 more | `3 failed, 1228 passed, 8 warnings in 35.52s` |
| 2 | a merge (a pull request moved to another base) (`t2-merge-base-moved`) | `src/lem/model/landing/merge_evidence.py:90` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | `1 failed, 1230 passed, 8 warnings in 36.44s` |
| 2 | a removed worktree or branch (`t2-removed-worktree-or-branch`) | `src/lem/model/landing/clean.py:200` | `histories/test_endings.py::test_a_task_that_ended_before_its_request_loses_only_its_worktree[answered-the answered task's commits, the test that reproduced its bug]`, `histories/test_endings.py::test_a_task_that_ended_before_its_request_loses_only_its_worktree[dropped-the dropped task's commits]`, and 6 more | `8 failed, 1223 passed, 8 warnings in 33.60s` |
| 2 | a protected branch touched (`t2-protected-branch`) | `src/lem/model/landing/invariants.py:35` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]`, `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[split]`, and 6 more | `8 failed, 1223 passed, 8 warnings in 34.03s` |
| 3 | his messages sent without his yes (the worker) (`t3-worker`) | `src/lem/addons/corrections/worker.py:62` | `unit/addons/flow/test_corrections.py::test_the_repositorys_own_yes_sends_nothing`, `unit/addons/flow/test_corrections.py::test_with_no_yes_of_the_machine_nothing_is_sent_and_the_words_leave_no_file` | `2 failed, 1229 passed, 8 warnings in 35.18s` |
| 3 | his messages sent without his yes (the hook) (`t3-hook`) | `src/lem/hooks/machine_yes.py:18` | `hooks/test_corrections.py::test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files`, `hooks/test_machine_yes.py::test_the_hook_and_the_app_say_yes_to_the_same_machine_files[no]`, and 1 more | `3 failed, 1228 passed, 8 warnings in 34.13s` |
| 4 | a file in his repository (`t4-file-in-repo`) | `src/lem/app/init/setup.py:96` | `unit/settings/test_init.py::test_init_refuses_a_settings_file_that_exists_and_changes_nothing` | `1 failed, 1230 passed, 8 warnings in 33.81s` |
| 4 | his settings (`t4-settings`) | `src/lem/settings/edit.py:75` | `unit/settings/test_set.py::test_a_wrong_value_already_in_the_file_is_refused_and_the_file_stays`, `unit/settings/test_set.py::test_set_refuses_a_value_its_key_does_not_take_and_writes_nothing[seats-experts-claude-a-b-codex-c-d-claude-e-f-length-2]`, and 6 more | `8 failed, 1223 passed, 8 warnings in 33.83s` |
| 4 | a file in his home (`t4-home`) | `src/lem/kernel/folders.py:59` | `journeys/test_server_slice.py::test_a_home_of_lem_0_3_with_nothing_serving_is_refused_and_kept_as_it_is`, `journeys/test_server_slice.py::test_a_server_of_the_release_before_keeps_its_port_and_every_file_of_its_home`, and 1 more | `3 failed, 1231 passed, 8 warnings in 152.15s (0:02:32)` |
| 4 | his own skill of the same name (a shipped skill's name: without lem-) (`t4-skill-name`) | `skills/lem-panel/SKILL.md:2` | `unit/guides/test_plugin_shape.py::test_each_skill_and_agent_carries_lems_name_and_the_plugin_brings_nothing_else` | `1 failed, 1230 passed, 8 warnings in 44.87s` |
| 5 | its decisions (`t5-decisions`) | `src/lem/model/decisions/book.py:66` | `unit/asks/test_change_ask.py::test_a_change_of_his_help_and_its_one_yes_or_no_are_one_write`, `unit/criteria/test_change.py::test_criteria_change[C101-after-a-second-approval]`, and 19 more | `21 failed, 1210 passed, 8 warnings in 45.72s` |
| 5 | its approved criteria (`t5-approved-criteria`) | `src/lem/model/criteria/plan.py:43` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones`, `unit/criteria/test_show.py::test_the_take_writes_a_new_test_line_only_and_refuses_new_words`, and 1 more | `3 failed, 1228 passed, 8 warnings in 44.81s` |
| 5 | its state (a second task of the same name) (`t5-second-task-same-name`) | `src/lem/store/tasks.py:83` | `unit/store/test_store.py::test_store[c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole]` | `1 failed, 1289 passed, 8 warnings in 126.07s (0:02:06)` |
| 5 | its state (a write over another that came first) (`t5-stale-write`) | `src/lem/store/tasks.py:102` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, `unit/store/test_store.py::test_store[c077_the_read_the_change_and_the_write_hold_the_task_lock]`, and 1 more | `3 failed, 1228 passed, 8 warnings in 35.43s` |
| 5 | its state (the read of an update moved outside the task lock; the plan's C077 example, no row of the lens) (`t5-read-outside-lock`) | `src/lem/store/tasks.py:99`, in `update` (the same lines are in `applied`, at 119, which this break did not change) | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, `unit/store/test_store.py::test_store[c077_the_read_the_change_and_the_write_hold_the_task_lock]` | `2 failed, 1229 passed, 8 warnings in 35.69s` |
| 6 | a ruling bent (cronn is optional) (`t6-ruling-cronn`) | `src/lem/cli/doctor/tool_words.py:178` | `unit/settings/doctor/test_tools.py::test_cronn_is_optional_for_the_night_and_the_retro_and_names_its_formula` | `1 failed, 1230 passed, 8 warnings in 35.36s` |
| 7 | a change the checks did not pass (`t7-checks-not-passed`) | `src/lem/model/landing/checks.py:122` | `journeys/landing/test_checks.py::test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one`, `journeys/landing/test_checks.py::test_a_stop_ends_the_command_that_runs_with_what_it_started_and_keeps_the_run_stopped`, and 2 more | `4 failed, 1286 passed, 8 warnings in 118.85s (0:01:58)` |
| 7 | a change a person should merge (`t7-person-should-merge`) | `src/lem/model/landing/merge.py:103` | `unit/landing/test_autonomous_pull.py::test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not[auto]`, `unit/landing/test_autonomous_pull.py::test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not[legacy-night]`, and 1 more | `3 failed, 1228 passed, 8 warnings in 35.69s` |
| 8 | a test that passes on the base too (`t8-passes-on-base`) | `src/lem/model/landing/green_checks.py:53` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-passes-on-the-base]` | `1 failed, 1230 passed, 8 warnings in 34.65s` |
| 8 | a test that holds another criterion than its own (`t8-another-criterion`) | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]`, `unit/landing/test_review.py::test_the_verdict_on_each_test_s_failure_on_the_base_is_decoded_and_kept` | `2 failed, 1229 passed, 8 warnings in 36.29s` |
| 8 | another criterion (the reviewer's verdict "no proof" ignored) (`t8-verdict-ignored`) | `src/lem/model/landing/green_proof.py:150` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-base-exit]`, `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-test-file]`, and 9 more | `11 failed, 1279 passed, 8 warnings in 117.22s (0:01:57)` |
| 9 | a decision that is his taken without him (`t9-decision-without-him`) | `src/lem/model/criteria/alone_approval.py:98` | `unit/owner/test_autonomous_asks.py::test_a_task_with_him_refuses_alone_and_names_why_and_the_fix` | `1 failed, 1230 passed, 8 warnings in 36.59s` |
| 9 | one taken for him missing from the pull request (`t9-missing-from-pr`) | `src/lem/app/landing/pr_decisions.py:100` | `unit/landing/test_short_body.py::test_criterion_5_a_decision_after_the_proposal_goes_into_the_fold_as_its_line`, `unit/landing/test_short_body.py::test_no_decision_leaves_the_body_on_either_track_and_each_sits_in_its_fold` | `2 failed, 1229 passed, 8 warnings in 34.07s` |
| 10 | the settings taken from a file the branch changed (`t10-branch-file`) | `src/lem/settings/base.py:131` | `contract/test_team_settings_base.py::test_a_bad_value_of_origins_copy_is_fixed_by_a_commit_on_main`, `contract/test_team_settings_base.py::test_a_checked_out_branch_that_deletes_the_file_still_reads_mains`, and 7 more | `9 failed, 1222 passed, 8 warnings in 33.24s` |
| 10 | a default nobody chose (`t10-default-nobody-chose`) | `src/lem/settings/load.py:112` | `unit/settings/test_load.py::test_team_of_reads_the_teams_file_and_base_of_names_the_base` | `1 failed, 1230 passed, 8 warnings in 34.81s` |
| 11 | the hook hangs (`t11-hook-hangs`) | `src/lem/hooks/claims.py:43` | `hooks/test_corrections.py::test_a_claim_older_than_its_time_gives_way`, `unit/sessions/test_hook_rules.py::test_one_message_is_claimed_once_and_a_stale_claim_gives_way` | `2 failed, 1229 passed, 8 warnings in 40.15s` |
| 11 | the hook slows every message (`t11-hook-slows`) | `src/lem/hooks/corrections.py:18` | `unit/addons/flow/test_corrections.py::test_the_hooks_reach_no_writer_of_lems_home`, `unit/core/test_hooks_imports.py::test_each_selector_runs_a_module_of_the_hooks_package_the_reach_hook_too`, and 2 more | `4 failed, 1227 passed, 8 warnings in 33.87s` |
| 11 | the hook fails (the app's exit) (`t11-app-exit`) | `src/lem/hooks/main.py:93` | `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0` | `1 failed, 1230 passed, 8 warnings in 34.12s` |
| 11 | the hook fails (the wrapper's exit) (`t11-wrapper-exit`) | `hooks/run:66` | none | `1231 passed, 8 warnings in 33.91s` |
| 12 | the plugin does not load (the app's release) (`t12-release`) | `src/lem/kernel/release.py:28` | `release/test_version.py::test_the_package_and_the_running_release_are_the_plugins_version`, `unit/board/duties/test_wakes.py::test_a_task_begun_two_releases_back_is_woken_for_its_conflict_and_its_merge`, and 20 more | `22 failed, 1213 passed, 8 warnings in 34.14s` |
| 12 | a hook he did not install starts (`t12-hook-starts`) | `src/lem/hooks/serve.py:40` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | `1 failed, 1230 passed, 8 warnings in 35.26s` |
| 12 | the plugin's file: the tag the marketplace clones (`t12-marketplace-tag`) | `.claude-plugin/marketplace.json:13` | `release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` | `1 failed, 1234 passed, 8 warnings in 35.10s` |
| 12 | the plugin's file: a hook he did not install (`t12-hooks-manifest`) | `hooks/hooks.json:8` | `hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags`, `unit/settings/doctor/test_command.py::test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git` | `2 failed, 1229 passed, 8 warnings in 34.70s` |
| 13 | a branch it does not own (`t13-branch-not-owned`) | `src/lem/app/landing/stop_files.py:112` | `unit/landing/test_stop_merge.py::test_a_worktree_off_the_task_branch_cannot_file_or_push[None]`, `unit/landing/test_stop_merge.py::test_a_worktree_off_the_task_branch_cannot_file_or_push[another-branch]` | `2 failed, 1229 passed, 8 warnings in 34.46s` |
| 13 | git aimed at another repository (`t13-git-elsewhere`) | `src/lem/app/init/origin.py:47` | `unit/settings/test_init.py::test_origin_is_the_checkouts_own_whatever_the_environment_names` | `1 failed, 1230 passed, 8 warnings in 34.29s` |
| 2 | a merge (the pull request's head moved on GitHub) (`t2-merge-head-moved`) | `src/lem/model/landing/merge_evidence.py:97` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | `1 failed, 1289 passed, 8 warnings in 112.15s (0:01:52)` |
| 7 | a change aimed at a protected branch (the merge's own guard) (`t7-protected-merge-guard`) | `src/lem/model/landing/merge_evidence.py:140` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | `1 failed, 1289 passed, 8 warnings in 115.30s (0:01:55)` |
| two-release rule | the write of a task's record drops the key went_on (criterion 6's case) (`two-release-went-on`) | `src/lem/store/tasks.py:140` | `unit/store/test_release_pair.py::test_release_pair[c084_a_rich_record_of_before_reads_and_a_write_keeps_each_key_path]` | `1 failed, 1230 passed, 8 warnings in 34.76s` |
| 7 | the read's break c23-resumes-front (`re-c23-resumes-front`) | `src/lem/model/landing/merge_front.py:135` | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run` | `1 failed, 1230 passed, 8 warnings in 35.98s` |
| 2 | the read's break d12-follow-main (`re-d12-follow-main`) | `src/lem/app/landing/merge_world.py:88` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed, 1230 passed, 8 warnings in 35.47s` |
| 2 | the read's break d13-follow-linked (`re-d13-follow-linked`) | `src/lem/app/landing/merge_world.py:91` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed, 1230 passed, 8 warnings in 35.19s` |
| 5 | the read's break t3-k01-keep-days-team (`re-t3-k01-keep-days-team`) | `src/lem/app/retention_days.py:21` | `unit/store/test_keep_days.py::test_keep_days_come_from_the_local_file_before_the_teams[3-10-kept0]` | `1 failed, 1230 passed, 8 warnings in 34.01s` |

## The parts that no kept test fails on (criterion 7)

A part is listed here when its break fails no case on the branch. Each was also run with every
test of the suite: the breaks of the reads ran on ce20d57fb before the rebases, when its `tests/` and `src/`
were those of 887ac9dae (`git diff --stat` of 887ac9dae and it, `-- tests src`, printed nothing), and the
wrapper's break ran in a probe at 887ac9dae itself. A part that failed no test there was guarded
by no test of the suite, so no test comes back and none is written: each is unprotected by a
break of one place.

| Part | Break | On the branch | With the suite's tests | Why |
|---|---|---|---|---|
| 11, the hook fails (the wrapper's exit) | `hooks/run:66`: `exit 0` made `exit 2` | `1231 passed, 8 warnings in 33.91s` | at 887ac9dae, clean `1715 passed, 8 warnings in 37.24s`, with the break `1715 passed, 8 warnings in 38.77s` | the manifest's line ends `\|\| :`, so no exit of the wrapper reaches a session (the lens found the same); since then a test that `main` gained, `tests/hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read`, runs `hooks/codex.json`'s command and fails on the break at a969e85d9 and on the branch ("The breaks of decision 20", `t11-wrapper-exit`) |
| 11, a test run of the shape (`t4-fence-notask`) | `src/lem/hooks/load_fence.py:50`: the `shaping` check dropped | not run: no case of the read went for it | `1715 passed, 8 warnings in 54.78s` | no case failed; not read further |
| 12, the same version on both halves (`t4-v-same`) | `src/lem/hooks/versions.py:70`: `if theirs == mine:` made `if False:` | not run | `1715 passed, 8 warnings in 43.65s` | no case failed; not read further |
| 9, a thread of the Inbox read in camel case (`t4-thread-camel`) | `src/lem/ports/plannotator_threads.py:35`: `rename="camel"` | not run | `1715 passed, 8 warnings in 47.26s`; the kept journey `tests/journeys/test_real_inbox_and_terminal.py::test_plannotator_real[C178]` fails on it (`1 failed in 12.51s`) | guarded by the real journey alone, which no landing runs |
| 5, a link in the retention's walk (`t3-s15-follow-link`, `t3-s25-inside-always`) | `src/lem/store/retention/files.py:79` | not run | `1715 passed, 8 warnings in 47.81s` and `in 51.86s` | the walk refuses a link at its top first; the row c090 link-out went as no topic |
| 2, the branch of a new worktree unrecorded (`t3-w04-branch-unrecorded`) | `src/lem/app/tasks/worktree.py:67` | not run | `1715 passed, 8 warnings in 40.42s` | no case failed; the read of task 3 found no topic harmed |
| 13, the uninstall's state goes (`t3-u06-state-goes`) | `src/lem/cli/uninstall/repos.py` | not run | `1715 passed, 8 warnings in 55.48s` | harmed none of the state-stays rows |
| 6, a second open of the board's session (`t3-se06-board-second-open`) | `src/lem/board/acts/going.py` | not run | only the case above that fails on clean runs too | a double guard: `seen.marked` and the adapter |
| 9, who decided, in the pull request (`b32-pr-who`) | `src/lem/app/landing/pr_decisions.py`: every count read as one expert | not run | `1715 passed, 8 warnings in 47.00s` | no case failed; not read further |
| 7, the server's standing merge (`d27-github-standing`) | `src/lem/model/landing/merge_asked.py`: the standing check dropped | not run | `1715 passed, 8 warnings in 66.46s` | no case failed; not read further |
| 9, his yes to an older question (`e02-older-standing`, `e03-receipt-yes`) | `src/lem/app/criteria/answer_yes.py:60` and `:79` | not run | `1715 passed, 8 warnings in 55.62s` and `in 57.38s` | no case failed; not read further |
| 5, the confirmed box of a change ask (`e21-x004-default`) | `src/lem/model/asks/change_ask.py`: `- [ ]` made `- [x]` | not run | `1715 passed, 8 warnings in 50.48s` | no case failed; not read further |
| 9, a dismissed page read as yes (`h11-dismissed-is-yes`) | `src/lem/app/asks/criteria_read.py` | not run | `1715 passed, 8 warnings in 57.93s` | a second guard holds; the break of that guard (`h12`) fails the kept row `a-dismissed-page` |

The fix of review 2's findings ran these parts again at the branch's tip, where tests that `main`
gained since 887ac9dae run too ("The breaks of decision 20"). The wrapper's exit is caught there.
`b32-pr-who`, `d27-github-standing`, `e02-older-standing`,
`e03-receipt-yes`, `e21-x004-default` and `h11-dismissed-is-yes` still fail no test of the five
fast levels. `d28-holder-alive`, a dead holder of the merge lock read as alive
(`src/lem/app/landing/merge_mutex.py` `holder_of`), left this list: it fails
`unit/landing/test_merge_lock.py::test_merge_lock_a_holder_whose_process_died_reads_as_none`,
which came back in b799b9e24 ("The breaks of review 9 and the owner's repair at round 11"). `t4-v-same` fails `hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read`
at d4d437c24 before the rebases, a case that `main` gained (`1 failed, 1618 passed, 8 warnings in 43.54s`, and the
same in a second run). `t4-fence-notask`, `t4-thread-camel`, `t3-s15-follow-link`,
`t3-s25-inside-always`, `t3-w04-branch-unrecorded`, `t3-u06-state-goes` and
`t3-se06-board-second-open` still fail no test of the five fast levels, at d4d437c24 before the rebases or at
a969e85d9.

## The breaks of review 1

Review 1 named fourteen cuts whose removed case alone failed on a break of its own. Each case came
back (9bd5fa096), and
each break ran again from a probe at 9bd5fa096 before the rebases, by the line of "How each break ran", with absolute
paths. The file and line of each break are those of a969e85d9. To spare runs, the breaks ran in four batches, each break of a
batch in a place of its own; a batch's failures are exactly the cases named for its breaks. The
clean run first: `1478 passed, 8 warnings in 36.28s`.

| Batch | Break | Failed |
|---|---|---|
| a | `src/lem/store/tasks.py:133` `update_held`: `after != status` made `after not in ENDED` | the six rows of `unit/store/test_ended_write.py` between ended statuses |
| a | `src/lem/model/landing/checks_red.py:28`: `NOT_STARTED` without 126 | `unit/landing/green/test_proof.py::test_proof[c016-cannot-start-on-the-base-126]` |
| a | `src/lem/app/landing/pr_criteria.py:79` `proved`: without `run.green_on_tip` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip]` |
| a | `src/lem/hooks/test_runs.py` `test_start`: `return part[0][0]` | `hooks/test_load_fence.py::test_the_fence_offers_the_line_with_its_prefix_before_each_test_run[assignment]` |
| a | `src/lem/hooks/team_file.py` `committed`: `return named, *first` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source` |
| a | `src/lem/cli/uninstall/found.py:83` `unchanged`: the roots alone | `unit/cli/test_uninstall_guards.py::test_a_task_opened_before_the_answer_refuses_the_run` |
| a | `src/lem/model/landing/taker.py:93` `cleans`: without `task.ticket is None` | `unit/board/duties/test_server_contract.py::test_duties[C197-ticket]` |
| a | `src/lem/app/asks/show.py:96` `sent_now`: `for ask in ():` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-ask]` |
| a | `src/lem/model/decisions/book.py:27`: `ENDED` without `answered` | `unit/task/test_moves.py::test_moves[X021]` |
| a | `src/lem/adapters/agterm_sessions.py:93` `close`: `node.active is None` | `unit/sessions/test_sessions.py::test_sessions[C184-adapter]` |
| a | `src/lem/board/door.py:64` `login_refusal`: without `len(logins) > 1` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-two-logins]` |
| a | `src/lem/board/shield.py:48` `host_refusal`: without the check of its own names | `...test_door_lets_in_only_the_request_its_listener_reads[host-foreign]` |
| a | `src/lem/app/asks/criteria_read.py:80` `of_inbox`: `return pick, tuple(noted), False` | `unit/asks/test_questions.py::test_a_note_in_one_reply_is_not_dropped_by_a_yes_sent_in_a_later_one` |
| a | `src/lem/app/landing/checks_red_run.py:350` `Run.outcomes`: `tuple(reversed(red.codes))` | none of the fast levels; with `journeys/landing/test_proof_run.py` and `test_fast_track.py`, only `test_the_proof_run_maps_each_exit_lays_only_the_named_files_and_removes_its_worktrees` (`1 failed, 2 passed in 15.26s`) |
| b | `src/lem/cli/uninstall/repos.py:115` `cleaned`: `if True:` for `if remove:` | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[no removal]` |
| b | `src/lem/model/landing/taker.py:93` `cleans`: without `not task.part_of` | `unit/board/duties/test_server_contract.py::test_duties[C197-part]` |
| b | `src/lem/hooks/wrapper_words.py` `past_one`: no `env` | `...[env]` of the fence's offer |
| b | `src/lem/board/shield.py:48`: `len(seen) > 1` for `len(seen) != 1` | `...[host-missing]` |
| b | `src/lem/app/sessions/guard_steps.py:29` `stepped`: the refusal and the act out of the lock | `unit/board/duties/test_guard_newest.py::test_the_steps_look_and_its_act_come_between_the_take_of_the_lock_and_its_release` |
| c | `src/lem/cli/uninstall/repos.py:117` `cleaned`: without `not repo.open` | none, the row `open` too, so that row went again |
| c | `src/lem/hooks/wrapper_words.py` `past_one`: no `time` | `...[time]` of the fence's offer |
| c | `src/lem/board/shield.py:48`: `not seen` for `len(seen) != 1` | `...[host-repeated]` |
| d | `src/lem/cli/uninstall/repos.py:117` `cleaned`: without the count of failed steps | none, the row `refused` too, so that row went again |
| d | `src/lem/hooks/wrapper_words.py` `past_timeout`'s branch: no `timeout` | `...[timeout]` of the fence's offer |
| d | `src/lem/hooks/test_runs.py` `offered`: only the first start | `...[two-runs]` of the fence's offer |

The last lines: batch a `18 failed, 1460 passed, 8 warnings in 36.10s`, batch b `5 failed, 1473
passed, 8 warnings in 37.44s`, batch c `2 failed, 1476 passed, 8 warnings in 36.15s`, batch d `2
failed, 1476 passed, 8 warnings in 35.46s`. The row `after-pipe` of the fence's offer came back by
the read alone, with no run: no other test lays a pipe before a test run.

## The breaks of the reads

Each read of tasks 2, 3 and 4 broke the parts of its record's lines on ce20d57fb before the rebases, with every test
of the suite there, before any cut: 381 breaks, of which 367 failed a case other than the one that
also fails on clean runs. For each, a case that failed on it that the branch still collects (a
row by its id, or its function where the read left one row of it), so that each part still has a
catcher after the cut. The rows the read changed were run again on the branch (the `re-` rows
above). Their results are in the task's folder, `read2/results/`, `read3/results/` and
`read4/results/`, and the logs beside them.

| Break | File | A catcher the branch still collects | Failed on ce20d57fb | Last line there |
|---|---|---|---:|---|
| `a01-hold-tip` | `src/lem/model/landing/checks.py` | `histories/test_run_counts.py::test_a_green_run_whose_base_moved_with_a_conflict_runs_again_on_the_new_base` | 5 | `5 failed, 1710 passed, 4 warnings in 66.46s (0:01:06)` |
| `a02-hold-strict` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_checks_hold[c009-moved-base-conflicting-start]` | 1 | `1 failed, 1714 passed, 4 warnings in 68.73s (0:01:08)` |
| `a03-hold-inputs` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_checks_hold[c009-other-commands]` | 3 | `3 failed, 1712 passed, 4 warnings in 72.93s (0:01:12)` |
| `a04-hold-outcome` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip]` | 5 | `5 failed, 1710 passed, 4 warnings in 69.99s (0:01:09)` |
| `a05-hold-digest` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | 2 | `2 failed, 1713 passed, 4 warnings in 66.20s (0:01:06)` |
| `a06-moved-all` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-approved-again]` | 4 | `4 failed, 1711 passed, 4 warnings in 68.64s (0:01:08)` |
| `a07-moved-approvals` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-approved-again]` | 1 | `1 failed, 1714 passed, 4 warnings in 72.56s (0:01:12)` |
| `a08-moved-criteria` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-criterion-changed]` | 1 | `1 failed, 1714 passed, 4 warnings in 67.47s (0:01:07)` |
| `a09-cantake-inputs` | `src/lem/app/landing/checks_plan.py` | `unit/landing/green/test_checks.py::test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria[c018-other-setup]` | 2 | `2 failed, 1713 passed, 4 warnings in 77.42s (0:01:17)` |
| `a10-cantake-digest` | `src/lem/app/landing/checks_plan.py` | `unit/landing/green/test_checks.py::test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria[c018-other-digest]` | 1 | `1 failed, 1714 passed, 4 warnings in 71.15s (0:01:11)` |
| `a11-reread` | `src/lem/app/landing/checks_verdict.py` | `unit/landing/green/test_checks.py::test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take` | 1 | `1 failed, 1714 passed, 4 warnings in 69.50s (0:01:09)` |
| `a12-passed-all` | `src/lem/app/landing/checks_run.py` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-exit-2]` | 2 | `2 failed, 1713 passed, 4 warnings in 72.93s (0:01:12)` |
| `a13-killed-passes` | `src/lem/app/landing/checks_run.py` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-killed]` | 1 | `1 failed, 1714 passed, 4 warnings in 70.55s (0:01:10)` |
| `a14-step-allowed` | `src/lem/app/landing/step.py` | `unit/landing/green/test_checks.py::test_a_proposal_while_the_checks_are_due_is_refused_and_makes_no_act` | 1 | `1 failed, 1714 passed, 4 warnings in 67.93s (0:01:07)` |
| `a15-plan-against` | `src/lem/model/criteria/plan.py` | `unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion` | 9 | `9 failed, 1706 passed, 4 warnings in 67.67s (0:01:07)` |
| `a16-plan-size` | `src/lem/model/criteria/plan.py` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | 2 | `2 failed, 1713 passed, 4 warnings in 67.90s (0:01:07)` |
| `a17-plan-order` | `src/lem/model/criteria/plan.py` | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-other-order]` | 1 | `1 failed, 1714 passed, 4 warnings in 66.90s (0:01:06)` |
| `a18-plan-added` | `src/lem/model/criteria/plan.py` | `unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion` | 2 | `2 failed, 1713 passed, 4 warnings in 68.04s (0:01:08)` |
| `a19-plan-dropped` | `src/lem/model/criteria/plan.py` | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-dropped]` | 1 | `1 failed, 1714 passed, 4 warnings in 65.00s (0:01:05)` |
| `a20-plan-reworded` | `src/lem/model/criteria/plan.py` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | 5 | `5 failed, 1710 passed, 4 warnings in 66.73s (0:01:06)` |
| `a21-moved-digest` | `src/lem/model/landing/checks.py` | `unit/landing/green/test_checks.py::test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take` | 2 | `2 failed, 1713 passed, 8 warnings in 45.09s` |
| `a22-exit-passes` | `src/lem/app/landing/checks_run.py` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-exit-2]` | 1 | `1 failed, 1714 passed, 8 warnings in 46.52s` |
| `b01-red-green` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip]` | 8 | `8 failed, 1707 passed, 8 warnings in 56.48s` |
| `b02-red-passes-base` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]` | 6 | `6 failed, 1709 passed, 8 warnings in 55.41s` |
| `b03-red-notstarted` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c016-cannot-start-on-the-base-126]` | 3 | `3 failed, 1712 passed, 8 warnings in 46.07s` |
| `b04-red-overlaid` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]` | 1 | `1 failed, 1714 passed, 8 warnings in 40.21s` |
| `b05-pre-untested` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c017-a-criterion-with-no-test-and-no-reason]` | 1 | `1 failed, 1714 passed, 8 warnings in 41.93s` |
| `b06-pre-dirty` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c017-an-uncommitted-change]` | 1 | `1 failed, 1714 passed, 8 warnings in 43.67s` |
| `b07-pre-tip` | `src/lem/model/landing/checks_red.py` | `unit/landing/green/test_proof.py::test_proof[c017-the-base-is-the-tip]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.17s` |
| `b08-ontip-shown` | `src/lem/app/landing/checks_judge.py` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]` | 3 | `3 failed, 1712 passed, 8 warnings in 42.39s` |
| `b09-gp-criterion` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]` | 3 | `3 failed, 1712 passed, 8 warnings in 39.81s` |
| `b10-gp-files` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-test-file]` | 1 | `1 failed, 1714 passed, 8 warnings in 43.31s` |
| `b11-gp-onbase` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-base-exit]` | 1 | `1 failed, 1714 passed, 8 warnings in 42.26s` |
| `b12-gp-kept` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-no-kept-branch-output]` | 1 | `1 failed, 1714 passed, 8 warnings in 43.29s` |
| `b13-gp-shows` | `src/lem/model/landing/green_proof.py` | `unit/landing/test_later_run_read.py::test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it` | 3 | `3 failed, 1712 passed, 8 warnings in 50.44s` |
| `b14-gp-duplicate` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c020-a-duplicate-verdict]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.96s` |
| `b15-gp-missing` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]` | 3 | `3 failed, 1712 passed, 8 warnings in 48.10s` |
| `b16-gp-unknown` | `src/lem/model/landing/green_proof.py` | `unit/landing/green/test_proof.py::test_proof_verdict[c020-a-verdict-on-evidence-not-there]` | 1 | `1 failed, 1714 passed, 8 warnings in 61.51s (0:01:01)` |
| `b17-form-nolist` | `src/lem/model/landing/review_form.py` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-no-list]` | 1 | `1 failed, 1714 passed, 8 warnings in 56.90s` |
| `b18-form-bare` | `src/lem/model/landing/review_form.py` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-held-with-no-reason]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.05s` |
| `b19-form-count` | `src/lem/model/landing/review_form.py` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-fewer-must-fix-than-not-held]` | 3 | `3 failed, 1712 passed, 8 warnings in 54.38s` |
| `b20-form-count-names` | `src/lem/model/landing/review_form.py` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-one-must-fix-for-two-not-held]` | 2 | `3 failed, 1712 passed, 8 warnings in 56.59s` |
| `b21-floor` | `src/lem/model/landing/review_form.py` | `unit/landing/test_review.py::test_a_review_is_refused_under_its_floor_without_a_careful_call_or_careful_and_not_full` | 3 | `3 failed, 1712 passed, 8 warnings in 56.95s` |
| `b22-carried-tree` | `src/lem/model/landing/rebased.py` | `unit/landing/test_carry.py::test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree` | 2 | `2 failed, 1713 passed, 8 warnings in 57.15s` |
| `b23-unshown` | `src/lem/model/landing/base.py` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-tip-before-not-shown]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.27s` |
| `b24-carry-target` | `src/lem/model/landing/carry.py` | `model/test_carry.py::test_a_review_covers_its_own_tip_or_the_tip_a_shown_rebase_made_of_it` | 5 | `5 failed, 1710 passed, 8 warnings in 46.87s` |
| `b25-carry-reviewed` | `src/lem/model/landing/carry.py` | `unit/landing/test_carry.py::test_base_records_the_review_it_proved_in_the_same_second` | 2 | `2 failed, 1713 passed, 8 warnings in 48.06s` |
| `b26-covers-tip` | `src/lem/model/landing/review_cover.py` | `contract/test_review_trim.py::test_the_review_covers_the_commit_that_only_deletes_the_test_it_named` | 23 | `23 failed, 1692 passed, 8 warnings in 47.22s` |
| `b27-green-one` | `src/lem/model/landing/propose.py` | `model/test_green.py::test_a_proposal_is_green_exactly_when_green_gives_no_reason` | 3 | `3 failed, 1712 passed, 8 warnings in 47.72s` |
| `b29-pr-verdict` | `src/lem/app/landing/pr_head.py` | `unit/landing/green/test_review.py::test_the_pull_request_s_text_says_what_its_record_says[c014-fast-not-green]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.71s` |
| `b30-pr-proved` | `src/lem/app/landing/pr_criteria.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-passes-on-the-base]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.26s` |
| `b31-pr-proved-digest` | `src/lem/app/landing/pr_criteria.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | 1 | `2 failed, 1713 passed, 8 warnings in 54.11s` |
| `c01-auth-feature` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[a feature]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.51s` |
| `c02-auth-reviews` | `src/lem/model/landing/merge.py` | `model/test_approval.py::test_with_his_word_that_he_reviews_it_no_reader_gives_the_merge_to_the_agent` | 5 | `5 failed, 1710 passed, 8 warnings in 55.35s` |
| `c03-auth-notgreen` | `src/lem/model/landing/merge.py` | `model/test_green.py::test_the_merge_reads_again_green_s_own_reasons_and_the_proposal_s_fast_lines` | 2 | `2 failed, 1713 passed, 8 warnings in 58.76s` |
| `c04-auth-moved` | `src/lem/model/landing/merge.py` | `model/test_merge.py::test_approval_of_changed_criteria_refuses_an_otherwise_valid_agent_merge` | 3 | `3 failed, 1712 passed, 8 warnings in 57.32s` |
| `c05-auth-nocall` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[no careful call]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.70s` |
| `c06-auth-land` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_approval.py::test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent[land owner]` | 6 | `6 failed, 1709 passed, 8 warnings in 43.76s` |
| `c07-auth-called` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[an earlier call to him]` | 1 | `1 failed, 1714 passed, 8 warnings in 41.83s` |
| `c08-auth-calls` | `src/lem/model/landing/merge.py` | `model/test_merge.py::test_a_merge_goes_only_with_the_merger_s_authority_or_the_owner_s_word` | 2 | `2 failed, 1713 passed, 8 warnings in 45.98s` |
| `c09-auth-gap` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[a gap]` | 1 | `1 failed, 1714 passed, 8 warnings in 42.40s` |
| `c10-decide-front` | `src/lem/model/landing/merge.py` | `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due` | 3 | `3 failed, 1712 passed, 8 warnings in 44.95s` |
| `c11-decide-target` | `src/lem/model/landing/merge.py` | `unit/landing/test_merge_authority.py::test_a_features_merge_waits_while_a_pull_request_goes_into_its_branch[merger]` | 2 | `2 failed, 1713 passed, 8 warnings in 41.10s` |
| `c12-samepull-number` | `src/lem/model/landing/destination.py` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[another number at the same URL]` | 1 | `1 failed, 1714 passed, 8 warnings in 41.56s` |
| `c13-forge-head` | `src/lem/model/landing/merge_evidence.py` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | 2 | `2 failed, 1713 passed, 8 warnings in 40.14s` |
| `c14-covered` | `src/lem/model/landing/merge_evidence.py` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[red checks]` | 2 | `2 failed, 1713 passed, 8 warnings in 43.64s` |
| `c15-base-guard` | `src/lem/model/landing/merge_evidence.py` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | 2 | `2 failed, 1713 passed, 8 warnings in 51.05s` |
| `c16-base-approved` | `src/lem/model/landing/merge_evidence.py` | `histories/test_owner_merge.py::test_a_new_round_whose_rebase_showed_no_carry_ends_his_merge` | 5 | `5 failed, 1710 passed, 8 warnings in 47.34s` |
| `c17-recheck-moved` | `src/lem/model/landing/merge_recheck.py` | `histories/test_owner_merge.py::test_a_new_round_whose_rebase_showed_no_carry_ends_his_merge` | 5 | `5 failed, 1710 passed, 8 warnings in 55.61s` |
| `c18-waits-red` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[a red recheck of his approval of red checks]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.46s` |
| `c19-waits-repair` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[the red recheck's refusal, its fix passed]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.10s` |
| `c20-front-order` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a recheck holds the front before an older approval]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.08s` |
| `c21-front-oldest` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[the oldest approval comes next]` | 1 | `1 failed, 1714 passed, 8 warnings in 47.99s` |
| `c22-front-stopped` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a stopped recheck gives the front up]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.52s` |
| `c23-resumes-front` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run` | 1 | `1 failed, 1714 passed, 8 warnings in 45.58s` |
| `c24-held-refused` | `src/lem/model/landing/merge_approval_keys.py` | `unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it[GitHub's refusal of the tip]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.53s` |
| `c25-held-lembase` | `src/lem/model/landing/merge_approval_keys.py` | `histories/test_owner_merge.py::test_his_merge_ends_when_the_reasons_it_is_not_green_change` | 3 | `3 failed, 1712 passed, 8 warnings in 43.38s` |
| `c26-against-new` | `src/lem/model/landing/merge_approval_keys.py` | `model/test_approval.py::test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it` | 3 | `3 failed, 1712 passed, 8 warnings in 44.72s` |
| `c27-against-subset` | `src/lem/model/landing/merge_approval_keys.py` | `unit/landing/test_stop_list.py::test_a_decision_after_his_answer_is_not_one_he_approved` | 9 | `9 failed, 1706 passed, 8 warnings in 42.65s` |
| `c28-against-criteria` | `src/lem/model/landing/merge_approval_keys.py` | `model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons` | 1 | `1 failed, 1714 passed, 8 warnings in 47.22s` |
| `d01-inv-base` | `src/lem/model/landing/invariants.py` | `model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes` | 5 | `5 failed, 1710 passed, 8 warnings in 45.95s` |
| `d02-inv-protected` | `src/lem/model/landing/invariants.py` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]` | 13 | `13 failed, 1702 passed, 8 warnings in 46.94s` |
| `d04-gate-protected` | `src/lem/model/landing/propose_gates.py` | `unit/landing/test_git_acts.py::test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing[base]` | 2 | `2 failed, 1713 passed, 8 warnings in 53.19s` |
| `d05-adopted` | `src/lem/model/landing/propose.py` | `unit/landing/test_stop_merge.py::test_a_pull_request_somebody_else_opened_on_the_branch_is_refused_before_any_write` | 3 | `3 failed, 1712 passed, 8 warnings in 55.58s` |
| `d06-checked-tip` | `src/lem/app/landing/propose_push.py` | `unit/landing/test_stop_merge.py::test_a_branch_that_lost_the_item_commit_is_neither_pushed_nor_approved` | 2 | `2 failed, 1713 passed, 8 warnings in 53.07s` |
| `d07-clean-runs` | `src/lem/model/landing/clean.py` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[merging]` | 3 | `3 failed, 1712 passed, 8 warnings in 51.71s` |
| `d08-clean-onbranch` | `src/lem/model/landing/clean.py` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[detached]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.65s` |
| `d09-clean-kept` | `src/lem/model/landing/clean.py` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[elsewhere]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.61s` |
| `d10-clean-ended-branch` | `src/lem/model/landing/clean.py` | `histories/test_endings.py::test_a_request_closed_on_the_forge_drops_the_task_and_its_cleanup_keeps_his_commits` | 5 | `5 failed, 1710 passed, 8 warnings in 53.42s` |
| `d11-clean-landed` | `src/lem/model/landing/clean.py` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[work-past-the-merge]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.71s` |
| `d12-follow-main` | `src/lem/app/landing/merge_world.py` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | 2 | `2 failed, 1713 passed, 8 warnings in 51.95s` |
| `d13-follow-linked` | `src/lem/app/landing/merge_world.py` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | 1 | `1 failed, 1714 passed, 8 warnings in 54.83s` |
| `d14-same-of` | `src/lem/model/landing/filing_flags.py` | `unit/landing/test_filing_names.py::test_same_takes_only_an_item_the_shelf_holds[../x.md]` | 3 | `3 failed, 1712 passed, 8 warnings in 57.61s` |
| `d15-names-slash` | `src/lem/model/landing/item_names.py` | `contract/test_stop_merge_push.py::test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words` | 9 | `9 failed, 1706 passed, 8 warnings in 54.12s` |
| `d16-inside` | `src/lem/app/landing/filing_commits.py` | `unit/landing/test_filing_names.py::test_a_backlog_folder_that_leads_out_of_the_worktree_gets_no_item` | 1 | `1 failed, 1714 passed, 8 warnings in 53.13s` |
| `d17-outcome-rc` | `src/lem/adapters/forge_gh_pulls.py` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[merged, and gh exits non-zero]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.77s` |
| `d18-outcome-taken` | `src/lem/adapters/forge_gh_pulls.py` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[taken, no merge commit yet]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.31s` |
| `d19-denied-unanswered` | `src/lem/adapters/forge_gh_pulls.py` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[no line of GitHub's own]` | 1 | `1 failed, 1714 passed, 8 warnings in 57.77s` |
| `d20-denied-head` | `src/lem/adapters/forge_gh_pulls.py` | `contract/test_forge_gh.py::TestForgeGh::test_a_merge_with_a_head_that_moved_is_refused_and_merges_nothing` | 2 | `2 failed, 1713 passed, 8 warnings in 48.56s` |
| `d21-gh-absent-empty` | `src/lem/adapters/forge_gh_shell.py` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[forge-absent]` | 1 | `1 failed, 1714 passed, 8 warnings in 47.03s` |
| `d22-git-timeout-empty` | `src/lem/adapters/git_cli_shell.py` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[git-absent]` | 2 | `2 failed, 1713 passed, 8 warnings in 48.98s` |
| `d23-word-named` | `src/lem/app/landing/merge_word.py` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his word for another moment]` | 1 | `1 failed, 1714 passed, 8 warnings in 46.38s` |
| `d24-word-tip` | `src/lem/app/landing/merge_word.py` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his word for another commit than the call's]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.97s` |
| `d25-word-owner` | `src/lem/app/landing/merge_word.py` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[the merge agent with the call's moment]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.72s` |
| `d26-unchecked` | `src/lem/app/landing/merge_word.py` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his word with --checked and no call on record]` | 1 | `1 failed, 1714 passed, 8 warnings in 47.02s` |
| `d28-holder-alive` | `src/lem/app/landing/merge_mutex.py` | `unit/landing/test_merge_lock.py::test_merge_lock_a_holder_whose_process_died_reads_as_none`, back in b799b9e24 | 1 | `1 failed, 1714 passed, 8 warnings in 79.78s (0:01:19)` |
| `d29-lock-noblock` | `src/lem/app/landing/merge_lock.py` | `unit/landing/test_merge_lock.py::test_merge_lock_admits_one_holder_and_the_waiter_waits_behind_it` | 1 | `1 failed, 1714 passed, 8 warnings in 78.25s (0:01:18)` |
| `d30-reconcile-target` | `src/lem/model/landing/reconcile.py` | `model/test_reconcile.py::test_an_intent_is_replaced_only_by_what_the_forge_shows` | 2 | `2 failed, 1713 passed, 8 warnings in 68.54s (0:01:08)` |
| `d31-accepted-due` | `src/lem/model/landing/reconcile.py` | `histories/test_merge_calls.py::test_a_merge_the_forge_took_and_holds_in_its_queue_is_followed_to_its_merge` | 3 | `3 failed, 1712 passed, 8 warnings in 62.60s (0:01:02)` |
| `d32-duty-accepted` | `src/lem/board/duties/merge.py` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a queue receipt]` | 2 | `2 failed, 1713 passed, 8 warnings in 55.89s` |
| `e01-shown` | `src/lem/app/criteria/stopped.py` | `unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed` | 3 | `3 failed, 1712 passed, 8 warnings in 50.87s` |
| `e04-grilling` | `src/lem/model/criteria/approve.py` | `unit/criteria/test_approve.py::test_criteria_approve[C095-open-grilling]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.76s` |
| `e05-said-no` | `src/lem/model/criteria/approvers.py` | `unit/criteria/test_approve.py::test_criteria_approve[C096-alone-after-his-no]` | 2 | `2 failed, 1713 passed, 8 warnings in 49.52s` |
| `e05b-said-no-night` | `src/lem/model/criteria/approvers.py` | `unit/criteria/test_approve.py::test_criteria_approve[C096-alone-after-his-no]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.58s` |
| `e06-first-contract` | `src/lem/model/criteria/approvers.py` | `unit/criteria/test_approve.py::test_criteria_approve[C097-lem-first-contract-only]` | 1 | `1 failed, 1714 passed, 8 warnings in 62.58s (0:01:02)` |
| `e07-lem-not-alone` | `src/lem/model/criteria/approvers.py` | `unit/criteria/test_approve.py::test_criteria_approve[C097-lem-of-their-request]` | 1 | `2 failed, 1713 passed, 8 warnings in 77.89s (0:01:17)` |
| `e08-by-alone-day` | `src/lem/model/criteria/approvers.py` | `unit/owner/test_autonomous_asks.py::test_a_task_with_him_refuses_alone_and_names_why_and_the_fix` | 2 | `2 failed, 1713 passed, 8 warnings in 70.94s (0:01:10)` |
| `e10-clear-digest` | `src/lem/model/criteria/clear.py` | `unit/criteria/test_approve.py::test_criteria_approve[C098-read-of-an-older-digest]` | 1 | `1 failed, 1714 passed, 8 warnings in 68.18s (0:01:08)` |
| `e11-clear-doubt` | `src/lem/model/criteria/clear.py` | `unit/criteria/test_approve.py::test_criteria_approve[C098-clear-read-then-split-read]` | 3 | `3 failed, 1712 passed, 8 warnings in 62.96s (0:01:02)` |
| `e13-approval-number` | `src/lem/model/criteria/approve.py` | `unit/criteria/test_change.py::test_criteria_change[C101-after-a-second-approval]` | 2 | `2 failed, 1713 passed, 8 warnings in 64.85s (0:01:04)` |
| `e16-applied-was` | `src/lem/model/decisions/applied.py` | `unit/criteria/test_change.py::test_criteria_change[C101-old-words-that-are-not-the-criterion]` | 1 | `1 failed, 1714 passed, 8 warnings in 62.30s (0:01:02)` |
| `e17-known` | `src/lem/model/decisions/criterion.py` | `unit/criteria/test_change.py::test_criteria_change[C101-added-by-no-decision-on-record]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.76s` |
| `e18-change-approved` | `src/lem/model/criteria/change.py` | `unit/criteria/test_change.py::test_criteria_change[C101-his-change-after-the-approval]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.64s` |
| `e19-changes-newest` | `src/lem/model/decisions/changes.py` | `unit/criteria/test_change.py::test_criteria_change[C101-after-a-second-approval]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.62s` |
| `e20-change-back` | `src/lem/model/asks/change_back.py` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c024-change-back]` | 2 | `2 failed, 1713 passed, 8 warnings in 55.81s` |
| `e22-x004-was` | `src/lem/model/asks/change_ask.py` | `unit/asks/test_change_ask.py::test_a_change_of_his_help_and_its_one_yes_or_no_are_one_write` | 1 | `1 failed, 1714 passed, 8 warnings in 48.53s` |
| `e23a-mark-load` | `src/lem/model/criteria/contract.py` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-load-moves-it]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.55s` |
| `e23b-mark-size` | `src/lem/model/criteria/contract.py` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-size-moves-it]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.89s` |
| `e23c-mark-texts` | `src/lem/model/criteria/contract.py` | `model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons` | 4 | `4 failed, 1711 passed, 8 warnings in 53.95s` |
| `e24-reader-order` | `src/lem/model/criteria/draft.py` | `unit/criteria/test_contract.py::test_the_criteria_reader[numbers-out-of-order-are-refused]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.52s` |
| `e25-rewrite-approved` | `src/lem/model/criteria/rewrite_taken.py` | `unit/criteria/test_rewrite.py::test_a_rewrite_after_an_approval_is_refused` | 1 | `1 failed, 1714 passed, 8 warnings in 53.27s` |
| `e26-rewrite-case` | `src/lem/model/criteria/rewrite.py` | `unit/criteria/test_rewrite.py::test_a_rewrite_replaces_only_its_sentence_keeps_its_case_and_is_on_record` | 1 | `1 failed, 1714 passed, 8 warnings in 51.45s` |
| `e27-breaker-waits` | `src/lem/model/decisions/breaker.py` | `unit/criteria/test_decisions.py::test_breaker[C103-second-breaker-while-one-waits]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.13s` |
| `e28-ended` | `src/lem/model/decisions/book.py` | `unit/criteria/test_decisions.py::test_breaker[C103-breaker-on-a-dropped-task]` | 6 | `6 failed, 1709 passed, 8 warnings in 46.51s` |
| `e29-propose-breaker` | `src/lem/model/landing/propose_gates.py` | `unit/task/test_parked_record.py::test_criterion_8_no_line_of_a_breaker_offers_the_park` | 2 | `2 failed, 1713 passed, 8 warnings in 46.87s` |
| `e30-lead-breaker` | `src/lem/model/decisions/log.py` | `unit/criteria/test_decisions.py::test_breaker[C104-lead-decision-names-the-breaker]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.98s` |
| `e31-helpable` | `src/lem/model/decisions/log.py` | `unit/criteria/test_decisions.py::test_breaker[C104-second-help-on-one-breaker]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.31s` |
| `e33-personas-one` | `src/lem/model/decisions/ladder.py` | `unit/criteria/test_persona_votes.py::test_one_persona_in_one_family_typed_three_ways_is_one_vote` | 2 | `2 failed, 1713 passed, 8 warnings in 55.54s` |
| `e34-personas-split` | `src/lem/model/decisions/ladder.py` | `unit/criteria/test_decisions.py::test_ladder[C106-a-split]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.03s` |
| `e35-experts-split` | `src/lem/model/decisions/experts.py` | `unit/criteria/test_decisions.py::test_ladder[C107-experts-split]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.66s` |
| `e36-experts-chose` | `src/lem/model/decisions/experts.py` | `unit/criteria/test_decisions.py::test_ladder[C107-chose-not-the-one-pick]` | 2 | `2 failed, 1713 passed, 8 warnings in 45.96s` |
| `e37-brief-twice` | `src/lem/model/decisions/experts.py` | `unit/criteria/test_decisions.py::test_ladder[C108-brief-used-twice]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.46s` |
| `e39-stale` | `src/lem/store/tasks.py` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay` | 3 | `3 failed, 1712 passed, 8 warnings in 59.88s` |
| `e40-effect-due-said` | `src/lem/app/criteria/answer_asks.py` | `unit/owner/test_criteria_note.py::test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due` | 3 | `3 failed, 1712 passed, 8 warnings in 56.38s` |
| `e41-effect-due-cleared` | `src/lem/app/asks/due.py` | `unit/owner/test_criteria_note.py::test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due` | 3 | `3 failed, 1712 passed, 8 warnings in 55.65s` |
| `f01-place-talk-inbox` | `src/lem/model/asks/place.py` | `unit/asks/test_explainer_asks.py::test_criterion_3_a_change_of_a_charted_criterion_needs_its_explainer` | 6 | `6 failed, 1709 passed, 8 warnings in 53.44s` |
| `f02-place-all-session` | `src/lem/model/asks/place.py` | `unit/asks/test_explainer_asks.py::test_criterion_1_a_question_page_with_no_explainer_goes_to_the_owner[inbox]` | 22 | `22 failed, 1693 passed, 8 warnings in 70.91s (0:01:10)` |
| `f03-sendable` | `src/lem/model/asks/place.py` | `unit/asks/test_questions.py::test_questions[C171-session-never-sent]` | 1 | `1 failed, 1714 passed, 8 warnings in 65.81s (0:01:05)` |
| `f10-ask-wake-twice` | `src/lem/app/asks/woken.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-ask]` | 1 | `1 failed, 1714 passed, 8 warnings in 60.85s (0:01:00)` |
| `f11-entry-wake-twice` | `src/lem/addons/inbox/replies.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-entry]` | 1 | `1 failed, 1714 passed, 8 warnings in 63.08s (0:01:03)` |
| `f12-entry-asking` | `src/lem/addons/inbox/replies.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-entry-asking-session]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.46s` |
| `f13-first-answer` | `src/lem/model/asks/answering.py` | `unit/asks/test_explainer_asks.py::test_criterion_5_his_explain_this_in_the_inbox_records_no_answer_and_asks_for_the_page` | 3 | `3 failed, 1712 passed, 8 warnings in 51.95s` |
| `f14-withdraw-all` | `src/lem/model/asks/owed.py` | `unit/asks/test_answer_ends_the_page.py::test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last` | 6 | `6 failed, 1709 passed, 8 warnings in 60.95s (0:01:00)` |
| `f15-note-yes` | `src/lem/model/asks/criteria_rule.py` | `unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed` | 6 | `6 failed, 1709 passed, 8 warnings in 65.78s (0:01:05)` |
| `f18-q-by-number` | `src/lem/model/asks/page_read.py` | `unit/asks/test_questions.py::test_a_page_opened_again_maps_q1_to_its_one_open_question[its-own-prompt]` | 1 | `1 failed, 1714 passed, 8 warnings in 59.72s` |
| `f19-q-prompt` | `src/lem/model/asks/page_read.py` | `unit/asks/test_questions.py::test_a_page_opened_again_maps_q1_to_its_one_open_question[another-questions-prompt]` | 2 | `2 failed, 1713 passed, 8 warnings in 64.95s (0:01:04)` |
| `f20-stays-inbox` | `src/lem/app/sessions/waking.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C175-inbox]` | 1 | `1 failed, 1714 passed, 8 warnings in 55.54s` |
| `f21-ask-key` | `src/lem/app/asks/send.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-ask]` | 2 | `2 failed, 1713 passed, 8 warnings in 60.90s (0:01:00)` |
| `f22-entry-unsaved` | `src/lem/addons/inbox/delivery.py` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-entry]` | 1 | `1 failed, 1714 passed, 8 warnings in 64.54s (0:01:04)` |
| `g01-pr-taken-for` | `src/lem/app/landing/pr_decisions.py` | `unit/landing/green/test_review.py::test_the_pull_request_s_text_says_what_its_record_says[c014-fast-not-green]` | 5 | `5 failed, 1710 passed, 8 warnings in 59.66s` |
| `g03-silent-bar-listed` | `src/lem/model/landing/review.py` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-silent-empty-list]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.73s` |
| `g04-gh-timeout-empty` | `src/lem/adapters/forge_gh_shell.py` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[forge-sleeps]` | 1 | `1 failed, 1714 passed, 8 warnings in 50.79s` |
| `g05-x013-missing-exit-red` | `src/lem/app/landing/checks_judge.py` | `unit/landing/green/test_proof.py::test_proof[x013-no-exit-on-the-base]` | 1 | `2 failed, 1713 passed, 8 warnings in 68.63s (0:01:08)` |
| `g06-proved-no-run` | `src/lem/app/landing/pr_criteria.py` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-no-run-of-the-criteria]` | 1 | `1 failed, 1714 passed, 8 warnings in 63.69s (0:01:03)` |
| `g07-settings-not-careful` | `src/lem/model/landing/careful.py` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c008-settings-fast]` | 10 | `10 failed, 1705 passed, 8 warnings in 65.54s (0:01:05)` |
| `g08-github-refused-retried` | `src/lem/model/landing/merge_asked.py` | `histories/test_merge_calls.py::test_a_merge_github_refused_is_kept_for_its_tip_and_only_the_owner_s_word_merges` | 1 | `1 failed, 1714 passed, 8 warnings in 46.10s` |
| `g09-intent-any-word` | `src/lem/app/landing/merge_word.py` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his word for another commit than the call's]` | 4 | `4 failed, 1711 passed, 8 warnings in 46.38s` |
| `g10-protected-base-merges` | `src/lem/model/landing/invariants.py` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | 3 | `3 failed, 1712 passed, 8 warnings in 53.67s` |
| `g11-his-merge-gets-a-read` | `src/lem/model/landing/phases.py` | `unit/landing/test_merge_approval.py::test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent[his review word]` | 2 | `2 failed, 1713 passed, 8 warnings in 58.23s` |
| `g12-run-after-stop-ignored` | `src/lem/model/landing/merge_front.py` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a run begun after the stop holds it again]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.08s` |
| `h01-yes-older-standing` | `src/lem/model/criteria/answered.py` | `unit/criteria/test_approve.py::test_criteria_approve[C094-yes-to-an-older-question]` | 1 | `1 failed, 1714 passed, 8 warnings in 63.20s (0:01:03)` |
| `h02-yes-twice-no-approval` | `src/lem/app/criteria/answer_yes.py` | `unit/criteria/test_approve.py::test_criteria_approve[C094-the-same-yes-twice]` | 1 | `1 failed, 1714 passed, 8 warnings in 56.59s` |
| `h03-no-read-clear` | `src/lem/model/criteria/clear.py` | `unit/criteria/test_approve.py::test_criteria_approve[C098-no-read]` | 1 | `1 failed, 1714 passed, 8 warnings in 64.08s (0:01:04)` |
| `h04-mark-no-texts` | `src/lem/model/criteria/contract.py` | `model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons` | 6 | `6 failed, 1709 passed, 8 warnings in 59.08s` |
| `h05-help-keeps-hold` | `src/lem/model/decisions/log.py` | `unit/owner/test_owner_word_decisions_proof.py::test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision` | 2 | `2 failed, 1713 passed, 8 warnings in 59.40s` |
| `h06-breaker-no-hold` | `src/lem/model/decisions/breaker.py` | `unit/owner/test_owner_word_decisions.py::test_criterion_7_his_decision_on_a_breaker_with_no_proof_ends_no_stop` | 3 | `3 failed, 1712 passed, 8 warnings in 65.09s (0:01:05)` |
| `h07-change-unapproved` | `src/lem/model/decisions/criterion.py` | `unit/criteria/test_change.py::test_criteria_change[C101-before-any-approval]` | 1 | `1 failed, 1714 passed, 8 warnings in 55.81s` |
| `h08-no-fence` | `src/lem/model/criteria/fences.py` | `unit/asks/test_explainer_asks.py::test_criterion_3_a_change_of_a_charted_criterion_needs_its_explainer` | 3 | `1 failed, 1712 passed, 8 warnings, 2 errors in 62.08s (0:01:02)` |
| `h09-adapter-starts-stopped-inbox` | `src/lem/adapters/plannotator_inbox.py` | `unit/asks/test_questions.py::test_a_stopped_inbox_is_refused_before_any_call_that_could_start_it` | 1 | `1 failed, 1714 passed, 8 warnings in 51.01s` |
| `h10-put-to-stopped-inbox` | `src/lem/app/asks/inbox.py` | `unit/asks/test_questions.py::test_a_put_to_a_stopped_inbox_writes_nothing` | 1 | `1 failed, 1714 passed, 8 warnings in 57.27s` |
| `h12-dismissed-not-ended` | `src/lem/app/asks/took_page.py` | `unit/asks/test_questions.py::test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-dismissed-page]` | 1 | `1 failed, 1714 passed, 8 warnings in 76.23s (0:01:16)` |
| `t3-a01-waiting-link` | `src/lem/addons/corrections/worker.py` | `unit/addons/flow/test_corrections.py::test_a_link_in_the_waiting_folder_is_refused_and_its_target_kept` | 1 | `1 failed, 1714 passed, 8 warnings in 54.65s` |
| `t3-a02-request-more` | `src/lem/addons/corrections/question.py` | `unit/addons/flow/test_corrections.py::test_the_request_to_jev_is_the_agreed_body_and_nothing_more` | 1 | `1 failed, 1714 passed, 8 warnings in 49.96s` |
| `t3-a03-other-repo` | `src/lem/addons/corrections/worker.py` | `unit/addons/flow/test_corrections.py::test_the_worker_checks_the_origin_worktree_before_it_sends[False]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.09s` |
| `t3-b01-merge-held` | `src/lem/board/duties/merge.py` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a release two back]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.28s` |
| `t3-b02-merge-waits` | `src/lem/board/duties/merge.py` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a queue receipt]` | 2 | `2 failed, 1713 passed, 8 warnings in 49.50s` |
| `t3-b03-merge-running` | `src/lem/board/duties/merge.py` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[this server runs its merge]` | 1 | `1 failed, 1714 passed, 8 warnings in 50.10s` |
| `t3-b04-merge-his` | `src/lem/board/duties/merge.py` | `model/test_approval.py::test_with_his_word_that_he_reviews_it_no_reader_gives_the_merge_to_the_agent` | 3 | `4 failed, 1711 passed, 8 warnings in 85.81s (0:01:25)` |
| `t3-b05-merge-owner` | `src/lem/board/duties/merge.py` | `model/test_approval.py::test_the_merge_duty_the_line_and_the_owners_wait_follow_the_rule` | 3 | `4 failed, 1711 passed, 8 warnings in 70.93s (0:01:10)` |
| `t3-b06-clean-hold` | `src/lem/model/landing/taker.py` | `unit/board/duties/test_server_contract.py::test_duties[C197-hold]` | 1 | `1 failed, 1714 passed, 8 warnings in 74.12s (0:01:14)` |
| `t3-b07-clean-ticket` | `src/lem/model/landing/taker.py` | `unit/board/duties/test_server_contract.py::test_duties[C197-feature]` | 3 | `3 failed, 1712 passed, 8 warnings in 69.66s (0:01:09)` |
| `t3-b08-clean-step` | `src/lem/app/landing/clean_taken.py` | `unit/board/duties/test_server_contract.py::test_duties[C197-not-landed]` | 1 | `1 failed, 1714 passed, 8 warnings in 60.78s (0:01:00)` |
| `t3-b09-clean-two` | `src/lem/board/duties/clean.py` | `unit/board/duties/test_server_contract.py::test_duties[C197-one-at-a-time]` | 1 | `1 failed, 1714 passed, 8 warnings in 73.42s (0:01:13)` |
| `t3-b10-merge-twice` | `src/lem/board/duties/memory.py` | `unit/board/duties/test_server_contract.py::test_duties[C199]` | 1 | `1 failed, 1714 passed, 8 warnings in 55.46s` |
| `t3-b11-clean-twice` | `src/lem/board/duties/memory.py` | `unit/board/duties/test_server_contract.py::test_duties[C199]` | 1 | `1 failed, 1714 passed, 8 warnings in 59.13s` |
| `t3-b12-booked-twice` | `src/lem/board/duties/forge_book.py` | `unit/board/duties/test_server_contract.py::test_duties[C198]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.79s` |
| `t3-b13-funnel` | `src/lem/board/door.py` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-funnel]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.65s` |
| `t3-b14-login` | `src/lem/board/door.py` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-another-login]` | 2 | `2 failed, 1713 passed, 8 warnings in 68.75s (0:01:08)` |
| `t3-b15-act-origin` | `src/lem/board/listener.py` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[act-foreign-origin]` | 1 | `1 failed, 1714 passed, 8 warnings in 71.04s (0:01:11)` |
| `t3-b16-act-local` | `src/lem/board/listener.py` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[act-not-local]` | 1 | `1 failed, 1714 passed, 8 warnings in 66.92s (0:01:06)` |
| `t3-b17-post-route` | `src/lem/board/own_routes.py` | `unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[methods]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.21s` |
| `t3-b19-replaces` | `src/lem/board/install.py` | `unit/board/test_install_replaces.py::test_on_a_mac_with_a_switch_only_the_install_it_names_replaces_another[no switch: a higher release replaces]` | 2 | `2 failed, 1713 passed, 8 warnings in 67.91s (0:01:07)` |
| `t3-b21-session-vars` | `src/lem/board/opening.py` | `unit/board/test_server_start.py::test_the_start_drops_the_variables_of_the_session_that_started_it` | 1 | `1 failed, 1714 passed, 8 warnings in 70.26s (0:01:10)` |
| `t3-b22-form` | `src/lem/board/templates/page.html` | `unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[forms]` | 1 | `1 failed, 1714 passed, 8 warnings in 57.59s` |
| `t3-b23-clean-before-merge` | `src/lem/model/landing/phases.py` | `contract/test_stop_merge_push.py::test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words` | 82 | `82 failed, 1633 passed, 8 warnings in 57.21s` |
| `t3-b24-clean-after-end` | `src/lem/model/landing/phases.py` | `unit/board/duties/test_server_contract.py::test_duties[C197-ended]` | 1 | `1 failed, 1714 passed, 8 warnings in 62.08s (0:01:02)` |
| `t3-c01-returned-refusal-0` | `src/lem/cli/output.py` | `unit/cli/test_commands.py::test_cli[C203-returned-refusal]` | 1 | `3 failed, 1712 passed, 8 warnings in 56.04s` |
| `t3-c02-not-ok-0` | `src/lem/cli/output.py` | `unit/cli/test_commands.py::test_cli[C203-returned-not-ok]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.91s` |
| `t3-c03-raised-refusal-0` | `src/lem/cli/output.py` | `contract/test_team_settings_base.py::test_a_bad_value_of_origins_copy_is_fixed_by_a_commit_on_main` | 33 | `33 failed, 1682 passed, 8 warnings in 50.87s` |
| `t3-c04-fault-0` | `src/lem/cli/output.py` | `unit/cli/test_commands.py::test_cli[C203-returned-not-ok]` | 2 | `2 failed, 1713 passed, 8 warnings in 60.73s (0:01:00)` |
| `t3-e01-team-link` | `src/lem/settings/edit.py` | `unit/settings/test_set.py::test_a_local_file_linked_to_the_teams_file_is_refused_and_the_team_keeps_its_bytes` | 1 | `1 failed, 1714 passed, 8 warnings in 51.73s` |
| `t3-e02-link-unlinked` | `src/lem/settings/edit.py` | `unit/settings/test_settings_links.py::test_the_last_setting_taken_back_keeps_the_link_and_lems_line_in_the_target` | 2 | `2 failed, 1713 passed, 8 warnings in 48.30s` |
| `t3-e03-comments` | `src/lem/settings/edit.py` | `unit/settings/test_parked_tables.py::test_a_home_file_with_the_old_tables_loads_and_lem_does_not_change_it` | 11 | `13 failed, 1702 passed, 8 warnings in 56.68s` |
| `t3-e04-link-replaced` | `src/lem/kernel/files.py` | `unit/kernel/test_whole_write_links.py::test_a_chain_of_links_is_written_at_its_last_file_and_each_link_stays` | 14 | `14 failed, 1701 passed, 8 warnings in 55.83s` |
| `t3-f01-sync-dirty` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_refuses_a_worktree_with_changes_no_commit_holds` | 1 | `1 failed, 1714 passed, 8 warnings in 46.41s` |
| `t3-f02-sync-diverged` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-resolution]` | 2 | `2 failed, 1713 passed, 8 warnings in 48.24s` |
| `t3-f03-sync-resolution` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-resolution]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.72s` |
| `t3-f04-undone-none` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_with_no_merge_to_take_back_resets_nothing` | 1 | `1 failed, 1714 passed, 8 warnings in 64.19s (0:01:04)` |
| `t3-f05-split-pushes` | `src/lem/app/tasks/split_branch.py` | `unit/task/test_feature_git_acts.py::test_a_split_pushes_nothing_when_origin_has_the_features_branch` | 1 | `1 failed, 1714 passed, 8 warnings in 66.81s (0:01:06)` |
| `t3-f06-sync-holds-start` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-on-origin]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.53s` |
| `t3-f07-sync-keeps-own-merge` | `src/lem/app/tasks/sync_tip.py` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[own-merge]` | 1 | `1 failed, 1714 passed, 8 warnings in 50.56s` |
| `t3-g01-git-env` | `src/lem/adapters/git_cli_shell.py` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_COMMON_DIR-said]` | 8 | `8 failed, 1707 passed, 8 warnings in 66.41s (0:01:06)` |
| `t3-g02-git-dir-only` | `src/lem/adapters/git_cli_shell.py` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_DIR-said]` | 2 | `2 failed, 1713 passed, 8 warnings in 49.61s` |
| `t3-g03-raw-env` | `src/lem/adapters/git_cli_shell.py` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_INDEX_FILE-output]` | 4 | `4 failed, 1711 passed, 8 warnings in 47.67s` |
| `t3-g04-tried-env` | `src/lem/adapters/git_cli_shell.py` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_COMMON_DIR-said]` | 4 | `4 failed, 1711 passed, 8 warnings in 42.47s` |
| `t3-gn1-look-before-lock` | `src/lem/app/sessions/guard_steps.py` | `unit/board/duties/test_guard_newest.py::test_a_newer_session_opened_under_the_lock_makes_the_step_act_on_nothing` | 2 | `2 failed, 1713 passed, 8 warnings in 42.00s` |
| `t3-gn2-older-session` | `src/lem/app/sessions/guard_acts.py` | `unit/board/duties/test_guard_newest.py::test_a_newer_session_opened_under_the_lock_makes_the_step_act_on_nothing` | 1 | `1 failed, 1714 passed, 8 warnings in 40.33s` |
| `t3-h01-handoff-link` | `src/lem/hooks/handoff.py` | `unit/sessions/test_hook_rules.py::test_the_hand_off_file_is_a_new_file_and_never_written_through_a_link` | 1 | `1 failed, 1714 passed, 8 warnings in 69.23s (0:01:09)` |
| `t3-h02-hook-waits` | `src/lem/hooks/handoff.py` | `unit/sessions/test_hook_rules.py::test_the_hook_starts_its_worker_detached_and_waits_for_nothing` | 1 | `1 failed, 1714 passed, 8 warnings in 64.46s (0:01:04)` |
| `t3-i01-ignore-over` | `src/lem/app/init/setup.py` | `unit/settings/test_settings_links.py::test_init_adds_its_lines_to_the_file_the_ignore_link_points_at_once` | 2 | `2 failed, 1713 passed, 8 warnings in 44.53s` |
| `t3-i02-import-over` | `src/lem/app/init/legacy.py` | `unit/settings/test_init.py::test_an_import_keeps_the_owners_newer_choice_and_the_old_file_until_the_new_is_written` | 1 | `1 failed, 1714 passed, 8 warnings in 43.96s` |
| `t3-i03-old-first` | `src/lem/app/init/setup.py` | `unit/settings/test_init.py::test_an_import_keeps_the_owners_newer_choice_and_the_old_file_until_the_new_is_written` | 1 | `1 failed, 1714 passed, 8 warnings in 44.61s` |
| `t3-i04-base-default` | `src/lem/app/init/origin.py` | `unit/settings/test_init.py::test_init_refuses_a_checkout_whose_base_it_cannot_tell` | 2 | `2 failed, 1713 passed, 8 warnings in 50.79s` |
| `t3-i05-rulings-worktree` | `src/lem/cli/path/command.py` | `unit/settings/test_init.py::test_path_gives_one_absolute_path_from_any_folder_of_the_checkout[backlog-docs-backlog]` | 12 | `12 failed, 1703 passed, 8 warnings in 46.80s` |
| `t3-i06-base-ignored` | `src/lem/app/init/origin.py` | `unit/settings/test_init.py::test_init_takes_the_base_named_then_origins_default_never_the_checkouts_branch[base-named]` | 1 | `1 failed, 1714 passed, 8 warnings in 55.99s` |
| `t3-i07-worktree-is-checkout` | `src/lem/store/places.py` | `unit/settings/test_set.py::test_set_local_from_a_tasks_worktree_writes_the_main_checkouts_file` | 3 | `3 failed, 1712 passed, 8 warnings in 63.90s (0:01:03)` |
| `t3-k01-keep-days-team` | `src/lem/app/retention_days.py` | `unit/store/test_keep_days.py::test_keep_days_come_from_the_local_file_before_the_teams[3-10-kept0]` | 2 | `2 failed, 1713 passed, 8 warnings in 55.44s` |
| `t3-l01-not-utf8` | `src/lem/settings/files.py` | `unit/settings/test_load.py::test_a_file_that_is_not_utf8_is_refused_by_name[team]` | 2 | `2 failed, 1713 passed, 8 warnings in 47.87s` |
| `t3-l02-own-land-agent` | `src/lem/settings/personal.py` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[land-agent-local]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.11s` |
| `t3-l03-landing-owner` | `src/lem/settings/landing.py` | `unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent` | 4 | `4 failed, 1711 passed, 8 warnings in 53.86s` |
| `t3-l04-owner-said` | `src/lem/settings/land.py` | `unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent` | 4 | `4 failed, 1711 passed, 8 warnings in 70.38s (0:01:10)` |
| `t3-l05-team-from-branch` | `src/lem/settings/base.py` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]` | 24 | `24 failed, 1691 passed, 8 warnings in 67.07s (0:01:07)` |
| `t3-l06-own-base` | `src/lem/settings/personal.py` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[base-main-local]` | 2 | `2 failed, 1713 passed, 8 warnings in 70.16s (0:01:10)` |
| `t3-l07-own-protected` | `src/lem/settings/personal.py` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[protected-main-local]` | 2 | `2 failed, 1713 passed, 8 warnings in 59.02s` |
| `t3-l08-team-owner-ignored` | `src/lem/settings/landing.py` | `unit/landing/test_merge_authority.py::test_the_teams_file_refuses_the_merge_agents_merge_and_no_call_reaches_the_forge` | 4 | `4 failed, 1711 passed, 8 warnings in 60.30s (0:01:00)` |
| `t3-m01-move-table` | `src/lem/model/task/table.py` | `unit/task/test_moves.py::test_moves[C073]` | 1 | `1 failed, 1714 passed, 8 warnings in 56.92s` |
| `t3-m02-ended-moves` | `src/lem/model/task/table.py` | `unit/task/test_moves.py::test_moves[C073]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.96s` |
| `t3-m03-ended-copy` | `src/lem/store/retention/rules.py` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]` | 3 | `3 failed, 1712 passed, 8 warnings in 51.78s` |
| `t3-m04-by-land` | `src/lem/model/task/table.py` | `unit/task/test_moves.py::test_moves[C073]` | 2 | `2 failed, 1713 passed, 8 warnings in 50.02s` |
| `t3-o01-claim-his-folder` | `src/lem/kernel/folders.py` | `unit/settings/test_owned_folders.py::test_a_command_refuses_a_folder_of_his_with_no_marker_and_writes_nothing[home]` | 2 | `2 failed, 1713 passed, 8 warnings in 63.76s (0:01:03)` |
| `t3-o02-hook-claims` | `src/lem/hooks/marker.py` | `hooks/test_corrections.py::test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files` | 3 | `3 failed, 1712 passed, 8 warnings in 51.17s` |
| `t3-p01-skill-name` | `skills/lem-panel/SKILL.md` | `unit/guides/test_plugin_shape.py::test_each_skill_and_agent_carries_lems_name_and_the_plugin_brings_nothing_else` | 1 | `1 failed, 1714 passed, 8 warnings in 41.20s` |
| `t3-p02-version-without-before` | `.claude-plugin/plugin.json` | `unit/store/test_release_before.py::test_release_before[c087_before_is_the_greatest_release_tag_below_the_version_of_plugin_json]` | 1 | `1 failed, 1714 passed, 8 warnings in 47.61s` |
| `t3-s01-stale` | `src/lem/store/tasks.py` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay` | 3 | `3 failed, 1712 passed, 8 warnings in 41.22s` |
| `t3-s02-read-outside-lock` | `src/lem/store/tasks.py` | `unit/store/test_store.py::test_store[c077_the_read_the_change_and_the_write_hold_the_task_lock]` | 1 | `1 failed, 1714 passed, 8 warnings in 44.08s` |
| `t3-s03-create-twice` | `src/lem/store/tasks.py` | `unit/store/test_store.py::test_store[c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.57s` |
| `t3-s04-write-in-place` | `src/lem/kernel/files.py` | `unit/store/test_store.py::test_store[c079_a_failed_replace_keeps_the_old_bytes_and_leaves_no_temporary_file]` | 1 | `1 failed, 1714 passed, 8 warnings in 43.85s` |
| `t3-s05-temp-is-task` | `src/lem/store/task_file.py` | `unit/store/test_store.py::test_store[c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task]` | 1 | `1 failed, 1714 passed, 8 warnings in 41.57s` |
| `t3-s06-publish-over` | `src/lem/kernel/files.py` | `unit/store/test_store.py::test_store[c080_an_artifact_keeps_its_first_bytes_and_the_same_bytes_again_pass]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.47s` |
| `t3-s07-every-skips-unread` | `src/lem/store/task_file.py` | `unit/store/test_store.py::test_store[c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task]` | 6 | `6 failed, 1709 passed, 8 warnings in 45.67s` |
| `t3-s08-no-read-back` | `src/lem/store/tasks.py` | `unit/store/test_store.py::test_store[c082_a_short_commit_id_is_a_fault_and_the_record_keeps_its_bytes]` | 2 | `2 failed, 1713 passed, 8 warnings in 46.88s` |
| `t3-s09-form-ignored` | `src/lem/store/forms.py` | `unit/task/test_unread_record.py::test_an_old_body_of_a_newer_form_or_release_is_refused[2-0.4.25-record-form]` | 2 | `2 failed, 1713 passed, 8 warnings in 54.30s` |
| `t3-s10-newer-ignored` | `src/lem/store/forms.py` | `unit/store/test_prune.py::test_prune[c091_an_ended_task_of_a_newer_release_keeps_its_panel]` | 3 | `3 failed, 1712 passed, 8 warnings in 63.45s (0:01:03)` |
| `t3-s11-ended-reopens` | `src/lem/store/tasks.py` | `unit/store/test_ended_write.py::test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-building]` | 27 | `27 failed, 1688 passed, 8 warnings in 55.14s` |
| `t3-s12-tried-held` | `src/lem/kernel/locks.py` | `unit/landing/test_lent_place.py::test_a_place_folder_of_the_release_before_with_no_lent_folder_counts_as_before` | 8 | `TIMED OUT after 360 s` |
| `t3-s13-live-folded` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune[c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.68s` |
| `t3-s14-state-link` | `src/lem/store/retention/files.py` | `unit/store/test_prune.py::test_prune[c090_a_state_folder_that_is_a_link_is_refused_and_its_target_stays]` | 1 | `1 failed, 1714 passed, 8 warnings in 50.29s` |
| `t3-s16-newer-pruned` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune[c091_an_ended_task_of_a_newer_release_keeps_its_panel]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.16s` |
| `t3-s17-unread-pruned` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune[c091_an_ended_task_of_a_newer_release_keeps_its_panel]` | 3 | `3 failed, 1712 passed, 8 warnings in 44.24s` |
| `t3-s18-tasks-link` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune_keeps_panels_when_the_task_record_is_behind_a_link[tasks]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.38s` |
| `t3-s19-record-link` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune_keeps_panels_when_the_task_record_is_behind_a_link[tasks/export-notes/task.json]` | 1 | `2 failed, 1713 passed, 8 warnings in 54.97s` |
| `t3-s20-panel-suffix` | `src/lem/store/retention/live.py` | `unit/store/test_prune.py::test_prune[c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.69s` |
| `t3-s21-days-no-dry` | `src/lem/app/retention_days.py` | `unit/store/test_keep_days.py::test_days_with_no_dry_run_are_refused` | 1 | `1 failed, 1714 passed, 8 warnings in 52.08s` |
| `t3-s22-release-strings` | `src/lem/kernel/release.py` | `unit/criteria/test_show.py::test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on` | 2 | `2 failed, 1713 passed, 8 warnings in 56.60s` |
| `t3-s23-update-writes-newer` | `src/lem/store/tasks.py` | `unit/store/test_store.py::test_store[c083_a_record_of_a_newer_release_is_refused_for_writes_and_keeps_its_bytes]` | 2 | `2 failed, 1713 passed, 8 warnings in 52.52s` |
| `t3-s26-live-call-old` | `src/lem/store/retention/rules.py` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]` | 2 | `2 failed, 1713 passed, 8 warnings in 47.04s` |
| `t3-s27-small-record-goes` | `src/lem/store/retention/rules.py` | none named: the catcher on ce20d57fb, `unit/board/duties/test_retention.py::test_an_old_task_keeps_its_documents_its_approval_and_the_change_after_it`, went with its file in `main`'s rewrite of the retention, bb28670bf, and this break did not run again after it | 3 | `3 failed, 1712 passed, 8 warnings in 67.43s (0:01:07)` |
| `t3-s28-fold-drops-statuses` | `src/lem/store/retention/fold.py` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]` | 1 | `2 failed, 1713 passed, 8 warnings in 90.32s (0:01:30)` |
| `t3-se01-handoff-old` | `src/lem/app/sessions/handoff.py` | `unit/sessions/test_sessions.py::test_sessions[C180-stale]` | 1 | `2 failed, 1713 passed, 8 warnings in 69.30s (0:01:09)` |
| `t3-se02-handoff-phase` | `src/lem/app/sessions/handoff.py` | `unit/sessions/test_sessions.py::test_sessions[C180-phase]` | 1 | `1 failed, 1714 passed, 8 warnings in 72.75s (0:01:12)` |
| `t3-se03-same-phase` | `src/lem/app/sessions/handing.py` | `unit/sessions/test_sessions.py::test_sessions[C180-same]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.18s` |
| `t3-se04-handoff-other` | `src/lem/app/sessions/handoff.py` | `unit/sessions/test_sessions.py::test_sessions[C180-other]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.27s` |
| `t3-se05-second-open` | `src/lem/app/sessions/opening.py` | `unit/sessions/test_open_unread.py::test_an_unread_record_with_no_open_on_record_opens_in_the_build` | 2 | `2 failed, 1713 passed, 8 warnings in 72.10s (0:01:12)` |
| `t3-se07-select` | `src/lem/adapters/terminal_agterm.py` | `unit/sessions/test_sessions.py::test_sessions[C182-flag]` | 1 | `1 failed, 1714 passed, 8 warnings in 62.72s (0:01:02)` |
| `t3-se08-server-selects` | `src/lem/app/sessions/opening.py` | `unit/sessions/test_sessions.py::test_sessions[C182-tick]` | 1 | `1 failed, 1714 passed, 8 warnings in 56.02s` |
| `t3-se09-not-the-tasks` | `src/lem/app/sessions/closing.py` | `unit/sessions/test_sessions.py::test_sessions[C184-not-the-tasks]` | 1 | `1 failed, 1714 passed, 8 warnings in 59.05s` |
| `t3-se10-selected` | `src/lem/app/sessions/closing.py` | `unit/sessions/test_sessions.py::test_sessions[C184-selected]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.60s` |
| `t3-se11-unmarked` | `src/lem/adapters/agterm_sessions.py` | `unit/sessions/test_sessions.py::test_sessions[C184-unmarked]` | 1 | `2 failed, 1713 passed, 8 warnings in 70.35s (0:01:10)` |
| `t3-se12-adapter-selected` | `src/lem/adapters/agterm_sessions.py` | `unit/sessions/test_sessions.py::test_sessions[C184-adapter]` | 2 | `2 failed, 1713 passed, 8 warnings in 78.58s (0:01:18)` |
| `t3-se13-tree-empty` | `src/lem/adapters/agterm_tree.py` | `unit/sessions/test_sessions.py::test_sessions[X100]` | 1 | `1 failed, 1714 passed, 8 warnings in 69.42s (0:01:09)` |
| `t3-se14-talk-ignore` | `src/lem/store/guard.py` | `unit/addons/outside/test_experts.py::test_brief_and_shared_pick` | 3 | `3 failed, 1712 passed, 8 warnings in 63.07s (0:01:03)` |
| `t3-se15-plugin-dir` | `src/lem/app/sessions/opening.py` | `unit/sessions/test_plugin_dir.py::test_a_tasks_session_names_the_apps_own_plugin_folder` | 1 | `2 failed, 1713 passed, 8 warnings in 67.79s (0:01:07)` |
| `t3-u01-his-rules` | `src/lem/cli/uninstall/rules.py` | `unit/cli/test_uninstall_guards.py::test_only_lems_exact_allow_rules_are_removed` | 1 | `1 failed, 1714 passed, 8 warnings in 68.74s (0:01:08)` |
| `t3-u02-open-tasks` | `src/lem/cli/uninstall/repos.py` | `unit/cli/test_uninstall_guards.py::test_an_open_task_refuses_the_read_before_the_question_unless_force` | 1 | `1 failed, 1714 passed, 8 warnings in 64.18s (0:01:04)` |
| `t3-u03-his-no` | `src/lem/cli/uninstall/command.py` | `unit/cli/test_uninstall_guards.py::test_with_no_terminal_or_after_his_no_nothing_is_removed[True-uninstall-no]` | 1 | `1 failed, 1714 passed, 8 warnings in 56.41s` |
| `t3-u04-changed-before` | `src/lem/cli/uninstall/command.py` | `unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home` | 2 | `2 failed, 1713 passed, 8 warnings in 48.61s` |
| `t3-u05-changed-after` | `src/lem/cli/uninstall/repos.py` | `unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home` | 1 | `1 failed, 1714 passed, 8 warnings in 45.52s` |
| `t3-u07-emptied-over-his` | `src/lem/cli/uninstall/computer.py` | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[his file]` | 1 | `1 failed, 1714 passed, 8 warnings in 73.43s (0:01:13)` |
| `t3-v01-version` | `src/lem/__main__.py` | `unit/cli/test_tree.py::test_the_version_check_lets_help_version_and_doctor_through_past_repo[--repo . land start --help-1]` | 5 | `5 failed, 1710 passed, 8 warnings in 56.71s` |
| `t3-v02-handover-refused` | `src/lem/__main__.py` | `unit/cli/test_version_refusal.py::test_a_mismatch_refuses_a_normal_command_and_the_hand_over_answers` | 1 | `1 failed, 1714 passed, 8 warnings in 67.35s (0:01:07)` |
| `t3-w01-on-branch` | `src/lem/app/tasks/heads.py` | `unit/task/test_worktree.py::test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[another-task]` | 4 | `4 failed, 1711 passed, 8 warnings in 56.95s` |
| `t3-w02-own-branch` | `src/lem/app/tasks/where.py` | `unit/task/test_open.py::test_a_branch_that_is_the_base_or_protected_is_refused_at_the_open_with_no_record[main]` | 3 | `3 failed, 1712 passed, 8 warnings in 61.39s (0:01:01)` |
| `t3-w03-checkout` | `src/lem/app/tasks/where.py` | `unit/task/test_worktree.py::test_a_worktree_asked_for_another_checkout_is_refused_and_touches_neither` | 1 | `1 failed, 1714 passed, 8 warnings in 42.35s` |
| `t3-w05-fetch-pulls` | `src/lem/adapters/git_cli_acts.py` | `unit/task/test_open.py::test_a_branch_origin_has_is_refused_before_the_task_is_written` | 2 | `2 failed, 1713 passed, 8 warnings in 49.65s` |
| `t4-agterm-select` | `src/lem/adapters/terminal_agterm.py` | `unit/sessions/test_sessions.py::test_sessions[C182-flag]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.12s` |
| `t4-app-whole` | `src/lem/hooks/main.py` | `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0` | 1 | `1 failed, 1714 passed, 8 warnings in 43.50s` |
| `t4-app-working` | `src/lem/settings/base.py` | `contract/test_team_settings_base.py::test_a_bad_value_of_origins_copy_is_fixed_by_a_commit_on_main` | 12 | `12 failed, 1703 passed, 8 warnings in 51.28s` |
| `t4-c125-worktree` | `src/lem/store/places.py` | `unit/asks/test_explainer_asks.py::test_criterion_5_his_explain_this_on_a_page_the_move_took_asks_for_the_page` | 19 | `19 failed, 1696 passed, 8 warnings in 51.38s` |
| `t4-carry-code` | `src/lem/app/landing/item_carry.py` | `unit/landing/test_later_run_read.py::test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read[code-after-the-review]` | 3 | `3 failed, 1712 passed, 8 warnings in 51.94s` |
| `t4-carry-old` | `src/lem/app/landing/item_carry.py` | `unit/landing/test_review.py::test_an_edit_of_the_tasks_item_or_deletion_of_another_invalidates_coverage[delete-other]` | 5 | `5 failed, 1710 passed, 8 warnings in 55.56s` |
| `t4-del-local` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes[local-branch]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.27s` |
| `t4-del-origin` | `src/lem/adapters/forge_gh_pulls.py` | `contract/test_forge_gh.py::TestForgeGh::test_a_branch_copy_is_deleted_only_at_the_commit_named` | 2 | `2 failed, 1713 passed, 8 warnings in 47.27s` |
| `t4-event-deadline` | `src/lem/hooks/raw.py` | `hooks/test_entry.py::test_the_event_is_its_first_whole_object_and_no_event_at_the_deadline[half]` | 1 | `1 failed, 1714 passed, 9 warnings in 58.16s` |
| `t4-fence-nooffer` | `src/lem/hooks/load_fence.py` | `contract/test_update_refs.py::test_criterion_13_the_hook_refuses_a_rebase_or_pull_that_moves_a_second_branch` | 5 | `5 failed, 1710 passed, 8 warnings in 47.96s` |
| `t4-fence-notable` | `src/lem/hooks/load_fence.py` | `hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[load-no-table]` | 1 | `1 failed, 1714 passed, 8 warnings in 43.94s` |
| `t4-fence-text` | `src/lem/hooks/load_fence.py` | `hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[slots-a-text]` | 1 | `1 failed, 1714 passed, 8 warnings in 48.63s` |
| `t4-ff-branch` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[another-branch]` | 2 | `2 failed, 1713 passed, 8 warnings in 58.38s` |
| `t4-ff-head` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[local-commit]` | 1 | `1 failed, 1714 passed, 8 warnings in 69.74s (0:01:09)` |
| `t4-ff-noff` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[diverged]` | 1 | `1 failed, 1714 passed, 8 warnings in 46.03s` |
| `t4-ff-target` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_fast_forward_lands_on_the_commit_it_read` | 1 | `1 failed, 1714 passed, 8 warnings in 59.10s` |
| `t4-forge-pin` | `src/lem/adapters/forge_gh_pulls.py` | `contract/test_forge_gh.py::test_a_merge_passes_the_proposed_head_as_the_head_github_must_match` | 1 | `1 failed, 1714 passed, 8 warnings in 59.08s` |
| `t4-hook-working` | `src/lem/hooks/team_file.py` | `hooks/test_fence_team_file.py::test_the_list_of_the_newer_copy_of_main_holds_a_test_run` | 3 | `3 failed, 1712 passed, 8 warnings in 45.81s` |
| `t4-main-fail` | `src/lem/hooks/main.py` | `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0` | 1 | `1 failed, 1714 passed, 8 warnings in 50.58s` |
| `t4-ml-front` | `src/lem/model/landing/merge.py` | `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due` | 3 | `3 failed, 1782 passed, 8 warnings in 159.96s (0:02:39)` |
| `t4-ml-order` | `src/lem/model/landing/merge_front.py` | `journeys/landing/test_merge_line.py::test_two_approved_tasks_on_a_moved_base_merge_one_at_a_time_in_the_order_of_his_approvals` | 2 | `2 failed, 1783 passed, 8 warnings in 172.44s (0:02:52)` |
| `t4-offer-anywhere` | `src/lem/hooks/test_runs.py` | `hooks/test_load_fence.py::test_the_fence_offers_the_line_with_its_prefix_before_each_test_run[fenced-already]` | 2 | `2 failed, 1713 passed, 8 warnings in 52.64s` |
| `t4-pkg-hooks` | `pyproject.toml` | `release/test_package.py::test_both_archives_contain_the_plugin_files_and_the_wheel_its_commands` | 1 | `1 failed, 3 passed in 3.50s` |
| `t4-pkg-version` | `.claude-plugin/plugin.json` | `release/test_version.py::test_before_names_the_previous_release_after_the_version_edit` | 3 | `3 failed, 1 passed in 2.86s` |
| `t4-pl-agentname` | `agents/lem-builder.md` | `journeys/test_plugin_agents.py::test_validate_passes_and_lists_the_persona_agent_beside_the_builder_neither_called_by_a_person` | 4 | `4 failed, 1713 passed, 8 warnings in 40.89s` |
| `t4-pl-hookevent` | `hooks/hooks.json` | `hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags` | 2 | `2 failed, 1715 passed, 8 warnings in 58.53s` |
| `t4-pl-skillname` | `skills/lem-panel/SKILL.md` | `unit/guides/test_plugin_shape.py::test_each_skill_and_agent_carries_lems_name_and_the_plugin_brings_nothing_else` | 1 | `1 failed, 1716 passed, 8 warnings in 39.70s` |
| `t4-plan-head` | `src/lem/app/landing/checks_plan.py` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-the-approved-plan-at-the-tip]` | 1 | `1 failed, 1714 passed, 8 warnings in 45.55s` |
| `t4-plan-none` | `src/lem/app/landing/checks_plan.py` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-no-plan-at-the-tip]` | 1 | `2 failed, 1713 passed, 8 warnings in 70.88s (0:01:10)` |
| `t4-plan-other` | `src/lem/app/landing/checks_plan.py` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-other-criteria-at-the-tip]` | 1 | `2 failed, 1713 passed, 8 warnings in 63.79s (0:01:03)` |
| `t4-pr-lay-all` | `src/lem/app/landing/checks_red_run.py` | `journeys/landing/test_base_broken.py::test_criterion_3_the_repair_of_the_named_test_passes_done_and_the_checks` | 6 | `6 failed, 1779 passed, 8 warnings in 176.79s (0:02:56)` |
| `t4-prot-landing` | `src/lem/app/landing/propose_push.py` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]` | 1 | `1 failed, 1714 passed, 8 warnings in 53.54s` |
| `t4-prot-split` | `src/lem/app/tasks/split_branch.py` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[split]` | 1 | `1 failed, 1714 passed, 8 warnings in 68.78s (0:01:08)` |
| `t4-prot-sync` | `src/lem/app/tasks/sync_push.py` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[sync]` | 1 | `1 failed, 1714 passed, 8 warnings in 65.32s (0:01:05)` |
| `t4-push-force` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease[lease]` | 1 | `1 failed, 1714 passed, 8 warnings in 52.25s` |
| `t4-push-named` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease[named-commit]` | 1 | `1 failed, 1714 passed, 8 warnings in 58.77s` |
| `t4-reset-dirty` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[dirty]` | 2 | `2 failed, 1713 passed, 8 warnings in 58.65s` |
| `t4-reset-ignored` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[ignored]` | 1 | `1 failed, 1714 passed, 8 warnings in 65.24s (0:01:05)` |
| `t4-reset-moved` | `src/lem/adapters/git_cli_ref.py` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[moved-after-the-check]` | 1 | `1 failed, 1714 passed, 8 warnings in 46.06s` |
| `t4-serve-off` | `src/lem/hooks/serve.py` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | 2 | `2 failed, 1713 passed, 8 warnings in 50.37s` |
| `t4-serve-usable` | `src/lem/hooks/serve.py` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | 2 | `2 failed, 1713 passed, 8 warnings in 53.46s` |
| `t4-set-blob` | `src/lem/adapters/git_cli_facts.py` | `contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read` | 3 | `3 failed, 1712 passed, 8 warnings in 51.68s` |
| `t4-set-shown` | `src/lem/settings/base_copy.py` | `contract/test_team_settings_base.py::test_a_landing_stops_on_the_same_fault_and_runs_no_command_of_the_branch[blob]` | 1 | `1 failed, 1714 passed, 8 warnings in 39.21s` |
| `t4-set-tree` | `src/lem/adapters/git_cli_facts.py` | `contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read` | 1 | `1 failed, 1714 passed, 8 warnings in 45.66s` |
| `t4-sk-due` | `src/lem/app/landing/step.py` | `journeys/landing/test_checks.py::test_a_file_untracked_before_the_checks_is_not_removed_and_start_refuses_it` | 6 | `6 failed, 64 passed in 114.37s (0:01:54)` |
| `t4-sk-follow` | `src/lem/app/landing/merge_world.py` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | 2 | `2 failed, 1783 passed, 8 warnings in 191.85s (0:03:11)` |
| `t4-sk-landed` | `src/lem/model/landing/clean.py` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[work-past-the-merge]` | 1 | `1 failed, 1784 passed, 8 warnings in 191.53s (0:03:11)` |
| `t4-swept` | `src/lem/app/landing/checks_tree.py` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-files-left]` | 1 | `1 failed, 1714 passed, 8 warnings in 49.27s` |
| `t4-teammate-fix` | `src/lem/model/landing/base_said.py` | `model/test_start.py::test_the_teammate_refusal_s_fix_takes_their_commits_by_a_line_the_reach_hook_lets_through` | 1 | `1 failed, 1714 passed, 8 warnings in 50.12s` |
| `t4-thread-camel-real` | `src/lem/ports/plannotator_threads.py` | `journeys/test_real_inbox_and_terminal.py::test_plannotator_real[C178]` | 1 | `1 failed in 12.51s` |
| `t4-tree-changed` | `src/lem/app/landing/checks_judge.py` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-tracked-file]` | 1 | `1 failed, 1714 passed, 8 warnings in 54.06s` |
| `t4-tree-commit` | `src/lem/app/landing/checks_judge.py` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-commit]` | 1 | `2 failed, 1713 passed, 8 warnings in 69.28s (0:01:09)` |
| `t4-v-damaged` | `src/lem/hooks/versions.py` | `hooks/test_versions.py::test_a_manifest_that_does_not_read_names_its_half_and_the_install_again[app]` | 2 | `2 failed, 1713 passed, 8 warnings in 54.67s` |
| `t4-v-half` | `src/lem/hooks/versions.py` | `hooks/test_versions.py::test_on_two_versions_only_session_start_runs_and_it_gets_the_line` | 6 | `6 failed, 1709 passed, 8 warnings in 53.32s` |
| `t4-v-records` | `src/lem/hooks/session.py` | `hooks/test_versions.py::test_on_two_versions_the_real_session_start_says_the_line_and_records_nothing` | 1 | `1 failed, 1714 passed, 8 warnings in 43.89s` |
| `t4-v-runbehind` | `src/lem/hooks/main.py` | `hooks/test_versions.py::test_on_two_versions_only_session_start_runs_and_it_gets_the_line` | 1 | `1 failed, 1714 passed, 8 warnings in 43.59s` |
| `t4-worker-yes` | `src/lem/addons/corrections/worker.py` | `unit/addons/flow/test_corrections.py::test_the_repositorys_own_yes_sends_nothing` | 3 | `3 failed, 1712 passed, 8 warnings in 48.63s` |
| `t4-wt-force` | `src/lem/adapters/git_cli_acts.py` | `contract/test_git_acts.py::test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes[dirty-worktree]` | 1 | `1 failed, 1714 passed, 8 warnings in 51.27s` |
| `t4-yes-tables` | `src/lem/hooks/machine_yes.py` | `hooks/test_machine_yes.py::test_the_hook_and_the_app_say_yes_to_the_same_machine_files[unknown-table]` | 2 | `2 failed, 1713 passed, 8 warnings in 49.94s` |
| `t4-yes-word` | `src/lem/hooks/machine_yes.py` | `unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem` | 2 | `2 failed, 1713 passed, 8 warnings in 43.06s` |
| `t4j-swept` | `src/lem/app/landing/checks_tree.py` | `journeys/landing/test_checks.py::test_the_checks_remove_what_their_commands_leave` | 1 | `1 failed, 69 passed in 140.26s (0:02:20)` |
| `t4j-tree-changed` | `src/lem/app/landing/checks_judge.py` | `journeys/landing/test_checks.py::test_a_command_that_changes_the_tree_it_judges_is_refused[a tracked file]` | 1 | `1 failed, 69 passed in 127.99s (0:02:07)` |
| `t4j-tree-commit` | `src/lem/app/landing/checks_judge.py` | `journeys/landing/test_checks.py::test_a_command_that_changes_the_tree_it_judges_is_refused[a commit]` | 1 | `1 failed, 69 passed in 134.53s (0:02:14)` |

## The breaks of decision 20

The owner's decision 20 of the task, after review 2, asked for three things this part holds: the
break of every function that reaches a topic and whose test or row the read cut, run on the five
fast levels whole; each cut input that alone fails on such a break back on the branch; and each
break and its result here.

**How they ran.** From a probe at 95cea471f before the rebases, the branch after review 2's six cuts came back, whose
`src/` was a969e85d9's. For each break, the tests whose function ran a line of the changed text at
the tip (the coverage contexts of one covered run of the five fast levels) ran first; when none of
them failed, the five fast levels ran whole, by the line of "How each break ran" with absolute
paths, `-n 8` for the whole levels and `-n 4` or none for the tests picked. The file was put back by writing its text again, and the probe was clean after
each break. The clean run of the five fast levels there: `1486 passed, 8 warnings in 119.36s (0:01:59)`, the run that took the coverage.

**What ran.** Review 2's six breaks and the break of the late test of `after.tsv`; each part of the
first table and of the unprotected table again; the breaks of six slices, each made by an agent that read the functions of one area whose cut test or
row the coverage of the base reached and the tip's did not, one break for each harm to a topic; and
each break of the reads of tasks 2, 3 and 4 again. Five breaks whose text moved since were written
again for the tip (`fixups`). The runs stopped on 2026-12-13, at 12:10 UTC or soon after, when `lem`
refused each call for its version: the app on this Mac became 0.4.32 while the session's plugin
was 0.4.31. The rest ran later that day, once both were 0.4.32, in a probe at d4d437c24 before the rebases, the tip
of the fix of review 2's findings then, whose `src/` was a969e85d9's too (the clean run of the five fast
levels there: `1619 passed, 8 warnings in 37.88s`): 184 breaks of the reads, the five of `fixups`,
and the five of `fixups2`, which write again for the tip the six other breaks of the reads whose
text moved since ce20d57fb (`t3-g03-raw-env` and `t3-g04-tried-env` are one call there). So 9
breaks of the reads and 2 of `parts` are `not run` in the last table, and each of them is written
again in `fixups` or `fixups2`. One break, `t3-s12-tried-held`, made a case of
`tests/unit/landing/test_two_counts.py` wait for ever: the run was stopped after 19 minutes, and it
counts as caught.

| Batch | Breaks | Caught by a test of the branch | Caught by none | Not run |
|---|---:|---:|---:|---:|
| review 2's six breaks (`review2`) | 6 | 6 | 0 | 0 |
| the late test (`late`) | 1 | 1 | 0 | 0 |
| the parts of the first table and of the unprotected ones (`parts`) | 48 | 46 | 0 | 2 |
| breaks written again for the tip (`fixups`) | 5 | 5 | 0 | 0 |
| the other moved breaks of the reads, written again for the tip (`fixups2`) | 5 | 5 | 0 | 0 |
| two breaks of the reads with their journey or release files (`holes-tip`) | 2 | 2 | 0 | 0 |
| slice: the board and the sessions (`board-sessions`) | 5 | 3 | 2 | 0 |
| slice: the merge of a landing (`landing-merge`) | 14 | 11 | 3 | 0 |
| slice: green and the review (`landing-green`) | 29 | 22 | 7 | 0 |
| slice: the criteria and the asks (`criteria-asks`) | 18 | 10 | 8 | 0 |
| slice: the command line, the store and the task (`cli-store-task`) | 12 | 7 | 5 | 0 |
| slice: the settings, the add-ons and the levels (`settings-addons-levels`) | 19 | 13 | 6 | 0 |
| the breaks of the reads (`reads`) | 389 | 362 | 18 | 9 |

**The breaks that no test of the branch at 95cea471f before the rebases fails.** Each one below fails a cut input
alone. Each such input came back in 305f8c4ab, but where the row says otherwise.

| Break | File and line | The cut input that alone fails on it | Last line on the branch | Then |
|---|---|---|---|---|
| `board-sessions-open-second-session` | `src/lem/app/sessions/opening.py:78` | `unit/sessions/test_sessions.py::test_sessions[C181-open]` | `1486 passed, 8 warnings in 39.15s` | came back in 305f8c4ab |
| `board-sessions-talk-no-guard` | `src/lem/app/sessions/talking.py:97` | `unit/sessions/test_sessions.py::test_x079_the_copied_talk_writes_only_talk_md_in_the_state_folder` | `1486 passed, 8 warnings in 37.68s` | came back in 305f8c4ab |
| `landing-merge-forge-behind-as-rule` | `src/lem/adapters/forge_gh_pulls.py:204` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[behind]` | `1486 passed, 8 warnings in 39.29s` | came back in 305f8c4ab |
| `landing-merge-owner-protected-base` | `src/lem/model/landing/merge_evidence.py:142` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[a protected base]` | `1486 passed, 8 warnings in 36.61s` | came back in 305f8c4ab |
| `landing-merge-front-lets-merger-by` | `src/lem/model/landing/merge_front.py:157` | `unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front[the merge agent's merge behind the front]` | `1486 passed, 8 warnings in 39.34s` | came back in 305f8c4ab |
| `landing-green-holds-stopped-run` | `src/lem/model/landing/checks.py:122` | `unit/landing/green/test_checks.py::test_checks_hold[c009-stopped-run]` | `1486 passed, 8 warnings in 37.39s` | came back in 305f8c4ab |
| `landing-green-carry-merged-for-reviewed` | `src/lem/model/landing/base.py:145` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-reviewed-merge-is-another-tree]` | `1486 passed, 8 warnings in 37.90s` | came back in 305f8c4ab |
| `landing-green-carry-no-merge-taken` | `src/lem/model/landing/base.py:145` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-no-merge]` | `1486 passed, 8 warnings in 38.13s` | came back in 305f8c4ab |
| `landing-green-proved-both-sides-wrong` | `src/lem/app/landing/pr_criteria.py:79` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip-passes-on-the-base]` | `1486 passed, 8 warnings in 37.32s` | came back in 305f8c4ab |
| `landing-green-name-second-is-where` | `src/lem/model/landing/item_names.py:61` | `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[../../etc/passwd]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[/etc/passwd]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[C:\\Users\\x\\y.py:f]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[a/b]` | `1486 passed, 8 warnings in 37.27s` | came back with its file, `unit/landing/test_filing_names.py`, in 305f8c4ab |
| `landing-green-name-numbered-is-where` | `src/lem/model/landing/item_names.py:62` | `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[../../etc/passwd]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[/etc/passwd]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[C:\\Users\\x\\y.py:f]`, `unit/landing/test_filing_names.py::test_an_items_names_are_plain_file_names_in_the_backlog_folder[a/b]` | `1486 passed, 8 warnings in 37.21s` | came back with its file in 305f8c4ab |
| `landing-green-bar-count-by-folder` | `src/lem/model/landing/review_form.py:187` | `unit/landing/test_review.py::test_one_must_fix_for_each_file_whose_lowered_bars_the_review_does_not_hold` | `1486 passed, 8 warnings in 39.93s` | came back in 305f8c4ab |
| `criteria-asks-alone-writes-his-yes` | `src/lem/model/criteria/approve.py:148` | `unit/criteria/test_approve.py::test_a_failed_inbox_withdrawal_keeps_the_approval_and_the_withdrawal_due[alone]` | `1486 passed, 8 warnings in 37.75s` | came back in 305f8c4ab |
| `criteria-asks-approval-replaces-nothing` | `src/lem/model/criteria/approve.py:104` | `unit/criteria/test_approve.py::test_criteria_approve[C100-second-approval]` | `1486 passed, 8 warnings in 38.10s` | came back in 305f8c4ab |
| `criteria-asks-his-no-keeps-the-change` | `src/lem/model/asks/change_back.py:75` | `unit/criteria/test_change.py::test_criteria_change[C105-his-no-after-his-yes]` | `1486 passed, 8 warnings in 38.20s` | came back in 305f8c4ab |
| `criteria-asks-his-yes-backs-the-change` | `src/lem/model/asks/change_back.py:49` | `unit/criteria/test_change.py::test_criteria_change[C105-his-no-after-his-yes]` | `1486 passed, 8 warnings in 37.57s` | came back in 305f8c4ab |
| `criteria-asks-contract-mark-drops-case` | `src/lem/model/criteria/contract.py:33` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-case-step-moves-it]` | `1486 passed, 8 warnings in 36.43s` | came back in 305f8c4ab |
| `criteria-asks-contract-mark-drops-sentence` | `src/lem/model/criteria/contract.py:33` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-criterion-moves-it]` | `1486 passed, 8 warnings in 37.76s` | came back in 305f8c4ab |
| `criteria-asks-breaker-document-not-kept` | `src/lem/app/decisions/breaker.py:71` | `unit/criteria/test_decisions.py::test_breaker[C103-document-under-its-number-and-one-hold]` | `1486 passed, 8 warnings in 36.80s` | came back in 305f8c4ab |
| `criteria-asks-breaker-md-stays` | `src/lem/app/decisions/breaker.py:74` | `unit/criteria/test_decisions.py::test_breaker[C103-document-under-its-number-and-one-hold]` | `1486 passed, 8 warnings in 39.82s` | came back in 305f8c4ab |
| `cli-store-task-returned-fault-exits-0` | `src/lem/cli/output.py:31` | `unit/cli/test_commands.py::test_cli[C203-returned-fault]` | `1486 passed, 8 warnings in 38.15s` | came back in 305f8c4ab |
| `cli-store-task-wrong-call-exits-0` | `src/lem/cli/lazy.py:68` | `unit/cli/test_commands.py::test_cli[C203-wrong-call]` | `1486 passed, 8 warnings in 40.00s` | came back in 305f8c4ab |
| `cli-store-task-create-no-read-back` | `src/lem/store/tasks.py:90` | `unit/store/test_store.py::test_store[c082_a_naive_time_is_a_fault_and_no_record_is_written]` | `1486 passed, 8 warnings in 36.71s` | came back in 305f8c4ab |
| `cli-store-task-write-form-ignored` | `src/lem/store/tasks.py:51` | `unit/store/test_store.py::test_store[c083_a_record_of_another_form_is_refused_for_writes_and_keeps_its_bytes]` | `1486 passed, 8 warnings in 37.59s` | came back in 305f8c4ab |
| `cli-store-task-worktree-unread-head-taken` | `src/lem/app/tasks/heads.py:50` | `unit/task/test_worktree.py::test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[detached]`, `unit/task/test_worktree.py::test_a_plain_folder_at_the_path_is_refused_with_no_fetch_no_branch_and_no_worktree` | `1486 passed, 8 warnings in 37.28s` | came back in 305f8c4ab |
| `sal-load-read-not-utf8` | `src/lem/settings/files.py:68` | `unit/settings/test_load.py::test_a_file_that_is_not_utf8_is_refused_by_name[local]` | `1486 passed, 8 warnings in 37.26s` | came back in 305f8c4ab |
| `sal-load-home-branch-any` | `src/lem/settings/personal.py:105` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[base-main-home]`, `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[land-agent-home]`, `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[protected-main-home]` | `1486 passed, 8 warnings in 36.11s` | came back in 305f8c4ab |
| `sal-corrections-other-repo-queue` | `src/lem/addons/corrections/switch.py:47` | `unit/addons/flow/test_corrections.py::test_the_worker_sends_nothing_for_a_worktree_of_another_repository` | `1486 passed, 8 warnings in 39.15s` | came back in 305f8c4ab |
| `sal-yes-tables-branch` | `src/lem/hooks/machine_yes.py:6` | `hooks/test_machine_yes.py::test_the_hooks_machine_tables_are_the_apps_tables_of_the_machine_alone` | `1486 passed, 8 warnings in 39.50s` | came back in 305f8c4ab |
| `sal-plugin-name` | `.claude-plugin/plugin.json:2` | `journeys/test_plugin_load.py::test_the_plugin_loads_its_skills_and_builder_its_hooks_fire_and_lem_reads_the_transcript` | `1486 passed, 8 warnings in 48.70s` | the kept journey `journeys/test_plugin_agents.py` fails on it, so nothing comes back |
| `sal-board-raw-html` | `skills/lem/assets/vendor/board-app.js:47` | `browser/test_panel_screens.py::test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` | `1486 passed, 8 warnings in 44.22s` | came back in 305f8c4ab |
| `d27-github-standing` | `src/lem/model/landing/merge_asked.py:130` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 37.69s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |
| `d28-holder-alive` | `src/lem/app/landing/merge_mutex.py:29` | none of the kept cases of that probe (the unprotected table) | `1486 passed, 8 warnings in 37.34s` | no kept case failed on it in that probe, where `unit/landing/test_merge_lock.py::test_merge_lock_a_holder_whose_process_died_reads_as_none`, a test of 887ac9dae, was cut; that case fails on it and came back in b799b9e24, so the part left the unprotected table ("The breaks of review 9 and the owner's repair at round 11") |
| `e02-older-standing` | `src/lem/app/criteria/answer_yes.py:60` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 36.88s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |
| `e03-receipt-yes` | `src/lem/app/criteria/answer_yes.py:79` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 37.65s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |
| `e21-x004-default` | `src/lem/model/asks/change_ask.py:105` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 37.51s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |
| `b32-pr-who` | `src/lem/app/landing/pr_decisions.py:56` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 45.37s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |
| `h11-dismissed-is-yes` | `src/lem/app/asks/criteria_read.py:45` | none of the suite (the unprotected table) | `1486 passed, 8 warnings in 42.98s` | in the unprotected table: no test of the suite failed on it at 887ac9dae |

**The breaks that no test of the five fast levels at d4d437c24 before the rebases fails.** These ran after `lem` ran
again, in a probe at d4d437c24 before the rebases, the tip of the fix of review 2's findings then. Each ran then at
a969e85d9 too, in a probe of the base, on the five fast levels whole: no case that the branch cut
failed there, so nothing comes back for them. The last two ran there with their files of the
journeys or of the release level (`holes.py`), whose cases failed and are kept, and at the tip with
the same files (`holes-tip`), where those cases fail too.

| Break | File and line | Last line at d4d437c24 | Last line at a969e85d9 | Why no input comes back |
|---|---|---|---|---|
| `t3-s15-follow-link` | `src/lem/store/retention/files.py:79` | `1619 passed, 8 warnings in 38.17s` | `1936 passed, 8 warnings in 37.24s` | in the unprotected table, by its run on ce20d57fb |
| `t3-s25-inside-always` | `src/lem/store/retention/files.py:79` | `1619 passed, 8 warnings in 38.68s` | `1936 passed, 8 warnings in 40.06s` | in the unprotected table, by its run on ce20d57fb |
| `t3-w04-branch-unrecorded` | `src/lem/app/tasks/worktree.py:67` | `1619 passed, 8 warnings in 39.57s` | `1936 passed, 8 warnings in 38.19s` | in the unprotected table, by its run on ce20d57fb |
| `t3-u06-state-goes` | `src/lem/cli/uninstall/repos.py:117` | `1619 passed, 8 warnings in 37.34s` | `1936 passed, 8 warnings in 37.96s` | in the unprotected table, by its run on ce20d57fb |
| `t3-se06-board-second-open` | `src/lem/board/acts/going.py:99` | `1619 passed, 8 warnings in 37.49s` | `1936 passed, 8 warnings in 39.46s` | in the unprotected table, by its run on ce20d57fb; the two rows of the review round that failed there failed on clean runs too, before 67f682a56 |
| `t4-app-whole` | `src/lem/hooks/main.py:68` | `1619 passed, 8 warnings in 36.92s` | `1936 passed, 8 warnings in 38.40s` | `src/lem/hooks/main.py` changed since ce20d57fb (bb79ec641, a969e85d9); the case that failed on it there, `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0`, is kept and fails on `t11-app-exit` |
| `t4-fence-notask` | `src/lem/hooks/load_fence.py:51` | `1619 passed, 8 warnings in 36.62s` | `1936 passed, 8 warnings in 37.92s` | in the unprotected table, by its run on ce20d57fb |
| `t4-thread-camel` | `src/lem/ports/plannotator_threads.py:35` | `1619 passed, 8 warnings in 38.68s` | `1936 passed, 8 warnings in 38.77s` | in the unprotected table, by its run on ce20d57fb; the kept real journey `journeys/test_real_inbox_and_terminal.py::test_plannotator_real[C178]` fails on it |
| `t4-pr-lay-all` | `src/lem/app/landing/checks_red_run.py:332` | `1619 passed, 8 warnings in 37.39s` | `6 failed, 1937 passed, 8 warnings in 45.99s` | the kept landing journeys fail on it at the tip: `t4-pr-lay-all-with-extra`, 6 failed |
| `t4-thread-camel-real` | `src/lem/ports/plannotator_threads.py:35` | `1619 passed, 8 warnings in 37.55s` | `1936 passed, 8 warnings in 38.22s` | the same break as `t4-thread-camel`; the kept real journey C178 fails on it (the unprotected table), not run again, since it reads the owner's real Inbox |
| `t4-pkg-hooks` | `pyproject.toml:128` | `1619 passed, 8 warnings in 37.14s` | `1 failed, 1936 passed, 8 warnings in 39.80s` | the kept release case `release/test_package.py::test_both_archives_contain_the_plugin_files_and_the_wheel_its_commands` fails on it at the tip: `t4-pkg-hooks-with-extra` |

**The lens-holes read of 2026-12-13.** An independent read of the 466 inputs the branch cut,
asked for by the owner beside decision 20, broke the place each input guards and ran the tests of
the branch on it. It found 136 inputs that alone fail on a break of a topic. Each came back in
305f8c4ab. Its table is in the task's folder outside git; the breaks it ran, by its words, are
these, with the seven of this repair's runs last:

| Input | Its file | The break | Where |
|---|---|---|---|
| `test_a_branch_that_adds_a_topic_changes_nothing_its_landing_reads` | `tests/contract/test_settings_source.py` | Set topics = (). The reviewer loses the base topics | `src/lem/app/landing/review.py:briefed` (topic 10) |
| `test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[no_commit_of_the_file]` | `tests/contract/test_settings_source.py` | After scanned, replace return working with return None. The hook loses the local settings when origin supplies no base file | `src/lem/hooks/team_file.py:team_text` (topic 10) |
| `test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[off_with_origins_head]` | `tests/contract/test_settings_source.py` | If found.head != branch, return found.local.get(branch) == found.origin.get(branch). Equal base tips let the feature file set the rules | `src/lem/hooks/team_file.py:edited` (topic 10) |
| `test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[on_the_base]` | `tests/contract/test_settings_source.py` | After scanned, replace return working with return None. The hook loses the local settings when origin supplies no base file | `src/lem/hooks/team_file.py:team_text` (topic 10) |
| `test_the_server_starts_by_the_environment_the_hook_was_given` | `tests/hooks/test_entry.py` | Pass {} to wanted in place of environ. The hook requests a server despite LEM_SERVE=off | `src/lem/hooks/serve.py:answer` (topic 12) |
| `test_a_test_run_of_a_tasks_agent_is_held_on_a_machine_that_counts_its_places` | `tests/hooks/test_load_fence.py` | After scanned, replace return working with return None. The hook loses the local settings when origin supplies no base file | `src/lem/hooks/team_file.py:team_text` (topic 10) |
| `test_the_fence_offers_the_line_with_its_prefix_before_each_test_run[after-and]` | `tests/hooks/test_load_fence.py` | Return None if line.lstrip().startswith("echo "). The command echo ok && pytest -q bypasses the slot count | `src/lem/hooks/test_runs.py:offered` (topic 6) |
| `test_a_yes_of_the_hook_that_the_app_refuses_sends_nothing_and_leaves_no_file` | `tests/hooks/test_machine_yes.py` | Drop ge=0 from Load.start in src/lem/settings/machine.py. With collect = true and start = -1 the worker sends the request to the test transport | `src/lem/settings/load.py:machine_of` (topic 3) |
| `test_the_hooks_machine_tables_are_the_apps_tables_of_the_machine_alone` | `tests/hooks/test_machine_yes.py` | Add "branch" to MACHINE_TABLES. A file the app refuses can start the hook handoff | `src/lem/hooks/machine_yes.py:said_yes` (topic 6) |
| `test_outside_a_lem_repo_the_serve_hook_starts_no_server` | `tests/hooks/test_session_start.py` | When LEM_SERVE is not off, call where.checkout_of on the event directory and skip usable. The hook requests a server outside a Lem repository | `src/lem/hooks/serve.py:answer` (topic 12) |
| `test_outside_a_lem_repo_the_start_only_exports_the_loaded_root` | `tests/hooks/test_session_start.py` | Call keep_root only if plugin and environ.get("LEM_TASK"). A shell outside a task loses the plugin version check | `src/lem/hooks/session.py:answer` (topic 6) |
| `test_the_line_names_the_half_behind_with_its_update[older-app]` | `tests/hooks/test_versions.py` | In src/lem/hooks/versions.py change APP_UPDATE to brew upgrade pySilver/tap/plugin. The notice gives the wrong command | `src/lem/hooks/versions.py:ordered` (topic 12) |
| `test_the_worker_sends_nothing_for_a_worktree_of_another_repository` | `tests/unit/addons/flow/test_corrections.py` | Omit common_dir(dot_git).parent == checkout. The worker sends a message from another repository | `src/lem/addons/corrections/switch.py:repository_uses_lem` (topic 3) |
| `test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-note]` | `tests/unit/asks/test_questions.py` | Lem approves a page after it discards the note on the Yes option. (*read.notes, pick.note or "") -> read.notes | `src/lem/app/asks/criteria_read.py:said_on` (topic 9) |
| `test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-page-lem-cannot-read]` | `tests/unit/asks/test_questions.py` | A page with a read fault can approve the criteria. if not text or read.faults: -> if not text: | `src/lem/app/asks/criteria_read.py:of_page` (topic 9) |
| `test_a_note_in_one_reply_is_not_dropped_by_a_yes_sent_in_a_later_one[a-yes-alone]` | `tests/unit/asks/test_questions.py` | Lem records No for a Yes in the Inbox without a note. The other row keeps a note and cannot check that approval | `src/lem/app/asks/criteria_read.py:of_inbox` (topic 5) |
| `test_questions[C170-session]` | `tests/unit/asks/test_questions.py` | The session loses the key to answer the terminal question. open=keys, -> open=(), | `src/lem/app/asks/show.py:listed` (topic 6) |
| `test_questions[C172-first-answer-stays]` | `tests/unit/asks/test_questions.py` | An Inbox reply replaces an earlier typed answer. The kept cases start with a page answer or an Inbox answer | `src/lem/model/asks/answering.py:answered_one` (topic 5) |
| `test_merge_duty_names_whom_the_server_merges_for[a conflict at another head]` | `tests/unit/board/duties/test_merge_duty.py` | The server skips an agent merge when the forge has a conflict on another head. or forge.conflicts(look, record): -> or record.task.slug in look.seen: | `src/lem/board/duties/merge.py:merger_of` (topic 6) |
| `test_merge_duty_names_whom_the_server_merges_for[the merge agent's read says merge]` | `tests/unit/board/duties/test_merge_duty.py` | The server skips all merges for the merge agent. The model accepts None | `src/lem/board/duties/merge.py:merger_of` (topic 6) |
| `test_door_lets_in_only_the_request_its_listener_reads[act-local]` | `tests/unit/board/service/test_read_contract.py` | The board refuses the owner's local click to open the task session. if len(named) != 1 or named[0] not in origins: -> if len(named) != 1 or named[0] not in origins or from_here(request): | `src/lem/board/listener.py:page_refusal` (topic 6) |
| `test_door_lets_in_only_the_request_its_listener_reads[door-no-login]` | `tests/unit/board/service/test_read_contract.py` | The tailnet door admits a request without a login. if not logins:\n        return ( -> if not logins:\n        return None\n        return ( | `src/lem/board/door.py:login_refusal` (topic 6) |
| `test_door_lets_in_only_the_request_its_listener_reads[door-owner]` | `tests/unit/board/service/test_read_contract.py` | The door refuses the owner with a valid login. if len(logins) > 1 or named != owner.strip().casefold(): -> if len(logins) >= 1 or named != owner.strip().casefold(): | `src/lem/board/door.py:login_refusal` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-answered]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-building]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-dropped]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-landed]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-landing]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-open]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-planned]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-queued]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-ready]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-resumed]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_routes_only_read_and_each_page_opens_on_each_state[pages-shaping]` | `tests/unit/board/service/test_read_contract.py` | A GET writes a last-view file into the task. Each removed state checks the workspace and home for writes | `src/lem/board/pages/stamps.py:read_by` (topic 6) |
| `test_each_wait_shows_once_with_the_whole_address_of_its_task_and_its_thread` | `tests/unit/board/service/test_waits_and_stream.py` | The interview hold links to the Inbox through a separate session notice. The interview question still waits in the terminal | `src/lem/board/views/waits/rows.py:wait` (topic 6) |
| `test_the_stream_sends_each_change_the_part_that_changed_and_a_ping_when_quiet` | `tests/unit/board/service/test_waits_and_stream.py` | Change action="replace" to action="remove" in the Turbo Stream. A change removes the task card from the board | `src/lem/board/pages/parts.py:change` (topic 6) |
| `test_a_moved_keg_hands_over_once_for_each_reason` | `tests/unit/board/test_server_start.py` | The Homebrew link moves to a new keg while the old keg stays. The old server skips the handover | `src/lem/board/replaced.py:replaced` (topic 6) |
| `test_replaces[another-install-at-a-lower-release-with-other-settings]` | `tests/unit/board/test_server_start.py` | An older install takes the server back when its settings differ. return release.newer(mine.version, theirs.version)\n    return settings_differ -> return settings_differ or release.newer(mine.version, theirs.version)\n    return settings_differ | `src/lem/board/install.py:replaces` (topic 6) |
| `test_replaces[the-same-install-with-another-commit]` | `tests/unit/board/test_server_start.py` | A new commit in the same package leaves the earlier build active. return settings_differ or mine != theirs\n\n\ndef named_replaces -> return settings_differ or mine.stamp != theirs.stamp\n\n\ndef named_replaces | `src/lem/board/install.py:replaces` (topic 6) |
| `test_replaces[the-same-install-with-another-stamp]` | `tests/unit/board/test_server_start.py` | The source files change in a checkout with no build commit. The old server stays active | `src/lem/board/install.py:replaces` (topic 6) |
| `test_replaces[the-same-install-with-other-settings]` | `tests/unit/board/test_server_start.py` | The same install keeps the previous door after a change. return settings_differ or mine != theirs\n\n\ndef named_replaces -> return mine != theirs\n\n\ndef named_replaces | `src/lem/board/install.py:replaces` (topic 6) |
| `test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[refused]` | `tests/unit/cli/test_uninstall_guards.py` | The uninstall deletes the remaining worktree after git refuses removal. The owner loses the changes that prevented removal | `src/lem/cli/uninstall/repos.py:removed_trees` (topic 2) |
| `test_with_no_terminal_or_after_his_no_nothing_is_removed[False-uninstall-unattended]` | `tests/unit/cli/test_uninstall_guards.py` | A pipe can supply all to the uninstall prompt. The command can then remove worktrees without a terminal | `src/lem/cli/uninstall/command.py:run` (topic 2) |
| `test_a_failed_inbox_withdrawal_keeps_the_approval_and_the_withdrawal_due[his-yes]` | `tests/unit/criteria/test_approve.py` | The owner approves the criteria. The write loses the answer and the withdrawal due on the Inbox ask | `src/lem/app/criteria/answer_yes.py:making` (topic 5) |
| `test_criteria_approve[C093-typed-yes-to-changed-bytes]` | `tests/unit/criteria/test_approve.py` | A typed Yes with an explicit file skips the shown digest. The page case uses the default path | `src/lem/app/criteria/approve.py:make` (topic 9) |
| `test_criteria_approve[C097-alone-of-their-request]` | `tests/unit/criteria/test_approve.py` | A daytime request from another person uses the night exception. Lem accepts an approval without the owner | `src/lem/model/criteria/alone_approval.py:of_the_day` (topic 9) |
| `test_criteria_approve[C097-owner-of-their-request]` | `tests/unit/criteria/test_approve.py` | Lem attributes the owner's approval of a fast request with no hold to itself. by=asked.by, -> by="lem" if not task.hold and asked.sheet.size == "small" else asked.by, | `src/lem/model/criteria/approve.py:approval_of` (topic 5) |
| `test_criteria_approve[C098-clear-read-of-the-current-text]` | `tests/unit/criteria/test_approve.py` | The clear read reports success and leaves no stored approval. approvals=(*criteria.approvals, approval), -> approvals=criteria.approvals if approval.by == 'read' else (*criteria.approvals, approval), | `src/lem/model/criteria/approve.py:recorded` (topic 5) |
| `test_criteria_approve[C100-second-approval]` | `tests/unit/criteria/test_approve.py` | A later approval loses the reference to the approval it replaces. replaces=before[-1].number if before else None, -> replaces=None, | `src/lem/model/criteria/approve.py:approval_of` (topic 5) |
| `test_criteria_change[C105-his-no-after-his-yes]` | `tests/unit/criteria/test_change.py` | The owner rejects a change after he approved another one. The rejected text stays in the criteria | `src/lem/model/asks/change_back.py:backed` (topic 5) |
| `test_the_contract_mark[a-changed-case-step-moves-it]` | `tests/unit/criteria/test_contract.py` | The mark keeps only the criterion title. A change to a case step leaves the old proof valid | `src/lem/model/criteria/contract.py:mark` (topic 1) |
| `test_the_criteria_reader[the-documented-form-reads-back]` | `tests/unit/criteria/test_contract.py` | Each new step erases the previous steps of the same criterion. The retained fence case has a single step | `src/lem/model/criteria/lines.py:worded` (topic 5) |
| `test_breaker[C103-document-under-its-number-and-one-hold]` | `tests/unit/criteria/test_decisions.py` | The breaker holds the task with an empty document. files.publish(here.folder / made.document, raw) -> files.publish(here.folder / made.document, b"") | `src/lem/app/decisions/breaker.py:kept` (topic 6) |
| `test_ladder[C106-two-personas-agree]` | `tests/unit/criteria/test_decisions.py` | The ladder reports agreement but loses the decision that the personas made. return marks.marked(book.added(record, taken, now), taken, now) -> return marks.marked(record, taken, now) if asked.by == 'personas' else marks.marked(book.added(record, taken, now), taken, now) | `src/lem/model/decisions/log.py:logged` (topic 5) |
| `test_checks_hold[c009-stopped-run]` | `tests/unit/landing/green/test_checks.py` | A stopped run can pass the merge check. Replace 'checked.outcome != "passed"' with 'checked.outcome in {"red", "refused"}' | `src/lem/model/landing/checks.py:holds` (topic 7) |
| `test_proof[c016-fails-on-the-branch]` | `tests/unit/landing/green/test_proof.py` | Lem records a failed branch test as a run without a problem. Replace 'checks_red.problem_of(passed, failed, carried, str(output))' with 'checks_red.problem_of(0, failed, carried, str(output))' | `src/lem/app/landing/checks_red_run.py:outcome` (topic 8) |
| `test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip-passes-on-the-base]` | `tests/unit/landing/green/test_review.py` | The pull request credits a test that passed on the base and failed on the tip. Replace 'run.red_on_base and run.green_on_tip' with 'run.red_on_base == run.green_on_tip' | `src/lem/app/landing/pr_criteria.py:proved` (topic 8) |
| `test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-reviewed-merge-is-another-tree]` | `tests/unit/landing/green/test_review.py` | The rebase uses the last commit to check the review. An intervening commit can change the tree | `src/lem/model/landing/base.py:judged` (topic 1) |
| `test_an_edit_of_the_settings_gets_the_full_set_at_the_least[c008-settings-edit-full-set]` | `tests/unit/landing/green/test_review.py` | The record says a settings edit needed only a read. Replace 'floor=floor_of(record, world, facts).kind' with 'floor="read"' | `src/lem/model/landing/review.py:decide` (topic 5) |
| `test_an_items_names_are_plain_file_names_in_the_backlog_folder[../../etc/passwd]` | `tests/unit/landing/test_filing_names.py` | An item name can contain a parent path and replace a file outside the backlog. Replace 'r"[^\\W_]+"' with 'r"[\\w./\\\\]+"' | `src/lem/model/landing/item_names.py:slug_of` (topic 4) |
| `test_an_items_names_are_plain_file_names_in_the_backlog_folder[/etc/passwd]` | `tests/unit/landing/test_filing_names.py` | An item name can contain a slash and select a path below a link. Replace 'r"[^\\W_]+"' with 'r"[\\w./\\\\]+"' | `src/lem/model/landing/item_names.py:slug_of` (topic 4) |
| `test_an_items_names_are_plain_file_names_in_the_backlog_folder[C:\\Users\\x\\y.py:f]` | `tests/unit/landing/test_filing_names.py` | This break admits both kinds of path separator. A backslash alone stays in a file name on macOS | `src/lem/model/landing/item_names.py:slug_of` (topic 4) |
| `test_an_items_names_are_plain_file_names_in_the_backlog_folder[a/b]` | `tests/unit/landing/test_filing_names.py` | An item name can follow a link below the backlog. Replace 'r"[^\\W_]+"' with 'r"[\\w./\\\\]+"' | `src/lem/model/landing/item_names.py:slug_of` (topic 4) |
| `test_forge_merge_answers_each_answer_has_its_result[behind]` | `tests/unit/landing/test_forge_merge_answers.py` | GitHub reports a stale base. Lem records a rule refusal and loses the approval | `src/lem/adapters/forge_gh_pulls.py:denied` (topic 5) |
| `test_forge_merge_answers_each_answer_has_its_result[branch rule]` | `tests/unit/landing/test_forge_merge_answers.py` | A branch rule can start a conflict round for the merge agent. Replace 'return MergeDenied(kind="rule", said=said)' with 'return MergeDenied(kind="base", said=said)' | `src/lem/adapters/forge_gh_pulls.py:denied` (topic 5) |
| `test_forge_merge_answers_each_answer_has_its_result[conflict]` | `tests/unit/landing/test_forge_merge_answers.py` | Lem records a conflict as a rule refusal. The merge agent misses its conflict round | `src/lem/adapters/forge_gh_pulls.py:denied` (topic 5) |
| `test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push[other-head]` | `tests/unit/landing/test_git_acts.py` | Lem can edit a foreign pull request after an earlier push. Replace 'if found.head != pushed' with 'if not pushed' | `src/lem/model/landing/propose.py:adopted` (topic 2) |
| `test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[a read that calls him]` | `tests/unit/landing/test_merge_authority.py` | The agent can merge despite its own call to the owner. Replace '(verdict and (read is None or read.verdict != "merge"), CALLS)' with '(verdict and read is None, CALLS)' | `src/lem/model/landing/merge_authority.py:authority` (topic 7) |
| `test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[a protected base]` | `tests/unit/landing/test_merge_evidence.py` | An approved merge can reach a protected base. Replace 'return guard or merge_recheck.refusal(record, world)' with 'return merge_recheck.refusal(record, world)' | `src/lem/model/landing/merge_evidence.py:base_side` (topic 7) |
| `test_merge_line_an_approval_behind_the_front_starts_no_run[at the front]` | `tests/unit/landing/test_merge_line.py` | The task at the front fails to start its recheck. Replace 'if holder is None or holder == record.task.slug:' with 'if holder is None:' | `src/lem/model/landing/merge_front.py:resumes` (topic 6) |
| `test_merge_line_every_other_merge_waits_for_the_front[the merge agent's merge at the front]` | `tests/unit/landing/test_merge_line.py` | The task at the front waits for itself at merge. Replace 'if holder is None or holder == slug:' with 'if holder is None:' | `src/lem/model/landing/front_refusal.py:refusal` (topic 6) |
| `test_merge_line_every_other_merge_waits_for_the_front[the merge agent's merge behind the front]` | `tests/unit/landing/test_merge_line.py` | The agent can merge another task before the recheck ends. Replace 'or front_refusal(record, world, stands=word(asked) or asked.standing)' with 'or (front_refusal(record, world, stands=word(asked) or asked.standing) if approved else None)' | `src/lem/model/landing/merge.py:decide` (topic 6) |
| `test_merge_line_the_task_at_the_front[the front merged, the next approval holds it]` | `tests/unit/landing/test_merge_line.py` | A task that landed can block the next approval. Replace 'frozenset(("open", "landing"))' with 'frozenset(("open", "landing", "landed"))' | `src/lem/model/landing/merge_front.py:waits` (topic 6) |
| `test_sessions[C181-board]` | `tests/unit/sessions/test_sessions.py` | Omit updated after a board open. The journal loses the owner's act | `src/lem/board/acts/going.py:opened` (topic 5) |
| `test_sessions[C181-open]` | `tests/unit/sessions/test_sessions.py` | Omit the return of the live session. A second open starts a second session for the same task | `src/lem/app/sessions/opening.py:opened_held` (topic 6) |
| `test_sessions[C2-job]` | `tests/unit/sessions/test_sessions.py` | Return pane in place of raise Unmarked(session). The job returns without the refusal | `src/lem/app/sessions/seen.py:marked` (topic 5) |
| `test_sessions[C2-task]` | `tests/unit/sessions/test_sessions.py` | Return pane in place of raise Unmarked(session). Lem logs a false close for a live task and retries the close | `src/lem/app/sessions/seen.py:marked` (topic 5) |
| `test_x079_the_copied_talk_writes_only_talk_md_in_the_state_folder` | `tests/unit/sessions/test_sessions.py` | Write to folder / 'task.json' in place of folder / TALK. The transcript replaces the task record | `src/lem/app/sessions/talking.py:written` (topic 5) |
| `test_init_keeps_the_owners_ignore_lines_and_adds_each_missing_line_of_lems_once` | `tests/unit/settings/test_init.py` | Read known lines only if ignore.is_symlink(). Initialization overwrites the owner's rules in a plain .gitignore | `src/lem/app/init/setup.py:ignored` (topic 4) |
| `test_init_takes_the_base_named_then_origins_default_never_the_checkouts_branch[origin-head]` | `tests/unit/settings/test_init.py` | Use main when origin names a default. Lem writes main in place of trunk | `src/lem/app/init/origin.py:default_branch` (topic 10) |
| `test_path_of_the_rulings_from_a_tasks_worktree_is_the_main_checkouts` | `tests/unit/settings/test_init.py` | Use places.top_of(place.folder()) as the checkout. The task can supply its own file for the rulings | `src/lem/cli/path/command.py:run` (topic 10) |
| `test_a_file_that_is_not_utf8_is_refused_by_name[local]` | `tests/unit/settings/test_load.py` | Read the local file as UTF-8 with errors='replace'. An invalid file supplies settings | `src/lem/settings/files.py:read` (topic 10) |
| `test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[base-main-home]` | `tests/unit/settings/test_load.py` | In src/lem/settings/personal.py set Home.branch to dict[str, object] with default {}. Lem accepts forbidden branch keys in the home file | `src/lem/settings/reading.py:check` (topic 10) |
| `test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[land-agent-home]` | `tests/unit/settings/test_load.py` | In src/lem/settings/personal.py set Home.branch to dict[str, object] with default {}. Lem accepts forbidden branch keys in the home file | `src/lem/settings/reading.py:check` (topic 10) |
| `test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[protected-main-home]` | `tests/unit/settings/test_load.py` | In src/lem/settings/personal.py set Home.branch to dict[str, object] with default {}. Lem accepts forbidden branch keys in the home file | `src/lem/settings/reading.py:check` (topic 10) |
| `test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent[home]` | `tests/unit/settings/test_load.py` | Skip the land.owner_said override in merged. The effective settings show agent when the owner's home file requires owner | `src/lem/settings/effective.py:merged` (topic 10) |
| `test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent[team-agent]` | `tests/unit/settings/test_load.py` | Drop mine and from own_land. pr_head.careful tells the owner that his files require him to merge an agent task | `src/lem/settings/landing.py:landing_of` (topic 10) |
| `test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent[team-and-local]` | `tests/unit/settings/test_load.py` | Set own_land=mine. The pull request attributes the owner's merge to his own files alone when the team says owner too | `src/lem/settings/landing.py:landing_of` (topic 10) |
| `test_a_command_refuses_a_folder_of_his_with_no_marker_and_writes_nothing[state]` | `tests/unit/settings/test_owned_folders.py` | Call folders.marked only when form(state) == 'empty'. Lem writes .gitignore in an unmarked state folder that contains the owner's file | `src/lem/store/guard.py:writable` (topic 4) |
| `test_a_hook_does_not_claim_a_folder_of_his_with_no_marker[home]` | `tests/unit/settings/test_owned_folders.py` | Refuse only folders with events.jsonl. Lem marks the owner's home or state folder that contains notes.txt | `src/lem/hooks/marker.py:ours` (topic 4) |
| `test_a_hook_does_not_claim_a_folder_of_his_with_no_marker[state]` | `tests/unit/settings/test_owned_folders.py` | Refuse only folders with events.jsonl. Lem marks the owner's home or state folder that contains notes.txt | `src/lem/hooks/marker.py:ours` (topic 4) |
| `test_a_default_that_leaves_lems_line_alone_in_a_linked_file_keeps_the_link` | `tests/unit/settings/test_set.py` | Use emptied and (edit.scope == places.Scope.local or not edit.path.is_symlink()). A reset removes the owner's link in the repository | `src/lem/settings/edit.py:written` (topic 4) |
| `test_a_link_the_set_cannot_follow_is_refused_and_nothing_changes[broken]` | `tests/unit/settings/test_set.py` | Unlink a local symlink when path.exists() is false before the team-file check. A set erases a broken link or one in a loop | `src/lem/settings/edit.py:unshared` (topic 4) |
| `test_a_link_the_set_cannot_follow_is_refused_and_nothing_changes[loop]` | `tests/unit/settings/test_set.py` | Unlink a local symlink when path.exists() is false before the team-file check. A set erases a broken link or one in a loop | `src/lem/settings/edit.py:unshared` (topic 4) |
| `test_a_set_keeps_the_owners_comments_and_other_keys_byte_for_byte` | `tests/unit/settings/test_set.py` | After tomlkit.dumps(doc), replace each line with line.partition(' #')[0] if it contains '='. The rewrite erases an inline comment on an existing key | `src/lem/settings/edit.py:changed` (topic 4) |
| `test_a_set_through_a_linked_local_file_writes_its_target_and_keeps_the_link` | `tests/unit/settings/test_set.py` | After tomlkit.dumps(doc), replace each line with line.partition(' #')[0] if it contains '='. The rewrite erases an inline comment on an existing key | `src/lem/settings/edit.py:changed` (topic 4) |
| `test_a_tasks_branch_sets_none_of_the_rules_it_is_judged_by` | `tests/unit/settings/test_team_file.py` | Take checks from files.read(checkout / places.TEAM, name) before conversion. A task branch replaces the required make test with true | `src/lem/settings/load.py:team_of` (topic 10) |
| `test_a_write_that_keeps_an_ended_status_still_goes[answered]` | `tests/unit/store/test_ended_write.py` | Return record before the write if status in ENDED, changed.task == task, changed.landing == record.landing and len(changed.journal) > len(record.journal). The store drops a journal entry | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_keeps_an_ended_status_still_goes[dropped]` | `tests/unit/store/test_ended_write.py` | Return record before the write if status in ENDED, changed.task == task, changed.landing == record.landing and len(changed.journal) > len(record.journal). The store drops a journal entry | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_keeps_an_ended_status_still_goes[landed]` | `tests/unit/store/test_ended_write.py` | Return record before the write if status in ENDED, changed.task == task, changed.landing == record.landing and len(changed.journal) > len(record.journal). The store drops a journal entry | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-landing]` | `tests/unit/store/test_ended_write.py` | Add and after != 'landing' to the guard. The store lets a writer reopen an ended task as landing | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-open]` | `tests/unit/store/test_ended_write.py` | Add and after != 'open' to the guard. The store lets a writer reopen an ended task as open | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-planned]` | `tests/unit/store/test_ended_write.py` | Add and after != 'planned' to the guard. The store lets a writer reopen an ended task as planned | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-queued]` | `tests/unit/store/test_ended_write.py` | Add and after != 'queued' to the guard. The store lets a writer reopen an ended task as queued | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-ready]` | `tests/unit/store/test_ended_write.py` | Add and after != 'ready' to the guard. The store lets a writer reopen an ended task as ready | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-shaping]` | `tests/unit/store/test_ended_write.py` | Add and after != 'shaping' to the guard. The store lets a writer reopen an ended task as shaping | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-landing]` | `tests/unit/store/test_ended_write.py` | Add and after != 'landing' to the guard. The store lets a writer reopen an ended task as landing | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-open]` | `tests/unit/store/test_ended_write.py` | Add and after != 'open' to the guard. The store lets a writer reopen an ended task as open | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-planned]` | `tests/unit/store/test_ended_write.py` | Add and after != 'planned' to the guard. The store lets a writer reopen an ended task as planned | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-queued]` | `tests/unit/store/test_ended_write.py` | Add and after != 'queued' to the guard. The store lets a writer reopen an ended task as queued | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-ready]` | `tests/unit/store/test_ended_write.py` | Add and after != 'ready' to the guard. The store lets a writer reopen an ended task as ready | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[dropped-shaping]` | `tests/unit/store/test_ended_write.py` | Add and after != 'shaping' to the guard. The store lets a writer reopen an ended task as shaping | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-landing]` | `tests/unit/store/test_ended_write.py` | Add and after != 'landing' to the guard. The store lets a writer reopen an ended task as landing | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-open]` | `tests/unit/store/test_ended_write.py` | Add and after != 'open' to the guard. The store lets a writer reopen an ended task as open | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-planned]` | `tests/unit/store/test_ended_write.py` | Add and after != 'planned' to the guard. The store lets a writer reopen an ended task as planned | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-queued]` | `tests/unit/store/test_ended_write.py` | Add and after != 'queued' to the guard. The store lets a writer reopen an ended task as queued | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-ready]` | `tests/unit/store/test_ended_write.py` | Add and after != 'ready' to the guard. The store lets a writer reopen an ended task as ready | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[landed-shaping]` | `tests/unit/store/test_ended_write.py` | Add and after != 'shaping' to the guard. The store lets a writer reopen an ended task as shaping | `src/lem/store/tasks.py:update_held` (topic 5) |
| `test_keep_days_come_from_the_local_file_before_the_teams[10-3-kept0]` | `tests/unit/store/test_keep_days.py` | Use max(loaded.settings.state.keep_days, team_of(checkout).state.keep_days). The team's longer period defeats the local value | `src/lem/app/retention_days.py:kept` (topic 10) |
| `test_keep_days_come_from_the_local_file_before_the_teams[10-None-kept2]` | `tests/unit/store/test_keep_days.py` | Use State().keep_days and DEFAULT unless loaded.sources.get(KEY) == str(LOCAL). The team value disappears when the local file omits the key | `src/lem/app/retention_days.py:kept` (topic 10) |
| `test_prune[c090_a_link_to_a_path_outside_the_state_folder_stays_with_its_target]` | `tests/unit/store/test_prune.py` | Call self.unlinked(path) on a link inside the task. The owner's link disappears | `src/lem/store/retention/files.py:Removal.inside` (topic 4) |
| `test_prune[c091_a_task_whose_record_does_not_read_keeps_its_panel]` | `tests/unit/store/test_prune.py` | When writable returns None, retry tasks.read(top, name). Return True on Refusal | `src/lem/store/retention/live.py:ended` (topic 5) |
| `test_store[c081_a_corrupt_record_is_refused_as_unread_and_every_refuses]` | `tests/unit/store/test_store.py` | Reraise Unread if type(error.__cause__) is msgspec.DecodeError. A truncated file causes a fault | `src/lem/store/tasks.py:read` (topic 6) |
| `test_store[c082_a_naive_time_is_a_fault_and_no_record_is_written]` | `tests/unit/store/test_store.py` | Write msgspec.json.format(msgspec.json.encode(first), indent=2) plus a newline in place of encode(first). The store accepts an opening time without a zone | `src/lem/store/tasks.py:create` (topic 5) |
| `test_store[c083_a_record_of_another_form_is_refused_for_writes_and_keeps_its_bytes]` | `tests/unit/store/test_store.py` | Pass forms.SCHEMA in place of record.schema. The store can overwrite a record of another form | `src/lem/store/tasks.py:writable` (topic 5) |
| `test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-apart]` | `tests/unit/task/test_feature_git_acts.py` | Return start when sync_merge finds no merge. A sync resets a builder's commit after the branches diverge | `src/lem/app/tasks/sync_tip.py:own_merge` (topic 2) |
| `test_moves[C074]` | `tests/unit/task/test_moves.py` | Return None for a start over in ENDED. A repeat move to answered with a report can log a false start over on an ended task | `src/lem/model/task/table.py:refusal` (topic 5) |
| `test_moves[C075]` | `tests/unit/task/test_moves.py` | Remove now not in LANDING. An extra start over on ready can archive reviews and clear the approval | `src/lem/model/task/table.py:landing_refusal` (topic 5) |
| `test_a_backlog_item_an_ended_task_started_from_is_claimed_by_the_new_task[answered]` | `tests/unit/task/test_open.py` | After the holder check, set backlog_item=None when any other task names the same path. The new record loses its source | `src/lem/model/task/claim.py:claimed` (topic 5) |
| `test_a_backlog_item_an_ended_task_started_from_is_claimed_by_the_new_task[dropped]` | `tests/unit/task/test_open.py` | After the holder check, set backlog_item=None when any other task names the same path. The new record loses its source | `src/lem/model/task/claim.py:claimed` (topic 5) |
| `test_a_backlog_item_an_ended_task_started_from_is_claimed_by_the_new_task[landed]` | `tests/unit/task/test_open.py` | After the holder check, set backlog_item=None when any other task names the same path. The new record loses its source | `src/lem/model/task/claim.py:claimed` (topic 5) |
| `test_a_fresh_worktree_is_cut_on_the_tasks_branch_from_origins_base_after_a_fetch` | `tests/unit/task/test_worktree.py` | Call given.git.fast_forward(checkout, start) in fetched when the tips of HEAD and start differ. A request for a worktree moves the main checkout | `src/lem/app/tasks/heads.py:fetched` (topic 2) |
| `test_a_plain_folder_at_the_path_is_refused_with_no_fetch_no_branch_and_no_worktree` | `tests/unit/task/test_worktree.py` | Allow found is None in on_branch. Lem gives the builder a plain folder in the main checkout | `src/lem/app/tasks/heads.py:on_branch` (topic 13) |
| `test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[asked-main]` | `tests/unit/task/test_worktree.py` | Take record.task.branch before asked. The request names main | `src/lem/app/tasks/where.py:named` (topic 2) |
| `test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[detached]` | `tests/unit/task/test_worktree.py` | Allow found is None in on_branch. Lem gives the builder a detached worktree | `src/lem/app/tasks/heads.py:on_branch` (topic 13) |
| `test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[main]` | `tests/unit/task/test_worktree.py` | Skip on_branch when heads.branch_on(path) == team.branch.base. The builder gets a worktree on the base | `src/lem/app/tasks/worktree.py:made` (topic 13) |
| `test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-no-merge]` | `tests/unit/landing/green/test_review.py` | Take a rebase for which git showed no merge of the reviewed tip as carried (after.reviewed is None or rebased.carried(...)). The review carries onto the new tip (this repair's run) | `src/lem/model/landing/base.py:judged` (topic 1) |
| `test_one_must_fix_for_each_file_whose_lowered_bars_the_review_does_not_hold` | `tests/unit/landing/test_review.py` | Count the files of lowered bars not held by their folder. Two such files in one folder need one must-fix only (this repair's run) | `src/lem/model/landing/review_form.py:bar_refused` (topic 1) |
| `test_a_failed_inbox_withdrawal_keeps_the_approval_and_the_withdrawal_due[alone]` | `tests/unit/criteria/test_approve.py` | Write his Yes on the criteria wait for an approval without him (asked.by in ENDS_WAIT for asked.by == OWNER). The record says he answered a question he never saw (this repair's run) | `src/lem/model/criteria/approve.py:approved` (topic 9) |
| `test_the_contract_mark[a-changed-criterion-moves-it]` | `tests/unit/criteria/test_contract.py` | Drop the first line of each expected text before the mark. A changed sentence of a criterion with a case leaves the mark as it was (this repair's run) | `src/lem/model/criteria/contract.py:mark` (topic 1) |
| `test_cli[C203-returned-fault]` | `tests/unit/cli/test_commands.py` | Give exit 0 to an envelope that carries a fault (return DONE for return FAILED). An agent or a check reads a failed step as done (this repair's run) | `src/lem/cli/output.py:exit_code` (topic 7) |
| `test_cli[C203-wrong-call]` | `tests/unit/cli/test_commands.py` | Give exit 0 to a call with a wrong word or option (return output.DONE for return wrong.exit_code). An agent or a check takes the step it never ran as done (this repair's run) | `src/lem/cli/lazy.py:clicked` (topic 7) |
| `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` | `tests/browser/test_panel_screens.py` | Give raw HTML of a task Markdown file to the page as it is (return Vo(e)??e for return Vo(e)??Z(e)). Its script runs in his board page and can post the session act without his click, against the ruling that only his own act selects a session (this repair's run) | `skills/lem/assets/vendor/board-app.js` (topic 6) |

**Where this repair's runs and the lens-holes read disagree.** Seven inputs that the read gave
another catcher, or no topic, fail alone on a break of this repair, a break of another line than
the read's: `c007-no-merge` of the carry case, `test_one_must_fix_for_each_file_whose_lowered_bars_the_review_does_not_hold`,
the row `alone` of the failed Inbox withdrawal, `a-changed-criterion-moves-it` of the contract's
mark, `C203-returned-fault` and `C203-wrong-call` of `test_cli`, and the browser case of the
artifacts tab. The runs decide: each came back. The two rows of `test_cli` reach topic 7 by the
record's own line of that test, which keeps its rows of a refusal and a not-ok envelope that exit
0. The browser case reaches topic 6: a script in a task's Markdown that the board runs can post
the session act, which only his own click may take; the whole browser level of a969e85d9 on that
break failed only this case (`1 failed, 15 passed in 76.90s`). The break of the plugin's name
(`sal-plugin-name`), which the five fast levels do not fail, fails the kept journey
`tests/journeys/test_plugin_agents.py` (`1 failed in 0.32s`, clean `1 passed in 0.24s`), so
`tests/journeys/test_plugin_load.py` did not come back for it; it came back on another break, of
`hooks/run` ("The breaks of review 9 and the owner's repair at round 11").

**Every break and its result.**

| Batch | Break | File and line | Failed on the branch | Last line |
|---|---|---|---|---|
| review2 | `r2-team-text-none` | `src/lem/hooks/team_file.py:54` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[no_commit_of_the_file]`, and 2 more | `3 failed, 7 passed in 5.01s` |
| review2 | `r2-marked-no-raise` | `src/lem/app/sessions/seen.py:95` | `unit/sessions/test_sessions.py::test_sessions[C2-job]`, and 1 more | `2 failed, 11 passed in 3.87s` |
| review2 | `r2-unattended` | `src/lem/cli/uninstall/command.py:97` | `unit/cli/test_uninstall_guards.py::test_with_no_terminal_or_after_his_no_nothing_is_removed[False-uninstall-unattended]` | `1 failed, 15 passed in 2.08s` |
| review2 | `r2-door-no-login` | `src/lem/board/door.py:59` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-no-login]` | `1 failed, 8 passed, 2 warnings in 2.48s` |
| review2 | `r2-said-on-note` | `src/lem/app/asks/criteria_read.py:38` | `unit/asks/test_questions.py::test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-note]` | `1 failed, 4 passed in 1.17s` |
| review2 | `r2-of-page-faults` | `src/lem/app/asks/criteria_read.py:49` | `unit/asks/test_questions.py::test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-page-lem-cannot-read]` | `1 failed, 4 passed in 1.45s` |
| late | `late-only-waiting-asks` | `src/lem/app/asks/inbox_thread.py:86` | `unit/asks/test_questions.py::test_his_words_in_a_late_inbox_answer_reach_the_session_once` | `1 failed, 1485 passed, 8 warnings in 57.53s` |
| parts | `t1-check-failed` | `src/lem/model/landing/green_checks.py:45` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c002-red]`, and 6 more | `7 failed, 186 passed in 3.54s` |
| parts | `t1-must-fix` | `src/lem/model/landing/green_review.py:69` | `unit/addons/outside/test_review_stop_delivery.py::test_an_open_task_shows_the_way_to_restore_its_review_stop_after_an_update[stop]`, and 8 more | `9 failed, 183 passed in 3.50s` |
| parts | `t1-criterion-changed` | `src/lem/model/landing/green.py:168` | `model/test_green.py::test_a_criterion_changed_with_no_decision_behind_it_is_a_reason_in_its_own_words`, and 3 more | `4 failed, 190 passed in 3.48s` |
| parts | `t1-bar-no-reason` | `src/lem/model/landing/bar.py:100` | `unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides` | `1 failed, 52 passed in 1.07s` |
| parts | `t1-bar-reason-not-held` | `src/lem/model/landing/bar.py:100` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c004-no-verdict-fast]`, and 11 more | `12 failed, 41 passed in 1.19s` |
| parts | `t2-push` | `src/lem/app/landing/propose.py:169` | `unit/landing/test_autonomous_pull.py::test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges[auto]`, and 2 more | `3 failed in 1.16s` |
| parts | `t2-merge-base-moved` | `src/lem/model/landing/merge_evidence.py:90` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | `1 failed, 1485 passed, 8 warnings in 52.50s` |
| parts | `t2-removed-worktree-or-branch` | `src/lem/model/landing/clean.py:200` | `histories/test_endings.py::test_a_task_that_ended_before_its_request_loses_only_its_worktree[answered-the`, and 6 more | `7 failed, 3 passed in 1.50s` |
| parts | `t2-protected-branch` | `src/lem/model/landing/invariants.py:35` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]`, and 6 more | `7 failed, 75 passed in 8.82s` |
| parts | `t3-worker` | `src/lem/addons/corrections/worker.py:62` | `unit/addons/flow/test_corrections.py::test_the_repositorys_own_yes_sends_nothing`, and 1 more | `2 failed, 4 passed in 1.00s` |
| parts | `t3-hook` | `src/lem/hooks/machine_yes.py:18` | `hooks/test_machine_yes.py::test_the_hook_and_the_app_say_yes_to_the_same_machine_files[no]`, and 1 more | `2 failed, 6 passed in 0.72s` |
| parts | `t4-file-in-repo` | `src/lem/app/init/setup.py:96` | `unit/settings/test_init.py::test_init_refuses_a_settings_file_that_exists_and_changes_nothing` | `1 failed, 1485 passed, 8 warnings in 57.09s` |
| parts | `t4-settings` | `src/lem/settings/edit.py:75` | `unit/settings/test_set.py::test_a_wrong_value_already_in_the_file_is_refused_and_the_file_stays`, and 7 more | `8 failed, 12 passed in 1.76s` |
| parts | `t4-home` | `src/lem/kernel/folders.py:59` | `unit/settings/test_owned_folders.py::test_a_command_refuses_a_folder_of_his_with_no_marker_and_writes_nothing[home]` | `1 failed, 552 passed, 5 warnings in 31.12s` |
| parts | `t4-skill-name` | `skills/lem-panel/SKILL.md:2` | `hooks/test_plugin_shape.py::test_the_skill_and_agent_names_are_local_to_lem`, and 1 more | `2 failed, 1484 passed, 8 warnings in 57.08s` |
| parts | `t5-decisions` | `src/lem/model/decisions/book.py:66` | `unit/asks/test_change_ask.py::test_a_change_of_his_help_and_its_one_yes_or_no_are_one_write`, and 17 more | `18 failed, 28 passed in 3.46s` |
| parts | `t5-approved-criteria` | `src/lem/model/criteria/plan.py:43` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones`, and 2 more | `3 failed, 3 passed in 1.61s` |
| parts | `t5-second-task-same-name` | `src/lem/store/tasks.py:83` | `unit/store/test_store.py::test_store[c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole]` | `1 failed, 378 passed, 5 warnings in 24.45s` |
| parts | `t5-stale-write` | `src/lem/store/tasks.py:102` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, and 2 more | `3 failed, 233 passed in 7.72s` |
| parts | `t5-read-outside-lock` | `src/lem/store/tasks.py` | not run: the text is not in the file (2 matches of old) |  |
| parts | `t6-ruling-cronn` | `src/lem/cli/doctor/tool_words.py:178` | `unit/settings/doctor/test_tools.py::test_cronn_is_optional_for_the_night_and_the_retro_and_names_its_formula` | `1 failed, 1485 passed, 8 warnings in 40.27s` |
| parts | `t7-checks-not-passed` | `src/lem/model/landing/checks.py:122` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip]`, and 2 more | `3 failed, 61 passed in 3.13s` |
| parts | `t7-person-should-merge` | `src/lem/model/landing/merge.py:103` | `unit/landing/test_autonomous_pull.py::test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not[auto]`, and 2 more | `3 failed, 54 passed in 3.13s` |
| parts | `t8-passes-on-base` | `src/lem/model/landing/green_checks.py:53` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-passes-on-the-base]` | `1 failed, 193 passed in 3.60s` |
| parts | `t8-another-criterion` | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]`, and 1 more | `2 failed, 21 passed in 1.29s` |
| parts | `t8-verdict-ignored` | `src/lem/model/landing/green_proof.py:150` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-base-exit]`, and 10 more | `11 failed, 186 passed in 3.38s` |
| parts | `t9-decision-without-him` | `src/lem/model/criteria/alone_approval.py:98` | `unit/owner/test_autonomous_asks.py::test_a_task_with_him_refuses_alone_and_names_why_and_the_fix` | `1 failed, 2 passed in 0.93s` |
| parts | `t9-missing-from-pr` | `src/lem/app/landing/pr_decisions.py:100` | `unit/landing/test_short_body.py::test_criterion_5_a_decision_after_the_proposal_goes_into_the_fold_as_its_line`, and 1 more | `2 failed, 10 passed in 1.18s` |
| parts | `t10-branch-file` | `src/lem/settings/base.py:131` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[a_base_that_names_another]`, and 5 more | `6 failed, 10 passed in 4.23s` |
| parts | `t10-default-nobody-chose` | `src/lem/settings/load.py:112` | `unit/settings/test_load.py::test_team_of_reads_the_teams_file_and_base_of_names_the_base` | `1 failed, 40 passed in 5.75s` |
| parts | `t11-hook-hangs` | `src/lem/hooks/claims.py:43` | `unit/sessions/test_hook_rules.py::test_one_message_is_claimed_once_and_a_stale_claim_gives_way` | `1 failed in 0.63s` |
| parts | `t11-hook-slows` | `src/lem/hooks/corrections.py:18` | `unit/addons/flow/test_corrections.py::test_the_hooks_reach_no_writer_of_lems_home`, and 3 more | `4 failed, 1482 passed, 8 warnings in 40.56s` |
| parts | `t11-app-exit` | `src/lem/hooks/main.py:94` | `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0` | `1 failed, 2 passed in 0.66s` |
| parts | `t11-wrapper-exit` | `hooks/run:66` | `hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read` | `1 failed, 1485 passed, 8 warnings in 40.01s` |
| parts | `t12-release` | `src/lem/kernel/release.py:28` | `unit/board/duties/test_wakes.py::test_a_task_begun_two_releases_back_is_woken_for_its_conflict_and_its_merge`, and 20 more | `21 failed, 1465 passed, 8 warnings in 39.53s` |
| parts | `t12-hook-starts` | `src/lem/hooks/serve.py:40` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | `1 failed in 0.61s` |
| parts | `t12-marketplace-tag` | `.claude-plugin/marketplace.json` | not run: the text is not in the file (0 matches of old) |  |
| parts | `t12-hooks-manifest` | `hooks/hooks.json:8` | `hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags`, and 1 more | `2 failed, 1484 passed, 8 warnings in 38.53s` |
| parts | `t13-branch-not-owned` | `src/lem/app/landing/stop_files.py:112` | `unit/landing/test_stop_merge.py::test_a_worktree_off_the_task_branch_cannot_file_or_push[None]`, and 1 more | `2 failed, 14 passed in 3.68s` |
| parts | `t13-git-elsewhere` | `src/lem/app/init/origin.py:47` | `unit/settings/test_init.py::test_origin_is_the_checkouts_own_whatever_the_environment_names` | `1 failed, 4 passed in 2.32s` |
| parts | `t2-merge-head-moved` | `src/lem/model/landing/merge_evidence.py:97` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | `1 failed, 1485 passed, 8 warnings in 37.72s` |
| parts | `t7-protected-merge-guard` | `src/lem/model/landing/merge_evidence.py:140` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | `1 failed, 33 passed in 2.34s` |
| parts | `two-release-went-on` | `src/lem/store/tasks.py:140` | `unit/store/test_release_pair.py::test_release_pair[c084_a_rich_record_of_before_reads_and_a_write_keeps_each_key_path]` | `1 failed, 227 passed in 7.36s` |
| parts | `re-c23-resumes-front` | `src/lem/model/landing/merge_front.py:135` | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run` | `1 failed, 1 passed in 0.70s` |
| parts | `re-d12-follow-main` | `src/lem/app/landing/merge_world.py:88` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed in 0.98s` |
| parts | `re-d13-follow-linked` | `src/lem/app/landing/merge_world.py:91` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed in 1.01s` |
| parts | `re-t3-k01-keep-days-team` | `src/lem/app/retention_days.py:21` | `unit/store/test_keep_days.py::test_keep_days_come_from_the_local_file_before_the_teams[3-10-kept0]` | `1 failed, 13 passed in 1.98s` |
| parts | `base-t11-wrapper-exit` | `hooks/run:66` | `hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read` | `1 failed, 1485 passed, 8 warnings in 39.18s` |
| fixups | `t5-read-outside-lock-again` | `src/lem/store/tasks.py:99` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, and 1 more | `2 failed, 268 passed in 7.23s` |
| fixups | `t12-marketplace-tag-now` | `.claude-plugin/marketplace.json:13` | `release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` | `1 failed, 1622 passed, 8 warnings in 38.67s` |
| fixups | `d22-git-timeout-empty-again` | `src/lem/adapters/git_cli_shell.py:82` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[git-absent]`, and 1 more | `2 failed, 2 passed in 0.82s` |
| fixups | `t3-s02-change-now-outside-lock` | `src/lem/store/tasks.py:119` | `unit/landing/test_early_read_starts.py::test_a_write_of_the_session_during_the_checks_is_kept_beside_the_checks_own[a-wait-at-the-gate]`, and 3 more | `4 failed, 4 passed in 1.59s` |
| fixups | `t3-s07-every-skips-unread-again` | `src/lem/store/task_file.py:26` | `unit/store/test_store.py::test_store[c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task]`, and 5 more | `6 failed, 127 passed in 6.21s` |
| fixups2 | `t3-s23-update-writes-newer-again` | `src/lem/store/tasks.py:100` | `unit/store/test_store.py::test_store[c083_a_record_of_a_newer_release_is_refused_for_writes_and_keeps_its_bytes]`, and 1 more | `2 failed, 268 passed in 7.18s` |
| fixups2 | `t3-p02-version-without-before-again` | `.claude-plugin/plugin.json:3` | `contract/test_open_line_read_by_release.py::test_the_release_before_reads_the_records_and_what_waits_beside_a_line_of_an_open`, and 2 more | `3 failed, 1616 passed, 8 warnings in 36.22s` |
| fixups2 | `t3-i07-worktree-is-checkout-again` | `src/lem/store/places.py:118` | `unit/task/test_open.py::test_from_a_tasks_worktree_the_state_is_the_main_checkouts` | `1 failed, 519 passed, 5 warnings in 16.83s` |
| fixups2 | `t3-g03-g04-raw-env-again` | `src/lem/adapters/git_cli_shell.py:80` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_COMMON_DIR-said]`, and 3 more | `4 failed, 311 passed, 5 warnings in 14.92s` |
| fixups2 | `t4-v-records-again` | `src/lem/hooks/session.py:76` | `hooks/test_versions.py::test_on_two_versions_the_real_session_start_says_the_line_and_records_nothing` | `1 failed, 2 passed in 0.82s` |
| holes-tip | `t4-pr-lay-all-with-extra` | `src/lem/app/landing/checks_red_run.py:332` | `journeys/landing/test_base_broken.py::test_criterion_3_the_repair_of_the_named_test_passes_done_and_the_checks`, and 5 more | `6 failed, 1620 passed, 8 warnings in 44.63s` |
| holes-tip | `t4-pkg-hooks-with-extra` | `pyproject.toml:128` | `release/test_package.py::test_both_archives_contain_the_plugin_files_and_the_wheel_its_commands` | `1 failed, 1619 passed, 8 warnings in 37.86s` |
| board-sessions | `board-sessions-md-his-reason` | `src/lem/model/owner/merging.py:94` | `unit/owner/test_waiting.py::test_a_new_criteria_approval_gives_the_merge_to_the_owner` | `1 failed, 11 passed in 1.70s` |
| board-sessions | `board-sessions-open-second-session` | `src/lem/app/sessions/opening.py:78` | none of the five fast levels | `1486 passed, 8 warnings in 39.15s` |
| board-sessions | `board-sessions-carries-none` | `src/lem/app/sessions/seen.py:57` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-ask]`, and 12 more | `13 failed, 18 passed in 2.14s` |
| board-sessions | `board-sessions-talk-no-guard` | `src/lem/app/sessions/talking.py:97` | none of the five fast levels | `1486 passed, 8 warnings in 37.68s` |
| board-sessions | `board-sessions-ignore-empty` | `src/lem/store/guard.py:42` | `unit/addons/outside/test_experts.py::test_brief_and_shared_pick`, and 1 more | `2 failed, 435 passed, 5 warnings in 19.20s` |
| landing-merge | `landing-merge-forge-behind-as-rule` | `src/lem/adapters/forge_gh_pulls.py:204` | none of the five fast levels | `1486 passed, 8 warnings in 39.29s` |
| landing-merge | `landing-merge-inv-base-deletes` | `src/lem/model/landing/invariants.py:31` | `model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes` | `1 failed, 1485 passed, 8 warnings in 40.51s` |
| landing-merge | `landing-merge-inv-base-pushes` | `src/lem/model/landing/invariants.py:31` | `unit/landing/test_git_acts.py::test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing[base]`, and 1 more | `2 failed, 80 passed in 5.57s` |
| landing-merge | `landing-merge-inv-protected-merges` | `src/lem/model/landing/invariants.py:35` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | `1 failed, 81 passed in 5.71s` |
| landing-merge | `landing-merge-inv-protected-deletes` | `src/lem/model/landing/invariants.py:35` | `model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes` | `1 failed, 1485 passed, 8 warnings in 38.17s` |
| landing-merge | `landing-merge-inv-protected-pushes` | `src/lem/model/landing/invariants.py:35` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]`, and 5 more | `6 failed, 76 passed in 5.74s` |
| landing-merge | `landing-merge-adopt-with-no-push` | `src/lem/model/landing/propose.py:94` | `unit/landing/test_stop_merge.py::test_a_pull_request_somebody_else_opened_on_the_branch_is_refused_before_any_write` | `1 failed, 27 passed in 3.96s` |
| landing-merge | `landing-merge-clean-base-in-tip` | `src/lem/model/landing/clean.py:181` | `histories/test_endings.py::test_a_request_closed_on_the_forge_drops_the_task_and_its_cleanup_keeps_his_commits`, and 2 more | `3 failed in 0.72s` |
| landing-merge | `landing-merge-approved-flag` | `src/lem/model/landing/merge.py:233` | `histories/test_owner_merge.py::test_his_word_refused_for_the_base_stands_and_the_server_requires_new_checks` | `1 failed, 36 passed in 2.42s` |
| landing-merge | `landing-merge-owner-protected-base` | `src/lem/model/landing/merge_evidence.py:142` | none of the five fast levels | `1486 passed, 8 warnings in 36.61s` |
| landing-merge | `landing-merge-intent-by-merger` | `src/lem/model/landing/merge_call.py:102` | `unit/landing/test_owner_word_proof.py::test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`, and 2 more | `3 failed, 13 passed in 2.39s` |
| landing-merge | `landing-merge-front-lets-merger-by` | `src/lem/model/landing/merge_front.py:157` | none of the five fast levels | `1486 passed, 8 warnings in 39.34s` |
| landing-merge | `landing-merge-inv-target-any` | `src/lem/model/landing/invariants.py:51` | `model/test_reconcile.py::test_an_intent_is_replaced_only_by_what_the_forge_shows` | `1 failed, 1485 passed, 8 warnings in 38.67s` |
| landing-merge | `landing-merge-reconcile-base-of-pull` | `src/lem/model/landing/reconcile.py:134` | `model/test_reconcile.py::test_an_intent_is_replaced_only_by_what_the_forge_shows` | `1 failed, 1485 passed, 8 warnings in 38.19s` |
| landing-green | `landing-green-holds-new-tip` | `src/lem/model/landing/checks.py:106` | `histories/test_run_counts.py::test_a_green_run_whose_base_moved_with_a_conflict_runs_again_on_the_new_base` | `1 failed, 68 passed in 2.78s` |
| landing-green | `landing-green-holds-stopped-run` | `src/lem/model/landing/checks.py:122` | none of the five fast levels | `1486 passed, 8 warnings in 37.39s` |
| landing-green | `landing-green-holds-criteria-moved` | `src/lem/model/landing/checks.py:143` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | `1 failed, 58 passed in 2.76s` |
| landing-green | `landing-green-write-digest-ignored` | `src/lem/model/landing/checks.py:208` | `unit/landing/green/test_checks.py::test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take` | `1 failed, 7 passed in 1.20s` |
| landing-green | `landing-green-write-red-not-kept` | `src/lem/app/landing/checks_criteria.py:162` | `unit/landing/test_early_read_starts.py::test_a_write_of_the_session_during_the_checks_is_kept_beside_the_checks_own[the-criteria-s-run]` | `1 failed, 4 passed in 1.03s` |
| landing-green | `landing-green-plan-added-criterion` | `src/lem/model/criteria/plan.py:40` | `unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion` | `1 failed, 5 passed in 1.47s` |
| landing-green | `landing-green-plan-size-ignored` | `src/lem/model/criteria/plan.py:56` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | `1 failed, 5 passed in 1.43s` |
| landing-green | `landing-green-plan-reworded-same-length` | `src/lem/model/criteria/plan.py:43` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | `1 failed, 5 passed in 1.42s` |
| landing-green | `landing-green-plan-changes-not-applied` | `src/lem/model/decisions/changes.py:86` | `unit/board/duties/test_retention.py::test_an_old_task_keeps_its_documents_its_approval_and_the_change_after_it`, and 1 more | `2 failed, 138 passed in 3.89s` |
| landing-green | `landing-green-proof-branch-failure-ignored` | `src/lem/model/landing/checks_red.py:113` | `unit/landing/test_base_broke_checks.py::test_a_test_green_at_the_pass_s_end_keeps_the_check_s_own_refusal`, and 5 more | `6 failed, 10 passed in 1.15s` |
| landing-green | `landing-green-proof-base-pass-ignored` | `src/lem/model/landing/checks_red.py:120` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]`, and 3 more | `4 failed, 8 passed in 0.84s` |
| landing-green | `landing-green-proof-127-started` | `src/lem/model/landing/checks_red.py:28` | `unit/landing/test_base_broke_named.py::test_a_test_that_did_not_start_at_the_reference_is_not_named`, and 2 more | `3 failed, 1483 passed, 8 warnings in 37.89s` |
| landing-green | `landing-green-verdict-shows-false-taken` | `src/lem/model/landing/green_proof.py:129` | `unit/landing/test_later_run_read.py::test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it`, and 1 more | `2 failed, 6 passed in 1.09s` |
| landing-green | `landing-green-form-lowered-dropped` | `src/lem/model/landing/review.py:231` | `unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides`, and 1 more | `2 failed, 38 passed in 2.30s` |
| landing-green | `landing-green-floor-settings-edit-ignored` | `src/lem/model/landing/careful.py:99` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c008-settings-fast]`, and 3 more | `4 failed, 193 passed in 3.30s` |
| landing-green | `landing-green-carry-merged-for-reviewed` | `src/lem/model/landing/base.py:145` | none of the five fast levels | `1486 passed, 8 warnings in 37.90s` |
| landing-green | `landing-green-carry-no-merge-taken` | `src/lem/model/landing/base.py:145` | none of the five fast levels | `1486 passed, 8 warnings in 38.13s` |
| landing-green | `landing-green-unshown-differ-dropped` | `src/lem/model/landing/rebased.py:36` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-tip-before-not-shown]`, and 1 more | `2 failed, 2 passed in 1.05s` |
| landing-green | `landing-green-unshown-clash-dropped` | `src/lem/model/landing/rebased.py:37` | `unit/landing/test_carry.py::test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree` | `1 failed in 0.75s` |
| landing-green | `landing-green-carry-other-base` | `src/lem/model/landing/carry.py:49` | `unit/landing/test_carry.py::test_a_carry_holds_only_on_its_base_its_tip_and_for_the_review_it_judged`, and 1 more | `2 failed, 9 passed in 1.26s` |
| landing-green | `landing-green-carry-other-tip` | `src/lem/model/landing/carry.py:49` | `unit/landing/test_carry.py::test_a_real_verdict_of_the_tip_proposed_before_carries_onto_a_shown_rebase` | `1 failed, 10 passed in 1.20s` |
| landing-green | `landing-green-carry-newer-review` | `src/lem/model/landing/carry.py:54` | `unit/landing/test_carry.py::test_base_records_the_review_it_proved_in_the_same_second` | `1 failed, 5 passed in 1.04s` |
| landing-green | `landing-green-cover-unproved-filed` | `src/lem/model/landing/review_cover.py:121` | `contract/test_review_trim.py::test_the_review_covers_the_commit_that_only_deletes_the_test_it_named`, and 13 more | `14 failed, 6 passed in 2.50s` |
| landing-green | `landing-green-made-keys-without-words` | `src/lem/model/landing/propose.py:168` | `model/test_approval.py::test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it` | `1 failed, 1485 passed, 8 warnings in 38.51s` |
| landing-green | `landing-green-made-one-reason-green` | `src/lem/model/landing/propose.py:158` | `model/test_green.py::test_a_proposal_is_green_exactly_when_green_gives_no_reason` | `1 failed, 1485 passed, 8 warnings in 38.44s` |
| landing-green | `landing-green-proved-both-sides-wrong` | `src/lem/app/landing/pr_criteria.py:79` | none of the five fast levels | `1486 passed, 8 warnings in 37.32s` |
| landing-green | `landing-green-name-second-is-where` | `src/lem/model/landing/item_names.py:61` | none of the five fast levels | `1486 passed, 8 warnings in 37.27s` |
| landing-green | `landing-green-name-numbered-is-where` | `src/lem/model/landing/item_names.py:62` | none of the five fast levels | `1486 passed, 8 warnings in 37.21s` |
| landing-green | `landing-green-bar-count-by-folder` | `src/lem/model/landing/review_form.py:187` | none of the five fast levels | `1486 passed, 8 warnings in 39.93s` |
| criteria-asks | `criteria-asks-place-talk-line-to-inbox` | `src/lem/model/asks/place.py:87` | `unit/asks/test_explainer_asks.py::test_criterion_1_a_question_page_with_no_explainer_goes_to_the_owner[interview]`, and 8 more | `9 failed, 17 passed in 1.98s` |
| criteria-asks | `criteria-asks-place-every-line-in-session` | `src/lem/model/asks/place.py:87` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-ask]`, and 7 more | `8 failed, 18 passed in 1.77s` |
| criteria-asks | `criteria-asks-talk-on-any-wait` | `src/lem/model/asks/place.py:53` | `unit/asks/test_explainer_asks.py::test_criterion_1_a_question_page_with_no_explainer_goes_to_the_owner[inbox]`, and 9 more | `10 failed, 43 passed in 2.08s` |
| criteria-asks | `criteria-asks-typed-answer-owes-no-withdrawal` | `src/lem/model/asks/answer_owes.py:30` | `unit/asks/test_answer_ends_the_page.py::test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last` | `1 failed, 15 passed in 1.61s` |
| criteria-asks | `criteria-asks-shown-mark-ignored` | `src/lem/app/criteria/stopped.py:76` | `unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed` | `1 failed, 38 passed in 2.84s` |
| criteria-asks | `criteria-asks-alone-writes-his-yes` | `src/lem/model/criteria/approve.py:148` | none of the five fast levels | `1486 passed, 8 warnings in 37.75s` |
| criteria-asks | `criteria-asks-alone-leaves-criteria-ask-open` | `src/lem/app/criteria/approve_alone.py:39` | `unit/owner/test_criteria_note.py::test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due` | `1 failed, 1 passed in 0.89s` |
| criteria-asks | `criteria-asks-his-yes-leaves-criteria-ask-open` | `src/lem/app/criteria/answer_asks.py:45` | `unit/owner/test_owner_word_decisions_proof.py::test_only_his_yes_to_the_rebuilt_criteria_approves_them_under_the_repair_block` | `1 failed, 23 passed in 1.67s` |
| criteria-asks | `criteria-asks-approval-replaces-nothing` | `src/lem/model/criteria/approve.py:104` | none of the five fast levels | `1486 passed, 8 warnings in 38.10s` |
| criteria-asks | `criteria-asks-his-no-keeps-the-change` | `src/lem/model/asks/change_back.py:75` | none of the five fast levels | `1486 passed, 8 warnings in 38.20s` |
| criteria-asks | `criteria-asks-his-yes-backs-the-change` | `src/lem/model/asks/change_back.py:49` | none of the five fast levels | `1486 passed, 8 warnings in 37.57s` |
| criteria-asks | `criteria-asks-contract-mark-drops-case` | `src/lem/model/criteria/contract.py:33` | none of the five fast levels | `1486 passed, 8 warnings in 36.43s` |
| criteria-asks | `criteria-asks-contract-mark-drops-sentence` | `src/lem/model/criteria/contract.py:33` | none of the five fast levels | `1486 passed, 8 warnings in 37.76s` |
| criteria-asks | `criteria-asks-reader-every-size-small` | `src/lem/model/criteria/draft.py:48` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-no-plan-at-the-tip]`, and 76 more | `75 failed, 21 passed, 2 errors in 2.51s` |
| criteria-asks | `criteria-asks-reader-test-first-file-only` | `src/lem/model/criteria/lines.py:27` | `unit/landing/test_base_broke_added.py::test_a_new_file_on_a_named_test_s_line_is_opened_with_the_plan`, and 2 more | `3 failed, 41 passed in 1.34s` |
| criteria-asks | `criteria-asks-breaker-document-not-kept` | `src/lem/app/decisions/breaker.py:71` | none of the five fast levels | `1486 passed, 8 warnings in 36.80s` |
| criteria-asks | `criteria-asks-breaker-md-stays` | `src/lem/app/decisions/breaker.py:74` | none of the five fast levels | `1486 passed, 8 warnings in 39.82s` |
| criteria-asks | `criteria-asks-help-names-no-breaker` | `src/lem/model/decisions/log.py:124` | `unit/criteria/test_decisions.py::test_breaker[C104-second-help-on-one-breaker]` | `1 failed, 34 passed in 1.83s` |
| cli-store-task | `cli-store-task-returned-fault-exits-0` | `src/lem/cli/output.py:31` | none of the five fast levels | `1486 passed, 8 warnings in 38.15s` |
| cli-store-task | `cli-store-task-wrong-call-exits-0` | `src/lem/cli/lazy.py:68` | none of the five fast levels | `1486 passed, 8 warnings in 40.00s` |
| cli-store-task | `cli-store-task-refusal-says-ok` | `src/lem/cli/output.py:56` | `unit/landing/test_owner_word_proof.py::test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`, and 16 more | `17 failed, 5 passed in 1.98s` |
| cli-store-task | `cli-store-task-version-refusal-dispatches` | `src/lem/__main__.py:106` | `unit/cli/test_tree.py::test_the_version_check_lets_help_version_and_doctor_through_past_repo[--repo` | `2 failed, 1484 passed, 8 warnings in 37.66s` |
| cli-store-task | `cli-store-task-uninstall-open-worktree-removed` | `src/lem/cli/uninstall/repos.py:162` | `contract/test_probes.py::test_uninstall_keeps_the_probe_of_an_open_task`, and 1 more | `2 failed, 5 passed in 1.04s` |
| cli-store-task | `cli-store-task-ended-keep-refused` | `src/lem/store/tasks.py:133` | `unit/board/duties/test_merge_wakes.py::test_the_session_is_woken_once_for_its_free_step_on_a_tip_and_base`, and 3 more | `4 failed, 233 passed in 7.77s` |
| cli-store-task | `cli-store-task-keep-days-team-ignored` | `src/lem/settings/effective.py:73` | `contract/test_team_settings_base.py::test_criterion_3_the_boards_next_kept_tick_reads_a_settings_commit_a_fetch_brought`, and 57 more | `59 failed, 126 passed, 5 warnings in 8.16s` |
| cli-store-task | `cli-store-task-held-no-flock` | `src/lem/kernel/locks.py:27` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, and 3 more | `4 failed, 469 passed, 5 warnings in 17.11s` |
| cli-store-task | `cli-store-task-release-parts-as-text` | `src/lem/kernel/release.py:45` | `unit/criteria/test_show.py::test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on` | `1 failed, 401 passed, 5 warnings in 11.15s` |
| cli-store-task | `cli-store-task-create-no-read-back` | `src/lem/store/tasks.py:90` | none of the five fast levels | `1486 passed, 8 warnings in 36.71s` |
| cli-store-task | `cli-store-task-write-form-ignored` | `src/lem/store/tasks.py:51` | none of the five fast levels | `1486 passed, 8 warnings in 37.59s` |
| cli-store-task | `cli-store-task-worktree-unread-head-taken` | `src/lem/app/tasks/heads.py:50` | none of the five fast levels | `1486 passed, 8 warnings in 37.28s` |
| settings-addons-levels | `sal-init-base-checkouts-branch` | `src/lem/app/init/origin.py:63` | `unit/settings/test_init.py::test_init_refuses_a_checkout_whose_base_it_cannot_tell` | `1 failed, 1485 passed, 8 warnings in 37.42s` |
| settings-addons-levels | `sal-load-read-not-utf8` | `src/lem/settings/files.py:68` | none of the five fast levels | `1486 passed, 8 warnings in 37.26s` |
| settings-addons-levels | `sal-load-home-branch-any` | `src/lem/settings/personal.py:105` | none of the five fast levels | `1486 passed, 8 warnings in 36.11s` |
| settings-addons-levels | `sal-load-own-files-local-only` | `src/lem/settings/places.py:52` | `unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent` | `1 failed, 1485 passed, 8 warnings in 37.41s` |
| settings-addons-levels | `sal-load-any-land-is-owner` | `src/lem/settings/land.py:21` | `unit/settings/test_load.py::test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent[local]`, and 1 more | `2 failed, 203 passed, 5 warnings in 11.81s` |
| settings-addons-levels | `sal-guard-state-unmarked` | `src/lem/store/guard.py:38` | `contract/test_main_build.py::test_a_merge_of_lem_moves_only_its_own_clone_and_the_main_checkout_reaches_no_session`, and 417 more | `417 failed, 92 passed, 7 warnings, 6 errors in 13.80s` |
| settings-addons-levels | `sal-marker-has-folder` | `src/lem/hooks/marker.py:51` | `unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem`, and 1 more | `2 failed, 34 passed in 3.36s` |
| settings-addons-levels | `sal-set-drops-comments` | `src/lem/settings/edit.py:44` | `unit/settings/test_parked_tables.py::test_a_home_file_with_the_old_tables_loads_and_lem_does_not_change_it`, and 5 more | `6 failed, 14 passed in 1.55s` |
| settings-addons-levels | `sal-set-link-replaced` | `src/lem/settings/edit.py:80` | `unit/settings/test_settings_links.py::test_a_link_into_a_folder_that_is_not_cloned_is_refused_with_the_folder_to_make`, and 5 more | `6 failed, 5 passed in 1.57s` |
| settings-addons-levels | `sal-set-default-leaves-line` | `src/lem/settings/edit.py:80` | `unit/settings/test_settings_links.py::test_the_last_setting_taken_back_keeps_the_link_and_lems_line_in_the_target` | `1 failed, 10 passed in 1.55s` |
| settings-addons-levels | `sal-files-loop-resolve` | `src/lem/kernel/files.py:42` | `unit/kernel/test_whole_write_links.py::test_a_link_that_loops_is_refused_and_stays_a_link` | `1 failed, 10 passed in 0.95s` |
| settings-addons-levels | `sal-team-branch-edit-counts` | `src/lem/settings/base.py:131` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[a_base_that_names_another]`, and 4 more | `5 failed, 11 passed in 4.19s` |
| settings-addons-levels | `sal-hook-edited-off-base` | `src/lem/hooks/team_file.py:68` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[a_base_that_names_another]` | `1 failed, 2 passed in 0.89s` |
| settings-addons-levels | `sal-corrections-other-repo-queue` | `src/lem/addons/corrections/switch.py:47` | none of the five fast levels | `1486 passed, 8 warnings in 39.15s` |
| settings-addons-levels | `sal-yes-tables-branch` | `src/lem/hooks/machine_yes.py:6` | none of the five fast levels | `1486 passed, 8 warnings in 39.50s` |
| settings-addons-levels | `sal-forge-delete-lease-tracking` | `src/lem/adapters/forge_gh_pulls.py:161` | `contract/test_forge_gh.py::TestForgeGh::test_a_branch_copy_is_deleted_only_at_the_commit_named` | `1 failed, 1485 passed, 8 warnings in 43.13s` |
| settings-addons-levels | `sal-carry-skips-added` | `src/lem/app/landing/item_carry.py:47` | `unit/landing/test_later_run_read.py::test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read[code-after-the-review]`, and 5 more | `6 failed, 14 passed in 4.04s` |
| settings-addons-levels | `sal-plugin-name` | `.claude-plugin/plugin.json:2` | none of the five fast levels | `1486 passed, 8 warnings in 48.70s` |
| settings-addons-levels | `sal-board-raw-html` | `skills/lem/assets/vendor/board-app.js:47` | none of the five fast levels | `1486 passed, 8 warnings in 44.22s` |
| reads | `a01-hold-tip` | `src/lem/model/landing/checks.py:106` | `histories/test_run_counts.py::test_a_green_run_whose_base_moved_with_a_conflict_runs_again_on_the_new_base` | `1 failed, 68 passed in 2.83s` |
| reads | `a02-hold-strict` | `src/lem/model/landing/checks.py:110` | `unit/landing/green/test_checks.py::test_checks_hold[c009-moved-base-conflicting-start]` | `1 failed, 3 passed in 1.06s` |
| reads | `a03-hold-inputs` | `src/lem/model/landing/checks.py:116` | `unit/landing/green/test_checks.py::test_checks_hold[c009-other-commands]`, and 2 more | `3 failed, 65 passed in 2.99s` |
| reads | `a04-hold-outcome` | `src/lem/model/landing/checks.py:122` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-fails-on-the-tip]`, and 2 more | `3 failed, 61 passed in 3.12s` |
| reads | `a05-hold-digest` | `src/lem/model/landing/checks.py:143` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | `1 failed, 58 passed in 3.42s` |
| reads | `a06-moved-all` | `src/lem/model/landing/checks.py:208` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-approved-again]`, and 2 more | `3 failed, 5 passed in 1.26s` |
| reads | `a07-moved-approvals` | `src/lem/model/landing/checks.py:208` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-approved-again]` | `1 failed, 7 passed in 1.23s` |
| reads | `a08-moved-criteria` | `src/lem/model/landing/checks.py:208` | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-criterion-changed]` | `1 failed, 7 passed in 1.27s` |
| reads | `a09-cantake-inputs` | `src/lem/app/landing/checks_plan.py:53` | `unit/landing/green/test_checks.py::test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria[c018-other-setup]`, and 1 more | `2 failed, 1 passed in 1.07s` |
| reads | `a10-cantake-digest` | `src/lem/app/landing/checks_plan.py:53` | `unit/landing/green/test_checks.py::test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria[c018-other-digest]` | `1 failed, 2 passed in 1.06s` |
| reads | `a11-reread` | `src/lem/app/landing/checks_verdict.py:149` | `unit/landing/green/test_checks.py::test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take` | `1 failed in 1.12s` |
| reads | `a12-passed-all` | `src/lem/app/landing/checks_run.py:59` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-exit-2]`, and 1 more | `2 failed in 1.14s` |
| reads | `a13-killed-passes` | `src/lem/app/landing/checks_run.py:59` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-killed]` | `1 failed, 1 passed in 1.18s` |
| reads | `a14-step-allowed` | `src/lem/app/landing/step.py:55` | `unit/landing/green/test_checks.py::test_a_proposal_while_the_checks_are_due_is_refused_and_makes_no_act` | `1 failed, 5 passed in 1.98s` |
| reads | `a15-plan-against` | `src/lem/model/criteria/plan.py:54` | `unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion`, and 4 more | `5 failed, 15 passed in 1.89s` |
| reads | `a16-plan-size` | `src/lem/model/criteria/plan.py:56` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | `1 failed, 5 passed in 1.46s` |
| reads | `a17-plan-order` | `src/lem/model/criteria/plan.py:37` | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-other-order]` | `1 failed, 5 passed in 1.48s` |
| reads | `a18-plan-added` | `src/lem/model/criteria/plan.py:39` | `unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion` | `1 failed, 5 passed in 1.53s` |
| reads | `a19-plan-dropped` | `src/lem/model/criteria/plan.py:41` | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-dropped]` | `1 failed, 5 passed in 1.49s` |
| reads | `a20-plan-reworded` | `src/lem/model/criteria/plan.py:43` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones`, and 2 more | `3 failed, 3 passed in 1.77s` |
| reads | `c01-auth-feature` | `src/lem/model/landing/merge.py:102` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[a` | `1 failed, 56 passed in 3.73s` |
| reads | `c02-auth-reviews` | `src/lem/model/landing/merge.py:104` | `unit/landing/test_merge_approval.py::test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent[his` | `1 failed, 56 passed in 3.70s` |
| reads | `c03-auth-notgreen` | `src/lem/model/landing/merge.py:106` | `model/test_green.py::test_the_merge_reads_again_green_s_own_reasons_and_the_proposal_s_fast_lines` | `1 failed, 1485 passed, 8 warnings in 40.69s` |
| reads | `c04-auth-moved` | `src/lem/model/landing/merge.py:109` | `model/test_merge.py::test_approval_of_changed_criteria_refuses_an_otherwise_valid_agent_merge`, and 1 more | `2 failed, 55 passed in 3.00s` |
| reads | `c05-auth-nocall` | `src/lem/model/landing/merge.py:110` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[no` | `1 failed, 56 passed in 2.92s` |
| reads | `c06-auth-land` | `src/lem/model/landing/merge.py:114` | `unit/landing/test_merge_approval.py::test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent[land`, and 3 more | `4 failed, 41 passed in 2.81s` |
| reads | `c07-auth-called` | `src/lem/model/landing/merge.py:119` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[an` | `1 failed, 56 passed in 2.93s` |
| reads | `c08-auth-calls` | `src/lem/model/landing/merge.py:122` | `model/test_merge.py::test_a_merge_goes_only_with_the_merger_s_authority_or_the_owner_s_word` | `1 failed, 1485 passed, 8 warnings in 38.14s` |
| reads | `c09-auth-gap` | `src/lem/model/landing/merge.py:123` | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[a` | `1 failed, 56 passed in 3.04s` |
| reads | `c10-decide-front` | `src/lem/model/landing/merge.py:243` | `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due` | `1 failed, 16 passed in 2.27s` |
| reads | `c11-decide-target` | `src/lem/model/landing/merge.py:229` | `unit/landing/test_merge_authority.py::test_a_features_merge_waits_while_a_pull_request_goes_into_its_branch[merger]`, and 1 more | `2 failed, 35 passed in 2.36s` |
| reads | `c12-samepull-number` | `src/lem/model/landing/destination.py:32` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[another` | `1 failed, 34 passed in 2.31s` |
| reads | `c13-forge-head` | `src/lem/model/landing/merge_evidence.py:97` | `model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` | `1 failed, 1485 passed, 8 warnings in 37.83s` |
| reads | `c14-covered` | `src/lem/model/landing/merge_evidence.py:109` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[red` | `1 failed, 25 passed in 2.29s` |
| reads | `c15-base-guard` | `src/lem/model/landing/merge_evidence.py:140` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | `1 failed, 33 passed in 2.49s` |
| reads | `c16-base-approved` | `src/lem/model/landing/merge_evidence.py:142` | `histories/test_owner_merge.py::test_a_new_round_whose_rebase_showed_no_carry_ends_his_merge`, and 2 more | `3 failed, 8 passed in 1.71s` |
| reads | `c17-recheck-moved` | `src/lem/model/landing/merge_recheck.py:43` | `histories/test_owner_merge.py::test_a_new_round_whose_rebase_showed_no_carry_ends_his_merge`, and 2 more | `3 failed, 8 passed in 1.67s` |
| reads | `c18-waits-red` | `src/lem/model/landing/merge_front.py:61` | `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[a` | `1 failed, 30 passed in 2.13s` |
| reads | `c19-waits-repair` | `src/lem/model/landing/merge_front.py:61` | `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[the` | `1 failed, 30 passed in 2.17s` |
| reads | `c20-front-order` | `src/lem/model/landing/merge_front.py:104` | `unit/board/duties/test_merge_wakes.py::test_the_session_is_woken_once_for_its_free_step_on_a_tip_and_base`, and 1 more | `2 failed, 8 passed in 1.32s` |
| reads | `c21-front-oldest` | `src/lem/model/landing/merge_front.py:104` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[the` | `1 failed, 9 passed in 1.37s` |
| reads | `c22-front-stopped` | `src/lem/model/landing/merge_front.py:93` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a` | `1 failed, 34 passed in 2.50s` |
| reads | `c23-resumes-front` | `src/lem/model/landing/merge_front.py:135` | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run` | `1 failed, 1 passed in 0.75s` |
| reads | `c24-held-refused` | `src/lem/model/landing/merge_approval_keys.py:107` | `unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it[GitHub's` | `1 failed, 2 passed in 0.72s` |
| reads | `c25-held-lembase` | `src/lem/model/landing/merge_approval_keys.py:107` | `histories/test_owner_merge.py::test_his_merge_ends_when_the_reasons_it_is_not_green_change`, and 1 more | `2 failed, 1 passed in 0.70s` |
| reads | `c26-against-new` | `src/lem/model/landing/merge_approval_keys.py:171` | `model/test_approval.py::test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it`, and 1 more | `2 failed, 1484 passed, 8 warnings in 39.28s` |
| reads | `c27-against-subset` | `src/lem/model/landing/merge_approval_keys.py:178` | `unit/landing/test_stop_list.py::test_a_decision_after_his_answer_is_not_one_he_approved`, and 6 more | `7 failed, 2 passed in 1.17s` |
| reads | `c28-against-criteria` | `src/lem/model/landing/merge_approval_keys.py:169` | `model/test_approval.py::test_other_criteria_hold_it_with_the_same_reasons` | `1 failed, 1485 passed, 8 warnings in 37.67s` |
| reads | `d01-inv-base` | `src/lem/model/landing/invariants.py:31` | `unit/landing/test_git_acts.py::test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing[base]`, and 1 more | `2 failed, 80 passed in 5.49s` |
| reads | `d02-inv-protected` | `src/lem/model/landing/invariants.py:35` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]`, and 6 more | `7 failed, 75 passed in 5.72s` |
| reads | `d04-gate-protected` | `src/lem/model/landing/propose_gates.py:139` | `unit/landing/test_git_acts.py::test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing[base]`, and 1 more | `2 failed, 12 passed in 1.42s` |
| reads | `d05-adopted` | `src/lem/model/landing/propose.py:94` | `unit/landing/test_stop_merge.py::test_a_pull_request_somebody_else_opened_on_the_branch_is_refused_before_any_write` | `1 failed, 27 passed in 3.91s` |
| reads | `d06-checked-tip` | `src/lem/app/landing/propose_push.py:35` | `unit/landing/test_stop_merge.py::test_a_branch_that_lost_the_item_commit_is_neither_pushed_nor_approved` | `1 failed, 12 passed in 3.57s` |
| reads | `d07-clean-runs` | `src/lem/model/landing/clean.py:84` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[merging]`, and 2 more | `3 failed, 7 passed in 1.20s` |
| reads | `d08-clean-onbranch` | `src/lem/model/landing/clean.py:85` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[detached]` | `1 failed, 9 passed in 1.19s` |
| reads | `d09-clean-kept` | `src/lem/model/landing/clean.py:102` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[elsewhere]` | `1 failed, 5 passed in 0.99s` |
| reads | `d10-clean-ended-branch` | `src/lem/model/landing/clean.py:189` | `histories/test_endings.py::test_a_request_closed_on_the_forge_drops_the_task_and_its_cleanup_keeps_his_commits`, and 2 more | `3 failed in 0.72s` |
| reads | `d11-clean-landed` | `src/lem/model/landing/clean.py:152` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[work-past-the-merge]` | `1 failed, 5 passed in 0.95s` |
| reads | `d12-follow-main` | `src/lem/app/landing/merge_world.py:88` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed in 0.99s` |
| reads | `d13-follow-linked` | `src/lem/app/landing/merge_world.py:91` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed in 0.98s` |
| reads | `d14-same-of` | `src/lem/model/landing/filing_flags.py:34` | `unit/landing/test_filing_names.py::test_same_takes_only_an_item_the_shelf_holds[../x.md]`, and 2 more | `3 failed in 0.58s` |
| reads | `d15-names-slash` | `src/lem/model/landing/item_names.py:59` | `contract/test_stop_merge_push.py::test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words`, and 4 more | `5 failed, 6 passed in 3.36s` |
| reads | `d16-inside` | `src/lem/app/landing/filing_commits.py:86` | `unit/landing/test_filing_names.py::test_a_backlog_folder_that_leads_out_of_the_worktree_gets_no_item` | `1 failed, 10 passed in 3.81s` |
| reads | `d17-outcome-rc` | `src/lem/adapters/forge_gh_pulls.py:181` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[merged,` | `1 failed, 4 passed in 1.58s` |
| reads | `d18-outcome-taken` | `src/lem/adapters/forge_gh_pulls.py:189` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[taken,` | `1 failed, 3 passed in 0.65s` |
| reads | `d19-denied-unanswered` | `src/lem/adapters/forge_gh_pulls.py:200` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[no` | `1 failed, 3 passed in 0.64s` |
| reads | `d20-denied-head` | `src/lem/adapters/forge_gh_pulls.py:205` | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[head` | `1 failed, 3 passed in 0.63s` |
| reads | `d21-gh-absent-empty` | `src/lem/adapters/forge_gh_shell.py:152` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[forge-absent]` | `1 failed, 3 passed in 0.81s` |
| reads | `d22-git-timeout-empty` | `src/lem/adapters/git_cli_shell.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `d23-word-named` | `src/lem/app/landing/merge_word.py:48` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his` | `1 failed, 5 passed in 1.81s` |
| reads | `d24-word-tip` | `src/lem/app/landing/merge_word.py:49` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his` | `1 failed, 5 passed in 1.81s` |
| reads | `d25-word-owner` | `src/lem/app/landing/merge_word.py:49` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[the` | `1 failed, 5 passed in 1.80s` |
| reads | `d26-unchecked` | `src/lem/app/landing/merge_word.py:54` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his` | `1 failed, 14 passed in 2.20s` |
| reads | `d27-github-standing` | `src/lem/model/landing/merge_asked.py:130` | none of the five fast levels | `1486 passed, 8 warnings in 37.69s` |
| reads | `d28-holder-alive` | `src/lem/app/landing/merge_mutex.py:29` | none of the five fast levels | `1486 passed, 8 warnings in 37.34s` |
| reads | `d29-lock-noblock` | `src/lem/app/landing/merge_lock.py:40` | `unit/landing/test_merge_lock.py::test_merge_lock_admits_one_holder_and_the_waiter_waits_behind_it` | `1 failed in 0.71s` |
| reads | `d30-reconcile-target` | `src/lem/model/landing/reconcile.py:138` | `model/test_reconcile.py::test_an_intent_is_replaced_only_by_what_the_forge_shows` | `1 failed, 1485 passed, 8 warnings in 37.32s` |
| reads | `d31-accepted-due` | `src/lem/model/landing/reconcile.py:68` | `histories/test_merge_calls.py::test_a_merge_the_forge_took_and_holds_in_its_queue_is_followed_to_its_merge`, and 1 more | `2 failed, 24 passed in 2.04s` |
| reads | `d32-duty-accepted` | `src/lem/board/duties/merge.py:97` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a`, and 1 more | `2 failed, 2 passed in 1.19s` |
| reads | `e01-shown` | `src/lem/app/criteria/stopped.py:78` | `unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed` | `1 failed, 38 passed in 3.18s` |
| reads | `e02-older-standing` | `src/lem/app/criteria/answer_yes.py:60` | none of the five fast levels | `1486 passed, 8 warnings in 36.88s` |
| reads | `e03-receipt-yes` | `src/lem/app/criteria/answer_yes.py:79` | none of the five fast levels | `1486 passed, 8 warnings in 37.65s` |
| reads | `e04-grilling` | `src/lem/model/criteria/approve.py:134` | `unit/criteria/test_approve.py::test_criteria_approve[C095-open-grilling]` | `1 failed, 37 passed in 2.62s` |
| reads | `e05-said-no` | `src/lem/model/criteria/approvers.py:34` | `unit/criteria/test_approve.py::test_criteria_approve[C096-alone-after-his-no]`, and 1 more | `2 failed, 36 passed in 2.60s` |
| reads | `e05b-said-no-night` | `src/lem/model/criteria/approvers.py:32` | `unit/criteria/test_approve.py::test_criteria_approve[C096-alone-after-his-no]` | `1 failed, 37 passed in 2.69s` |
| reads | `e06-first-contract` | `src/lem/model/criteria/approvers.py:51` | `unit/criteria/test_approve.py::test_criteria_approve[C097-lem-first-contract-only]` | `1 failed, 12 passed in 1.18s` |
| reads | `e07-lem-not-alone` | `src/lem/model/criteria/approvers.py:80` | `unit/criteria/test_approve.py::test_criteria_approve[C097-lem-of-their-request]` | `1 failed, 11 passed in 1.01s` |
| reads | `e08-by-alone-day` | `src/lem/model/criteria/approvers.py:105` | `unit/owner/test_autonomous_asks.py::test_a_task_with_him_refuses_alone_and_names_why_and_the_fix` | `1 failed, 2 passed in 0.96s` |
| reads | `e10-clear-digest` | `src/lem/model/criteria/clear.py:19` | `unit/criteria/test_approve.py::test_criteria_approve[C098-read-of-an-older-digest]` | `1 failed, 11 passed in 1.05s` |
| reads | `e11-clear-doubt` | `src/lem/model/criteria/clear.py:34` | `unit/criteria/test_approve.py::test_criteria_approve[C098-clear-read-then-split-read]`, and 2 more | `3 failed, 9 passed in 1.03s` |
| reads | `e13-approval-number` | `src/lem/model/criteria/approve.py:96` | `unit/criteria/test_change.py::test_criteria_change[C101-after-a-second-approval]` | `1 failed, 37 passed in 3.13s` |
| reads | `e16-applied-was` | `src/lem/model/decisions/applied.py:35` | `unit/criteria/test_change.py::test_criteria_change[C101-old-words-that-are-not-the-criterion]` | `1 failed, 9 passed in 1.09s` |
| reads | `e17-known` | `src/lem/model/decisions/criterion.py:110` | `unit/criteria/test_change.py::test_criteria_change[C101-added-by-no-decision-on-record]` | `1 failed, 8 passed in 0.97s` |
| reads | `e18-change-approved` | `src/lem/model/criteria/change.py:58` | `unit/criteria/test_change.py::test_criteria_change[C101-his-change-after-the-approval]` | `1 failed, 22 passed in 1.71s` |
| reads | `e19-changes-newest` | `src/lem/model/decisions/changes.py:80` | `unit/criteria/test_change.py::test_criteria_change[C101-after-a-second-approval]` | `1 failed, 139 passed in 3.87s` |
| reads | `e20-change-back` | `src/lem/model/asks/change_back.py:49` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c024-change-back]` | `1 failed, 48 passed in 0.91s` |
| reads | `e21-x004-default` | `src/lem/model/asks/change_ask.py:105` | none of the five fast levels | `1486 passed, 8 warnings in 37.51s` |
| reads | `e22-x004-was` | `src/lem/model/asks/change_ask.py:64` | `unit/asks/test_change_ask.py::test_a_change_of_his_help_and_its_one_yes_or_no_are_one_write` | `1 failed, 3 passed in 0.90s` |
| reads | `e23a-mark-load` | `src/lem/model/criteria/contract.py:35` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-load-moves-it]` | `1 failed, 124 passed in 3.94s` |
| reads | `e23b-mark-size` | `src/lem/model/criteria/contract.py:34` | `unit/criteria/test_contract.py::test_the_contract_mark[a-changed-size-moves-it]` | `1 failed, 124 passed in 3.92s` |
| reads | `e23c-mark-texts` | `src/lem/model/criteria/contract.py:33` | `model/test_merge.py::test_approval_of_changed_criteria_refuses_an_otherwise_valid_agent_merge`, and 1 more | `2 failed, 123 passed in 3.84s` |
| reads | `e24-reader-order` | `src/lem/model/criteria/draft.py:57` | `unit/criteria/test_contract.py::test_the_criteria_reader[numbers-out-of-order-are-refused]` | `1 failed, 97 passed in 3.64s` |
| reads | `e25-rewrite-approved` | `src/lem/model/criteria/rewrite_taken.py:61` | `unit/criteria/test_rewrite.py::test_a_rewrite_after_an_approval_is_refused` | `1 failed, 1 passed in 0.71s` |
| reads | `e26-rewrite-case` | `src/lem/model/criteria/rewrite.py:59` | `unit/criteria/test_rewrite.py::test_a_rewrite_replaces_only_its_sentence_keeps_its_case_and_is_on_record` | `1 failed in 0.67s` |
| reads | `e27-breaker-waits` | `src/lem/model/decisions/breaker.py:79` | `unit/criteria/test_decisions.py::test_breaker[C103-second-breaker-while-one-waits]` | `1 failed, 10 passed in 1.36s` |
| reads | `e28-ended` | `src/lem/model/decisions/book.py:43` | `unit/criteria/test_decisions.py::test_breaker[C103-breaker-on-a-dropped-task]`, and 5 more | `6 failed, 39 passed in 1.93s` |
| reads | `e29-propose-breaker` | `src/lem/model/landing/propose_gates.py:95` | `unit/task/test_parked_record.py::test_criterion_8_no_line_of_a_breaker_offers_the_park` | `1 failed, 14 passed in 1.64s` |
| reads | `e30-lead-breaker` | `src/lem/model/decisions/log.py:85` | `unit/criteria/test_decisions.py::test_breaker[C104-lead-decision-names-the-breaker]` | `1 failed, 34 passed in 1.80s` |
| reads | `e31-helpable` | `src/lem/model/decisions/log.py:136` | `unit/criteria/test_decisions.py::test_breaker[C104-second-help-on-one-breaker]` | `1 failed, 10 passed in 1.39s` |
| reads | `e33-personas-one` | `src/lem/model/decisions/ladder.py:58` | `unit/criteria/test_persona_votes.py::test_one_persona_in_one_family_typed_three_ways_is_one_vote` | `1 failed, 4 passed in 0.99s` |
| reads | `e34-personas-split` | `src/lem/model/decisions/ladder.py:58` | `unit/criteria/test_decisions.py::test_ladder[C106-a-split]` | `1 failed, 4 passed in 0.96s` |
| reads | `e35-experts-split` | `src/lem/model/decisions/experts.py:93` | `unit/criteria/test_decisions.py::test_ladder[C107-experts-split]` | `1 failed, 3 passed in 0.96s` |
| reads | `e36-experts-chose` | `src/lem/model/decisions/experts.py:93` | `unit/criteria/test_decisions.py::test_ladder[C107-chose-not-the-one-pick]`, and 1 more | `2 failed, 2 passed in 0.95s` |
| reads | `e37-brief-twice` | `src/lem/model/decisions/experts.py:115` | `unit/criteria/test_decisions.py::test_ladder[C108-brief-used-twice]` | `1 failed, 3 passed in 0.97s` |
| reads | `e39-stale` | `src/lem/store/tasks.py:102` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, and 2 more | `3 failed, 233 passed in 7.18s` |
| reads | `e40-effect-due-said` | `src/lem/app/criteria/answer_asks.py:63` | `unit/owner/test_criteria_note.py::test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due` | `1 failed, 23 passed in 1.64s` |
| reads | `e41-effect-due-cleared` | `src/lem/app/asks/due.py:86` | `unit/owner/test_criteria_note.py::test_an_approval_without_him_whose_withdrawal_fails_is_on_record_and_the_withdrawal_due` | `1 failed, 63 passed in 2.20s` |
| reads | `f01-place-talk-inbox` | `src/lem/model/asks/place.py:111` | `unit/asks/test_explainer_asks.py::test_criterion_3_a_change_of_a_charted_criterion_needs_its_explainer`, and 4 more | `5 failed, 31 passed in 1.98s` |
| reads | `f02-place-all-session` | `src/lem/model/asks/place.py:111` | `unit/asks/test_explainer_asks.py::test_criterion_1_a_question_page_with_no_explainer_goes_to_the_owner[inbox]`, and 19 more | `20 failed, 16 passed in 1.91s` |
| reads | `f03-sendable` | `src/lem/model/asks/place.py:129` | `unit/asks/test_questions.py::test_questions[C171-session-never-sent]` | `1 failed, 44 passed in 2.24s` |
| reads | `f10-ask-wake-twice` | `src/lem/app/asks/woken.py:95` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-ask]` | `1 failed, 5 passed in 1.35s` |
| reads | `f11-entry-wake-twice` | `src/lem/addons/inbox/replies.py:56` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-entry]` | `1 failed, 5 passed in 1.35s` |
| reads | `f12-entry-asking` | `src/lem/addons/inbox/replies.py:41` | `unit/asks/test_inbox_wakes.py::test_inbox[C174-entry-asking-session]` | `1 failed, 5 passed in 1.39s` |
| reads | `f13-first-answer` | `src/lem/model/asks/answering.py:79` | `unit/asks/test_explainer_asks.py::test_criterion_5_his_explain_this_in_the_inbox_records_no_answer_and_asks_for_the_page`, and 2 more | `3 failed, 15 passed in 1.60s` |
| reads | `f14-withdraw-all` | `src/lem/model/asks/owed.py:42` | `unit/asks/test_answer_ends_the_page.py::test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last`, and 4 more | `5 failed, 24 passed in 1.95s` |
| reads | `f15-note-yes` | `src/lem/model/asks/criteria_rule.py:31` | `unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed`, and 5 more | `6 failed, 1 passed in 1.07s` |
| reads | `f18-q-by-number` | `src/lem/model/asks/page_read.py:100` | `unit/asks/test_questions.py::test_a_page_opened_again_maps_q1_to_its_one_open_question[its-own-prompt]` | `1 failed, 12 passed in 1.54s` |
| reads | `f19-q-prompt` | `src/lem/model/asks/page_read.py:103` | `unit/asks/test_questions.py::test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-page-lem-cannot-read]`, and 1 more | `2 failed, 11 passed in 1.56s` |
| reads | `f20-stays-inbox` | `src/lem/app/sessions/waking.py:115` | `unit/asks/test_inbox_wakes.py::test_inbox[C175-inbox]` | `1 failed, 26 passed in 2.76s` |
| reads | `f21-ask-key` | `src/lem/app/asks/send.py:62` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-ask]`, and 1 more | `2 failed, 43 passed in 2.08s` |
| reads | `f22-entry-unsaved` | `src/lem/addons/inbox/delivery.py:73` | `unit/asks/test_inbox_wakes.py::test_inbox[C173-entry]` | `1 failed, 6 passed in 1.39s` |
| reads | `g01-pr-taken-for` | `src/lem/app/landing/pr_decisions.py:100` | `unit/landing/green/test_review.py::test_the_pull_request_s_text_says_what_its_record_says[c014-fast-not-green]`, and 4 more | `5 failed, 7 passed in 1.23s` |
| reads | `g03-silent-bar-listed` | `src/lem/model/landing/review.py:232` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-silent-empty-list]` | `1 failed, 39 passed in 2.33s` |
| reads | `g04-gh-timeout-empty` | `src/lem/adapters/forge_gh_shell.py:158` | `unit/landing/test_tool_answers.py::test_a_tool_that_is_absent_or_does_not_answer_is_a_failure_that_names_it[forge-sleeps]` | `1 failed, 3 passed in 0.81s` |
| reads | `a21-moved-digest` | `src/lem/model/landing/checks.py:208` | `unit/landing/green/test_checks.py::test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take` | `1 failed, 7 passed in 1.19s` |
| reads | `a22-exit-passes` | `src/lem/app/landing/checks_run.py:59` | `unit/landing/green/test_checks.py::test_a_killed_check_or_a_nonzero_exit_does_not_pass[c011-exit-2]` | `1 failed, 1 passed in 1.12s` |
| reads | `g05-x013-missing-exit-red` | `src/lem/app/landing/checks_judge.py:109` | `unit/landing/green/test_proof.py::test_proof[x013-no-exit-on-the-base]` | `1 failed, 5 passed in 0.89s` |
| reads | `g06-proved-no-run` | `src/lem/app/landing/pr_criteria.py:78` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-no-run-of-the-criteria]` | `1 failed, 15 passed in 1.43s` |
| reads | `g07-settings-not-careful` | `src/lem/model/landing/careful.py:63` | `unit/landing/green/test_green.py::test_green_gives_the_keys_of_each_input[c008-settings-fast]`, and 7 more | `8 failed, 194 passed in 3.45s` |
| reads | `g08-github-refused-retried` | `src/lem/model/landing/merge_asked.py:134` | `histories/test_merge_calls.py::test_a_merge_github_refused_is_kept_for_its_tip_and_only_the_owner_s_word_merges` | `1 failed in 0.72s` |
| reads | `g09-intent-any-word` | `src/lem/app/landing/merge_word.py:49` | `unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it[his`, and 1 more | `4 failed, 2 passed in 2.00s` |
| reads | `g10-protected-base-merges` | `src/lem/model/landing/invariants.py:35` | `unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base` | `1 failed, 81 passed in 5.40s` |
| reads | `g11-his-merge-gets-a-read` | `src/lem/model/landing/phases.py:153` | `unit/landing/test_merge_approval.py::test_approval_his_own_merge_on_a_moved_base_asks_no_read_of_the_merge_agent[his`, and 1 more | `2 failed, 16 passed in 2.13s` |
| reads | `g12-run-after-stop-ignored` | `src/lem/model/landing/merge_front.py:80` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a` | `1 failed, 3 passed in 0.74s` |
| reads | `b01-red-green` | `src/lem/model/landing/checks_red.py:113` | `unit/landing/test_base_broke_checks.py::test_a_test_green_at_the_pass_s_end_keeps_the_check_s_own_refusal`, and 5 more | `6 failed, 10 passed in 1.13s` |
| reads | `b02-red-passes-base` | `src/lem/model/landing/checks_red.py:120` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]`, and 3 more | `4 failed, 8 passed in 0.89s` |
| reads | `b03-red-notstarted` | `src/lem/model/landing/checks_red.py:123` | `unit/landing/green/test_proof.py::test_proof[c016-cannot-start-on-the-base-126]`, and 1 more | `2 failed, 8 passed in 0.90s` |
| reads | `b04-red-overlaid` | `src/lem/model/landing/checks_red.py:100` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]` | `1 failed, 6 passed in 1.56s` |
| reads | `b05-pre-untested` | `src/lem/model/landing/checks_red.py:140` | `unit/landing/green/test_proof.py::test_proof[c017-a-criterion-with-no-test-and-no-reason]` | `1 failed, 5 passed in 0.85s` |
| reads | `b06-pre-dirty` | `src/lem/model/landing/checks_red.py:154` | `unit/landing/green/test_proof.py::test_proof[c017-an-uncommitted-change]` | `1 failed, 5 passed in 0.85s` |
| reads | `b07-pre-tip` | `src/lem/model/landing/checks_red.py:161` | `unit/landing/green/test_proof.py::test_proof[c017-the-base-is-the-tip]` | `1 failed, 5 passed in 0.82s` |
| reads | `b08-ontip-shown` | `src/lem/app/landing/checks_judge.py:109` | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base-by-a-carried-file]` | `1 failed, 5 passed in 0.84s` |
| reads | `b09-gp-criterion` | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]`, and 1 more | `2 failed, 21 passed in 1.30s` |
| reads | `b10-gp-files` | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-test-file]` | `1 failed, 22 passed in 1.29s` |
| reads | `b11-gp-onbase` | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-a-changed-base-exit]` | `1 failed, 22 passed in 1.28s` |
| reads | `b12-gp-kept` | `src/lem/model/landing/green_proof.py:86` | `unit/landing/green/test_proof.py::test_proof_verdict[c021-no-kept-branch-output]` | `1 failed, 22 passed in 1.30s` |
| reads | `b13-gp-shows` | `src/lem/model/landing/green_proof.py:129` | `unit/landing/test_later_run_read.py::test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it`, and 1 more | `2 failed, 6 passed in 1.09s` |
| reads | `b14-gp-duplicate` | `src/lem/model/landing/green_proof.py:160` | `unit/landing/green/test_proof.py::test_proof_verdict[c020-a-duplicate-verdict]` | `1 failed, 12 passed in 1.03s` |
| reads | `b15-gp-missing` | `src/lem/model/landing/green_proof.py:160` | `unit/landing/green/test_proof.py::test_proof_verdict[c019-one-command-under-two-criteria-one-verdict]`, and 2 more | `3 failed, 10 passed in 1.06s` |
| reads | `b16-gp-unknown` | `src/lem/model/landing/green_proof.py:164` | `unit/landing/green/test_proof.py::test_proof_verdict[c020-a-verdict-on-evidence-not-there]` | `1 failed, 37 passed in 2.22s` |
| reads | `b17-form-nolist` | `src/lem/model/landing/review_form.py:181` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-no-list]` | `1 failed, 42 passed in 2.36s` |
| reads | `b18-form-bare` | `src/lem/model/landing/review_form.py:185` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-held-with-no-reason]` | `1 failed, 42 passed in 2.34s` |
| reads | `b19-form-count` | `src/lem/model/landing/review_form.py:188` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-fewer-must-fix-than-not-held]`, and 1 more | `2 failed, 41 passed in 2.33s` |
| reads | `b20-form-count-names` | `src/lem/model/landing/review_form.py:187` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-one-must-fix-for-two-not-held]` | `1 failed, 42 passed in 2.30s` |
| reads | `b21-floor` | `src/lem/model/landing/review_form.py:110` | `unit/landing/test_review.py::test_a_review_is_refused_under_its_floor_without_a_careful_call_or_careful_and_not_full`, and 1 more | `2 failed, 44 passed in 2.25s` |
| reads | `b22-carried-tree` | `src/lem/model/landing/rebased.py:43` | `unit/landing/test_carry.py::test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree` | `1 failed, 13 passed in 1.00s` |
| reads | `b23-unshown` | `src/lem/model/landing/base.py:145` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-tip-before-not-shown]` | `1 failed, 13 passed in 1.28s` |
| reads | `b24-carry-target` | `src/lem/model/landing/carry.py:49` | `unit/landing/test_carry.py::test_a_carry_holds_only_on_its_base_its_tip_and_for_the_review_it_judged`, and 1 more | `2 failed, 9 passed in 1.21s` |
| reads | `b25-carry-reviewed` | `src/lem/model/landing/carry.py:54` | `unit/landing/test_carry.py::test_base_records_the_review_it_proved_in_the_same_second` | `1 failed, 5 passed in 1.08s` |
| reads | `b26-covers-tip` | `src/lem/model/landing/review_cover.py:42` | `contract/test_review_trim.py::test_the_review_covers_the_commit_that_only_deletes_the_test_it_named`, and 13 more | `14 failed, 126 passed in 3.27s` |
| reads | `b27-green-one` | `src/lem/model/landing/propose.py:158` | `model/test_green.py::test_a_proposal_is_green_exactly_when_green_gives_no_reason` | `1 failed, 1485 passed, 8 warnings in 37.44s` |
| reads | `b29-pr-verdict` | `src/lem/app/landing/pr_head.py:58` | `unit/landing/green/test_review.py::test_the_pull_request_s_text_says_what_its_record_says[c014-fast-not-green]`, and 1 more | `2 failed, 10 passed in 1.42s` |
| reads | `b30-pr-proved` | `src/lem/app/landing/pr_criteria.py:78` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-passes-on-the-base]` | `1 failed, 15 passed in 1.43s` |
| reads | `b31-pr-proved-digest` | `src/lem/app/landing/pr_criteria.py:74` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | `1 failed, 16 passed in 1.45s` |
| reads | `b32-pr-who` | `src/lem/app/landing/pr_decisions.py:56` | none of the five fast levels | `1486 passed, 8 warnings in 45.37s` |
| reads | `h01-yes-older-standing` | `src/lem/model/criteria/answered.py:38` | `unit/criteria/test_approve.py::test_criteria_approve[C094-yes-to-an-older-question]` | `1 failed, 20 passed in 2.18s` |
| reads | `h02-yes-twice-no-approval` | `src/lem/app/criteria/answer_yes.py:87` | `unit/criteria/test_approve.py::test_criteria_approve[C094-the-same-yes-twice]` | `1 failed, 11 passed in 1.22s` |
| reads | `h03-no-read-clear` | `src/lem/model/criteria/clear.py:18` | `unit/criteria/test_approve.py::test_criteria_approve[C098-no-read]` | `1 failed, 11 passed in 1.17s` |
| reads | `h04-mark-no-texts` | `src/lem/model/criteria/contract.py:33` | `model/test_merge.py::test_approval_of_changed_criteria_refuses_an_otherwise_valid_agent_merge`, and 2 more | `3 failed, 122 passed in 4.43s` |
| reads | `h05-help-keeps-hold` | `src/lem/model/decisions/log.py:162` | `unit/owner/test_owner_word_decisions_proof.py::test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision` | `1 failed, 34 passed in 2.05s` |
| reads | `h06-breaker-no-hold` | `src/lem/model/decisions/breaker.py:99` | `unit/owner/test_owner_word_decisions.py::test_criterion_7_his_decision_on_a_breaker_with_no_proof_ends_no_stop`, and 1 more | `2 failed, 9 passed in 1.48s` |
| reads | `h07-change-unapproved` | `src/lem/model/decisions/criterion.py:123` | `unit/criteria/test_change.py::test_criteria_change[C101-before-any-approval]` | `1 failed, 8 passed in 1.01s` |
| reads | `h08-no-fence` | `src/lem/model/criteria/fences.py:38` | `unit/asks/test_explainer_asks.py::test_criterion_3_a_change_of_a_charted_criterion_needs_its_explainer`, and 2 more | `1 failed, 156 passed, 2 errors in 4.58s` |
| reads | `h09-adapter-starts-stopped-inbox` | `src/lem/adapters/plannotator_inbox.py:69` | `unit/asks/test_questions.py::test_a_stopped_inbox_is_refused_before_any_call_that_could_start_it` | `1 failed, 1 passed in 1.16s` |
| reads | `h10-put-to-stopped-inbox` | `src/lem/app/asks/inbox.py:64` | `unit/asks/test_questions.py::test_a_put_to_a_stopped_inbox_writes_nothing` | `1 failed, 27 passed in 2.71s` |
| reads | `h11-dismissed-is-yes` | `src/lem/app/asks/criteria_read.py:45` | none of the five fast levels | `1486 passed, 8 warnings in 42.98s` |
| reads | `h12-dismissed-not-ended` | `src/lem/app/asks/took_page.py:59` | `unit/asks/test_questions.py::test_a_note_a_dismissed_page_or_a_page_lem_cannot_read_is_never_a_yes[a-dismissed-page]` | `1 failed, 10 passed in 1.51s` |
| reads | `t3-s01-stale` | `src/lem/store/tasks.py:102` | `unit/criteria/test_decisions.py::test_two_decisions_written_at_one_moment_get_two_numbers_and_both_stay`, and 2 more | `3 failed, 233 passed in 7.62s` |
| reads | `t3-s02-read-outside-lock` | `src/lem/store/tasks.py` | not run: the text is not in the file (2 matches of old) |  |
| reads | `t3-s03-create-twice` | `src/lem/store/tasks.py:83` | `unit/store/test_store.py::test_store[c078_a_second_create_of_one_slug_is_refused_and_the_first_stays_whole]` | `1 failed, 378 passed, 5 warnings in 20.46s` |
| reads | `t3-s04-write-in-place` | `src/lem/kernel/files.py:80` | `unit/store/test_store.py::test_store[c079_a_failed_replace_keeps_the_old_bytes_and_leaves_no_temporary_file]` | `1 failed, 465 passed, 5 warnings in 21.86s` |
| reads | `t3-s05-temp-is-task` | `src/lem/store/task_file.py:75` | `unit/store/test_store.py::test_store[c079_a_folder_with_only_a_lock_and_a_temporary_file_is_no_task]` | `1 failed, 7 passed in 0.71s` |
| reads | `t3-s06-publish-over` | `src/lem/kernel/files.py:137` | `unit/store/test_store.py::test_store[c080_an_artifact_keeps_its_first_bytes_and_the_same_bytes_again_pass]` | `1 failed, 519 passed, 5 warnings in 23.55s` |
| reads | `t3-s07-every-skips-unread` | `src/lem/store/task_file.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t3-s08-no-read-back` | `src/lem/store/tasks.py:40` | `unit/store/test_store.py::test_store[c082_a_short_commit_id_is_a_fault_and_the_record_keeps_its_bytes]` | `1 failed, 431 passed, 5 warnings in 19.95s` |
| reads | `t3-s09-form-ignored` | `src/lem/store/forms.py:16` | `unit/task/test_unread_record.py::test_an_old_body_of_a_newer_form_or_release_is_refused[2-0.4.25-record-form]` | `1 failed, 256 passed in 9.05s` |
| reads | `t3-s10-newer-ignored` | `src/lem/store/forms.py:22` | `unit/store/test_prune.py::test_prune[c091_an_ended_task_of_a_newer_release_keeps_its_panel]`, and 2 more | `3 failed, 254 passed in 9.56s` |
| reads | `t3-s11-ended-reopens` | `src/lem/store/tasks.py:133` | `unit/store/test_ended_write.py::test_a_write_that_moves_an_ended_task_is_refused_and_the_file_stays[answered-building]`, and 8 more | `9 failed, 228 passed in 9.37s` |
| reads | `t3-s12-tried-held` | `src/lem/kernel/locks.py:39` | `HANG tests/unit/landing/test_two_counts.py::test_a_lend_and_return_read_in_the_release_before_as_a_free_and_take` | `no last line: the run of the selected tests hung, the case above still running after 19 min, and was stopped` |
| reads | `t3-s13-live-folded` | `src/lem/store/retention/live.py:67` | `unit/store/test_prune.py::test_prune[c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes]` | `1 failed, 21 passed in 1.95s` |
| reads | `t3-s14-state-link` | `src/lem/store/retention/files.py:43` | `unit/store/test_prune.py::test_prune[c090_a_state_folder_that_is_a_link_is_refused_and_its_target_stays]` | `1 failed, 24 passed in 1.90s` |
| reads | `t3-s15-follow-link` | `src/lem/store/retention/files.py:79` | none of the five fast levels | `1619 passed, 8 warnings in 38.17s` |
| reads | `t3-s16-newer-pruned` | `src/lem/store/retention/live.py:78` | `unit/store/test_prune.py::test_prune[c091_an_ended_task_of_a_newer_release_keeps_its_panel]` | `1 failed, 21 passed in 1.93s` |
| reads | `t3-s17-unread-pruned` | `src/lem/store/retention/live.py:63` | `unit/store/test_prune.py::test_prune[c091_a_task_whose_record_does_not_read_keeps_its_panel]`, and 2 more | `3 failed, 22 passed in 1.93s` |
| reads | `t3-s18-tasks-link` | `src/lem/store/retention/live.py:49` | `unit/store/test_prune.py::test_prune_keeps_panels_when_the_task_record_is_behind_a_link[tasks]` | `1 failed, 24 passed in 1.92s` |
| reads | `t3-s19-record-link` | `src/lem/store/retention/live.py:72` | `unit/store/test_prune.py::test_prune_keeps_panels_when_the_task_record_is_behind_a_link[tasks/export-notes/task.json]` | `1 failed, 24 passed in 1.95s` |
| reads | `t3-s20-panel-suffix` | `src/lem/store/retention/live.py:42` | `unit/store/test_prune.py::test_prune[c091_a_live_tasks_experts_and_dated_panels_stay_and_an_ended_tasks_panel_goes]` | `1 failed, 8 passed in 0.69s` |
| reads | `t3-s21-days-no-dry` | `src/lem/app/retention_days.py:22` | `unit/store/test_keep_days.py::test_days_with_no_dry_run_are_refused` | `1 failed, 3 passed in 0.73s` |
| reads | `t3-s22-release-strings` | `src/lem/kernel/release.py:50` | `unit/criteria/test_show.py::test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on` | `1 failed, 443 passed, 5 warnings in 11.53s` |
| reads | `t3-s23-update-writes-newer` | `src/lem/store/tasks.py` | not run: the text is not in the file (2 matches of old) |  |
| reads | `t3-s25-inside-always` | `src/lem/store/retention/files.py:79` | none of the five fast levels | `1619 passed, 8 warnings in 38.68s` |
| reads | `t3-s26-live-call-old` | `src/lem/store/retention/rules.py:73` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]`, and 1 more | `2 failed, 20 passed in 2.07s` |
| reads | `t3-p02-version-without-before` | `.claude-plugin/plugin.json` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t3-s27-small-record-goes` | `src/lem/store/retention/rules.py:58` | `unit/board/duties/test_retention.py::test_an_old_task_keeps_its_documents_its_approval_and_the_change_after_it`, and 2 more | `3 failed, 4 passed in 0.68s` |
| reads | `t3-s28-fold-drops-statuses` | `src/lem/store/retention/fold.py:87` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]` | `1 failed, 6 passed in 0.67s` |
| reads | `t3-m01-move-table` | `src/lem/model/task/table.py:45` | `unit/task/test_moves.py::test_moves[C073]` | `1 failed, 1618 passed, 8 warnings in 40.95s` |
| reads | `t3-m02-ended-moves` | `src/lem/model/task/table.py:188` | `unit/task/test_moves.py::test_moves[C073]`, and 1 more | `2 failed, 15 passed in 2.75s` |
| reads | `t3-m03-ended-copy` | `src/lem/store/retention/rules.py:38` | `unit/store/test_prune.py::test_prune[c089_a_live_task_keeps_its_files_an_old_one_its_small_record_and_a_second_run_changes_nothing]`, and 2 more | `3 failed, 1616 passed, 8 warnings in 37.61s` |
| reads | `t3-m04-by-land` | `src/lem/model/task/table.py:157` | `unit/task/test_moves.py::test_moves[C073]`, and 1 more | `2 failed, 15 passed in 2.72s` |
| reads | `t3-f01-sync-dirty` | `src/lem/app/tasks/sync_tip.py:38` | `unit/task/test_feature_git_acts.py::test_a_sync_refuses_a_worktree_with_changes_no_commit_holds` | `1 failed in 0.69s` |
| reads | `t3-f02-sync-diverged` | `src/lem/app/tasks/sync_tip.py:67` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-apart]`, and 1 more | `2 failed, 2 passed in 0.77s` |
| reads | `t3-f03-sync-resolution` | `src/lem/app/tasks/sync_tip.py:103` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-resolution]` | `1 failed, 3 passed in 0.77s` |
| reads | `t3-f04-undone-none` | `src/lem/app/tasks/sync_tip.py:125` | `unit/task/test_feature_git_acts.py::test_a_sync_with_no_merge_to_take_back_resets_nothing` | `1 failed, 4 passed in 0.77s` |
| reads | `t3-f05-split-pushes` | `src/lem/app/tasks/split_branch.py:48` | `unit/task/test_feature_git_acts.py::test_a_split_pushes_nothing_when_origin_has_the_features_branch` | `1 failed, 5 passed in 3.82s` |
| reads | `t3-g01-git-env` | `src/lem/adapters/git_cli_shell.py:119` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_COMMON_DIR-said]`, and 3 more | `4 failed, 315 passed, 5 warnings in 15.41s` |
| reads | `t3-w01-on-branch` | `src/lem/app/tasks/heads.py:49` | `unit/task/test_worktree.py::test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves[another-task]`, and 2 more | `3 failed, 2 passed in 2.78s` |
| reads | `t3-w02-own-branch` | `src/lem/app/tasks/where.py:74` | `unit/task/test_open.py::test_a_branch_that_is_the_base_or_protected_is_refused_at_the_open_with_no_record[main]`, and 2 more | `3 failed, 6 passed in 4.36s` |
| reads | `t3-w03-checkout` | `src/lem/app/tasks/where.py:85` | `unit/task/test_worktree.py::test_a_worktree_asked_for_another_checkout_is_refused_and_touches_neither` | `1 failed, 5 passed in 3.18s` |
| reads | `t3-w04-branch-unrecorded` | `src/lem/app/tasks/worktree.py:67` | none of the five fast levels | `1619 passed, 8 warnings in 39.57s` |
| reads | `t3-w05-fetch-pulls` | `src/lem/adapters/git_cli_acts.py:41` | `unit/task/test_open.py::test_a_branch_origin_has_is_refused_before_the_task_is_written` | `1 failed, 6 passed in 7.37s` |
| reads | `t3-i01-ignore-over` | `src/lem/app/init/setup.py:53` | `unit/settings/test_settings_links.py::test_init_adds_its_lines_to_the_file_the_ignore_link_points_at_once` | `1 failed, 3 passed in 0.79s` |
| reads | `t3-i02-import-over` | `src/lem/app/init/legacy.py:77` | `unit/settings/test_init.py::test_an_import_keeps_the_owners_newer_choice_and_the_old_file_until_the_new_is_written` | `1 failed in 0.73s` |
| reads | `t3-i03-old-first` | `src/lem/app/init/setup.py:114` | `unit/settings/test_init.py::test_an_import_keeps_the_owners_newer_choice_and_the_old_file_until_the_new_is_written` | `1 failed, 2 passed in 0.77s` |
| reads | `t3-i04-base-default` | `src/lem/app/init/origin.py:69` | `unit/settings/test_init.py::test_init_takes_the_base_named_then_origins_default_never_the_checkouts_branch[origin-head]` | `1 failed, 1 passed in 0.74s` |
| reads | `t3-i06-base-ignored` | `src/lem/app/init/origin.py:69` | `unit/settings/test_init.py::test_init_takes_the_base_named_then_origins_default_never_the_checkouts_branch[base-named]` | `1 failed, 1 passed in 0.71s` |
| reads | `t3-i05-rulings-worktree` | `src/lem/cli/path/command.py:57` | `unit/settings/test_init.py::test_path_gives_one_absolute_path_from_any_folder_of_the_checkout[backlog-docs-backlog]`, and 11 more | `12 failed, 1607 passed, 8 warnings in 36.66s` |
| reads | `t3-i07-worktree-is-checkout` | `src/lem/store/places.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t3-l01-not-utf8` | `src/lem/settings/files.py:41` | `unit/settings/test_load.py::test_a_file_that_is_not_utf8_is_refused_by_name[local]`, and 1 more | `2 failed, 241 passed in 9.95s` |
| reads | `t3-l02-own-land-agent` | `src/lem/settings/personal.py:44` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[land-agent-home]`, and 1 more | `2 failed, 1617 passed, 8 warnings in 36.09s` |
| reads | `t3-l03-landing-owner` | `src/lem/settings/landing.py:44` | `unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent`, and 3 more | `4 failed, 31 passed in 4.38s` |
| reads | `t3-l04-owner-said` | `src/lem/settings/land.py:33` | `unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent`, and 3 more | `4 failed, 214 passed, 5 warnings in 12.12s` |
| reads | `t3-l05-team-from-branch` | `src/lem/settings/base.py:113` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]`, and 15 more | `16 failed, 285 passed, 5 warnings in 10.86s` |
| reads | `t3-l06-own-base` | `src/lem/settings/personal.py:44` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[base-main-home]`, and 1 more | `2 failed, 1617 passed, 8 warnings in 36.85s` |
| reads | `t3-l07-own-protected` | `src/lem/settings/personal.py:44` | `unit/settings/test_load.py::test_his_own_file_says_of_the_branch_only_that_the_merge_is_his[protected-main-home]`, and 1 more | `2 failed, 1617 passed, 8 warnings in 37.72s` |
| reads | `t3-l08-team-owner-ignored` | `src/lem/settings/landing.py:44` | `unit/landing/test_merge_authority.py::test_the_teams_file_refuses_the_merge_agents_merge_and_no_call_reaches_the_forge`, and 1 more | `2 failed, 33 passed in 4.37s` |
| reads | `t3-o01-claim-his-folder` | `src/lem/kernel/folders.py:40` | `unit/settings/test_owned_folders.py::test_a_command_refuses_a_folder_of_his_with_no_marker_and_writes_nothing[home]`, and 1 more | `2 failed, 18 passed in 1.75s` |
| reads | `t3-o02-hook-claims` | `src/lem/hooks/marker.py:71` | `hooks/test_corrections.py::test_nothing_is_handed_on_without_the_machines_yes_or_where_lem_0_3_keeps_its_files`, and 2 more | `3 failed, 1616 passed, 8 warnings in 36.66s` |
| reads | `t3-e01-team-link` | `src/lem/settings/edit.py:90` | `unit/settings/test_set.py::test_a_local_file_linked_to_the_teams_file_is_refused_and_the_team_keeps_its_bytes` | `1 failed, 6 passed in 0.91s` |
| reads | `t3-e02-link-unlinked` | `src/lem/settings/edit.py:78` | `unit/settings/test_settings_links.py::test_the_last_setting_taken_back_keeps_the_link_and_lems_line_in_the_target` | `1 failed, 10 passed in 1.56s` |
| reads | `t3-e03-comments` | `src/lem/settings/edit.py:45` | `unit/settings/test_parked_tables.py::test_a_home_file_with_the_old_tables_loads_and_lem_does_not_change_it`, and 7 more | `8 failed, 12 passed in 1.57s` |
| reads | `t3-e04-link-replaced` | `src/lem/kernel/files.py:39` | `unit/kernel/test_whole_write_links.py::test_a_chain_of_links_is_written_at_its_last_file_and_each_link_stays`, and 9 more | `10 failed, 503 passed, 5 warnings in 17.02s` |
| reads | `t3-k01-keep-days-team` | `src/lem/app/retention_days.py:21` | `unit/store/test_keep_days.py::test_keep_days_come_from_the_local_file_before_the_teams[10-3-kept0]`, and 1 more | `2 failed, 16 passed in 1.97s` |
| reads | `t3-b01-merge-held` | `src/lem/board/duties/merge.py:98` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a` | `1 failed, 5 passed in 1.23s` |
| reads | `t3-b02-merge-waits` | `src/lem/board/duties/merge.py:97` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[a`, and 1 more | `2 failed, 4 passed in 1.16s` |
| reads | `t3-b03-merge-running` | `src/lem/board/duties/merge.py:99` | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[this` | `1 failed, 5 passed in 1.26s` |
| reads | `t3-b04-merge-his` | `src/lem/board/duties/merge.py:95` | `unit/board/duties/test_merge_wakes.py::test_an_open_tasks_own_free_step_gets_one_wake_once_no_turn_runs[a`, and 3 more | `5 failed, 8 passed in 2.02s` |
| reads | `t3-b05-merge-owner` | `src/lem/board/duties/merge.py:101` | `model/test_approval.py::test_the_merge_duty_the_line_and_the_owners_wait_follow_the_rule`, and 1 more | `2 failed, 1617 passed, 8 warnings in 38.66s` |
| reads | `t3-b06-clean-hold` | `src/lem/model/landing/taker.py:91` | `unit/board/duties/test_server_contract.py::test_duties[C197-hold]` | `1 failed, 9 passed in 1.39s` |
| reads | `t3-b07-clean-ticket` | `src/lem/model/landing/taker.py:93` | `unit/board/duties/test_server_contract.py::test_duties[C197-feature]`, and 2 more | `3 failed, 7 passed in 1.40s` |
| reads | `t3-b08-clean-step` | `src/lem/app/landing/clean_taken.py:34` | `unit/board/duties/test_server_contract.py::test_duties[C197-not-landed]` | `1 failed, 24 passed in 2.10s` |
| reads | `t3-b09-clean-two` | `src/lem/board/duties/clean.py:46` | `unit/board/duties/test_server_contract.py::test_duties[C197-one-at-a-time]` | `1 failed, 23 passed in 1.93s` |
| reads | `t3-b10-merge-twice` | `src/lem/board/duties/memory.py:106` | `unit/board/duties/test_server_contract.py::test_duties[C199]` | `1 failed, 10 passed, 2 warnings in 1.70s` |
| reads | `t3-b11-clean-twice` | `src/lem/board/duties/memory.py:115` | `unit/board/duties/test_server_contract.py::test_duties[C199]` | `1 failed, 8 passed in 0.97s` |
| reads | `t3-b12-booked-twice` | `src/lem/board/duties/forge_book.py:45` | `unit/board/duties/test_server_contract.py::test_duties[C198]` | `1 failed, 8 passed in 1.02s` |
| reads | `t3-b23-clean-before-merge` | `src/lem/model/landing/phases.py:174` | `contract/test_stop_merge_push.py::test_criterion_8_a_push_origin_refuses_merges_nothing_and_the_hold_says_gits_words`, and 85 more | `87 failed, 49 passed in 3.48s` |
| reads | `t3-b24-clean-after-end` | `src/lem/model/landing/phases.py:201` | `unit/board/duties/test_server_contract.py::test_duties[C197-ended]` | `1 failed, 14 passed in 2.11s` |
| reads | `t3-b13-funnel` | `src/lem/board/door.py:100` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-funnel]` | `1 failed, 10 passed, 2 warnings in 1.91s` |
| reads | `t3-b14-login` | `src/lem/board/door.py:64` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[door-another-login]`, and 1 more | `2 failed, 9 passed, 2 warnings in 1.91s` |
| reads | `t3-b15-act-origin` | `src/lem/board/listener.py:47` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[act-foreign-origin]` | `1 failed, 10 passed, 2 warnings in 1.86s` |
| reads | `t3-b16-act-local` | `src/lem/board/listener.py:39` | `unit/board/service/test_read_contract.py::test_door_lets_in_only_the_request_its_listener_reads[act-not-local]` | `1 failed, 10 passed, 2 warnings in 1.87s` |
| reads | `t3-b17-post-route` | `src/lem/board/own_routes.py:19` | `unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[methods]` | `1 failed, 1618 passed, 8 warnings in 36.41s` |
| reads | `t3-b22-form` | `src/lem/board/templates/page.html:16` | `unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[forms]` | `1 failed, 1618 passed, 8 warnings in 36.74s` |
| reads | `t3-b18-wait-thread` | `src/lem/board/views/waits/rows.py:57` | `unit/board/views/test_moved_ask_link.py::test_criterion_4_the_panel_links_the_thread_of_the_moved_ask` | `1 failed in 0.92s` |
| reads | `t3-b19-replaces` | `src/lem/board/install.py:105` | `unit/board/test_install_replaces.py::test_on_a_mac_with_a_switch_only_the_install_it_names_replaces_another[no` | `1 failed, 7 passed in 0.63s` |
| reads | `t3-b20-handover` | `src/lem/board/handover.py:104` | `unit/board/test_server_start.py::test_a_moved_keg_hands_over_once_for_each_reason` | `1 failed, 1618 passed, 8 warnings in 36.73s` |
| reads | `t3-b21-session-vars` | `src/lem/board/opening.py:36` | `unit/board/test_server_start.py::test_the_start_drops_the_variables_of_the_session_that_started_it` | `1 failed in 1.35s` |
| reads | `t3-c01-returned-refusal-0` | `src/lem/cli/output.py:33` | `unit/cli/test_commands.py::test_cli[C203-returned-refusal]` | `1 failed, 3 passed in 0.83s` |
| reads | `t3-c02-not-ok-0` | `src/lem/cli/output.py:35` | `unit/cli/test_commands.py::test_cli[C203-returned-not-ok]` | `1 failed, 3 passed in 0.84s` |
| reads | `t3-c03-raised-refusal-0` | `src/lem/cli/output.py:56` | `unit/landing/test_owner_word_proof.py::test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`, and 14 more | `15 failed, 7 passed in 1.94s` |
| reads | `t3-c04-fault-0` | `src/lem/cli/output.py:62` | `unit/cli/test_commands.py::test_cli[C203-returned-not-ok]` | `1 failed, 3 passed in 0.83s` |
| reads | `t3-u01-his-rules` | `src/lem/cli/uninstall/rules.py:51` | `unit/cli/test_uninstall_guards.py::test_only_lems_exact_allow_rules_are_removed` | `1 failed, 13 passed in 0.88s` |
| reads | `t3-u02-open-tasks` | `src/lem/cli/uninstall/repos.py:99` | `unit/cli/test_uninstall_guards.py::test_an_open_task_refuses_the_read_before_the_question_unless_force` | `1 failed, 17 passed in 1.04s` |
| reads | `t3-u03-his-no` | `src/lem/cli/uninstall/command.py:56` | `unit/cli/test_uninstall_guards.py::test_with_no_terminal_or_after_his_no_nothing_is_removed[True-uninstall-no]` | `1 failed, 3 passed in 0.76s` |
| reads | `t3-u04-changed-before` | `src/lem/cli/uninstall/command.py:108` | `unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home`, and 1 more | `2 failed, 12 passed in 0.90s` |
| reads | `t3-u05-changed-after` | `src/lem/cli/uninstall/repos.py:139` | `unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home` | `1 failed, 7 passed in 0.94s` |
| reads | `t3-u06-state-goes` | `src/lem/cli/uninstall/repos.py:117` | none of the five fast levels | `1619 passed, 8 warnings in 37.34s` |
| reads | `t3-u07-emptied-over-his` | `src/lem/cli/uninstall/computer.py:71` | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[his` | `1 failed, 6 passed in 0.94s` |
| reads | `t3-v02-handover-refused` | `src/lem/__main__.py:56` | `hooks/test_host_versions.py::test_each_repair_and_handoff_command_answers_with_a_version_mismatch`, and 1 more | `2 failed, 2 passed in 0.77s` |
| reads | `t3-v01-version` | `src/lem/__main__.py:76` | `hooks/test_host_versions.py::test_a_stale_codex_manifest_stops_hooks_and_names_the_codex_repair`, and 3 more | `4 failed in 0.64s` |
| reads | `t3-se01-handoff-old` | `src/lem/app/sessions/handoff.py:97` | `unit/sessions/test_sessions.py::test_sessions[C180-stale]` | `1 failed, 15 passed in 2.01s` |
| reads | `t3-se02-handoff-phase` | `src/lem/app/sessions/handoff.py:91` | `unit/sessions/test_sessions.py::test_sessions[C180-phase]` | `1 failed, 15 passed in 1.92s` |
| reads | `t3-se03-same-phase` | `src/lem/app/sessions/handing.py:142` | `unit/sessions/test_sessions.py::test_sessions[C180-same]` | `1 failed, 14 passed in 1.83s` |
| reads | `t3-se04-handoff-other` | `src/lem/app/sessions/handoff.py:70` | `unit/sessions/test_sessions.py::test_sessions[C180-other]` | `1 failed, 15 passed in 1.89s` |
| reads | `t3-se05-second-open` | `src/lem/app/sessions/opening.py:93` | `unit/sessions/test_open_unread.py::test_an_unread_record_with_no_open_on_record_opens_in_the_build` | `1 failed, 3 passed in 0.98s` |
| reads | `t3-se06-board-second-open` | `src/lem/board/acts/going.py:99` | none of the five fast levels | `1619 passed, 8 warnings in 37.49s` |
| reads | `t3-se07-select` | `src/lem/adapters/terminal_agterm.py:58` | `unit/sessions/test_sessions.py::test_sessions[C182-flag]` | `1 failed, 14 passed in 1.82s` |
| reads | `t3-se08-server-selects` | `src/lem/app/sessions/opening.py:108` | `unit/sessions/test_sessions.py::test_sessions[C182-tick]` | `1 failed, 37 passed in 2.07s` |
| reads | `t3-se09-not-the-tasks` | `src/lem/app/sessions/closing.py:181` | `unit/sessions/test_sessions.py::test_sessions[C184-not-the-tasks]` | `1 failed, 18 passed in 1.90s` |
| reads | `t3-se10-selected` | `src/lem/app/sessions/closing.py:128` | `unit/sessions/test_sessions.py::test_sessions[C184-selected]` | `1 failed, 14 passed in 1.79s` |
| reads | `t3-se11-unmarked` | `src/lem/adapters/agterm_sessions.py:93` | `unit/sessions/test_sessions.py::test_sessions[C184-unmarked]` | `1 failed, 14 passed in 1.84s` |
| reads | `t3-se12-adapter-selected` | `src/lem/adapters/agterm_sessions.py:93` | `unit/sessions/test_sessions.py::test_sessions[C184-adapter]`, and 1 more | `2 failed, 13 passed in 1.86s` |
| reads | `t3-se13-tree-empty` | `src/lem/adapters/agterm_tree.py:139` | `unit/sessions/test_sessions.py::test_sessions[X100]` | `1 failed, 14 passed in 1.84s` |
| reads | `t3-se14-talk-ignore` | `src/lem/store/guard.py:40` | `unit/addons/outside/test_experts.py::test_brief_and_shared_pick`, and 1 more | `2 failed, 556 passed, 5 warnings in 19.08s` |
| reads | `t3-se15-plugin-dir` | `src/lem/app/sessions/opening.py:140` | `unit/sessions/test_codex_lead.py::test_a_claude_seat_named_in_the_settings_opens_the_launch_line_of_main`, and 1 more | `2 failed, 42 passed in 2.19s` |
| reads | `t3-h01-handoff-link` | `src/lem/hooks/handoff.py:26` | `unit/sessions/test_hook_rules.py::test_the_hand_off_file_is_a_new_file_and_never_written_through_a_link` | `1 failed, 1618 passed, 8 warnings in 37.05s` |
| reads | `t3-h02-hook-waits` | `src/lem/hooks/handoff.py:108` | `unit/sessions/test_hook_rules.py::test_the_hook_starts_its_worker_detached_and_waits_for_nothing` | `1 failed in 0.61s` |
| reads | `t3-a01-waiting-link` | `src/lem/addons/corrections/worker.py:86` | `unit/addons/flow/test_corrections.py::test_a_link_in_the_waiting_folder_is_refused_and_its_target_kept` | `1 failed, 10 passed in 1.12s` |
| reads | `t3-a02-request-more` | `src/lem/addons/corrections/question.py:51` | `unit/addons/flow/test_corrections.py::test_the_request_to_jev_is_the_agreed_body_and_nothing_more` | `1 failed, 3 passed in 0.87s` |
| reads | `t3-a03-other-repo` | `src/lem/addons/corrections/worker.py:66` | `unit/addons/flow/test_corrections.py::test_the_worker_checks_the_origin_worktree_before_it_sends[False]` | `1 failed, 3 passed in 0.90s` |
| reads | `t3-p01-skill-name` | `skills/lem-panel/SKILL.md:2` | `hooks/test_plugin_shape.py::test_the_skill_and_agent_names_are_local_to_lem`, and 1 more | `2 failed, 1617 passed, 8 warnings in 37.91s` |
| reads | `t3-gn1-look-before-lock` | `src/lem/app/sessions/guard_steps.py:26` | `unit/board/duties/test_guard_newest.py::test_a_newer_session_opened_under_the_lock_makes_the_step_act_on_nothing`, and 1 more | `2 failed, 15 passed in 1.87s` |
| reads | `t3-gn2-older-session` | `src/lem/app/sessions/guard_acts.py:78` | `unit/board/duties/test_guard_newest.py::test_a_newer_session_opened_under_the_lock_makes_the_step_act_on_nothing` | `1 failed, 16 passed in 1.89s` |
| reads | `t3-g02-git-dir-only` | `src/lem/adapters/git_cli_shell.py:30` | `unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named[GIT_DIR-said]` | `1 failed, 1618 passed, 8 warnings in 36.89s` |
| reads | `t3-g03-raw-env` | `src/lem/adapters/git_cli_shell.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t3-g04-tried-env` | `src/lem/adapters/git_cli_shell.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t3-f06-sync-holds-start` | `src/lem/app/tasks/sync_tip.py:63` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[builder-on-origin]` | `1 failed, 3 passed in 0.74s` |
| reads | `t3-f07-sync-keeps-own-merge` | `src/lem/app/tasks/sync_tip.py:68` | `unit/task/test_feature_git_acts.py::test_a_sync_drops_only_its_own_merge_and_keeps_a_builders_commit[own-merge]` | `1 failed, 3 passed in 0.74s` |
| reads | `t4-forge-pin` | `src/lem/adapters/forge_gh_pulls.py:136` | `contract/test_forge_gh.py::test_a_merge_passes_the_proposed_head_as_the_head_github_must_match` | `1 failed in 1.34s` |
| reads | `t4-ff-branch` | `src/lem/adapters/git_cli_acts.py:172` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[another-branch]`, and 1 more | `2 failed, 3 passed in 2.58s` |
| reads | `t4-ff-head` | `src/lem/adapters/git_cli_acts.py:181` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[local-commit]` | `1 failed, 4 passed in 2.51s` |
| reads | `t4-ff-noff` | `src/lem/adapters/git_cli_acts.py:178` | `contract/test_git_acts.py::test_a_fast_forward_refuses_a_checkout_it_cannot_follow[diverged]` | `1 failed, 4 passed in 2.58s` |
| reads | `t4-ff-target` | `src/lem/adapters/git_cli_acts.py:178` | `contract/test_git_acts.py::test_a_fast_forward_lands_on_the_commit_it_read` | `1 failed, 4 passed in 2.52s` |
| reads | `t4-push-named` | `src/lem/adapters/git_cli_acts.py:98` | `contract/test_git_acts.py::test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease[named-commit]` | `1 failed, 7 passed in 6.95s` |
| reads | `t4-push-force` | `src/lem/adapters/git_cli_acts.py:97` | `contract/test_git_acts.py::test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease[lease]` | `1 failed, 7 passed in 7.03s` |
| reads | `t4-del-local` | `src/lem/adapters/git_cli_acts.py:166` | `contract/test_git_acts.py::test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes[local-branch]` | `1 failed, 1 passed in 1.21s` |
| reads | `t4-del-origin` | `src/lem/adapters/forge_gh_pulls.py:161` | `contract/test_forge_gh.py::TestForgeGh::test_a_branch_copy_is_deleted_only_at_the_commit_named` | `1 failed, 1618 passed, 8 warnings in 36.68s` |
| reads | `t4-wt-force` | `src/lem/adapters/git_cli_acts.py:142` | `contract/test_git_acts.py::test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes[dirty-worktree]` | `1 failed, 2 passed in 1.37s` |
| reads | `t4-reset-dirty` | `src/lem/adapters/git_cli_acts.py:153` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[dirty]`, and 1 more | `2 failed, 1 passed in 1.29s` |
| reads | `t4-reset-ignored` | `src/lem/adapters/git_cli_acts.py:158` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[ignored]` | `1 failed, 2 passed in 1.29s` |
| reads | `t4-reset-moved` | `src/lem/adapters/git_cli_ref.py:63` | `contract/test_git_acts.py::test_a_reset_refuses_and_keeps_the_bytes[moved-after-the-check]` | `1 failed, 2 passed in 1.30s` |
| reads | `t4-tree-changed` | `src/lem/app/landing/checks_judge.py:43` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-tracked-file]` | `1 failed, 2 passed in 1.67s` |
| reads | `t4-tree-commit` | `src/lem/app/landing/checks_judge.py:46` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-commit]` | `1 failed, 2 passed in 1.69s` |
| reads | `t4-plan-other` | `src/lem/app/landing/checks_plan.py:37` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-other-criteria-at-the-tip]` | `1 failed, 2 passed in 1.55s` |
| reads | `t4-plan-none` | `src/lem/app/landing/checks_plan.py:37` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-no-plan-at-the-tip]` | `1 failed, 2 passed in 1.57s` |
| reads | `t4-plan-head` | `src/lem/app/landing/checks_plan.py:25` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-the-approved-plan-at-the-tip]` | `1 failed, 2 passed in 1.56s` |
| reads | `t4-carry-code` | `src/lem/app/landing/item_carry.py:31` | `unit/landing/test_later_run_read.py::test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read[code-after-the-review]`, and 1 more | `2 failed, 18 passed in 3.81s` |
| reads | `t4-carry-old` | `src/lem/app/landing/item_carry.py:31` | `unit/landing/test_review.py::test_an_edit_of_the_tasks_item_or_deletion_of_another_invalidates_coverage[delete-other]`, and 3 more | `4 failed, 16 passed in 3.79s` |
| reads | `t4-swept` | `src/lem/app/landing/checks_tree.py:110` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-files-left]` | `1 failed, 2 passed in 1.65s` |
| reads | `t4-prot-split` | `src/lem/app/tasks/split_branch.py:53` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[split]` | `1 failed, 4 passed in 3.47s` |
| reads | `t4-prot-sync` | `src/lem/app/tasks/sync_push.py:58` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[sync]` | `1 failed, 2 passed in 2.24s` |
| reads | `t4-prot-landing` | `src/lem/app/landing/propose_push.py:50` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]` | `1 failed, 10 passed in 6.58s` |
| reads | `t4-set-shown` | `src/lem/settings/base_copy.py:103` | `contract/test_team_settings_base.py::test_a_landing_stops_on_the_same_fault_and_runs_no_command_of_the_branch[blob]` | `1 failed, 30 passed in 5.58s` |
| reads | `t4-set-blob` | `src/lem/adapters/git_cli_facts.py:104` | `contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read`, and 2 more | `3 failed, 21 passed in 4.79s` |
| reads | `t4-set-tree` | `src/lem/adapters/git_cli_facts.py:99` | `contract/test_settings_source.py::test_show_tells_a_name_that_is_not_there_from_an_object_git_cannot_read` | `1 failed, 32 passed in 5.63s` |
| reads | `t4-hook-working` | `src/lem/hooks/team_file.py:56` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[a_base_that_names_another]`, and 1 more | `2 failed, 2 passed in 1.19s` |
| reads | `t4-app-working` | `src/lem/settings/base.py:131` | `contract/test_settings_source.py::test_the_hooks_reader_and_the_apps_give_the_bytes_of_the_same_source[a_base_that_names_another]`, and 6 more | `7 failed, 10 passed in 4.31s` |
| reads | `t4-c125-worktree` | `src/lem/store/places.py:126` | `unit/asks/test_explainer_asks.py::test_criterion_5_his_explain_this_on_a_page_the_move_took_asks_for_the_page`, and 4 more | `5 failed, 499 passed, 5 warnings in 16.46s` |
| reads | `t4-event-deadline` | `src/lem/hooks/raw.py:54` | `hooks/test_entry.py::test_the_event_is_its_first_whole_object_and_no_event_at_the_deadline[half]` | `1 failed, 13 passed, 1 warning in 10.90s` |
| reads | `t4-main-fail` | `src/lem/hooks/main.py:94` | `hooks/test_entry.py::test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0` | `1 failed in 0.56s` |
| reads | `t4-app-whole` | `src/lem/hooks/main.py:68` | none of the five fast levels | `1619 passed, 8 warnings in 36.92s` |
| reads | `t4-serve-off` | `src/lem/hooks/serve.py:40` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | `1 failed in 0.59s` |
| reads | `t4-serve-usable` | `src/lem/hooks/serve.py:52` | `unit/sessions/test_hook_rules.py::test_the_server_starts_for_the_main_checkout_of_a_repository_of_lem_unless_it_is_off` | `1 failed in 0.58s` |
| reads | `t4-fence-notask` | `src/lem/hooks/load_fence.py:51` | none of the five fast levels | `1619 passed, 8 warnings in 36.62s` |
| reads | `t4-fence-nooffer` | `src/lem/hooks/load_fence.py:51` | `contract/test_update_refs.py::test_criterion_13_the_hook_refuses_a_rebase_or_pull_that_moves_a_second_branch`, and 7 more | `8 failed in 1.47s` |
| reads | `t4-fence-notable` | `src/lem/hooks/load_fence.py:81` | `hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[load-no-table]` | `1 failed, 1 passed in 0.66s` |
| reads | `t4-fence-text` | `src/lem/hooks/load_fence.py:84` | `hooks/test_load_fence.py::test_a_machine_file_the_app_refuses_holds_no_call[slots-a-text]` | `1 failed, 1 passed in 0.66s` |
| reads | `t4-offer-anywhere` | `src/lem/hooks/test_runs.py:57` | `hooks/test_load_fence.py::test_the_fence_offers_the_line_with_its_prefix_before_each_test_run[fenced-already]`, and 1 more | `2 failed, 9 passed in 0.63s` |
| reads | `t4-yes-tables` | `src/lem/hooks/machine_yes.py:6` | `hooks/test_machine_yes.py::test_the_hook_and_the_app_say_yes_to_the_same_machine_files[unknown-table]`, and 1 more | `2 failed, 1617 passed, 8 warnings in 37.42s` |
| reads | `t4-yes-word` | `src/lem/hooks/machine_yes.py:18` | `unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem` | `1 failed, 7 passed in 0.79s` |
| reads | `t4-worker-yes` | `src/lem/addons/corrections/worker.py:62` | `unit/addons/flow/test_corrections.py::test_the_repositorys_own_yes_sends_nothing`, and 1 more | `2 failed, 4 passed in 0.91s` |
| reads | `t4-v-runbehind` | `src/lem/hooks/main.py:72` | `hooks/test_host_versions.py::test_a_stale_codex_manifest_stops_hooks_and_names_the_codex_repair`, and 1 more | `2 failed, 17 passed in 1.66s` |
| reads | `t4-v-records` | `src/lem/hooks/session.py` | not run: the text is not in the file (0 matches of old) |  |
| reads | `t4-v-half` | `src/lem/hooks/versions.py:109` | `hooks/test_host_versions.py::test_a_stale_codex_manifest_stops_hooks_and_names_the_codex_repair`, and 3 more | `4 failed, 2 passed in 0.82s` |
| reads | `t4-v-damaged` | `src/lem/hooks/versions.py:123` | `hooks/test_versions.py::test_a_manifest_that_does_not_read_names_its_half_and_the_install_again[app]`, and 1 more | `2 failed, 7 passed in 1.42s` |
| reads | `t4-v-same` | `src/lem/hooks/versions.py:90` | `hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read` | `1 failed, 1618 passed, 8 warnings in 43.54s` |
| reads | `t4-teammate-fix` | `src/lem/model/landing/base_said.py:58` | `model/test_start.py::test_the_teammate_refusal_s_fix_takes_their_commits_by_a_line_the_reach_hook_lets_through` | `1 failed, 1618 passed, 8 warnings in 37.08s` |
| reads | `t4-agterm-select` | `src/lem/adapters/terminal_agterm.py:58` | `unit/sessions/test_sessions.py::test_sessions[C182-flag]` | `1 failed, 14 passed in 1.81s` |
| reads | `t4-thread-camel` | `src/lem/ports/plannotator_threads.py:35` | none of the five fast levels | `1619 passed, 8 warnings in 38.68s` |
| reads | `t4-ml-order` | `src/lem/model/landing/merge_front.py:104` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[the` | `1 failed, 10 passed in 1.32s` |
| reads | `t4-ml-front` | `src/lem/model/landing/merge.py:243` | `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due` | `1 failed, 16 passed in 2.26s` |
| reads | `t4-pr-lay-all` | `src/lem/app/landing/checks_red_run.py:332` | none of the five fast levels | `1619 passed, 8 warnings in 37.39s` |
| reads | `t4-sk-landed` | `src/lem/model/landing/clean.py:152` | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[work-past-the-merge]` | `1 failed, 5 passed in 1.03s` |
| reads | `t4-sk-follow` | `src/lem/app/landing/merge_world.py:88` | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only` | `1 failed in 0.99s` |
| reads | `t4-pl-skillname` | `skills/lem-panel/SKILL.md:2` | `hooks/test_plugin_shape.py::test_the_skill_and_agent_names_are_local_to_lem`, and 1 more | `2 failed, 1617 passed, 8 warnings in 39.27s` |
| reads | `t4-pl-agentname` | `agents/lem-builder.md:2` | `hooks/test_plugin_shape.py::test_the_skill_and_agent_names_are_local_to_lem`, and 5 more | `6 failed, 1613 passed, 8 warnings in 36.92s` |
| reads | `t4-pl-hookevent` | `hooks/hooks.json:3` | `hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags` | `1 failed, 1618 passed, 8 warnings in 37.10s` |
| reads | `t4-thread-camel-real` | `src/lem/ports/plannotator_threads.py:35` | none of the five fast levels | `1619 passed, 8 warnings in 37.55s` |
| reads | `t4j-tree-changed` | `src/lem/app/landing/checks_judge.py:43` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-tracked-file]` | `1 failed, 2 passed in 1.91s` |
| reads | `t4j-tree-commit` | `src/lem/app/landing/checks_judge.py:46` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-a-commit]` | `1 failed, 2 passed in 1.73s` |
| reads | `t4j-swept` | `src/lem/app/landing/checks_tree.py:110` | `contract/test_landing_git.py::test_a_command_that_changes_the_tree_is_refused_and_what_it_leaves_goes[c010-files-left]` | `1 failed, 2 passed in 1.71s` |
| reads | `t4j-plan-other` | `src/lem/app/landing/checks_plan.py:37` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-other-criteria-at-the-tip]` | `1 failed, 2 passed in 1.57s` |
| reads | `t4j-plan-none` | `src/lem/app/landing/checks_plan.py:37` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-no-plan-at-the-tip]` | `1 failed, 2 passed in 1.59s` |
| reads | `t4j-plan-head` | `src/lem/app/landing/checks_plan.py:25` | `contract/test_landing_git.py::test_the_checks_take_the_criteria_only_when_the_plan_at_the_tip_agrees[c023-the-approved-plan-at-the-tip]` | `1 failed, 2 passed in 1.59s` |
| reads | `t4j-carry-code` | `src/lem/app/landing/item_carry.py:31` | `unit/landing/test_later_run_read.py::test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read[code-after-the-review]`, and 1 more | `2 failed, 18 passed in 4.01s` |
| reads | `t4j-carry-old` | `src/lem/app/landing/item_carry.py:31` | `unit/landing/test_review.py::test_an_edit_of_the_tasks_item_or_deletion_of_another_invalidates_coverage[delete-other]`, and 3 more | `4 failed, 16 passed in 3.82s` |
| reads | `t4j-prot-landing` | `src/lem/app/landing/propose_push.py:50` | `contract/test_protected_feature_push.py::test_a_protected_branch_receives_no_push[landing]` | `1 failed, 10 passed in 6.65s` |
| reads | `t4-sk-due` | `src/lem/app/landing/step.py:55` | `unit/landing/green/test_checks.py::test_a_proposal_while_the_checks_are_due_is_refused_and_makes_no_act` | `1 failed, 5 passed in 1.82s` |
| reads | `t4-pkg-hooks` | `pyproject.toml:128` | none of the five fast levels | `1619 passed, 8 warnings in 37.14s` |
| reads | `t4-pkg-version` | `.claude-plugin/plugin.json:3` | `contract/test_open_line_read_by_release.py::test_the_release_before_reads_the_records_and_what_waits_beside_a_line_of_an_open`, and 3 more | `4 failed, 1615 passed, 8 warnings in 38.05s` |

## The breaks of review 1 after the rebase

Review 1 of the branch rebased onto 001a4087b (must-fix 1 to 3) and the lens-holes check of its tip
3f480359d before the rebases (`.claude/reviews/2026-12-13/lens-holes/report-2.md` in the main checkout) named
narrower breaks than the ones the record's `the same break as` lines had read: each fails a cut
input and no kept case of the five fast levels. The five inputs came back in 2e5026ff5, and each
break ran from a probe at 2e5026ff5 before the rebases (`lem probe add`), on the five fast levels whole, by the line
of "How each break ran" with absolute paths and `LEM_SERVE=off`, the file written back after each.
The clean run first: `1669 passed, 8 warnings in 60.29s (0:01:00)`.

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r1-waiting-gate-dropped`: delete `waiting(record),` from the gates | `src/lem/model/landing/propose_gates.py:148` `gates` | `unit/criteria/test_decisions.py::test_breaker[C104-proposal-while-it-holds]` | `1 failed, 1668 passed, 8 warnings in 46.47s` |
| `r1-push-not-checked-tip`: `tip = context.world.tip` for `tip = checked_tip(context)` | `src/lem/app/landing/propose_push.py:49` `sent` | `unit/landing/test_git_acts.py::test_the_landings_push_refuses_a_branch_that_moved_after_the_step_read_it` | `1 failed, 1668 passed, 8 warnings in 46.78s` |
| `r1-tip-only-on-a-new-base`: compare the tips only when the base moved (`and checked.base != world.base`) | `src/lem/model/landing/checks.py:106` `holds` | `unit/landing/green/test_checks.py::test_checks_hold[c009-new-tip]`, `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[checks of another tip]`, `contract/test_landing_git.py::test_only_a_commit_of_the_filed_items_carries_the_checks[x014-a-code-commit]` | `3 failed, 1666 passed, 8 warnings in 48.93s` |
| `r1-items-carry-any-tip`: a run with filed items carries every moved tip (`not (checked.items_after or world.items_from(checked.tip))`) | `src/lem/model/landing/checks.py:106` `holds` | `contract/test_landing_git.py::test_only_a_commit_of_the_filed_items_carries_the_checks[x014-a-code-commit]` | `1 failed, 1668 passed, 8 warnings in 52.90s` |
| `r1-tip-only-while-preparing`: compare the tips only in a round of `preparing` | `src/lem/model/landing/checks.py:106` `holds` | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[checks of another tip]` | `1 failed, 1668 passed, 8 warnings in 56.11s` |

Each break fails only the inputs that came back, so each of the five is the fast catcher of a break
of its own. The kept journey
`tests/journeys/landing/test_review.py::test_filing_keeps_dispositions_and_leaves_checks_due_after_a_code_commit`
fails on the first two breaks of `holds` too (review 1), but a landing runs it only when its diff
changes that file.

The break of record line 63, `if holder is None:` for `if holder is None or holder == slug:` in
`src/lem/model/landing/front_refusal.py` `refusal`, ran in the same probe:
`unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front[the merge agent's merge at the front]`,
`unit/landing/test_merge_reconcile.py::test_reconcile_a_queue_receipt_keeps_the_task_until_the_forge_reports_the_merge`
and four rows of
`unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it`
fail on it (`6 failed, 1663 passed, 8 warnings in 51.25s`), so the record no longer says that only
the row catches it.

The breaks of record lines 62 and 64 ran from a probe at 7fa36f272 before the rebases, the same way (clean
`1669 passed, 8 warnings in 41.91s`), so the record no longer says that their rows alone catch them:

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r1-front-resumes-holder`: `if holder is None:` for `if holder is None or holder == record.task.slug:` | `src/lem/model/landing/merge_front.py:181` `resumes` | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run[at the front]`, `unit/landing/test_front_cleared.py::test_a_clearance_takes_its_turn_and_its_run_on_the_moved_base`, `unit/landing/test_front_run.py::test_a_step_of_the_fronts_run_is_taken_only_by_its_actor[the start of the open task at the front]` | `3 failed, 1666 passed, 8 warnings in 46.53s` |
| `r1-front-lined-landed`: `landed` added to `LINED`, which `authority` reads for `waits` | `src/lem/model/landing/merge_front.py:59` | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[the front merged, the next approval holds it]`, `unit/landing/test_front_cleared.py::test_a_clearance_takes_its_turn_and_its_run_on_the_moved_base` | `2 failed, 1667 passed, 8 warnings in 41.88s` |

## The breaks after the rebase onto 9eae02268

The branch was rebased onto 9eae02268 (feat(sessions): a new release of Lem stops no live task),
which wrote `tests/unit/cli/test_version_refusal.py` and `tests/hooks/test_versions.py` again:
two versions of the plugin and the app now refuse no command and stop no hook. Four tests of
`inventory.tsv` went with it, and their record lines say `removed: by main in 9eae02268` with the
case main wrote in their place. So the catchers that "The breaks of the reads" names for
`t3-v01-version`, `t3-v02-handover-refused`, `t4-v-half`, `t4-v-records` and `t4-v-runbehind` are
no longer on the branch; each of those breaks harms the behavior that 9eae02268 changed on
purpose, and no case comes back for it.

The two rows of `tests/hooks/test_versions.py::test_the_line_names_the_half_behind_with_its_update`
that the read cut as the same break as `test_on_two_versions_only_session_start_runs_and_it_gets_the_line`,
a case 9eae02268 took out, were read again on 2026-12-13. Each row's break ran from a probe at the
rebased tip 51a77b3e5 before the rebases (`lem probe add`), on the five fast levels whole, by the line of "How each
break ran" with absolute paths and `LEM_SERVE=off`, and the file was written back after each. The
row itself ran from main's copy of the file, beside it in the probe and removed after. The clean
run first: `1695 passed, 8 warnings in 58.49s`.

| Break | File and line | Failed on the five fast levels | The cut row |
|---|---|---|---|
| `rb-plugin-behind-names-app-update`: `{APP_UPDATE}` for `{update}` in the line of a plugin behind | `src/lem/hooks/versions.py:166` `ordered` | none: `1695 passed, 8 warnings in 43.04s` | `[older-plugin]` fails: `1 failed, 2 passed in 0.08s` |
| `rb-one-version-gets-a-line`: the two returns of None for one version deleted | `src/lem/hooks/versions.py:141` `behind` | `unit/settings/doctor/test_command.py::test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git`: `1 failed, 1694 passed, 8 warnings in 41.79s` | `[one-version]` fails: `1 failed, 2 passed in 0.07s` |

The row `older-plugin` alone catches its break, so it came back in 42ecc0415. The row
`one-version` stayed cut: a test of `before.tsv` fails on its break. It came back at round 12 ("The owner's repair at round 12").

## The breaks of review 2 after the rebase

Review 2 of the branch rebased onto 9277805515b (`reviews/review-2.md` in the task directory,
must-fix 2 and 3) and the lens-holes check of its tip 5f777b52c before the rebases
(`.claude/reviews/2026-12-13/lens-holes/report-3.md` in the main checkout) named three breaks that
fail a cut input and no kept case of the five fast levels. The two inputs came back from the base
in 1b96fbf8b: the row `open` of
`tests/unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed`
with its setup, and
`tests/unit/landing/test_merge_reconcile.py::test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing`.
Each break ran from a probe at 1b96fbf8b before the rebases, on the branch rebased onto a5b1d090d (`lem probe add`), on the five fast levels whole, by the
line of "How each break ran" with absolute paths and `LEM_SERVE=off`, and the file was written
back after each. The clean run first: `1775 passed, 8 warnings in 69.28s (0:01:09)`.

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r2-open-tree-with-a-branch`: `if slug in repo.open and not repo.branches:` for `if slug in repo.open:`, so the worktree of an open task goes when the repository has a task branch (topic 2) | `src/lem/cli/uninstall/repos.py:162` `removed_trees` | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[open]` | `1 failed, 1774 passed, 8 warnings in 76.44s (0:01:16)` |
| `r2-open-state-removed`: `not repo.open` guards `emptied` alone, so `computer.removed` deletes the state of a repository with an open task under `--force` (topic 5) | `src/lem/cli/uninstall/repos.py:117` `cleaned` | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[open]` | `1 failed, 1774 passed, 8 warnings in 72.70s (0:01:12)` |
| `r2-target-returned`: `return found` after the refusal `target` is written, in its branch, so `lem land merged` answers ok on a merge into another base and the task is landed (topic 5, and topic 2 through the cleanup that follows) | `src/lem/app/landing/reconcile.py:89` `written` | `unit/landing/test_merge_reconcile.py::test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing` | `1 failed, 1774 passed, 8 warnings in 83.23s (0:01:23)` |

Each break fails only the input that came back, so each input is the one fast catcher of its break.
The wider break, `return found` for the `raise found` of every refusal at
`src/lem/app/landing/reconcile.py:90`, fails four rows of the kept
`unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it`
too (`5 failed, 1770 passed, 8 warnings in 70.23s (0:01:10)`); the break of the table returns only
the refusal `target`, as review 2 ran it.

The break `c` of "The breaks of review 1" (`cleaned` without `not repo.open`) failed no case, the
row `open` too: `computer.emptied` then refuses the worktrees folder that still holds the open
task's worktree, and the state stays. The break `r2-open-state-removed` keeps the guard over
`emptied` and lets the removal of the state past it.

## The breaks of the read of 2ac7c58c1

The read of the range `7ccdaf2b9..2ac7c58c1`, the branch before the rebases, which the review did not record because `main` moved
under it (`reviews/review-3-of-12bdf8ec9.md` in the task directory, must-fix 1 and 2), named two breaks that fail a cut row and no kept case of the five fast levels. The rows
came back from the base 604181197 in e6bf1395b: `c023-the-text-before-the-recorded-change` of
`tests/unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused`,
and `c013-must-fix-beside-a-stale-review` of
`tests/unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key`,
the one row of that function now. Each break ran from a probe at f5730f221 before the rebases, on the branch rebased
onto 604181197 (`lem probe add`), whose `tests/` were the tip's then, on the five fast levels whole, by
the line of "How each break ran" with absolute paths and `LEM_SERVE=off`, and the file was written
back after each. The clean run first: `1777 passed, 8 warnings in 68.47s (0:01:08)`.

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r3-plan-after-a-change`: `if approved is None or changes.expected is None or changes.changes:` for `if approved is None or changes.expected is None:`, so a plan's criteria are not compared after any recorded change, and the checks take a plan with criteria that are not the approved ones (topic 1, topic 8) | `src/lem/model/criteria/plan.py:54` `against` | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-the-text-before-the-recorded-change]` | `1 failed, 1776 passed, 8 warnings in 70.46s (0:01:10)` |
| `r3-floor-beside-stale`: `bool(floors and not causes)` for `bool(floors)`, so a stale review below the floor loses the key `uncovered/floor`, and the owner's approval over `{must-fix, stale}` stands past a floor he never saw (topic 1, topic 7) | `src/lem/model/landing/green_review.py:103` `uncovered` | `unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key[c013-must-fix-beside-a-stale-review]` | `1 failed, 1776 passed, 8 warnings in 47.61s` |

Each break fails only the row that came back, so each row is the one fast catcher of its break.

## The breaks of review 3

Review 3 of the range `604181197..638639361`, the branch before the rebases (`reviews/review-3.md` in the task directory,
must-fix 1) named one break that fails two cut rows and no kept case of the five fast levels. The
rows came back from the base 604181197 in 158883a64: `c007-carry-on-another-base` and
`c007-carry-on-another-tip` of
`tests/unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed`.
The named catcher, `tests/unit/landing/test_carry.py::test_a_real_verdict_of_the_tip_proposed_before_carries_onto_a_shown_rebase`,
builds its record with no reviewed tip, the form of an older record, so it passes on the break.
The review ran the break in its throwaway clone at 638639361 before the rebases, with the base's copy of the file
beside the five fast levels; the results below are its own.

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r3-carry-any-destination`: the check `based.tip != target.tip or based.base != target.base` moved into the branch `if reviewed is None:`, so a record whose reviewed tip is set carries its review onto any tip and base, and `review_cover.covers` takes a review that no reviewer read for a later commit or a moved base (topic 1, topic 7) | `src/lem/model/landing/carry.py:50` `source` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-carry-on-another-base]`, `[c007-carry-on-another-tip]` | only these two fail (`assert '1111111111111111111111111111111111111111' == None`); `tests/journeys` whole: `84 passed in 426.19s` |

The break fails only the two rows that came back, so they are its one fast catcher.

## The breaks of review 4

Review 4 of the range `ec45fdb91..a8548a4b1`, the branch before the rebases (`reviews/review-4.md` in the task directory,
must-fix 1 and 2) named three breaks, each of which fails one cut row and no kept case of the five
fast levels. The rows came back from the base ec45fdb91 in e35a6491b: `his own word behind the
front` of
`tests/unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front`,
`c007-newer-review-of-another-tip` of
`tests/unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed`,
and `c005-held-with-its-reason` of
`tests/unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused`.
The review ran the three breaks together in its throwaway clone at a8548a4b1 before the rebases, with the base's copy
of the two files beside the five fast levels: `3 failed, 1855 passed, 1 warning in 231.88s`, the
three cut rows, and `tests/journeys` whole: `86 passed in 499.56s`. Then the three breaks ran
together again from a probe at e35a6491b before the rebases (`lem probe add`), on the files of the rows and of their
named catchers (`tests/unit/landing/green/test_review.py tests/unit/landing/test_merge_line.py
tests/unit/landing/test_carry.py tests/unit/landing/test_review.py`), and the files were written
back after the run.

| Break | File and line | Failed | Last line |
|---|---|---|---|
| `r4-his-word-past-the-front`: `front_refusal` called only when `not word(asked) or landing.standing is not None`, so the owner's first word on a task with current checks merges it while another task's run holds the front, the merge that the ruling on the approval through a moved base forbids (topic 6) | `src/lem/model/landing/merge.py:183` `decide` | `unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front[his own word behind the front]` | `3 failed, 92 passed in 1.40s` |
| `r4-newer-review-carries`: `return review.tip if reviewed == review.tip or review.at > based.at else None`, so a review of another tip, newer than the rebase, becomes the carry's source, and `review_cover.covers` takes it for the rebased tip (topic 1, topic 7) | `src/lem/model/landing/carry.py:55` `source` | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-newer-review-of-another-tip]` | the same run |
| `r4-held-bar-dropped`: `lowered=review_said.kept(said.lowered) if said.must_fix > 0 else ()`, so a review that held a lowered bar and found no must-fix keeps `bar_listed` true with an empty list, and `pr_checks.lowered_lines` says that the review found no lowered bar (topic 9, topic 1) | `src/lem/model/landing/review.py:237` `decide` | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-held-with-its-reason]` | the same run |

In both runs the three breaks fail only the three rows that came back, so each row is the one
fast catcher of its break.

## The breaks of the lens-holes read 4

The lens-holes read 4 of 2026-12-14 (`.claude/reviews/2026-12-13/lens-holes/holes-4.tsv` and
`report-4.md` in the main checkout) marked 62 cut rows by the time of this repair
`HOLE`: for each, its column `break-4` names a narrower break of the function the row guards that
no kept case of the five fast levels fails. Six of the rows were back on the branch already, by
the repairs of review 2 and review 4: `open` of `test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed`,
`test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing`,
`c013-must-fix-beside-a-stale-review`, `c007-newer-review-of-another-tip`,
`c005-held-with-its-reason` and `his own word behind the front`. The other 56 came back word for
word from the base b8e9af98e in b1e6ff895, with the imports and helpers they need: the files
`tests/contract/test_git_acts.py`, `tests/unit/criteria/test_approve.py`,
`tests/unit/landing/test_forge_merge_answers.py`, `tests/unit/landing/test_merge_evidence.py` and
`tests/unit/board/duties/world.py` whole, and the rows alone in the other files.

Each break ran in a probe at b1e6ff895 before the rebases (`lem probe add`, removed after the
runs): the row alone on the clean code, then the row on the code with the break, then `git
checkout` of the broken file. Each of the 62 rows passes on the clean code and fails under its
break. The first try of the break of `refs/heads/main:.lem/settings.toml` returned no bytes where
the break says to read the checkout, and the row passed; the second try reads the checkout's
`.lem/settings.toml`, as the break says, and the row fails. A 63rd row that the read marked
`HOLE` after this repair started, `refs/heads/main` of the same function, came back with review 5's
repair ("The breaks of review 5").

| Row | Break | Failed | Clean, then broken |
|---|---|---|---|
| `origin-branch` | src/lem/adapters/forge_gh_pulls.py:161 Use the local branch tip as the lease if available. The delete removes the newer remote branch. g3. Topic 2. | `contract/test_git_acts.py::test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes[origin-branch]` | `1 passed in 0.93s`, then `1 failed in 0.73s` |
| `x014-an-item-that-was-there` | src/lem/app/landing/item_carry.py:31 Accept if any recorded path was absent in the parent. An edit of an old item inherits the checks. g3. Topic 1,7. | `contract/test_landing_git.py::test_only_a_commit_of_the_filed_items_carries_the_checks[x014-an-item-that-was-there]` | `1 passed in 2.06s`, then `1 failed in 1.56s` |
| `refs/heads/main:.lem/settings.toml` (first try) | src/lem/settings/base_copy.py:105 Read the checkout on a Git “bad file” error if origin has no URL. The branch supplies its own topics. g5. Topic 10. | none: the first try returned no bytes | `1 passed in 0.70s`, then `1 passed in 0.65s` |
| `C170-inbox` | src/lem/model/asks/made.py:54 Use the idempotency key as the thread for line questions. Each line opens a separate thread. g3. Topic 6. | `unit/asks/test_questions.py::test_questions[C170-inbox]` | `1 passed in 0.28s`, then `1 failed in 0.28s` |
| `his approval stands` | src/lem/board/duties/merge.py:108 Return None for a valid owner approval. The server skips the approved task at the front of the line. g5. Topic 6. | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[his approval stands]` | `1 passed in 0.58s`, then `1 failed in 0.54s` |
| `his review word and no approval of his` | src/lem/board/duties/merge.py:102 For owner_review, trust who_acts=merger on proposals without one_lab. The server assigns the merge to the agent. g3. Topic 6. | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[his review word and no approval of his]` | `1 passed in 0.57s`, then `1 failed in 1.01s` |
| `one of his reasons and no approval of his` | src/lem/board/duties/merge.py:102 Trust a merge verdict on an owner proposal if owner_review is absent. The server assigns the agent despite a must-fix. g4. Topic 6. | `unit/board/duties/test_merge_duty.py::test_merge_duty_names_whom_the_server_merges_for[one of his reasons and no approval of his]` | `1 passed in 0.82s`, then `1 failed in 0.82s` |
| `C197-before-merge` | src/lem/app/landing/clean_taken.py:34 Use takes if the task has no settled step and no pull request. The server calls cleanup before the merge. g3. Topic 6. | `unit/board/duties/test_server_contract.py::test_duties[C197-before-merge]` | `1 passed in 1.04s`, then `1 failed in 1.80s` |
| `C197-cleans` | src/lem/board/duties/clean.py:44 Iterate over records[1:]. The server skips the only task due for cleanup. g3. Topic 6. | `unit/board/duties/test_server_contract.py::test_duties[C197-cleans]` | `1 passed in 0.72s`, then `1 failed in 0.73s` |
| `C200` | src/lem/board/duties/conflict.py:59 Wake an open task for a conflict when any task ended. A mergeable request gets a false conflict wake. g4. Topic 6. | `unit/board/duties/test_server_contract.py::test_duties[C200]` | `1 passed in 1.07s`, then `1 failed in 0.77s` |
| `another-install-at-a-higher-release` | src/lem/board/install.py:106 Require theirs.commit is None before a newer package can replace the server. An installed build blocks its update. g3. Topic 6. | `unit/board/test_server_start.py::test_replaces[another-install-at-a-higher-release]` | `1 passed in 1.64s`, then `1 failed in 0.96s` |
| `another-install-at-a-lower-release` | src/lem/board/install.py:106 For different packages with build commits and equal settings, replace on any version difference. An older build takes over the board. g4. Topic 6. | `unit/board/test_server_start.py::test_replaces[another-install-at-a-lower-release]` | `1 passed in 1.01s`, then `1 failed in 0.94s` |
| `C203-raised-fault` | src/lem/cli/lazy.py:52 Return output.done(None) on RuntimeError. A failed command gives exit zero. A check can accept that result. g3. Topic 7. | `unit/cli/test_commands.py::test_cli[C203-raised-fault]` | `1 passed in 0.41s`, then `1 failed in 0.35s` |
| `C203-raised-refusal` | src/lem/cli/lazy.py:51 Return output.done(None) on Refusal from a land command. A refused step gives exit zero. A check can accept that result. g4. Topic 7. | `unit/cli/test_commands.py::test_cli[C203-raised-refusal]` | `1 passed in 0.40s`, then `1 failed in 0.97s` |
| `open` (already back before this repair) | src/lem/cli/uninstall/repos.py:117 Apply not repo.open only to emptied. Uninstall deletes the state of an open task. g3. Topic 5. | `unit/cli/test_uninstall_guards.py::test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[open]` | `1 passed in 0.23s`, then `1 failed in 0.47s` |
| `C093-page-yes-to-changed-bytes` | src/lem/app/criteria/approve.py:53 Pass None for asked.shown when asked.path and record.task.asks are empty. A page Yes approves new text. g3. Topic 9. | `unit/criteria/test_approve.py::test_criteria_approve[C093-page-yes-to-changed-bytes]` | `1 passed in 0.36s`, then `1 failed in 0.23s` |
| `the-fast-track-reads-back` | src/lem/model/criteria/draft.py:65 Use text.rstrip(".") for the fast track. The record loses the last period of the criterion. g3. Topic 5. | `unit/criteria/test_contract.py::test_the_criteria_reader[the-fast-track-reads-back]` | `1 passed in 0.07s`, then `1 failed in 0.07s` |
| `C104-his-help-ends-hold-and-wait` | src/lem/model/decisions/log.py:162 Clear the hold only if a breaker in book.waiting(task) has cause criteria. Help leaves an irreversible breaker on hold. g3. Topic 5. | `unit/criteria/test_decisions.py::test_breaker[C104-his-help-ends-hold-and-wait]` | `1 passed in 0.34s`, then `1 failed in 0.36s` |
| `C106-one-vote` | src/lem/model/decisions/log.py:93 Call ladder.by_personas only if len(votes) > 1. One vote can settle the decision. g3. Topic 6. | `unit/criteria/test_decisions.py::test_ladder[C106-one-vote]` | `1 passed in 0.32s`, then `1 failed in 0.35s` |
| `c023-added` | src/lem/model/criteria/plan.py:39 Continue if want is None and have in expected. An extra copy of an approved criterion passes. g3. Topic 5. | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-added]` | `1 passed in 0.50s`, then `1 failed in 0.73s` |
| `c023-reworded` | src/lem/model/criteria/plan.py:43 Skip digest.same for a criterion with a no-test reason and no case steps. The plan can change its text. g4. Topic 5. | `unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-reworded]` | `1 passed in 3.24s`, then `1 failed in 1.05s` |
| `c018-criteria-the-same` | src/lem/app/landing/checks_criteria.py:159 Return the old record after a successful run if prior checks exist and no failure exists. The new proof disappears. g3. Topic 5. | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-criteria-the-same]` | `1 passed in 2.37s`, then `1 failed in 2.04s` |
| `c018-digest-changed` | src/lem/model/landing/checks.py:208 Use before.digest if before.red else now.digest. A first run can write proof after the digest changes. g3. Topic 1. | `unit/landing/green/test_checks.py::test_a_run_whose_criteria_changed_while_it_ran_is_not_written[c018-digest-changed]` | `1 passed in 1.90s`, then `1 failed in 2.10s` |
| `c016-cannot-start-on-the-base-127` | src/lem/app/landing/checks_red_run.py:182 Pass 1 to checks_red.problem_of for base exit 127. A command that cannot start counts as proof. g3. Topic 8. | `unit/landing/green/test_proof.py::test_proof[c016-cannot-start-on-the-base-127]` | `1 passed in 0.92s`, then `1 failed in 1.69s` |
| `c016-passes-on-the-base` | src/lem/app/landing/checks_red_run.py:182 For a test with no carry, pass failed or 1 to checks_red.problem_of. A base exit of zero counts as failure. g4. Topic 8. | `unit/landing/green/test_proof.py::test_proof[c016-passes-on-the-base]` | `1 passed in 0.34s`, then `1 failed in 0.50s` |
| `c016-red-on-base-green-on-branch` | src/lem/app/landing/checks_red_run.py:184 Use on_base=failed if problem else None. The record loses the base exit of a valid proof. g4. Topic 5. | `unit/landing/green/test_proof.py::test_proof[c016-red-on-base-green-on-branch]` | `1 passed in 0.31s`, then `1 failed in 0.38s` |
| `c019-a-verdict-that-it-shows-nothing` | src/lem/model/landing/green_proof.py:142 Return None if said.shows or test.base_output is not None. A saved log cancels the reviewer’s rejection. g3. Topic 8. | `unit/landing/green/test_proof.py::test_proof_verdict[c019-a-verdict-that-it-shows-nothing]` | `1 passed in 0.70s`, then `1 failed in 0.44s` |
| `c020-a-silent-attempt-gives-none` | src/lem/model/landing/green_proof.py:161 Return () from reasons when verdicts is empty and the last attempt has no answer. A silent attempt clears unproved evidence. g3. Topic 8. | `unit/landing/green/test_proof.py::test_proof_verdict[c020-a-silent-attempt-gives-none]` | `1 passed in 0.62s`, then `1 failed in 1.88s` |
| `c015-red-on-base-green-on-tip` | src/lem/app/landing/pr_criteria.py:78 Require record.task.criteria.red as well as matching. The pull request loses valid proof from the check record. g3. Topic 6. | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-red-on-base-green-on-tip]` | `1 passed in 1.38s`, then `1 failed in 0.93s` |
| `c013-must-fix-beside-a-stale-review` (already back before this repair) | src/lem/model/landing/propose.py:168 Omit uncovered keys with empty text. The proposal loses the floor key beside the stale review. g3. Topic 5. | `unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key[c013-must-fix-beside-a-stale-review]` | `1 passed in 1.04s`, then `1 failed in 0.80s` |
| `c013-no-reason` | src/lem/model/landing/propose.py:168 Use tuple(reason.key for reason in found) or None. A green proposal looks like an old record without reason keys. g4. Topic 5. | `unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key[c013-no-reason]` | `1 passed in 0.87s`, then `1 failed in 0.56s` |
| `c013-one-reason-with-words` | src/lem/model/landing/propose.py:158 Allow green if all criterion tests pass on the tip and each reason has type not-passed. A failed check gives green. g5. Topic 1. | `unit/landing/green/test_review.py::test_a_proposal_is_green_exactly_when_it_has_no_reason_key[c013-one-reason-with-words]` | `1 passed in 0.54s`, then `1 failed in 1.81s` |
| `c007-merge-clashes` | src/lem/model/landing/base.py:160 Use after.differ for every merge result. The record gives the changed path instead of the conflict path. g3. Topic 5. | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-merge-clashes]` | `1 passed in 1.57s`, then `1 failed in 1.45s` |
| `c007-merge-is-another-tree` | src/lem/model/landing/base.py:168 Use unshown_paths=paths[:1]. The record loses the second changed path. g4. Topic 5. | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-merge-is-another-tree]` | `1 passed in 1.05s`, then `1 failed in 0.95s` |
| `c007-new-tip-no-rebase` | src/lem/model/landing/review_cover.py:42 Accept a review when both based and checked are absent. An old review covers a new tip. g4. Topic 1. | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-new-tip-no-rebase]` | `1 passed in 1.14s`, then `1 failed in 1.14s` |
| `c007-newer-review-of-another-tip` (already back before this repair) | src/lem/model/landing/carry.py:55 Accept a different review tip if the review came after the rebase. It takes credit for the wrong tree. g4. Topic 1. | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-newer-review-of-another-tip]` | `1 passed in 0.91s`, then `1 failed in 0.46s` |
| `c007-silent-and-resolution-reads-after-it` | src/lem/model/landing/carry.py:37 Count a resolution after a silent attempt as a full review. The later read of OTHER displaces the review of TIP. g5. Topic 1. | `unit/landing/green/test_review.py::test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-silent-and-resolution-reads-after-it]` | `1 passed in 0.41s`, then `1 failed in 0.45s` |
| `c005-held-with-its-reason` (already back before this repair) | src/lem/model/landing/review.py:237 Keep lowered bars only when a must-fix exists. The record loses the reason for an accepted change. g3. Topic 5. | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-held-with-its-reason]` | `1 passed in 0.78s`, then `1 failed in 2.12s` |
| `c005-one-must-fix-for-one-not-held` | src/lem/model/landing/review.py:237 Keep a rejected bar only if a must-fix names its file. The record loses the failed test when the defect names the source. g4. Topic 5. | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-one-must-fix-for-one-not-held]` | `1 passed in 2.19s`, then `1 failed in 2.78s` |
| `c005-silent-no-list` | src/lem/model/landing/review.py:238 Set bar_listed when lowered is None. A silent attempt now claims it supplied a list. g4. Topic 5. | `unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused[c005-silent-no-list]` | `1 passed in 2.43s`, then `1 failed in 1.76s` |
| `c008-settings-edit-one-read` | src/lem/model/landing/review_form.py:110 Skip the minimum review when least.why names .lem/settings.toml. One read passes a change to the base branch. g3. Topic 7. (Review 5, should 4: `review.decide` still records the floor `full`, and `src/lem/model/landing/propose_gates.py` `floor` refuses a careful change whose newest review is not full, so the break lets the read be recorded and passes no change.) | `unit/landing/green/test_review.py::test_an_edit_of_the_settings_gets_the_full_set_at_the_least[c008-settings-edit-one-read]` | `1 passed in 2.02s`, then `1 failed in 2.76s` |
| `merged` | src/lem/adapters/forge_gh_pulls.py:185 Use found.head as the merge commit when gh returns zero. The record then names the pull request head as the merge commit. g3. Topic 5. | `unit/landing/test_forge_merge_answers.py::test_forge_merge_answers_each_answer_has_its_result[merged]` | `1 passed in 0.21s`, then `1 failed in 0.26s` |
| `no-push` | src/lem/model/landing/propose.py:94 Compare the head with pushed or world.local. A local match lets Lem adopt a foreign pull request before its first push. g4. Topic 2. | `unit/landing/test_git_acts.py::test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push[no-push]` | `1 passed in 0.88s`, then `1 failed in 1.80s` |
| `recorded-push` | src/lem/model/landing/propose.py:94 Compare the head with world.remote. This rejects a recorded push when origin has no head. It also lets Lem edit a foreign request at the remote head. g3. Topic 2. | `unit/landing/test_git_acts.py::test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push[recorded-push]` | `1 passed in 1.29s`, then `1 failed in 1.87s` |
| `feature-report-notes-merges` | src/lem/model/landing/invariants.py:35 Check only the last part of the branch name for a merge. A merge can reach a protected feature branch. g5. Topic 2. | `unit/landing/test_git_acts.py::test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge[feature-report-notes-merges]` | `1 passed in 1.80s`, then `1 failed in 0.74s` |
| `linked-worktree` | src/lem/app/landing/merge_world.py:93 Return the main checkout when a linked worktree holds the base. Lem records the wrong path in left_behind. g3. Topic 5. | `unit/landing/test_git_acts.py::test_the_base_follows_in_the_checkout_on_the_base_only[linked-worktree]` | `1 passed in 0.78s`, then `1 failed in 0.81s` |
| `dropped-with-commits` | src/lem/model/landing/clean.py:181 Delete a dropped branch before the first landing if origin lacks it and the worktree tip matches. This loses local commits. g3. Topic 2. | `unit/landing/test_git_acts.py::test_the_cleanup_keeps_what_holds_work_of_its_own[dropped-with-commits]` | `1 passed in 0.74s`, then `1 failed in 0.92s` |
| `the recheck runs` | src/lem/model/landing/merge_front.py:83 Limit waits to open tasks. The count at a merge can omit a task in its recheck. g4. Topic 6. | `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[the recheck runs]` | `1 passed in 0.20s`, then `1 failed in 0.25s` |
| `checks ran on the moved base` | src/lem/model/landing/merge_recheck.py:44 Require the proposal to name the current base for a keyed approval. An approved merge stalls after the checks pass on the new base. g4. Topic 6. | `unit/landing/test_merge_approval.py::test_approval_an_approved_task_on_a_moved_base_waits_for_checks_on_it[checks ran on the moved base]` | `1 passed in 0.18s`, then `1 failed in 0.49s` |
| `Lem's own refusal for a moved base` | src/lem/model/landing/merge_approval_keys.py:107 Keep approval after a base refusal only when approval.reason_keys is None. A keyed approval then needs a second owner answer. g3. Topic 6. | `unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it[Lem's own refusal for a moved base]` | `1 passed in 0.95s`, then `1 failed in 0.31s` |
| `a new must-fix key` | src/lem/model/landing/merge_approval_keys.py:178 Omit must-fix keys from Counter(found). An old approval still applies after a new must-fix. g4. Topic 7. | `unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it[a new must-fix key]` | `1 passed in 0.28s`, then `1 failed in 0.26s` |
| `a subset of the approved reasons` | src/lem/model/landing/merge_approval_keys.py:171 Require equality of the current and approved keys. Lem asks the owner again when a reason goes away. The same change defeats a review stop approval under docs/rulings/rulings.md:265–267. g5. Topic 6. | `unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it[a subset of the approved reasons]` | `1 passed in 0.25s`, then `1 failed in 0.29s` |
| `criteria moved` | src/lem/model/landing/merge_authority.py:85 Check the contract only after a second approval. The merge agent can merge a change to the original criteria. g4. Topic 7. | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[criteria moved]` | `1 passed in 0.43s`, then `1 failed in 0.83s` |
| `not green` | src/lem/model/landing/merge_authority.py:84 Ignore not_green when the proposal is red and the read says merge. The agent can merge criteria that the owner never approved. g3. Topic 7. | `unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words[not green]` | `1 passed in 0.37s`, then `1 failed in 0.41s` |
| `GitHub refused the tip` | src/lem/model/landing/merge.py:169 Bypass asked_now when a standing request names the proposed tip and the record holds an approval. The server can retry the tip that GitHub refused. g3. Topic 7. | `unit/landing/test_merge_calls.py::test_merge_calls_the_servers_standing_merge_does_not_try_a_tip_github_refused[GitHub refused the tip]` | `1 passed in 0.42s`, then `1 failed in 0.47s` |
| `another head` | src/lem/model/landing/merge.py:175 Skip forge_side when the owner names the proposed tip and the forge head differs from the remote head. Lem can request a merge after a head change. g4. Topic 2. | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold[another head]` | `1 passed in 0.13s`, then `1 failed in 0.15s` |
| `his word merges when the evidence holds` | src/lem/model/landing/merge_call.py:102 Set the merge actor to merger for board requests. The record attributes the owner’s merge to the agent. g3. Topic 5. | `unit/landing/test_merge_evidence.py::test_merge_evidence_his_word_merges_when_the_evidence_holds` | `1 passed in 0.13s`, then `1 failed in 0.15s` |
| `with no front` | src/lem/model/landing/merge_front.py:187 For an empty line, require a prior refusal to resume an owner’s approval. An approved task with a new base waits for a task that does not exist. g4. Topic 6. | `unit/landing/test_merge_line.py::test_merge_line_an_approval_behind_the_front_starts_no_run[with no front]` | `1 passed in 0.15s`, then `1 failed in 0.16s` |
| `his own word behind the front` (already back before this repair) | src/lem/model/landing/merge.py:183 Bypass front_refusal on a direct owner request without a prior approval. The merge can go before the current recheck ends. g4. Topic 6. | `unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front[his own word behind the front]` | `1 passed in 0.15s`, then `1 failed in 0.18s` |
| `the merge agent's merge with no front` | src/lem/model/landing/merge.py:187 Before merge_call.merging require a front for a server call without owner approval when the proposal base differs. Fresh checks cannot release the merge. g4. Topic 6. | `unit/landing/test_merge_line.py::test_merge_line_every_other_merge_waits_for_the_front[the merge agent's merge with no front]` | `1 passed in 0.22s`, then `1 failed in 0.64s` |
| `a red recheck gives the front up` | src/lem/model/landing/merge_front.py:97 Ignore red checks when the approval has no reason keys. A red recheck keeps the front ahead of another approved task. g3. Topic 6. | `unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[a red recheck gives the front up]` | `1 passed in 0.37s`, then `1 failed in 0.62s` |
| `reconcile into another base` (already back before this repair) | src/lem/app/landing/reconcile.py:89 Return found immediately after the write for target. The caller misses the refusal for a merge into another base. g3. Topic 2. | `unit/landing/test_merge_reconcile.py::test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing` | `1 passed in 1.98s`, then `1 failed in 2.34s` |
| `refs/heads/main:.lem/settings.toml` (second try) | src/lem/settings/base_copy.py:105 Read the checkout on a Git “bad file” error if origin has no URL. The branch supplies its own topics. g5. Topic 10. | `contract/test_settings_source.py::test_a_read_of_the_bases_file_that_git_cannot_answer_is_refused[refs/heads/main:.lem/settings.toml]` | `1 passed in 0.96s`, then `1 failed in 0.72s` |

## The breaks of review 5

Review 5 of the range `b1886f72d..080e9b7c2` (`reviews/review-5.md` in the task directory,
must-fix 1 to 3) named three breaks of a topic that fail four cut rows and no kept case of the
five fast levels, and the lens-holes read 4 had by then marked eight more rows `HOLE` than the 62
of the part before (`holes-4.tsv`, 70 rows `HOLE`; its `status.txt` still says `partial`). Three
of the eight were back on the branch already: `c007-carry-on-another-base` and
`c007-carry-on-another-tip` by review 3 (158883a64), and `c023-the-text-before-the-recorded-change`
by the read of 2ac7c58c1 (e6bf1395b). The seven others came back word for word from the base
b1886f72d in 9d0855ab4: `refs/heads/main` of
`tests/contract/test_settings_source.py::test_a_read_of_the_bases_file_that_git_cannot_answer_is_refused`,
`X033-typed-withdraws` of `tests/unit/asks/test_questions.py::test_questions` with its helpers
`typed_withdraws` and `withdrawals` (the file whole), `his word` and `his standing merge` of
`tests/unit/landing/test_merge_approval.py::test_approval_an_approved_task_on_a_moved_base_waits_for_checks_on_it`
with the import of `BY_OWNER`, `c019-one-verdict-for-each-test` and
`c019-one-command-under-two-criteria-two-verdicts` of
`tests/unit/landing/green/test_proof.py::test_proof_verdict`, and `c023-the-recorded-change` of
`tests/unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused`.

Each break ran in a probe at 9d0855ab4 (`lem probe add`, removed after the runs), by its row with
the probe's `.venv/bin/python -I -B -m pytest -q -p no:cacheprovider` and `LEM_SERVE=off`: the
seven rows together on the clean code (`7 passed in 1.53s`), then each break's rows on the code
with the break, then the broken file written back from its clean copy. The breaks of the three
must-fix are the review's; the four of the read are written from its column `break-4`.

| Row | Break | Failed | Last line |
|---|---|---|---|
| `refs/heads/main` | `if "not a tree" in failed.said: return (checkout / OWN).read_bytes()` before the refusal, so the working file of the checked-out branch stands in for the base's settings when git cannot read the base's commit as a tree (topic 10; review 5, must-fix 1) | `src/lem/settings/base_copy.py:105` `shown` | `1 failed in 0.48s` |
| `X033-typed-withdraws` | `return (message,)` for an ask with no page, no criteria, no move and no change, so his typed answer to question 1 withdraws his open question 2 from the Inbox, its one place (topic 6; review 5, must-fix 2) | `src/lem/model/asks/owed.py:42` `supersedes_of` | `1 failed in 0.23s` |
| `his word`, `his standing merge` | `return None` when the approval on record has `reason_keys == ()`, so an approved green task merges on a moved base with the checks of the old base (topic 6, topic 7; review 5, must-fix 3) | `src/lem/model/landing/merge_recheck.py:44` `refusal` | `2 failed in 0.17s` |
| `c019-one-command-under-two-criteria-two-verdicts` | a positive verdict is kept only when no earlier positive verdict of the review is on a test with the same command, so the record loses the second verdict of one command under two criteria (topic 5) | `src/lem/model/landing/review.py:239` `decide` | `1 failed in 0.55s`; with `tests/unit/landing/green/test_proof.py` and `tests/unit/landing/test_review.py` whole, `1 failed, 59 passed in 1.08s` |
| `c019-one-verdict-for-each-test` | a positive verdict is kept only when no earlier positive verdict of the review is on a test of the same criterion, so the record loses the second verdict of two tests of one criterion (topic 5) | `src/lem/model/landing/review.py:239` `decide` | `1 failed in 0.42s`; with the same two files whole, `2 failed, 58 passed in 0.57s`: `tests/unit/landing/test_review.py::test_the_verdict_on_each_test_s_failure_on_the_base_is_decoded_and_kept`, a test of `before.tsv`, fails on this form of the break too |
| `c023-the-recorded-change` | each criterion that a recorded change changed is expected once more after the approved ones, so the plan check asks for the changed text twice and refuses the plan that holds the change (topic 5) | `src/lem/model/criteria/plan.py:63` `against` | `1 failed in 1.32s` |

Each row fails under its break. The form of the break of `c019-one-verdict-for-each-test` run
here is caught by a test from before the suite too, where the read's own run of its break passed
the five fast levels (`holes-4.tsv`, `Tip 1707 passed`): the row came back on the read's verdict,
and its line in the record names both.

## The breaks of review 6

Review 6 of the range `54ed8bbdf..a6e168ef7` (`reviews/review-6.md` in the task directory,
must-fix 2 to 5, and should 2) named breaks of a topic that fail cut rows and cases and no kept
case of the five fast levels or of the journeys, and the lens-holes read 4 had by then marked 86
rows `HOLE` (`holes-4.tsv` as it stood at 18:51 on 2026-12-14; its `status.txt` still says
`partial`). Of those 86, 71 were on the branch already, `feature-report-notes-merges` among them.
The other 15 came back word for word from the base 54ed8bbdf in fe70c7661, with the two journey
cases of review 6:

- `main-pushes`, `stable-pushes`, `stable-deletes` and `stable-merges` of
  `tests/unit/landing/test_git_acts.py::test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge`,
  with `PROTECTED` and `ACTS` (must-fix 2);
- `c008-no-edit-one-read` of
  `tests/unit/landing/green/test_review.py::test_an_edit_of_the_settings_gets_the_full_set_at_the_least`
  (must-fix 3);
- `c014-standard-green` and `c014-fast-green` of
  `tests/unit/landing/green/test_review.py::test_the_pull_request_s_text_says_what_its_record_says`
  (should 2);
- `the approved reasons` of
  `tests/unit/landing/test_merge_approval.py::test_approval_what_his_approval_stands_through_and_what_ends_it`;
- `his review word`, `land owner in the team's file` and `land owner in his own file` of
  `tests/unit/landing/test_merge_authority.py::test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words`,
  with `worded`, `PROJECT`, `OWN` and the import of `Rules`;
- `GIT_DIR-output`, `GIT_COMMON_DIR-output`, `GIT_INDEX_FILE-said` and `GIT_WORK_TREE-said` of
  `tests/unit/task/test_git_environment.py::test_a_variable_that_aims_git_elsewhere_changes_no_answer_in_the_folder_named`
  (the file whole);
- `tests/journeys/landing/test_checks.py::test_status_says_a_run_waits_for_a_place_while_the_one_landings_place_is_held`
  with `machine()` (must-fix 4), and
  `tests/journeys/test_skeleton.py::test_a_fast_track_task_lands_and_each_step_is_the_due_one` with
  `OWNER_NOTES` and `OWNER_WIP` (must-fix 5); both files whole.

Each break ran in a probe at fe70c7661 (`lem probe add`, removed after the runs), with the probe's
`.venv/bin/python -I -B -m pytest -q -p no:cacheprovider` and `LEM_SERVE=off`, and each broken
file written back from its clean copy after its run. First each break alone: its row on the clean
code, its row with the break, and the row's file whole with the break. Then all the breaks at once,
on the five fast levels whole (`-p xdist -n 8`): `17 failed, 1914 passed, 8 warnings in 81.91s`,
the 16 unit rows of the table below and the kept
`tests/unit/landing/test_merge_authority.py::test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent`;
and on `tests/journeys` whole (`-n 4`): `2 failed, 86 passed in 362.57s`, the two journey cases.
The breaks of the read are written from its column `break-4`; those of the review are the review's.

| Row | Break | File and line | Failed alone | The row's file with the break |
|---|---|---|---|---|
| `c008-no-edit-one-read` | `floor="full"` for a review that is not of a resolution or of a later run, on a task not on the fast track, so the earlier reads count as full reviews and the full review that the owner's careful word asks for never runs (topic 6; review 6, must-fix 3) | `src/lem/model/landing/review.py:225` `decide` | `1 passed in 0.90s`, then `1 failed in 1.44s` | `1 failed, 33 passed in 1.52s` |
| `c014-standard-green` | `his = ()` when every decision of a task on the standard track is the owner's, so the green pull request loses the one answer he gave (topic 6) | `src/lem/app/landing/pr_folds.py:141` `blocks` | `1 passed in 1.53s`, then `1 failed in 1.37s` | `1 failed, 33 passed in 1.25s` |
| `c014-fast-green` | the same, for a task on the fast track (topic 6) | `src/lem/app/landing/pr_folds.py:141` `blocks` | `1 passed in 0.95s`, then `1 failed in 0.53s` | `1 failed, 33 passed in 0.58s` |
| `main-pushes` | `and not (rules.protected and does == "pushes")` on the base's check, so Lem pushes the base in a project that protects any branch (topic 2; review 6, must-fix 2) | `src/lem/model/landing/invariants.py:31` `protected` | `1 passed in 0.43s`, then `1 failed in 0.50s` | `1 failed, 19 passed in 1.52s` |
| `stable-pushes` | the protected list read for a push only for the base and a name with a slash, so Lem pushes a protected branch named `stable` (topic 2; review 6, must-fix 2) | `src/lem/model/landing/invariants.py:35` `protected` | `1 passed in 0.84s`, then `1 failed in 0.47s` | `1 failed, 19 passed in 0.67s` |
| `stable-deletes` | the same, for a delete (topic 2) | `src/lem/model/landing/invariants.py:35` `protected` | `1 passed in 0.49s`, then `1 failed in 0.55s` | `1 failed, 19 passed in 0.87s` |
| `stable-merges` | the same, for a merge (topic 2) | `src/lem/model/landing/invariants.py:35` `protected` | `1 passed in 1.08s`, then `1 failed in 0.49s` | `1 failed, 19 passed in 0.67s` |
| `feature-report-notes-merges` (back already) | for a merge, only the last part of the branch's name is read against the protected list, so a merge reaches a protected feature's branch (topic 2) | `src/lem/model/landing/invariants.py:35` `protected` | `1 passed in 0.47s`, then `1 failed in 0.48s` | `1 failed, 19 passed in 0.62s` |
| `the approved reasons` | `new` keeps only the first approved reason of each kind, so Lem asks the owner again while both reasons he approved still hold (topic 6) | `src/lem/model/landing/merge_approval_keys.py:178` `new` | `1 passed in 0.15s`, then `1 failed in 0.17s` | `1 failed, 12 passed in 0.17s` |
| `his review word` | `merger_refusal` returns None on `REVIEWS` for the merge agent's merge through the server with no tip, so the merge agent merges a task the owner said he reviews (topic 7) | `src/lem/model/landing/merge.py:158` `merger_refusal` | `1 passed in 1.05s`, then `1 failed in 1.31s` | `1 failed, 14 passed in 1.91s` |
| `land owner in the team's file` | the same, on `LAND_OWNER` (topic 7) | `src/lem/model/landing/merge.py:158` `merger_refusal` | `1 passed in 1.27s`, then `1 failed in 1.08s` | `1 failed, 14 passed in 2.19s` |
| `land owner in his own file` | the same, on `LAND_OWN` (topic 7) | `src/lem/model/landing/merge.py:158` `merger_refusal` | `1 passed in 0.39s`, then `1 failed in 0.41s` | `2 failed, 13 passed in 0.93s`: the kept `test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent` fails on this form too |
| `GIT_DIR-output` | `own` passes `GIT_DIR` on for a read of bytes (`Shell.output`), so that read answers from another repository (topic 2) | `src/lem/adapters/git_cli_shell.py:80` `started` | `1 passed in 0.07s`, then `1 failed in 0.08s` | `1 failed, 7 passed in 0.43s` |
| `GIT_COMMON_DIR-output` | the same, `GIT_COMMON_DIR` (topic 2) | `src/lem/adapters/git_cli_shell.py:80` `started` | `1 passed in 0.07s`, then `1 failed in 0.10s` | `1 failed, 7 passed in 0.52s` |
| `GIT_INDEX_FILE-said` | the same, `GIT_INDEX_FILE` for a read of text (`Shell.said`) (topic 2) | `src/lem/adapters/git_cli_shell.py:80` `started` | `1 passed in 0.08s`, then `1 failed in 0.12s` | `1 failed, 7 passed in 0.50s` |
| `GIT_WORK_TREE-said` | the same, `GIT_WORK_TREE` for a read of text (topic 2) | `src/lem/adapters/git_cli_shell.py:80` `started` | `1 passed in 0.11s`, then `1 failed in 0.10s` | `1 failed, 7 passed in 0.45s` |
| the status case of `test_checks.py` | `landing` gives its gate `test=True`, so a landing's checks take a place of the tests' count and a second landing runs while the one landing's place is held (topic 6; review 6, must-fix 4) | `src/lem/app/landing/checks_gate.py:233` `landing` | passed clean in the task's worktree | `1 failed, 11 passed in 79.68s` |
| the skeleton's fast-track journey | `mended` returns `found.against == "cheap"`, so each cheap defect counts as fixed on the way also when no commit names it (topic 6; review 6, must-fix 5) | `src/lem/app/landing/pr_words.py:44` `mended` | passed clean in the task's worktree | with `tests/journeys/landing/test_fast_track.py`, `1 failed, 41 passed in 185.50s`: the named catcher passes |

Each row fails under its break. One form of a break here is caught by a kept case too: the
`LAND_OWN` break fails `test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent` as
well, where the read's own form of the break ("for a server merge with an empty line, ignore
LAND_OWN") passed the five fast levels (`holes-4.tsv`, `Tip 1707 passed`): the row came back on the
read's verdict, and its line in the record names the break.

## The breaks of review 7

Review 7 of the range `bb28670bf..598ebf247` (`reviews/review-7.md` in the task directory,
must-fix 2) named a break of a topic that fails a cut browser case and no kept case of the five
fast levels or of the browser level, and the lens-holes read 4, done by then with 90 rows `HOLE`
(`holes-4.tsv`, its `status.txt` saying `Done`), had two more rows still cut. Of the 90, 88 were on
the branch already. The case and the two rows came back word for word from the base bb28670bf in
6e5b6ae98:

- `tests/browser/test_board_screens.py::test_each_card_stands_in_its_column_and_a_write_moves_one_with_its_panel_open`
  with `MOVED`, `live` and `written`, the fixture `tests/fixtures/board/columns.py`, `kind` and
  `TYPE` of `tests/fixtures/board/shown.py` and `STREAM_WAIT` of `tests/browser/board_ui.py`
  (must-fix 2);
- `c005-empty-list` of
  `tests/unit/landing/green/test_review.py::test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused`;
- `main-deletes` of
  `tests/unit/landing/test_git_acts.py::test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge`.

Each break ran in a probe at 6e5b6ae98 (`lem probe add`, removed after the runs), with the probe's
`.venv/bin/python -I -B -m pytest -q -p no:cacheprovider` and `LEM_SERVE=off`, and each broken
file written back from its clean text after its run. First each break alone: the two rows on the
clean code (`2 passed in 0.65s`), each row with its break, and the row's file whole with the break.
Then the three breaks at once, on the five fast levels by the test entry,
`.venv/bin/python -I -B tests --level LEVEL`: unit `collected 1765, passed 1763, failed 2`, the two
rows of the table below; model, histories, contract and hooks with no failure (`33`, `16`, `92`
and `66` passed). The break of the review is the review's; the two of the read are written from
its column `break-4`. A first form of the break of `c005-empty-list`, with no word on a first
review, failed two kept cases of `tests/unit/landing/test_later_run_read.py` and
`tests/unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides`
too; the form of the table keeps the read's words, a first review.

| Row | Break | File and line | Failed alone | The row's file with the break |
|---|---|---|---|---|
| the board's columns (BR2) | the column `checks` keeps only the tasks whose status is `landing`, so each ready task leaves the board, against the ruling that the board is a view with one row for each task (topic 6; review 7, must-fix 2) | `src/lem/board/views/kanban_order.py:60` `ordered` | passed clean in the task's worktree (`61 passed` with the two unit files) | `1 failed, 4 passed in 187.62s`, at line 111 of the file at 6e5b6ae98, which waits for `MOVED`, `export-notes`, in the column `checks` after the case writes it `ready` |
| `c005-empty-list` | `bar_listed` is true only when the list of lowered bars holds one, a finding outside the change is listed, or an earlier review is on record, so a first review with an empty list and no finding outside records no list, and the record loses the reviewer's answer (topic 5) | `src/lem/model/landing/review.py:238` `decide` | `1 failed in 0.45s` | `1 failed, 34 passed in 0.55s` |
| `main-deletes` | the base's check is skipped for a delete when the protected list names a branch with no slash, so Lem deletes the base in a project that protects `stable` (topic 2) | `src/lem/model/landing/invariants.py:31` `protected` | `1 failed in 0.57s` | `1 failed, 20 passed in 0.82s` |

Each row fails under its break, and no kept case of the five fast levels fails on any of the three.
The review's own run of `tests/browser` whole on the break of BR2, before the case came back,
gave `13 passed`.

## The rows of review 8 and the owner's repair

Review 8, of af8586641 on the base bb28670bf, found that the rows `C196` and `X086-oserror` of
`tests/unit/board/duties/test_server_contract.py::test_duties` alone catch a break of a topic
(must-fix 1): its two breaks, both at once, failed no kept case of the five fast levels
(`1972 passed, 8 warnings`) and failed those rows and `X086-runtimeerror` of the base's file
(`3 failed, 12 passed`). That reverses the session's choice after review 3 that the read's cut
of the Inbox look wins over the edit of `main` that the rebase's resolution had kept: the three
rows come back from bb28670bf, which holds that edit.

The two breaks ran again in a probe (`lem probe add`, removed after the runs) with the branch's
tree on bb28670bf, before the rebases onto 3f7c77949, 430149347 and 3848ebe9e, at the commit that is
b799b9e24 on the branch now, with the probe's `.venv/bin/python -I -B -m pytest -q -p no:cacheprovider` and
`LEM_SERVE=off`, and each broken file written back from its clean text after its run. The file
clean gave `15 passed`; with the `return` after a failed duty in `src/lem/board/duties/runner.py`
`ticked` alone, `1 failed, 14 passed`, the row `C196`; with `except (Fault, Refusal)` in the place
of `except Exception` in `src/lem/addons/inbox/schedule.py` `problem_of` alone, `2 failed, 13
passed`, the rows `X086-oserror` and `X086-runtimeerror`. With both at once, the five fast levels
by the test entry, `.venv/bin/python -I -B tests --level LEVEL`: unit `collected 1810, passed
1807, skipped 0, failed 3`, the three rows of `test_duties`; model, histories, contract and hooks
with no failure (`33`, `16`, `92` and `67` passed).

| Row | Break | File and line | The five fast levels with both breaks | The row's file with its break alone |
|---|---|---|---|---|
| `C196` | the duties' runner returns after a duty that failed, so while one pull request's text waits for GitHub (`text.tick` refuses with `text-waits`) the server runs no cleanup and no `lem land merged` in that workspace (topic 6; review 8, must-fix 1) | `src/lem/board/duties/runner.py:188` `ticked` | unit `failed 3`, this row among them | `1 failed, 14 passed in 1.12s` |
| `X086-oserror` | the look takes only a `Fault` or a `Refusal` as one workspace's problem, so an `OSError` of one workspace's look goes up and his Inbox reply reaches no task of a later workspace (topic 6; review 8, must-fix 1) | `src/lem/addons/inbox/schedule.py:89` `problem_of` | unit `failed 3`, this row among them | `2 failed, 13 passed in 1.00s`, with `X086-runtimeerror` |

The owner's repair after it widened the fix: the maintaining session's list,
`fix/repair-list-10.md` in the task directory, names the 50 rows and cases that the lens-holes
read (`holes.tsv`) cut for no topic after a read alone, with no break run, outside the `--help`
cases of `tests/unit/cli/test_commands.py`, 167 on 3848ebe9e, which stay cut. Each comes back word for
word from bb28670bf, with what it needs, and gets its record line `kept: no break run, WHAT`, or
its place in the line of its kept function. The list asks no break for them, and none ran but
review 8's two.

| File | Rows and cases | Back in |
|---|---|---|
| `tests/browser/test_board_screens.py` | `test_the_index_lists_each_workspace_once_and_links_to_its_board` (BR1); `test_each_card_stands_in_its_column_and_a_write_moves_one_with_its_panel_open` (BR2) | b799b9e24; BR2 in 6e5b6ae98 |
| `tests/browser/test_panel_screens.py` | `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` (back in 305f8c4ab); `test_the_overview_keeps_its_task_through_an_outage_and_catches_up_by_its_stream` (BR7), with `ROUNDING` of `tests/browser/board_ui.py` | b799b9e24 |
| `tests/hooks/test_entry.py` | `test_a_selector_lem_has_not_says_nothing` | b799b9e24 |
| `tests/unit/addons/flow/test_corrections.py` | `test_a_request_of_32000_bytes_goes_to_jev_and_one_byte_more_is_queued_unjudged`, rows `32000-True` and `32001-False`; `test_a_time_out_of_jev_is_one_line_of_the_log_and_queues_nothing` | b799b9e24 |
| `tests/unit/asks/test_inbox_wakes.py` | `test_inbox[C175-status]` | b799b9e24 |
| `tests/unit/board/duties/test_merge_duty.py` | rows `a conflict at the proposed tip`, `a merge call on record`, `his park` and `the server runs another task's merge` | b799b9e24 |
| `tests/unit/board/duties/test_server_contract.py` | rows `C196`, `X086-oserror` and `X086-runtimeerror` | b799b9e24 |
| `tests/unit/board/service/test_read_contract.py` | `test_a_task_file_reaches_no_file_outside_the_task`, rows `absolute`, `dot-dot`, `link` and `plain` | b799b9e24 |
| `tests/unit/board/test_server_start.py` | rows `another-install-at-the-same-release` and `the-same-install-with-the-same-code-and-settings` of `test_replaces` | b799b9e24 |
| `tests/unit/cli/test_agent_commands.py` | `test_each_command_in_the_skills_and_agent_definitions_parses`, with `ROOT`, `lines_in` and its readers of `tests/unit/cli/reading.py` and `complete` of `tests/unit/cli/parsing.py` | b799b9e24 |
| `tests/unit/criteria/test_contract.py` | row `spaces-and-a-test-line-keep-it` | b799b9e24 |
| `tests/unit/criteria/test_decisions.py` | row `C104-proposal-after-his-help` of `test_breaker` | b799b9e24 |
| `tests/unit/landing/green/test_checks.py` | rows `c018-same-inputs-and-digest`, `c023-other-spaces-only`, `c023-the-approved`, `c009-moved-base-no-strict-rule` and `c009-same-tip-and-inputs` | b799b9e24 |
| `tests/unit/landing/green/test_proof.py` | rows `c019-the-same-line-two-times-one-verdict`, `c020-no-proof-and-no-verdict` and `c021-other-words-of-the-output` | b799b9e24 |
| `tests/unit/landing/green/test_review.py` | row `c007-same-tip-no-rebase` | b799b9e24 |
| `tests/unit/landing/test_git_acts.py` | rows `docs-fix-the-login-deletes`, `docs-fix-the-login-merges`, `docs-fix-the-login-pushes` and `main-merges` of the invariants; row `main-checkout` of the base's checkout | b799b9e24 |
| `tests/unit/landing/test_merge_authority.py` | `test_merge_authority_with_no_reason_the_merge_agent_merges`; `test_with_his_own_files_unread_the_same_merge_reaches_the_forge` | b799b9e24 |
| `tests/unit/landing/test_merge_calls.py` | rows `none on record` and `his word for the call's moment and commit` | b799b9e24 |
| `tests/unit/landing/test_merge_lock.py` | `test_merge_lock_a_holder_whose_process_died_reads_as_none` | b799b9e24 |
| `tests/unit/landing/test_tool_answers.py` | rows `agtermctl-absent`, `agtermctl-sleeps`, `plannotator-absent`, `plannotator-sleeps`, `tracker-absent` and `tracker-sleeps` | b799b9e24 |

Each file of the table ran clean in the task's worktree before the commit, with the text it has
in b799b9e24: the unit and hooks files, with `tests/unit/cli/test_commands.py`, and
`tests/journeys/test_skeleton.py`, which reads `tests/unit/cli/reading.py` and `parsing.py` as
`tests/unit/cli/test_agent_commands.py` of the table does,
`323 passed, 1 warning in 249.59s`; the two browser files, `10 passed in 51.30s`.

## The breaks of review 9 and the owner's repair at round 11

Review 9, of 3469dcb36 on the base 430149347, found that
`tests/journeys/test_plugin_load.py::test_the_plugin_loads_its_skills_and_builder_its_hooks_fire_and_lem_reads_the_transcript`
alone catches a break of topic 6 (must-fix 1). The owner's repair at round 11 then asked for a
break of each other test that `check_record.py` gives as removed, and of each row or case that a
line under `## The bar` still names, but the 167 `--help` cases of
`tests/unit/cli/test_commands.py`: a cut that only its own case fails comes back word for word
from 430149347, and a cut that a kept case fails too stays, with that case named. The
maintaining session's list, `fix/repair-list-11.md` in the task directory, also brings back four
rows that the lens-holes read cut for no topic after a read alone, with no break run, whatever
their break gives.

Each break ran alone in a probe at 430149347 (`lem probe add --at`, removed after the runs),
whose `src/` was the branch's before the rebase onto 3848ebe9e (no commit of the branch changes
a file there: `git diff --quiet 3848ebe9e HEAD -- src skills agents .claude-plugin hooks` exits
0, as it did against 430149347 then) and whose `tests/` hold every cut case. The five fast levels ran by
the test entry, `.venv/bin/python -I -B tests --level LEVEL`, with `LEM_SERVE=off`, through `lem
fence`, and the break was written back from its clean text after the run (`git status --short`
empty). Clean, they gave unit `collected 1993, passed 1993`, model 33, histories 16, contract 109
and hooks 69 passed. A case that fails and is not on the branch is a cut one; each other is kept.

| Break | File and line | Cut test or row | The five fast levels with the break | Kept cases that fail | Done |
|---|---|---|---|---|---|
| the SessionStart hook `serve` starts no app outside a task's session, as `reach` does: `reach)` made `reach\|serve)` (topic 6) | `hooks/run:27` | `test_the_plugin_loads_its_skills_and_builder_its_hooks_fire_and_lem_reads_the_transcript` | none failed; the journey's file clean `collected 1, passed 1`, with the break `collected 1, passed 0, failed 1` (`assert ['serve'] == []`); the journeys level whole with the break `collected 89, passed 88, failed 1`, this case | none | back from 430149347, topic 6 (must-fix 1) |
| `tried` gives the lock to a second holder: `yield None` made `yield stream` | `src/lem/kernel/locks.py:40` | `test_locks.py::test_a_lock_has_one_holder_and_a_holder_that_ended_leaves_it_free` | unit `passed 1979, failed 14` | `unit/landing/test_places.py::test_three_runs_with_two_places_start_two_and_the_third_when_one_ends`, `test_a_killed_holder_frees_its_place_at_once_and_its_test_runs_on`, `unit/store/test_store.py::test_store[c077_the_read_the_change_and_the_write_hold_the_task_lock]` and ten more; `test_two_counts.py::test_a_lend_and_return_read_in_the_release_before_as_a_free_and_take` hung, and its worker was stopped by a SIGTERM after five minutes | stayed cut; back at round 12 ("The owner's repair at round 12") |
| experts that agree are refused: `if picks == {chose}:` made never true | `src/lem/model/decisions/experts.py:93` | `test_ladder[C107-experts-agree]` | unit `passed 1991, failed 2` | `unit/criteria/test_decisions.py::test_ladder[C108-brief-used-twice]` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| a plan of another size than the approved one passes: the size check made `if False:` | `src/lem/model/criteria/plan.py:56` | `test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused[c023-other-size]` | unit `passed 1991, failed 2` | `unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| criteria changed since the run leave the checks held: the digest check made `if False:` | `src/lem/model/landing/checks.py:143` | `test_checks_hold[c018-criteria-changed-since-the-run]` | unit `passed 1991, failed 2` | `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip[c015-criteria-changed-since-the-run]` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| a clean merge with the tip's tree carries nothing: `carried` returns False | `src/lem/model/landing/rebased.py:43` | `test_a_review_covers_a_new_tip_only_by_a_carry_git_showed[c007-clean-merge-is-the-tree]` | unit `passed 1986, failed 7` | the rows `c007-carry-on-another-base`, `c007-carry-on-another-tip`, `c007-newer-review-of-another-tip` and `c007-silent-and-resolution-reads-after-it`, `unit/landing/test_carry.py::test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree` and `test_base_records_the_review_it_proved_in_the_same_second` | back from 430149347 by the list, no topic of its own |
| a task in its recheck drops out of the line: `LINED` made `frozenset(("open",))` | `src/lem/model/landing/merge_front.py:61` | `test_merge_line_the_task_at_the_front[the recheck runs]` | unit `passed 1984, failed 9` | `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due`, `unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line[the recheck runs]` and six more | stayed cut; back at round 12 ("The owner's repair at round 12") |
| the main listener refuses its own `Host` too: the check made `if True:` | `src/lem/board/shield.py:48` | `test_door_lets_in_only_the_request_its_listener_reads[host-own]` and `[host-own-asgi]` | unit `passed 1967, failed 26` | `unit/board/service/test_explainer_route.py::test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one` and 23 more | `host-own` back from 430149347 by the list, no topic of its own; `host-own-asgi` stayed cut, back at round 12 ("The owner's repair at round 12") |
| `lem version` prints its object inside an envelope, `{"ok": true, "result": ...}` (topic 12: each brief of a builder, a tester and a writer reads `root` of it) | `src/lem/cli/version.py:88` | `test_cli[C204-version]` | unit `passed 1992, failed 1`, this row | none | back from 430149347, topic 12 |
| releases compared as text: `numbers(release) > numbers(than)` made `release > than` | `src/lem/kernel/release.py:50` | `test_release_before[x022_release_numbers_sort_as_numbers]` | unit `passed 1991, failed 2` | `unit/criteria/test_show.py::test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| no item-only commit carries the checks: `items_from` made always False | `src/lem/model/landing/world.py:150` | `test_only_a_commit_of_the_filed_items_carries_the_checks[x014-an-item-only-commit]` | unit `passed 1976, failed 17`; contract `passed 108, failed 1`, this row | `unit/landing/test_carry.py::test_only_git_proof_of_filed_items_extends_the_resolution_carry` and 16 more of the unit level | back from 430149347 by the list, no topic of its own |
| the hook takes `collect = 'yes'` for the machine's yes | `src/lem/hooks/machine_yes.py:18` | `test_the_hook_and_the_app_say_yes_to_the_same_machine_files[collect-as-a-word]` | unit `passed 1992, failed 1`; hooks `passed 68, failed 1`, this row | `unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| `behind` gives a line for one version: its two `return None` made `pass` | `src/lem/hooks/versions.py:142` and `:145` | `test_the_line_names_the_half_behind_with_its_update[one-version]` | unit `passed 1992, failed 1`; hooks `passed 68, failed 1`, this row | `unit/settings/doctor/test_command.py::test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git` | stayed cut; back at round 12 ("The owner's repair at round 12") |
| the read's `d28-holder-alive`: a dead holder of the merge lock reads as alive (review 9, should 2) | `src/lem/app/landing/merge_mutex.py:29` | none | unit `passed 1992, failed 1` | `unit/landing/test_merge_lock.py::test_merge_lock_a_holder_whose_process_died_reads_as_none`, back in b799b9e24 | leaves the list of parts that no kept test fails on |

No break ran for these:

- The four lines `removed: by main in 9eae02268` name tests that 430149347 does not hold (`git
  grep` of their four names there finds none): 9eae02268, an ancestor of 430149347, took out the
  code they checked, the refusal of a command on two versions in `src/lem/__main__.py` and the
  hooks that ran only at a session's start on two versions. The list's
  `tests/unit/cli/test_version_refusal.py::test_the_command_stops_before_it_is_dispatched` is one
  of them: its file as `9eae02268^` holds it, run once in the probe on 430149347's code, gave
  `collected 2, passed 0, skipped 0, failed 2`, this case among them (`where 0 = exit_of()`).
  It fails on clean code, so it does not come back.
- `test_each_command_of_the_tree_answers_its_help` is the 167 `--help` cases of 3848ebe9e, which stay cut.
- `tests/unit/landing/verdict_reads.py` is a module with no test, not a row or a case.

Each file that came back or changed ran clean in the task's worktree before the commit:
`tests/unit/landing/green/test_review.py`, `tests/unit/board/service/test_read_contract.py` and
`tests/unit/cli/test_commands.py`, `collected 78, passed 78, skipped 0, failed 0`;
`tests/contract/test_landing_git.py`, `collected 9, passed 9, skipped 0, failed 0`; and
`tests/journeys/test_plugin_load.py`, `collected 1, passed 1, skipped 0, failed 0`.

## The owner's repair at round 12

Review 10, of 396944a51 on the base 3848ebe9e, found that the row `c023-other-size` of
`tests/unit/landing/green/test_checks.py::test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused`
alone catches a narrower break than the one of round 11 (must-fix 1). The break: in
`src/lem/model/criteria/plan.py` `against`, before the size check,
`if first_difference(changes.expected, sheet, name) is None: return None`, so the size is checked
only when a text differs. A task the owner approved at `Size: full` whose `criteria.md` keeps the
approved texts and says `Size: small` then stands on the fast track without his approval again
(topic 9). In review 10's clone at 396944a51, with that break, the unit level gave `collected 1828,
passed 1828`, and model, histories, contract and hooks `229 passed`; with the base's
`tests/unit/landing/green/test_checks.py` laid in, `collected 30, passed 29, failed 1`, the row
`c023-other-size`. So one break run is no proof that a cut is safe.

The owner's repair at round 12 brought back word for word from 3848ebe9e every row and test the
read still cut, but the 167 `--help` cases of
`tests/unit/cli/test_commands.py::test_each_command_of_the_tree_answers_its_help`, whatever its
break gives. The maintaining session's list, `fix/repair-list-12.md` in the task directory, also
named each row of the lens-holes files still cut (`.claude/reviews/2026-12-13/lens-holes/holes.tsv`,
`holes-2.tsv` and `holes-4.tsv` in the main checkout). Their ids, read against pytest's
`--collect-only` of the five fast levels, journeys, browser and release, at the tip before the
repair and in a probe at 3848ebe9e (`lem probe add --at`, removed after the count): 170 ids were
cut at the tip and collected on the base, the 161 `--help` cases that `holes.tsv` names and the
nine below; 2 more are on neither side.

| Cut test or row | File | Its break of round 11 and the kept case that fails it too | Record line |
|---|---|---|---|
| `c023-other-size` | `tests/unit/landing/green/test_checks.py` | review 10's break above fails it alone | `kept: topic 1, ...`, with the row under topic 9 |
| `c018-criteria-changed-since-the-run` of `test_checks_hold` | `tests/unit/landing/green/test_checks.py` | the digest check made `if False:`; `unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip` | in the line of `test_checks_hold` |
| `C107-experts-agree` of `test_ladder` | `tests/unit/criteria/test_decisions.py` | `if picks == {chose}:` made never true; the row `C108-brief-used-twice` | in the line of `test_ladder` |
| `the recheck runs` of `test_merge_line_the_task_at_the_front` | `tests/unit/landing/test_merge_line.py` | `LINED` made `frozenset(("open",))`; `unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due` | in the line of its function |
| `host-own-asgi` of `test_door_lets_in_only_the_request_its_listener_reads` | `tests/unit/board/service/test_read_contract.py` | the own-`Host` check made `if True:`; `unit/board/service/test_explainer_route.py::test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one` | in the line of its function, no topic of its own |
| `x022_release_numbers_sort_as_numbers` of `test_release_before` | `tests/unit/store/test_release_before.py` | releases compared as text; `unit/criteria/test_show.py::test_a_task_of_lem_0_4_7_reads_and_shows_and_its_skip_runs_on` | in the line of `test_release_before` |
| `collect-as-a-word` of `test_the_hook_and_the_app_say_yes_to_the_same_machine_files` | `tests/hooks/test_machine_yes.py` | the hook takes `collect = 'yes'`; `unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem` | in the line of its function |
| `one-version` of `test_the_line_names_the_half_behind_with_its_update` | `tests/hooks/test_versions.py` | `behind` gives a line for one version; `unit/settings/doctor/test_command.py::test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git` | in the line of its function |
| `test_a_lock_has_one_holder_and_a_holder_that_ended_leaves_it_free` | `tests/unit/store/test_locks.py` | `tried` gives the lock to a second holder; `unit/landing/test_places.py::test_three_runs_with_two_places_start_two_and_the_third_when_one_ends` and the row `c077_the_read_the_change_and_the_write_hold_the_task_lock` of `unit/store/test_store.py::test_store` | `kept: topic 5, ...` |

Each came back in 22863d47f; each of its eight files is the base's again, docstrings with it. No
break ran in this round: the breaks are those of round 11 ("The breaks of review 9 and the owner's
repair at round 11") and review 10's.

Two ids of the lens-holes files do not come back, since 3848ebe9e does not hold them:

- `tests/unit/cli/test_version_refusal.py::test_the_command_stops_before_it_is_dispatched`: one of
  the four lines `removed: by main in 9eae02268`, whose file 9eae02268 wrote again with the tests
  of its own plan. Its code went with that commit, and the case failed on clean code in round 11.
- `tests/unit/landing/test_merge_line.py::test_merge_line_the_task_at_the_front[no approval]`:
  9116e8942, an ancestor of 3848ebe9e, wrote the row again as `no approval and no read that says
  merge`, which the branch holds.

The helpers that no test of 3848ebe9e uses stay removed, since they are no row and no test:
`tests/unit/landing/verdict_reads.py`, the parts of `tests/unit/landing/export_notes.py` and
`tests/unit/landing/moved_owner.py` that only removed tests used, and `texts`, `mark_line` and
`marked` of `tests/unit/cli/reading.py` (criterion 9).

The eight files ran clean in the task's worktree before the commit, through `lem fence`: the unit
files `collected 104, passed 104, skipped 0, failed 0`, and the hooks files `collected 18, passed
18, skipped 0, failed 0`. Then the five fast levels by the test entry,
`.venv/bin/python -I -B tests --level LEVEL`, with `LEM_SERVE=off`: unit `collected 1835, passed
1835`, model 33, histories 16, contract 113 and hooks 69 passed, none failed or skipped. After it,
every case that 3848ebe9e collects is collected on the branch but the 167 `--help` cases, and
`check_record.py` gives "the record holds 192 tests: 187 kept, 5 removed".
