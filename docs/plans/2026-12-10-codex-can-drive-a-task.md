# Codex can drive a task

careful: yes, because the Codex plugin and its hooks change what Lem's plugin brings (the topic "Lem as a plugin does not load, or brings a hook or a command he did not install"), a Codex builder gets write access to the shared git folders ("A builder or a lead works outside its brief"), new seat keys change how settings load ("Lem reads a project's settings wrong"), the session record gains an `agent` key ("A task's record is lost or wrong"), a Codex session needs its own reader of who typed a turn ("A developer's typed messages leave the machine without his yes"), and the ruling "Claude Code and agterm first, and Codex for reviews" changes ("A change bends a ruling of the owner").

The owner's ask of 2026-12-10: "Making Codex being able to work with lem as main driver (so it's up
to user whether to use Codex as main runner or Claude Code models)". The outcome, its story and the
out-of-scope list are in the task's `task.md`; his directions are in `directions.md`. The start
point is his pick: the four commits 03c89030f, 3abfcde57, 2718dd135 and b10d167b0 of the local
branch `feat/herdr-and-codex`, on this branch from `main`, then what they lack.

## Acceptance criteria

Size: full, because the change reaches the settings, the session's launch, the workers' start, the plugin, `lem doctor`, the records and the public pages, and five careful topics.

1. In my settings I can name Codex or Claude Code, with a model and an effort, for each job of a task (the agent that runs the task, the planner, the builder, the tester, the writer), a job I leave out keeps today's agent, and `lem seat show` shows what each job runs on.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py::test_each_seat_from_each_of_the_four_places` in `tests/unit/settings/test_load.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py::test_a_default_worker_seat_shows_the_projects_agent_file_and_refuses_none_of_its_fields` in `tests/unit/sessions/test_worker_seats.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py::test_a_worker_seat_a_settings_file_names_shows_that_seat_and_no_agent_file` in `tests/unit/sessions/test_worker_seats.py`
2. When the agent that runs a task is Codex, `lem session open` opens the task's agterm tab with Codex on model `gpt-6.2-sol` at effort `high`, and that agent starts on the task with Lem's rules.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_codex_lead.py::test_a_codex_session_seat_opens_codex_off_the_daemon_on_its_model_and_effort` in `tests/unit/sessions/test_codex_lead.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_codex_lead.py::test_the_lead_and_the_plan_talks_defender_on_codex_both_start_off_the_daemon` in `tests/unit/sessions/test_codex_lead.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_hook_rules.py::test_a_codex_session_judges_the_path_of_the_agents_shell_not_the_hooks` in `tests/unit/sessions/test_hook_rules.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py::test_a_codex_leads_patch_meets_the_rule_of_an_edit_tool` in `tests/unit/hooks/test_reach.py`, `tests/unit/hooks/reach_world.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_codex_path.py::test_a_project_s_codex_settings_count_only_where_the_owner_trusts_it` in `tests/unit/hooks/test_codex_path.py`
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_host_versions.py::test_a_stale_codex_manifest_stops_hooks_and_names_the_codex_repair` in `tests/hooks/test_host_versions.py`
3. A project that names no Codex seat runs as on `main` today. This repository, with `session = "claude/opus:high"`, opens a task's session with the same `claude` launch line, and its lead starts each builder with Claude Code's Agent tool and `lem:lem-builder`, as on `main` at dd9f70f6d.
   - no test: the criterion holds on the base by its nature, so no test can fail there for its reason (rule 1 of "The rules of a test"): at 67f682a56 every seat is Claude Code's, and `opening.launch_line` builds the `claude` line of `seats.session`. It reaches the topic "Lem reads a project's settings wrong". The break of rule 2, the line `seat = shown.selected()` of `opening.launch_line` deleted, fails the base's session tests only on `NameError: name 'seat' is not defined` (`tests/unit/sessions/test_sessions.py`, `test_plugin_dir.py`, `test_open_unread.py`), which is no catch. `tests/unit/sessions/test_default_seats.py` and `tests/unit/sessions/test_codex_lead.py::test_a_claude_seat_named_in_the_settings_opens_the_launch_line_of_main` hold the Claude line on the branch
4. Each seat runs on its own agent, also in a mix:
   1. A Claude lead whose builder seat is Codex starts that builder with `lem seat run` in the task's worktree.
   2. A Codex lead whose builder seat is Claude starts a Claude builder that keeps the developer's `CLAUDE.md`, skills, plugins and hooks: no builder starts with `--safe-mode`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_build_roles.py::test_a_working_role_runs_its_own_model_and_rules_in_its_reach` in `tests/unit/sessions/test_build_roles.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_seat_run.py::test_a_claude_builder_keeps_the_owners_rules_and_each_flag_is_claudes` in `tests/unit/sessions/test_seat_run.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_reach.py::test_a_claude_worker_a_codex_lead_starts_has_claude_codes_hooks_read_claude_codes_transcript` in `tests/unit/sessions/test_worker_reach.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_seat_run.py::test_a_claude_merger_has_a_shell_in_a_sandbox_that_writes_nothing` in `tests/unit/sessions/test_seat_run.py`
5. A Codex builder commits in its own worktree by itself, through a write profile over that worktree and the shared `.git/` folders it needs, and writes no file of the main checkout or of another task's worktree. In the trial, the builder of `report-dates-stay-whole` runs `git commit` in `.lem/worktrees/report-dates-stay-whole`, the commit is on that task's branch (`fix/report-dates-stay-whole`, since its shape's type was `fix`), and its write to `README.md` of the main checkout is refused.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_worker_profile.py::test_a_codex_worker_commits_in_its_worktree_and_writes_nothing_of_the_checkout` in `tests/contract/test_worker_profile.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_seat_run.py::test_a_codex_builder_writes_its_reach_and_keeps_the_rules_and_reviewers_only_read` in `tests/unit/sessions/test_seat_run.py`
6. When Codex is the main agent, Lem's messages (for example, "task merged") reach Codex through a separate channel, and Lem never types text into the box where I type.
   - no test: the channel is not Lem's code: Lem sends each line as agterm pane mail, `agtermctl msg send` in `src/lem/adapters/agterm_sessions.py:tell`, which this branch does not change, and the agterm mailbox recipe's `on message` hook hands it to the Codex thread with `codex queue`. The trial showed Lem's lines reach Codex leads as queued turns (task 6, `.lem/state/tasks/codex-can-drive-a-task/reports/06g-trial-run.md`). That such a turn is never taken for the owner's words is criterion 7, with its own tests
7. Lem records only the words that I type into a Codex session as my corrections, never the messages that Lem itself sends there.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_corrections_turn.py::test_in_a_codex_session_only_a_typed_turn_is_judged_and_lems_lines_go_nowhere` in `tests/unit/addons/flow/test_corrections_turn.py`, `tests/fixtures/codex/rollout-typed-and-queued.jsonl`
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_corrections.py::test_a_codex_lead_hands_on_its_turn_id_and_agent_for_the_rollouts_read` in `tests/hooks/test_corrections.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_codex_harness.py::test_a_queue_wake_cannot_be_an_owner_even_with_the_same_words` in `tests/unit/sessions/test_codex_harness.py`, `tests/fixtures/codex/rollout-typed-and-queued.jsonl`
8. A Mac with only Codex runs Lem: with no `claude` program and every seat on Codex, `lem doctor` shows no missing Claude Code row, and a task goes from `/lem new` to its pull request. On the same Mac with no seat named, Lem picks no agent by itself: `lem doctor` says that the default seats name Claude Code, which is missing, and that the fix is a Codex seat in the settings.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py::test_a_mac_with_only_codex_and_every_seat_on_codex_has_no_missing_claude_code_row` in `tests/unit/settings/doctor/test_codex_seats.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py::test_with_no_seat_named_and_no_claude_the_claude_row_gives_the_codex_seats_to_name` in `tests/unit/settings/doctor/test_codex_seats.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_cast.py::test_the_panel_of_a_codex_leads_task_reads_on_its_sessions_family` in `tests/unit/addons/outside/test_cast.py`
9. `lem doctor` shows one row for each part that Codex needs and does not have, each with a command that I can copy to install it, and Lem changes no Codex setting by itself.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py::test_each_part_a_codex_lead_lacks_is_a_row_whose_line_gets_it_and_lem_writes_no_codex_file` in `tests/unit/settings/doctor/test_codex_seats.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py::test_a_hook_of_lems_plugin_counts_only_trusted_and_on` in `tests/unit/settings/doctor/test_codex_seats.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_codex_seats.py::test_a_codex_builder_needs_the_rule_always_and_the_program_unless_a_stand_in_can_start` in `tests/unit/settings/doctor/test_codex_seats.py`
10. When I answer 'Yes' in the Inbox to a question from a task that Codex runs, the answer reaches that task, the task goes on, and the question closes in the Inbox, as it does with Claude Code.
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_inbox_identity.py::test_a_codex_leads_question_goes_out_from_its_thread_and_its_reply_owes_no_wake` in `tests/unit/sessions/test_inbox_identity.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/owner/test_owner_word.py::test_his_answer_typed_in_a_codex_leads_terminal_proves_his_word_and_lems_line_does_not` in `tests/unit/owner/test_owner_word.py`, `tests/fixtures/codex/rollout-typed-and-queued.jsonl`
11. A record that this release writes is still readable by the previous release, and this release reads the previous release's records as Claude Code sessions.
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py::test_a_failed_builder_stands_in_from_the_workers_list_that_the_release_before_reads_past` in `tests/unit/sessions/test_worker_seats.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py::test_a_blocked_builder_holds_the_task_where_the_release_before_reads_it_and_go_on_clears_it` in `tests/unit/sessions/test_worker_seats.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py::test_a_task_of_the_release_before_with_a_reviewers_stand_in_reads_with_no_workers_list` in `tests/unit/sessions/test_worker_seats.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_hook_rules.py::test_a_codex_session_line_names_its_agent_and_an_older_release_reads_it` in `tests/unit/sessions/test_hook_rules.py`
12. Lem writes no new seat key into a settings file by itself: `lem init` on a Mac with Codex writes no Codex seat for the session, the planner or a worker, and a project's settings file that names no new key loads on Lem 0.4.27 as before.
    - no test: the criterion holds on the base by its nature, so no test can fail there for its reason (rule 1 of "The rules of a test"): `lem init` at 67f682a56 writes no seat for the session or a worker, the planner as `claude/opus:high`, and no new key. It reaches the topic "Lem reads a project's settings wrong" and the two-release rule. The branch changes only comments of `src/lem/app/init/template.py`, so the break of rule 2 is the review's: `template.written` that writes `session = "codex/gpt-6.2-sol:high"` on a Mac with Codex. No test on the base catches it: the one test of `lem init`, `tests/unit/settings/test_init.py`, is a file the branch changes. On the branch its `test_the_file_init_writes_holds_every_key_of_the_teams_file` fails on that break (`assert not (workers | {"session"}) & set(tables["seats"])`), and holds the criterion there
13. The proof runs before this task's own pull request: in `pySilver/lem-scratch`, a fast-track task and a standard-track task, each with every seat on Codex and no `claude` on the PATH of its session, reach a green pull request in agterm.
    - no test: the proof is a run of two tasks in pySilver/lem-scratch with every seat on Codex (task 6, `.lem/state/tasks/codex-can-drive-a-task/reports/06g-trial-run.md`: #36 and #37 green and merged), which no test of this repository can hold
14. The pages say that Codex can drive a task: `docs/install.md` gives the Codex install, `docs/settings.md` gives the seats with an example of each agent, and `README.md` and the landing page name Codex in one line beside Claude Code.
    - no test: the change is the words of the pages, which reach no topic of `flow.topics` and no compatibility rule; `tests/unit/guides` holds the form the pages share
15. The bullet "Claude Code and agterm first, and Codex for reviews" of `docs/rulings/rulings.md` says the owner's ruling of 2026-12-10: each seat can use its own agent and model, and agterm and Claude Code stay the default.
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_rulings_held.py::test_each_seat_runs_on_its_own_agent_and_agterm_and_claude_code_stay_the_default` in `tests/unit/guides/test_rulings_held.py`

## How it works

Which agent a job of a task runs on, and how it starts, by the seat the settings name:

```mermaid
flowchart TD
  A["A job of the task starts"] --> B{"Is it the task's session?"}
  B -->|"yes"| C{"Session seat"}
  C -->|"claude, or none named"| D["agterm tab with claude, the launch line of main today"]
  C -->|"codex"| E["agterm tab with codex, Lem's Codex plugin, the brief as first prompt"]
  B -->|"no, a worker or the planner"| F{"A Claude lead, and the seat at Lem's default?"}
  F -->|"yes"| G["Claude Code's Agent tool with lem:lem-builder, as on main"]
  F -->|"no: a seat a settings file names, or a Codex lead"| H["lem seat run SLUG ROLE --brief FILE"]
  H --> I{"Worker seat"}
  I -->|"codex"| J["codex exec with the write profile: the worktree and its git folders"]
  I -->|"claude"| K["claude -p with the developer's CLAUDE.md, skills, plugins and hooks"]
```

How Lem's own lines reach a Codex lead (criterion 6): Lem sends each line as agterm pane mail
(`agtermctl msg send`, as for a Claude lead today); the agterm mailbox recipe's `on message` hook
hands it to the Codex thread with `codex queue`, so Codex starts a turn from it and the input box
is never typed into. The Codex rollout marks that turn as queued, which is how the corrections
reader of task 4 tells Lem's line that opens it from a turn the owner typed. A text the owner types
while that turn runs joins it (Codex's steer), and the reader takes that text as his
(criterion 7, decision 52).

## Tasks

The installed Lem that runs this build (0.4.27) has no tester and no writer stage, which `main`
added after it. Each builder below therefore writes the tests of its own task by "The rules of a
test" in `agents/lem-tester.md` of this branch, and the builder of task 7 writes the pages by the
rules in `agents/lem-writer.md`. No builder runs the whole suite.

1. **The seats name an agent for each job, on today's `main`.** Criteria 1, 3, 11, 12.
   - Put the four commits 03c89030f, 3abfcde57, 2718dd135 and b10d167b0 on the branch with
     `git cherry-pick`, in that order, keeping their messages. Seven files conflict with `main`,
     mostly with the brainstorm commit fbff48f95 (`skills/lem/harness/README.md`,
     `src/lem/app/sessions/seating.py`, `src/lem/app/sessions/seats.py`,
     `src/lem/cli/seat/show.py`, `tests/unit/cli/tree.json`, `tests/unit/settings/test_init.py`,
     `tests/unit/settings/test_load.py`): keep `main`'s brainstorm seat as `main` has it, Claude
     only.
   - One copy of the seat rule: `src/lem/settings/seats.py` holds it and
     `src/lem/app/sessions/seating.py` reads it. `session` and `planner` take `claude` or `codex`;
     the keys `builder`, `tester` and `writer` are new; `brainstorm` stays Claude only.
   - A worker seat the settings name wins over the model of a project's own
     `.claude/agents/lem-builder.md`; a worker seat left out keeps today's start (the agent file
     decides), so nothing changes for a project that names none (criteria 1 and 3).
   - Drop `seat_host.codex_only()` and every caller: Lem never picks Codex because `claude` is
     missing (criterion 8, second sentence).
   - `lem init` writes no new seat key and no Codex seat for the session, the planner or a worker
     (criterion 12; see decision 6 for the reviewer and the experts).
   - The session line keeps its key `claude` and gains `agent` beside it; a line with no `agent`
     reads as a Claude Code session. A failed worker seat (builder, tester, writer, and the
     investigator and scout on the builder's seat) goes through `lem seat failed SLUG ROLE`, whose
     roles gain those names, and takes the fallback or blocks as a failed reviewer does today
     (`src/lem/app/sessions/seats.py:standing_in`, `with_failure`). Its `StandIn` goes into a new
     list `worker_stand_ins` of the task, beside `stand_ins`, never into `stand_ins`: Lem 0.4.27
     reads `StandIn.seat` as only `reviewer`, `planner` or `merger` and would refuse the whole
     record, and it reads a record with a key it does not know (`Frozen` has no
     `forbid_unknown_fields`, `src/lem/records/base.py`). The hold `blocked` and its journal line
     go into the fields 0.4.27 reads, so the old board shows the block; the new board's
     `tell_seats.SEATS` names the worker roles, and every reader of `stand_ins` reads
     `worker_stand_ins` too: `seats.standing`, so the fallback is the seat in use at the worker's
     next start; `seats_again.with_again` and `waiting_seats`, so `lem seat again SLUG` clears a
     worker's block and ends its stand-ins; and the board's `happenings.by_seat`. A unit case
     writes a builder's `StandIn` into `worker_stand_ins` and finds the fallback in
     `seats.standing` (the ladder's pick on question 10). Each gets the two-release test of
     `AGENTS.md`: it reads a record of the old form and finds each old key in one the new code
     writes (criterion 11).
   - `src/lem/cli/doctor/command.py` imports its rows statically again (the cut made it an
     `importlib` import, which import-linter and pyrefly cannot follow).
   - `lem seat show SLUG ROLE` shows each of the seven jobs with its agent, model, effort and
     where it came from. For a worker seat at Lem's default it shows the model and effort of the
     agent file the Agent tool starts: the project's own `.claude/agents/lem-ROLE.md` when there,
     else the plugin's `agents/lem-ROLE.md`. The display reads only `model` and `effort` of that
     file and refuses nothing, since the Agent tool takes every field of it today; `lem seat run`
     keeps the cut's refusal of another field for a default Claude seat it starts itself (a
     Codex lead's), where it cannot apply that field. A unit case checks the display against a
     project file that says `sonnet`, `low` and `tools` (the ladder's pick on question 6).
   Files: `src/lem/settings/`, `src/lem/app/sessions/`, `src/lem/app/seat_host.py`,
   `src/lem/app/init/`, `src/lem/records/sessions.py`, `src/lem/records/work.py`,
   `src/lem/store/sessions.py`, `src/lem/cli/seat/`, `src/lem/cli/doctor/command.py`, their tests.
   Gates and the unit level of the touched folders are green at the end.

2. **A worker on any agent starts with `lem seat run`.** Criteria 4, 5.
   - A Codex worker (builder, tester, writer) runs `codex exec` with a permission profile given on
     the command line, as the reviewer's `lem_review` profile is today, so Lem writes no file of
     the developer's Codex settings: read on the whole machine, write on the task's worktree, its
     own folder under the common git folder (`worktrees/NAME`), and the common `objects`, `refs`
     and `logs`, plus the task's own directory (`lem task dir SLUG`), which `lem seat run` takes
     from the task's record and never from the brief's text: the explainer page of
     `skills/lem/prompts/landing.md` and a worker's report go there, and a brief that names
     another path outside the worktree gets no grant for it. The task directory is Lem's state,
     which git ignores, where a Claude builder writes its report today; no other file of the main
     checkout is writable (criterion 5). Measure the profile first with
     `codex sandbox` and then with `codex exec` (codex-cli 0.176.0 on this Mac) in a throwaway
     repository with a linked worktree: `git add` and `git commit` pass in the worktree, and a
     write to the main checkout's `README.md` and to a second worktree is refused. Keep the
     narrowest profile that commits; if a narrower `refs` grant than the whole folder commits, take
     it.
   - A worker's `lem` commands write Lem's state outside that profile: the fast track's builder
     runs `lem task move SLUG ready` and `lem criteria record` (`skills/lem/prompts/small.md`,
     steps 4 to the end), every builder runs its tests as `lem fence -- COMMAND`
     (`agents/lem-builder.md`, rule 4), and the fence takes `load.lock` in Lem's home folder. So
     the Codex worker runs without the cut's `--ignore-rules`: the developer's rule that lets
     Codex run `lem` (decision 3, the doctor row of task 5) then runs each `lem` command outside
     the worker's sandbox, as that rule runs the reviewer's mailbox send today
     (`skills/lem/harness/claude-code/second-opinion.md`, the Codex line). The worker's reach
     through `lem` is a Claude builder's through `Bash(lem *)`, and decision 2 holds for it.
   - The test run of a Codex worker takes its place in the machine's count through `lem fence --
     COMMAND`, by rule 4 of the builder's standing rules. The worker keeps `LEM_TASK` in its
     environment, as a Claude builder inside its session does, so the fence counts the run for
     its task (`src/lem/app/landing/fence_run.py`); the cut removed it so that the child could not
     register as a lead, and the child's hooks are off, so nothing registers it. The child runs no
     load-fence hook, so a test command that the worker runs without the fence is not denied: the
     rule alone holds it, which the trial reads in the fence's count.
   - The two `lem` commands that run a command they are given, `lem fence -- COMMAND` and `lem
     serial -- COMMAND`, take their place outside the sandbox as before, then run that command
     inside the worker's own write profile with the network on for it alone, when a Codex worker
     started them (the ladder's pick on the plan talk's questions 1 and 8, by the dialectic). So
     `lem fence -- sh -c 'echo x > MAIN/README.md'` is refused as the worker's own write is
     (criterion 5), and a test that needs the network passes. Both reach the command through
     `checks_group.exited` (`src/lem/app/landing/fence_run.py:168`,
     `src/lem/app/landing/checks_serial.py:123`), which wraps it in `codex sandbox` with the profile
     on the command line, as `lem seat run` gives it, read from the worker's environment; Lem
     writes no Codex settings file. A probe of `codex sandbox` 0.176.0 with a command-line profile
     refused a write outside its roots and let the network through with
     `permissions.NAME.network.enabled=true` (the dialectic's thesis, 2026-12-10, on plain folders,
     not a git worktree). A test that writes outside the profile, such as a tool's cache in the
     home folder, fails in a Codex worker and passes in the landing's checks: its refusal says the
     sandbox and the path in one line, so the builder reports it and does not mend the test.
   - The profile's measurement of the first bullet also runs, in `codex exec`, one `lem --repo
     WORKTREE task move` and one `lem fence -- true` through the `lem` rule, and both write; one
     `lem fence -- sh -c 'echo x > MAIN/README.md'`, which is refused; one `lem fence -- curl -sI
     https://pypi.org`, which answers; and one `lem serial -- lem fence -- true`, whose inner fence
     runs inside the sandbox and must take no lock (`src/lem/app/landing/checks_place.py`,
     "inside").
   - A Claude worker that a Codex lead starts runs `claude -p` with neither `--restricted` nor
     `--safe-mode`, so it keeps the project's and the developer's `CLAUDE.md`, skills, plugins
     and hooks (criterion 4.2).
   - `lem seat run` takes two more roles, both on the builder's seat, since each is a builder
     (`skills/lem/harness/claude-code.md`, "spawn-builder"): `investigator`, a worker with the
     worker's profile in the task's worktree, which `skills/lem/stages/investigate.md` makes
     (step 1) before the investigator starts (step 2), and in which it commits its failing test
     (`skills/lem/prompts/investigator.md`, "A bug"); and `scout`, which reads before any
     worktree exists, read-only, in the main checkout. Every other role needs the task's
     worktree.
   - `lem seat run` writes the worker's reply into the task directory's report file as well, for a
     worker that ends without writing it.
   - A worker's prompt is never taken for the owner's words: the child runs with no correction
     hook, or the hook knows it for Lem's.
   - Delete `skills/lem/harness/worker-commit.md` (the lead commits for nobody now) and the two
     unit tests that fail on it at the cut's tip.
   Files: `src/lem/adapters/seat_command.py`, `seat_process.py`, `seat_reply.py`,
   `src/lem/cli/seat/run.py`, `src/lem/adapters/builder_definition.py`, the load fence's files,
   their tests, and a contract case for the profile that runs only where `codex` is on the PATH.

3. **A Codex lead runs a task in agterm.** Criteria 2, 3, 4, 6.
   - `lem session open` launches `codex --no-daemon` with the session seat's model and effort and
     the brief as the first prompt when the session seat is Codex; for a Claude seat the launch
     line stays byte for byte that of `main` (a unit test compares the two lines).
   - One function of the Codex launch module builds every interactive Codex line, with
     `--no-daemon` in it: the task's lead and the plan talk's Codex defender alike. The mailbox
     recipe refuses a Codex that the daemon started (`is_codex_daemon` in the installed
     `mailbox-chat.py`), and the cut's line for a Codex defender left `--no-daemon` out
     (`skills/lem/harness/claude-code/plan-talk.md`, step 1, at b10d167b0). `plan-talk.md` and
     `codex.md` give that line, and a unit case finds `--no-daemon` in both lines it builds.
   - The Codex plugin: `.codex-plugin/plugin.json` (no `mcpServers`), `.agents/plugins/marketplace.json`,
     `hooks/codex.json` and its packaging in `pyproject.toml`. Its hooks: SessionStart writes the
     session line with `agent = "codex"`, says the version notice, and puts the record and
     `handoff.md` back after a compaction; UserPromptSubmit runs the correction hook with task 4's
     reader; the load fence where Codex has a hook before a shell command. No Herdr hook, no mail
     server.
   - `skills/lem/harness/codex.md`, rewritten for agterm from the cut's text: every capability of
     `skills/lem/harness/README.md`, with no Herdr. Its `spawn-builder` is `lem seat run`;
     `run-in-background` says that a Codex lead runs the command as a background process of its
     shell tool (`unified_exec`, stable and on in codex-cli 0.176.0, `codex features list`) and
     looks at it again while its turn goes on, never in one call that blocks until the command
     ends. Each look returns to the model, and a message the owner types while the turn runs
     joins the turn there (`steer`, on in the same list). So while `lem ask page` waits, his
     typed answer reaches the lead at its next look; the lead runs `lem ask took`, which closes
     the page, and the page command ends (`skills/lem/harness/claude-code/ask-owner.md`, "The
     page at the Mac"). This rests on the two flags, and task 6's trial showed it (codex-cli
     0.177.1, 2026-12-11): `A1 B1 C1`, typed in the terminal while the lead's page q1 was open,
     was taken with `lem ask took`, and the page closed.
     Lem's lines and
     the plan talk's mail arrive through the agterm mailbox recipe, and the talk's mail stays
     between the defender and the reviewer. It names the date and the Codex and agterm versions
     of the trial of task 6, which writes them.
   - Every harness text that starts an investigator or a scout says that its seat's failure is
     reported as `lem seat failed SLUG builder`, since `lem seat failed` takes the worker roles
     `builder`, `tester` and `writer` only (task 1, decision 13).
   - `skills/lem/harness/claude-code.md`: the seat's `source` in `lem seat show SLUG ROLE`
     decides the start, as the cut's text does. A worker seat that a file of the settings names,
     on any agent and so also `claude/sonnet:low`, starts with `lem seat run` in the background,
     with its own model and effort (criterion 4.1); a worker seat at Lem's default keeps the
     Agent tool and `lem:lem-builder`, as on `main` (criterion 3). `skills/lem/harness/claude-code/plan-talk.md`: a Codex
     planner opens in the pair's companion.
   - The criteria read runs on one family, the session's own: the Claude seats in a Claude
     session, as today, and the Codex seats in a Codex session, with `codex exec` as the panel's
     Codex seat already runs, and its moderator too. The session's family is the `agent` of the
     task's newest session line (task 1's new key; a line with none is Claude), the agent that
     runs now, never the settings' seat, which the owner may change while it runs. A persona that
     names no seat of that family answers on that agent with the model of that line's seat, so a
     cast that names only Claude seats still gets its answers on a Mac with only Codex; the
     session line carries its seat beside `agent` for this (the ladder's pick on question 5). Both texts
     that say "the Claude seats only" change to this: `skills/lem/stages/interview.md`, step 5,
     and `skills/lem-panel/SKILL.md`, the "Criteria read" steps.
   - `src/lem/addons/cast/person.py:named` marks a `claude` seat present only when the `claude`
     program answers, as it marks a `codex` seat (`experts.answers`), so a Claude seat on a Mac
     with only Codex is in `left_out`, never asked and silent.
   Files: `src/lem/app/sessions/opening.py`, `src/lem/adapters/claude_launch.py` and a Codex
   launch module beside it, `src/lem/app/harnesses.py`, `src/lem/app/wiring.py`, `src/lem/hooks/`,
   `.codex-plugin/`, `.agents/plugins/`, `hooks/codex.json`, `pyproject.toml`,
   `skills/lem/harness/`, `skills/lem-panel/SKILL.md`, `skills/lem/stages/interview.md`,
   `src/lem/addons/cast/person.py`, `skills/lem/SKILL.md` (its line on the harness file), their
   tests.

4. **A Codex session's words, answers and tokens.** Criteria 7, 10, 11.
   - The correction hook in a Codex session reads the turn's origin from the Codex rollout
     (`src/lem/adapters/codex_turns.py`, without the Herdr cue lines): the text that opens a turn
     the mailbox recipe queued is Lem's, and the text that opens a turn typed in the terminal is
     the owner's; a text typed into a running turn (Codex's steer) is the owner's whatever opened
     the turn, unless its words are Lem's (decision 52); a text whose origin it cannot read is not
     sent (criterion 7).
   - An Inbox reply to a question of a Codex task reaches its session by the identity
     `codex:THREAD` (`src/lem/app/sessions/identity.py`, `src/lem/addons/inbox/live.py`,
     `rpc.py`, `src/lem/cli/ask/put.py`), and the question closes as with Claude Code
     (criterion 10). The send that a lead's `lem ask put` makes is `InboxCalls.send`
     (`src/lem/app/asks/send.py:sent`), a `plannotator inbox call send_message` whose caller
     Plannotator reads from the environment, `CODEX_THREAD_ID` for a Codex thread
     (`src/lem/adapters/plannotator_inbox.py:CALLER`), not from the RPC payload the cut tests.
     The unit case runs `lem ask put` with a fake `plannotator` that records its environment and
     its JSON, and finds the Codex lead's thread in that call. Whether Plannotator brings the
     reply into a Codex thread is a fact only the trial shows: task 6 answers Yes in the Inbox to
     a question of the Codex lead and records the wake, the task's next state and the closed
     question.
   - `lem session talk` and the token count read a Codex rollout (`codex_rollout.py`,
     `codex_tokens.py`, `src/lem/addons/scan/transcripts.py`); a session line with no `agent`
     still reads as Claude Code's transcript (criterion 11).
   Files: `src/lem/addons/corrections/`, `src/lem/hooks/corrections.py`,
   `src/lem/adapters/codex_*.py`, `src/lem/adapters/harness_codex.py`, the identity and Inbox
   files above, `src/lem/cli/session/talk.py`, their tests. It may run beside task 5: the two
   share no file.

5. **`lem doctor` names what each seat needs.** Criteria 8, 9.
   - A row for each part a Codex seat needs, by the path that starts that seat:
     - the `codex` program, for every Codex seat;
     - the rule that lets Codex run `lem` (`prefix_rule(pattern=["lem"], decision="allow")` in the
       developer's Codex rules), for a Codex session, planner or worker, each of which runs `lem`;
     - Lem's Codex plugin installed and enabled, and each of its hooks trusted by name
       (SessionStart, UserPromptSubmit and the one before a shell command), and the Codex side of
       the mailbox recipe with its hook trusted, for a Codex session or planner, which run in an
       agterm pane with the plugin; the mailbox recipe also for a Codex reviewer, which gets the
       talk's mail;
     - none of the plugin and mailbox rows for a Codex worker, merger or expert alone: `codex
       exec` starts them with plugins and hooks off.
     A row is required unless a stand-in can start: `seats.standing_in`
     (`src/lem/app/sessions/seats.py`), the function that decides the stand-in at the seat's
     failure, names one, and that stand-in's own program is on the machine. So `fallback = false`
     makes a Codex planner's rows required, and so does a Codex fallback on a Mac with no `codex`
     (the ladder's pick on question 11). The `lem` rule's row is required whatever the fallback
     (decision 26): a missing rule is none of the seat errors, so no stand-in starts, and the Codex
     seat's `lem fence` is refused. Each missing row carries one command to copy; Lem writes none of these files.
   - A Claude Code row (the program, the plugin, its hooks, Lem's agents, the page explainer
     skill) is required only when a seat names Claude.
   - With no seat named and no `claude` program, the row says that the default seats name Claude
     Code, which is missing, and that the fix is a Codex seat in the settings.
   Files: `src/lem/cli/doctor/` (`active.py`, `codex.py`, `codex_mailbox.py`, `mailbox_hooks.py`,
   `tool_parts.py`, `rows.py`), their tests.

6. **The proof in `pySilver/lem-scratch`.** Criteria 13, and the trial parts of 2, 5, 6, 7, 8.
   - Make a Mac state with this branch's Lem first on the PATH, Lem's Codex plugin from this
     branch, every seat of `lem-scratch` on Codex, and no `claude` on the PATH of each task
     session. Change no file of the owner's own Codex settings: where the trial needs one (the
     plugin's install, its hooks' trust, the `lem` rule), stop and give the lead the exact
     commands, which go to the owner as a step of his.
   - The PATH is read where each agent runs, never in the shell that started the trial: agterm
     starts each pane in the owner's login shell (`src/lem/adapters/agterm_ctl.py:login_line`),
     whose own setup can put `claude` back. In each task's session pane, in each plan talk
     companion's panes, and in one `codex exec` worker (a brief that runs the two commands),
     `command -v claude` prints nothing and `command -v lem` prints this branch's `.venv/bin/lem`;
     the report quotes each output. Where a pane still finds `claude`, the trial stops, and the
     step that takes it off that pane's PATH goes to the owner as a step of his; criterion 13 is
     not shown until every pane passes.
   - Run a fast-track task and the standard-track task `report-dates-stay-whole` in agterm, each
     to a green pull request. Record in the report, from the task's own records: the session's
     launch line, the builder's commit on the task's branch and the refused write to
     `README.md`, a Lem line that reached the Codex lead with no typing, and that the correction
     queue holds none of Lem's lines.
   - The corrections are read in one live Codex lead, with the machine's `collect = true` and the
     plugin's UserPromptSubmit hook trusted (its doctor row of task 5): first type one correction
     in its terminal and find it in the queue, then let a Lem line reach the same session and
     find no new entry. An empty queue with no typed correction before it proves nothing.
   - In the standard-track task, while a question page of the Codex lead is open, type the
     answer in its terminal, and record that the lead took it and the page closed (task 3,
     `run-in-background`). Answer one question of the Codex lead Yes in the Inbox, and record the
     wake, the task's next state and the closed question (task 4, criterion 10).
   - Run one fast-track task in a Claude Code project with no Codex seat to its pull request, and
     compare its launch line and its builder's start with `main`'s.
   - Each defect the trial finds goes back to the task that owns its file, as a new builder.
     `skills/lem/harness/codex.md` gets the trial's date and versions.

7. **The pages say that Codex can drive a task.** Criteria 14, 15.
   - `docs/install.md`: the Codex install (the plugin, its hooks' trust, the `lem` rule, the
     mailbox recipe), as the doctor rows give it.
   - `docs/settings.md`: the seats, each job, with an example of a Claude seat and a Codex seat,
     and that a team file with a new key needs this release on each Mac of the team.
   - `docs/settings.md` also says today that `seats.planner` and `seats.session` take only
     `claude`, and that the fallback stands in only for the reviewer, the planner or the merge
     agent (its seats part and its table rows): both are false after task 1.
   - `docs/backlog/a-codex-planner-in-the-plan-talk.md`: its step 1 is done by task 1 and its text
     names `ROLES` of `seating.py`, which is gone; the item is removed or narrowed to what is left.
   - `README.md` and `landing/`: one line each that names Codex beside Claude Code.
   - `docs/rulings/rulings.md`: the bullet "Claude Code and agterm first, and Codex for reviews"
     takes his ruling of 2026-12-10 in its place, and its ledger row in `tests/ledger/rows.tsv`
     follows.
   - `AGENTS.md`: the release steps name the version in `.codex-plugin/plugin.json` too, and the
     layout list names `.codex-plugin/` and `hooks/codex.json`.
   - Each changed page is looked at on the built site at 375, 390 and 430, a tablet's width and a
     desktop's.

## Plan talk

Who argued the plan, 2026-12-10, 22:11 to about 23:05 UTC:

- the reviewer: Codex, `gpt-6.2-sol` at `high` as its pane's status line showed ("GPT 6.2 Sol
  high"), the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; the one reviewer that sat;
- the defender: Claude Code, Opus 5.5 at `high` as its pane's status line showed.
- Two families: not the same family.

The turns are in the task directory's `talk-turns.md`: 7 turns, the reviewer's list of 13
questions in its first turn, and no question after it.

The list, as the reviewer numbered it, and how each ended:

1. **The fast-track worker must move the task.** Open, a design choice on decision 3, which
   question 8 names too. The repair (3f79d2655) runs each `lem` command of a Codex worker through
   the developer's `lem` rule, outside its sandbox. Reviewer: `holds, layer over D3`: `lem fence
   -- COMMAND` then runs a worker's test outside the write profile, and the reach of a Claude
   builder's `Bash(lem *)` does not establish criterion 5 for a Codex worker
   (`src/lem/app/landing/fence_run.py`). The defender had no refutation. Positions: keep
   decision 3 (every `lem` command, the fence's command too, outside the sandbox), against the
   fence running a Codex worker's command inside that worker's write profile. `stages/plan.md`,
   step 5, takes it.
2. **The Codex planner must receive the first message of the plan talk.** Settled, at the cause:
   one function builds every interactive Codex line with `--no-daemon` (b92a4945c); cite
   `is_codex_daemon` of the installed `mailbox-chat.py`. Settled by the two, not checked by the
   review.
3. **A wait can stop the answer that ends it.** Settled, at the cause: a Codex lead runs a
   waiting command as a background process of its shell tool and looks at it within its turn, so
   a typed answer joins the turn (be28f3330, 82787df49); cite `codex features list` on codex-cli
   0.176.0 (`unified_exec`, `steer`), not run: task 6 checks it. Settled by the two, not checked
   by the review.
4. **The brief alone gives too much write access.** Open, a design choice on decision 7, held
   twice. The repair (5eec5886c) makes the task's directory, taken from the record, the one write
   root outside the worktree and its git folders. Reviewer: `holds, at the cause`: that grant
   covers `task.json`, which `skills/lem/prompts/session.md`, "The task directory", reserves for
   Lem and `src/lem/store/tasks.py:update` writes under its lock and revision. Defender's
   refutation: a Claude builder writes that directory today with no sandbox
   (`skills/lem/stages/build.md`, 33-36; `skills/lem/harness/claude-code.md`, "spawn-builder"),
   and criterion 5 names files of the checkout and other worktrees. Reviewer: still holds.
   Positions: the task directory whole, against only the report and page paths of the job, which
   Lem takes from its record, never `task.json`. `stages/plan.md`, step 5, takes it.
5. **The criteria read still selects Claude in the caller.** Open, a design choice. The repair
   (1c537f719): the read runs on the session's own family, a persona with no seat of it on the
   session's seat, and `cast/person.py:named` checks `claude`. Reviewer: `holds, at the cause`:
   `lem seat show SLUG session` reads the current settings (`seats.effective`), so a live Codex
   lead after the owner's change of the session seat to Claude picks Claude. No refutation.
   Positions: the session's seat as `lem seat show` prints it, against the session's family from
   the task's newest session line, its new `agent` key.
6. **A Claude seat can show one model and start another.** Open, a design choice. The repair
   (84178d432): the seat's `source` decides the start, and `builder_definition.selection` gives
   the display and the launch. Reviewer: `holds, at the cause`: the chart of "How it works" still
   sends a Claude pair to the Agent tool, and `selection` at b10d167b0 refuses a project agent
   file with a `tools` field, which the Agent tool takes today. No refutation. Positions: the
   source rule with `selection` for the display, against a display of a default seat that reads
   only `model` and `effort` and refuses nothing, with the chart drawn by the source rule.
7. **The investigator needs the worktree for a fix.** Settled, at the cause: `investigator` is a
   worker role in the task's worktree, `scout` reads in the main checkout (3b9489e64); cite
   `skills/lem/stages/investigate.md`, steps 1 and 2. Settled by the two, not checked by the
   review.
8. **The worker cannot enter the machine's test gate with the stated profile.** Open, a design
   choice on decision 3, the same decision as question 1 (3f79d2655: the fence through the `lem`
   rule, the worker keeps `LEM_TASK`). The reviewer closed it as a design choice with question 1.
9. **The Inbox address must reach the actual send.** Settled: the unit case reads the caller of
   `InboxCalls.send`, and task 6 proves the reply's wake (08c9b0751, 82787df49); cite
   `src/lem/adapters/plannotator_inbox.py:CALLER`. Settled by the two, not checked by the review.
10. **The new worker failure must go through the full record path.** Open, a design choice. The
    repair (edfc38873): `lem seat failed` takes the worker roles, and their stand-ins go into
    `worker_stand_ins` beside `stand_ins`. Reviewer: `holds, layer over` the two-release
    decision of task 1: `seats.standing`, `seats_again.with_again` and the board's
    `happenings.by_seat` read `stand_ins` alone, so a worker's fallback has no effect on its next
    start. No refutation. Positions: the new list as written, against the new list read by every
    reader of `stand_ins`.
11. **The doctor rule depends on the role and its available fallback.** Open, a design choice.
    The repair (53773e770): rows by the path that starts each seat, required by
    `seats.standing_in`. Reviewer: `holds, at the cause`: `standing_in` checks the fallback's
    agent against the role, not that its program is on the machine. No refutation. Positions:
    required by `standing_in` alone, against required unless the stand-in's own program answers.
12. **An empty correction queue can pass the proposed trial.** Settled: the trial types a
    correction first in a lead with `collect = true` and the hook trusted, then reads that a Lem
    line adds none (f5a8c1a4b). Settled by the two, not checked by the review.
13. **The trial's shell can restore Claude to its PATH.** Settled: `command -v` inside each task
    pane, companion and worker (9b9cb4f6e). Settled by the two, not checked by the review.

Mechanisms the repairs added, each with the decision it sits on and the reviewer's word:

- each `lem` command of a Codex worker through the developer's `lem` rule (questions 1 and 8):
  a layer over decision 3, whose cite, the reach of `Bash(lem *)` of a Claude builder, the
  reviewer did not accept for criterion 5; a design choice.
- `worker_stand_ins`, a new key of the task's record (question 10): a layer over the two-release
  rule of `AGENTS.md` and criterion 11; a design choice, for the readers it left out.
- the extra write root of a worker (question 4): it changed decision 7, at the cause; a design
  choice.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by task: task 1 (questions 6, 10), task 2 (questions 1, 4, 7, 8),
task 3 (questions 2, 3, 5, 6), task 4 (question 9), task 5 (questions 11, 12), task 6
(questions 3, 9, 12, 13), decision 7 (question 4). Each design choice above went to the ladder
of `stages/plan.md`, step 5, and its pick is written into the plan (`lem decisions list` holds
each):

- questions 1 and 8: the dialectic took D, decision 9: `lem fence` and `lem serial` run a Codex
  worker's command inside its write profile, with the network on for that command (task 2,
  decision 3). The gate held it, the defender picked B (no network), the personas `developer`
  and `newcomer` both chose D (leaning), and the antithesis found no break. A pick of the
  dialectic: the pull request is not green for it.
- question 4: the gate (checkable) kept decision 7, decision 4: the whole task directory, since
  workers also write `media/` there.
- question 5: the gate (checkable) took B, decision 5: the family of the session's newest line.
- question 6: the gate (checkable) took B, decision 6: the display reads only `model` and
  `effort`, and the chart follows the source rule.
- question 10: the gate (checkable) took B, decision 7: every reader of `stand_ins` reads
  `worker_stand_ins` too.
- question 11: the gate (checkable) took B, decision 8: a row is required unless a stand-in can
  start on this machine.

## Decisions

1. **The builders write the tests.** The installed Lem 0.4.27 has no tester stage; each builder
   writes its tests by the tester's rules. Undo: a later release's tester rewrites none of them.
2. **No check after a Codex builder that only its branch moved.** The profile gives the common
   `refs` folder, so a builder could move another branch; a Claude builder today has no sandbox
   at all and the same reach. The lessons ask a new mechanism to name the act it prevents; a
   builder that moves another task's branch against its brief is not an act Lem does. Undo: a
   snapshot of `refs/heads` before and after each Codex worker in `lem seat run`.
3. **One Codex rule for all of `lem`**, the reach of `Bash(lem *)` of a Claude lead today, except
   the command that `lem fence` and `lem serial` run for a Codex worker, which goes back into the
   worker's write profile with the network on (the plan talk's questions 1 and 8, settled by the
   dialectic). Undo: a rule for each command, or the fence's command outside the sandbox again.
4. **A Claude Code row of `lem doctor` is required only where a seat names Claude.** Undo: the rows
   are required again.
5. **A settings file that names a new key is refused by Lem 0.4.27**, with its "unknown field"
   reason, and the docs say to update each Mac of a team first. Criterion 12 covers a file with
   no new key. Undo: new keys only in `.lem/settings.local.toml`.
6. **`lem init` keeps writing today's Codex reviewer and Codex expert on `--codex yes`**, and
   writes no Codex seat for the session, the planner or a worker and no new key. Criterion 12's
   example changed by record to say so (change 11, from decision 10): its rule, "no new seat key
   by itself", stays. The ladder settled it at the dialectic (the gate held it, the newcomer and
   the teammate had no pick between B and C and leaned against A, and the antithesis found no
   break), so the pull request is not green for it. Undo: `lem init` writes no Codex seat, and
   criterion 12 goes back to its approved words.
7. **A worker's one write root outside the worktree and its git folders is its task's directory**,
   which Lem takes from the task's record; a brief's text grants nothing. The task directory is
   Lem's state, which git ignores; the explainer page of the landing and the report are written
   there, and so do the pictures of `media/` (`skills/lem/prompts/small.md`,
   `skills/lem/prompts/writing.md`), which a list of paths would refuse; the gate kept this
   decision on the plan talk's question 4. Undo: `lem seat run` writes those files from the reply.

## Not verified

- A long `lem seat run` holds the Codex lead's turn until it ends; the trial shows whether a
  standard-track task's lead still answers Lem's lines in time, and nothing measures it before.
- A Codex worker has no network, so it cannot run `uv sync` or `npm ci`: Lem's `checks.setup`
  ran them when the worktree was made. A project whose tests need the network in the worker is
  not tried.
- A Codex lead on the Mac mini, or with a planner seat of another lab in the plan talk, is not
  tried.
