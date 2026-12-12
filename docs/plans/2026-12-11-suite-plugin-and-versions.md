# The plugin and its versions have their tests

careful: yes, because the tests hold topic 12 ("Lem as a plugin does not load in a developer's Claude Code, or brings a hook or a command he did not install") and the ruling that a version mismatch stops Lem with one line that names the half behind, and a new test that cannot fail lowers the bar of topic 1 ("A pull request says green when it should not").

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 10 (C159 to C169, with the input X105) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `hooks.json` registers each selector of the app once, on its event, and that test goes red when one selector is registered twice.
   - no test: the change of this criterion is the tests themselves, of rules that hold on the base, so no test of them can fail before it; the landing's levels run them. The doubled selector is the new assert of `tests/hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags`, red when the tester registered the `session-start` group twice in `hooks/hooks.json` and when it added a selector to `lem.hooks.main.SELECTORS` alone; each other row's case went red on its own one-line break of the code (27 breaks, B01 to B27, in the tester's report `.lem/state/tasks/suite-plugin-and-versions/reports/tests-first.md`), and C166 stays held by the kept `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` and `::test_the_package_and_the_running_release_are_the_plugins_version`. The task changes no code of the app.

## How it works

Area 10 of the merged list has eleven rows, C159 to C169, and the input X105. The feature branch
at 2d15a22fd holds one row whole (C166) and four in part (C159, C160, C161, C162). The other rows and the input get a new test,
or a new assert in a test that is there. The read of 2026-12-11 is the lead's map, in the task
directory (`map.md`): one break run (a doubled `session-start` group in `hooks/hooks.json`, red),
the others read from the code.

| Row | The rule | Held by |
| --- | --- | --- |
| C159 | `hooks.json` registers each app selector once, on its event, with the one command form and its time limit | kept for a doubled or a changed entry: `tests/hooks/test_manifest.py::test_the_manifest_registers_each_selector_on_its_event_matcher_and_flags` (a guard of `docs/rulings/history.md`), red on a doubled `session-start` group (run). Its expected list is typed in the test, so a selector added to `lem.hooks.main.SELECTORS` and not to `hooks.json` stays green; new assert, task 1 |
| C160 | each skill and agent carries Lem's name and a valid head; the root holds no command, server or style part | partial: `tests/unit/guides/test_rulings_held.py::test_opinionated_no_shipped_skill_is_out_of_scope_and_the_set_is_the_ten` reads the folder names only; new, task 1 |
| C161 | a local opt-out wins; another checkout's install never counts | kept for another checkout's install and a local turn-on: `tests/contract/test_harness.py::test_the_plugin_folder_is_given_only_where_the_project_loads_no_installed_plugin`. No assert has the local file turn the plugin off over an enabled install; new assert, task 1 |
| C162 | a task's session adds the packaged plugin only when no enabled install loads it | partial: the adapter is kept (`tests/contract/test_harness.py::test_the_plugin_folder_is_given_only_where_the_project_loads_no_installed_plugin`, `::test_the_launch_line_has_no_plugin_dir_where_the_project_loads_the_installed_plugin`); nothing checks that the open (`app/sessions/opening.py`, `line_for`) gives the app's own folder; new, task 1 |
| C163 | with a version mismatch, each hook does nothing but the one `session-start` line | none; new, task 2 |
| C164 | the line names the half that is behind: an older plugin, an older app, a damaged manifest | none; new, task 2 |
| C165 | a mismatch refuses a normal command with the code `version`; the repair and hand-over commands answer | none; new, task 2 |
| C166 | `plugin.json`, `marketplace.json` and the tag agree | kept: `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https`, `::test_the_package_and_the_running_release_are_the_plugins_version` |
| C167 | the built archives hold the plugin's data files and the hook script | none; new, task 3 |
| C168 | a real Claude Code loads the candidate's plugin, lists its skills and builder, and its hooks fire | none; new, task 4 |
| X105 | one prompt's transcript holds the keys Lem reads | none; new assert of C168, task 4 |
| C169 | in a repository without Lem, `session-start` only exports `LEM_PLUGIN_ROOT`, and nothing starts | none; new, task 1 |

The rule of C163 and C164, as a hook runs it (`lem.hooks.main.run`, `lem.hooks.versions.behind`):

```mermaid
flowchart TD
  A["A hook of Lem's plugin runs"] --> B{"The plugin's and the app's manifests: the same bytes or the same version?"}
  B -->|"yes"| R["The hook does its work"]
  B -->|"no"| C{"Is this hook session-start?"}
  C -->|"no"| S["The hook says nothing and does nothing"]
  C -->|"yes"| D{"Does each manifest read?"}
  D -->|"no"| E["One line: Lem cannot tell, and the fix installs that half again"]
  D -->|"yes"| F{"Which version is lower?"}
  F -->|"the plugin's"| G["One line: the plugin is behind, with the plugin's update"]
  F -->|"the app's"| H["One line: the app is behind, with the app's update"]
```

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in their time on main plus 1 to 2 minutes. This part adds about 9 functions
(unmeasured estimate). Tasks 1 and 2 are in-process cases in `tmp_path` (with one run of the
real `hooks/run` for C169, as the kept hook cases do), with no Claude Code, `gh`, agterm or
network. Task 3 builds the two archives with `uv build`, in the `release` level only, which
no landing runs. Task 4 runs one real Claude Code against a model on loopback: a journey, so a
landing runs it only when its file changes, and the full run each night. No case asserts a time.
The tester reports the time of each file it adds.

## Tasks

Each task is tests only. The tester writes them all in its run 1 ("tests first": the task is its
tests). A builder starts for a task only when one of its tests is red on the branch, which is a
defect of the code (decision 1). Each new case comes with its break in the tester's report: the
one-line change of the code that holds the rule, run once, the case red on it, and the code put
back. The candidate commit 0a1226d1d (the local tag `archive/portable-lem`; the read of it in
`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-and-building.md` of the main
checkout, and the lead's map) may be taken case by case where this list says so, each case
checked by its break as any other. No Codex case, and none of its hunks of `pyproject.toml`,
`src/lem/hooks/main.py` or `tests/unit/core/test_release_level.py`, is taken (decision 2).

1. **The plugin's parts and where they load.** Serves criterion 1, rows C159, C160, C161, C162
   and C169. Tests first. Files: `tests/hooks/test_manifest.py`, a new
   `tests/unit/guides/test_plugin_shape.py`, a new `tests/hooks/test_session_start.py`,
   `tests/contract/test_harness.py`, and a unit case for C162 beside the session tests of
   `tests/unit/sessions/`.
   - C159: the guard test keeps its name and its typed list, and takes one more assert: the set
     of selectors its entries name equals the names of `lem.hooks.main.SELECTORS`, and each
     name is there once. The selector is the word right after `hooks/run"` in each command, as
     `tests/hooks/claude_code.py:manifest_lines` reads it (the last word is `:`, from
     `2>/dev/null || :`), and the words are kept as a list, not a dict, so that a doubled entry
     counts twice: the sorted list equals the sorted names. Red when `hooks.json` registers
     one selector twice (as today), and when a selector of `SELECTORS` has no entry in
     `hooks.json`.
   - C160: take `test_the_skill_and_agent_names_are_local_to_lem` of 0a1226d1d into the new unit
     file: each `skills/*/SKILL.md` and `agents/*.md` has a head that reads, whose `name` is its
     folder's or file's name and is `lem` or starts with `lem-`, and a `description` that is a
     text. Beside it, the plugin's root has no `commands` or `output-styles` folder and no
     `.mcp.json` or `.lsp.json` file, and `.claude-plugin/plugin.json` names no `commands`,
     `mcpServers`, `outputStyles` or `lspServers` (the parts Claude Code loads from a plugin
     beside skills, agents and hooks). Red when a skill's head names it `review`, when a
     `commands/` folder is added, and when `plugin.json` gains `mcpServers`.
   - C161: the kept case keeps its name and takes one more assert: with a user install
     (`{"scope": "user"}`, which gives None with no settings) and the checkout's
     `settings.local.json` turning `lem@lem` off, `plugin_folder(root)` is `root`; and with
     `settings.local.json` off over `settings.json` on, it is `root` too. Red when
     `claude_plugin.selected` or `turned_on` skips a false word of `settings.local.json`, or
     reads `settings.json` before it.
   - C162: `opening.line_for` with the fake harness of `tests/fakes/harness.py`: the launch it
     records names `paths.root()`, the app's own folder, as the folder for `--plugin-dir`. Red
     when `line_for` gives the checkout or None in its place. The choice between that folder and
     an installed plugin stays held by the kept contract cases.
   - C169: take `test_outside_a_lem_repo_the_start_only_exports_the_loaded_root` of 0a1226d1d,
     with two changes from the map: `LEM_TASK` is empty, so the case runs a normal session in a
     repository without Lem and not the path of a task with no state folder; and it runs
     `session-start` only, since `serve` starts a detached child that can write after the
     assert. Asserted: exit 0, no output, the `CLAUDE_ENV_FILE` holds the one line `export
     LEM_PLUGIN_ROOT='ROOT'`, the repository has no new file, and the stand-in `lem` was never
     called. Red when `session.answer` records the session or starts the stand-in in a
     repository without Lem, and when `keep_root` writes nothing.
     The serve half of "nothing starts" is in-process, with no detached child and so no race:
     `serve.answer` on a SessionStart event of the same repository without Lem (`raw.event`
     stood in, `LEM_SERVE` not set), with `serve.start` stood in by a recorder. Asserted: it
     returns "" and the recorder was never called. Red when `serve.answer` starts on the
     event's checkout although `wanted` gave None (the kept cases call `wanted` alone, or
     `answer` only with the team file there).
2. **The two versions.** Serves criterion 1, rows C163, C164 and C165. Tests first. Files: a new
   `tests/hooks/test_versions.py` (C163, C164) and a new `tests/unit/cli/test_version_refusal.py`
   (C165). Each case writes the two manifests in `tmp_path` and stands in `versions.app_root`
   or `paths.root` for the app's folder.
   - C163: `main.run` in-process for each selector of `main.SELECTORS`, with the plugin's
     manifest at 0.4.1 and the app's at 0.4.2, and each selector's `answer` stood in by a
     recorder. Asserted: only `session-start`'s recorder was called, it got the line of the half
     behind as `behind`, and every other selector returned "". The same run with one version
     calls each recorder with `behind` None. Red when the check `selector != SAYS_BEHIND` goes:
     the old case (`test_on_two_versions_only_session_start_says_the_line` at 2b0b24b0c) stayed
     green on that break, because the real answers print nothing on a SessionStart event.
   - C163, the real `session-start`: `main.run("session-start", env)` in-process with no
     stand-in, the plugin at 0.4.1 and the app at 0.4.2, `LEM_TASK` naming a task whose folder
     is whole (`workspace` of `tests/hooks/claude_code.py`), a SessionStart event of that
     checkout (`raw.event` stood in), `CLAUDE_ENV_FILE` in `tmp_path` and `PATH` at
     `/usr/bin:/bin`, so that no other `lem` is named. Asserted: the output is one JSON object
     whose `systemMessage` is the line of the half behind and which has no
     `hookSpecificOutput`, and the task's `sessions.jsonl` does not exist. The same run with
     one version writes one line into `sessions.jsonl`, so the case can tell the two. Red when
     `session.answer` calls `recorded` while `behind` is set, and when it drops the line from
     `systemMessage`.
   - C164: a table of `versions.behind(plugin, app)`, one row each, with ids, and each row
     asserts the whole line, written out in the test with the case's paths (no constant of
     `versions` in the expected text), as the old case at 2b0b24b0c did. Plugin 0.4.1 and app
     0.4.2: "lem: Lem's plugin 0.4.1 (PLUGIN) is behind Lem's app 0.4.2; the owner runs
     `claude plugin update lem@lem` and starts the session again". Plugin 0.4.2 and app 0.4.1:
     "lem: Lem's app 0.4.1 (APP) is behind Lem's plugin 0.4.2; the owner runs `brew upgrade
     pySilver/tap/lem` and starts the session again". A plugin manifest of `{`: the line starts
     "lem: Lem cannot tell", names "the plugin's manifest" and holds "the owner installs Lem's
     plugin again"; the same for the app's, with "the app's manifest" and "the owner installs
     Lem again". Two manifests of 0.4.2: None. Red when `damaged` is skipped (the candidate's
     assert of the manifest's path stays green then, D1), when `ordered` gives the line of one
     half for both (D2), and when the words "plugin" and "app" swap in a line of `ordered`
     while its command stays.
   - C165: `lem.__main__.refusal(argv, environ)` with `LEM_PLUGIN_ROOT` at a plugin of 0.4.1 and
     the app at 0.4.2, `AGTERM_SESSION_ID` set to the case's pane. Refused with the code
     `version`: `land checks SLUG`, `--repo PATH land checks SLUG`, `task move SLUG building`,
     `session next SLUG` with no `--update`, and `session close SLUG --session OTHER`, another
     pane's close. Answer (None): `session next SLUG --update`, `session close
     SLUG --session PANE`, the caller's own close, `session handoff`, `task show SLUG`, each
     word of `UNCHECKED`, and `--repo PATH task show SLUG`. With one version, `land checks SLUG`
     answers. Take the Claude half of
     `test_each_repair_and_handoff_command_answers_with_a_version_mismatch` of 0a1226d1d, on
     this branch's `versions.behind(plugin, app)` and with real commands in place of
     `waiting`. Red when `session next` answers with no `--update`, when another pane's close
     answers, and when `refusal` lets a normal command through.
   - C165, the command itself: `lem.__main__.main` in-process, with `sys.argv` at `lem land
     checks SLUG`, the same two manifests, `LEM_TASK` not set, and `lazy.main` stood in by a
     recorder. Asserted: it exits 1 (`SystemExit`), its standard output is one envelope with
     `ok` false and the refusal's code `version`, and the recorder was never called. The same
     run with one version reaches the recorder. Red when `main` no longer calls `refusal`, or
     dispatches before it (the old case at 2b0b24b0c checked the exit and the envelope of a
     run of `lem`).
3. **The archives.** Serves criterion 1, row C167. Tests first. File: a new
   `tests/release/test_package.py`.
   - Take `test_both_archives_contain_the_plugin_files` of 0a1226d1d with the Claude entries
     only: drop `.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json`,
     `hooks/codex.json` and `.claude-plugin/marketplace.json`. It builds the sdist and the wheel
     into `tmp_path` and finds in each the plugin's manifest, `hooks/hooks.json`, `hooks/run`,
     each `SKILL.md` and each agent, under the wheel's `lem/data/`. Red when a part leaves
     `only-include` or `force-include` of `pyproject.toml`.
   - The hook's command: the wheel's `*.dist-info/entry_points.txt`, read with
     `configparser`, has under `console_scripts` the two commands of the install, `lem =
     lem.__main__:main` and `lem-hook = lem.hooks.main:main`. `hooks/run` finds an installed
     app only by its `lem-hook`, and the journey gives its own through `LEM_HOOK_BIN`, so no
     other case sees that command go. Red when `lem-hook` leaves `[project.scripts]` of
     `pyproject.toml`. Its run needs `uv`, which the
     release level runs under; a machine with no `uv` fails with the install line, never a skip.
4. **The real load.** Serves criterion 1, row C168 and the input X105. Tests first. File: a new
   `tests/journeys/test_plugin_load.py`.
   - Take `test_the_native_plugin_loads_its_skills_agents_and_one_prompt` of 0a1226d1d: one
     prompt to a real Claude Code with `--plugin-dir` at the checkout, in a home of the test,
     against a model on loopback, its hooks run through a script that keeps each event.
     Asserted: each skill as `lem:NAME` and each agent as `lem:NAME` in the init event, and the
     `serve`, `session-start` and `corrections` events of one session: the hook script keeps
     each selector's event in a file of its own, and the `serve` file is there with the same
     `session_id`, so that a Claude Code that runs one of the two matching SessionStart groups
     only goes red.
   - D3: find the program and start it as the old `tests/journeys/test_plugin_validate.py` at
     2b0b24b0c did (`claude_program`: the native `~/.local/bin/claude` of the account's home
     first, then `claude` on the `PATH`; `started_version`: `claude --version` under the test's
     home before the case). A missing program, or one that cannot start, fails with
     `pytest.fail` and the install line as a fault of the machine (AGENTS.md, "A release"), never
     a skip and never a bare assert.
   - X105: run Lem's own readers on the real transcript, in place of the candidate's asserts of
     keys Lem does not read (`sessionId`), each reader on the real transcript:
     - the first prompt of the transcript is the case's prompt by
       `lem.adapters.claude_transcript`;
     - the end of the turn: `claude_turns.turn_of` on the transcript's entries, newest first,
       gives `ended` with a moment that reads, which needs the assistant record's
       `message.stop_reason` (`claude_turns.assistant_turn`) and its `timestamp`;
     - counted once: the model on loopback replies with two text blocks in one message, so
       that Claude Code writes two assistant records with one `message.id` and one `usage`
       (`claude_tokens`' docstring, read on 2.1.327), and `claude_tokens.tokens_of` gives the
       fixture's usage once. A renamed `message.id` then falls back to each record's `uuid`
       and counts the reply twice.
     Red when Claude Code renames a key one of the three readers needs (`stop_reason` and
     `message.id` among them), and when the plugin's hooks do not fire.

## Decisions of the plan

1. A task of this plan is tests only, so the tester writes it, and a builder starts only for a
   test that is red on the branch. Rests on `stages/build.md` (a builder writes code only) and
   on the ask, which changes no behavior; the same decision as the part before
   (`docs/plans/2026-12-11-suite-hooks-and-load-fence.md`, decision 1).
2. No Codex case. The rulings put Claude Code first, and the Codex half of the candidate tests
   code this branch does not have (`versions.CODEX_MANIFEST`, the `agent=` argument). Another
   task carries Codex.
3. C163 and C164 go in `tests/hooks`, beside the hook cases they hold, so one area stays in one
   folder (the part before, decision 2). C165 is a rule of the command line, so it goes in
   `tests/unit/cli`. C160 reads the repository's files and runs no hook, so it is a unit case.
4. C166 stays in the release level: at step 2 of a release the tag does not exist yet, so the
   agreement it checks is `ref == v{version}`.
5. C167 runs in the release level, not each night: it builds two archives, and its break is an
   edit of `pyproject.toml` that a release then catches before the tag.

## What it will not verify

- The pinned Claude Code of the shadow CI (2.1.339): the journey's flags `--tools ""` and
  `--setting-sources ""` were run on 2.1.345 only (the map).
- A real Claude Code in a landing of another task: the journey runs each night, and in a landing
  only when its file changes.
- The choice of an installed plugin over the packaged one inside Claude Code itself: C161 and
  C162 hold Lem's side, what Lem puts on the launch line.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.2 Sol at high effort (its pane's status line;
the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`), the one reviewer that sat, of
another family than the defender; and the defender, Claude Code, Opus 5.5 at high effort (its
pane's status line). Seven turns, nine questions, all settled; no design choice, no question
left open, no question raised after the list, no addition refused. Each repair is an assert of
a planned test and adds no mechanism to Lem, so no repair sits on a decision of the plan.

The list, as the reviewer gave it, and how each ended. Each is settled by the two, not checked
by the review.

1. C167: nothing proved that the wheel installs the `lem-hook` command, which `hooks/run` looks
   for (`pyproject.toml` `[project.scripts]`). Settled by a repair: task 3 reads the wheel's
   `entry_points.txt` for `lem` and `lem-hook` (2abe05d08).
2. C165: every case called `refusal` directly, so a `main` that no longer calls it stayed green,
   and the table had no `session next` without `--update`. Settled by a repair: task 2 runs
   `lem.__main__.main` in-process with `lazy.main` stood in, and refuses `session next SLUG`
   and `--repo PATH land checks SLUG` (174d951af).
3. C163: the recorder in place of `answer` hid a `session-start` that records the session or
   drops the line on two versions (`session.py:answer`). Settled by a repair: task 2 runs the
   real `session-start` on a whole task folder (0f611e620).
4. C159: the last word of each command is `:` (`2>/dev/null || :`), so the planned read failed
   on the intact manifest. Settled by a repair: the word after `hooks/run"`, as
   `manifest_lines` reads it, kept as a list (3a20aa163).
5. X105: the journey did not read `message.stop_reason`, and "counted once" passed with one
   block. Settled by a repair (ac587e05a: `claude_turns.turn_of` gives `ended`; the model on
   loopback replies with two blocks), which held once: the two-record premise is not asserted.
   Settled by the refutation: `claude_tokens.Tally.add_reply` keys on `message.id`, else on
   the record's `uuid`, so a reply of one record counts once with no id, and the case is red on
   each input where a lost id makes the count wrong; the reviewer added that
   `tests/contract/test_harness.py::test_each_reply_counts_once_with_its_subagents` keeps a
   two-record case.
6. C169: no case held that `serve.answer` starts nothing in a repository without Lem when it
   goes past `wanted`. Settled by a repair: task 1 calls `serve.answer` in-process with
   `serve.start` stood in (5ce6dcb02).
7. C168: the journey did not see the `serve` SessionStart group fire. Settled by a repair: it
   asserts the `serve` event file with the same `session_id` (35a710075).
8. C161: no kept assert had `settings.local.json` turn the plugin off over an enabled install.
   Settled by a repair: task 1 adds that assert to the kept contract case, and the table calls
   C161 partial (0fbf7fafd).
9. C164: asserts of the update commands alone stayed green when "plugin" and "app" swapped in a
   line. Settled by a repair: each row asserts the whole line, written out (61fb042ea).

What changed in the plan: task 1 takes C161 and the new asserts of C159, C169 (serve) and C161;
task 2 takes the real `session-start` case, the entry case and the whole lines; task 3 takes the
console scripts; task 4 takes the `serve` event, the end of the turn and a reply of two blocks.
