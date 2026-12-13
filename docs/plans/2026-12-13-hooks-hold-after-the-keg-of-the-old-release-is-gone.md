# Hooks hold after the keg of the old release is gone

careful: yes, because it reaches three topics in the owner's words: "A builder or a lead works outside its brief: it edits the main checkout, another task's worktree or a branch it does not own, or it pushes" (task 1: today a session whose plugin folder an upgrade removed runs no reach guard, and `lem` lets its work go on), "Lem as a plugin does not load in a developer's Claude Code, or brings a hook or a command he did not install" (tasks 1 and 2: a session with no hooks, and the record the plugin module writes into Lem's home), and "A criterion's test is taken as its proof when it is not" (task 3: two tests of #384 pass whatever `refusal` does).

## Acceptance criteria

Size: full, because it adds a refusal before every `lem` command of a task's session, changes what the plugin module writes into Lem's home, and replaces two tests that hold the version rule of #384.

1. After an update deletes the folder that an open task session loaded its plugin from, every `lem` command that session runs for its task's work stops with `plugin-gone`, names the deleted folder, says that the task's work is kept, and lists the steps that the session's agent then takes by itself, with no wait for the owner: it moves the task to a fresh session of the same phase of the task, then closes the old one.
   1. Task A's session was opened by Lem 0.4.32 with its plugin in `/opt/homebrew/Cellar/lem/0.4.32/libexec/lib/python3.14/site-packages/lem/data`.
   2. The owner runs `brew upgrade pySilver/tap/lem`, and that folder is gone, so no hook of session A runs any more, the guard that keeps an agent out of the main checkout too.
   3. Session A runs `lem task move A building --line "..."`.
   4. It stops with `plugin-gone`: its reason says that an update removed that folder and that the task's work is kept, and its steps end with `lem session next A --same`, then the close of the old session that this step prints.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_host_versions.py::test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes` in `tests/hooks/test_host_versions.py`
2. In the old session, only the commands that show the task, report on Lem, remove Lem, switch which Lem this Mac runs, or hand the task to a fresh session still work (`help`, `version`, `doctor`, `uninstall`, `use`, `task show A`, `session handoff A`, `session next A`, `probe remove A`), and `session close A` works only when it closes that old session itself; any other close stops with `plugin-gone`, so the old session can never close the fresh one.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_host_versions.py::test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes` in `tests/hooks/test_host_versions.py`
3. A Codex task session whose hook program an update removed stops the same way as a Claude Code one, and names the missing file: session B was opened with its hook program at `/opt/homebrew/Cellar/lem/0.4.32/libexec/bin/lem-hook`, that file is gone after the upgrade, and the next `lem` command of the task's work in session B stops with `plugin-gone` and names that file.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_host_versions.py::test_a_codex_task_session_whose_lem_hook_is_gone_refuses_its_work` in `tests/hooks/test_host_versions.py`
4. No `lem` command stops with `plugin-gone` in a session that runs no task, whoever opened it, or in a task session whose plugin folder is still there: right after the same upgrade, `lem waiting` typed in a terminal that runs no task still answers.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_host_versions.py::test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes` in `tests/hooks/test_host_versions.py`
5. When a person reloads the plugin by hand and the new plugin is newer than the installed `lem` app, Lem records which plugin the session now runs, tells the session that the app is behind and gives the app's update command, and holds the task until the app catches up instead of failing it:
   1. Session A runs plugin 0.4.33 on app 0.4.33. Plugin 0.4.34 is installed, and the app is still 0.4.33.
   2. The plugin's own reload of 0.4.34 did not take, and the person types `/reload-plugins --force`; or the person typed `/reload-plugins` before the plugin tried any reload.
   3. Plugin 0.4.34 loads, and Lem records that session A now runs it.
   4. Session A runs a command that only plugin 0.4.34 knows: it ends with the line that the app is behind the plugin and the app's update command, and `lem task wait-app A` holds the task instead of refusing.
   - test: `node --test --test-name-pattern="^a reload the person types:" tests/unit/hooks/reloader.test.ts` in `tests/unit/hooks/reloader.test.ts`
6. A plugin reload that a person types by hand does not use up Lem's one automatic reload for a later release, and Lem writes its record of that reload only into Lem's home folder (`~/.config/lem`, unless `XDG_CONFIG_HOME` names another), never into a folder of the repository: after a typed reload of 0.4.34, Lem 0.4.35 still reloads the plugin once by itself, and a home folder with no `lem-state.json` file gets no record.
   - test: `node --test --test-name-pattern="^a reload the person types:" tests/unit/hooks/reloader.test.ts` in `tests/unit/hooks/reloader.test.ts`

## How it works

What `lem` does before it dispatches a command, in a task's session:

```mermaid
flowchart TD
  A["A lem command runs"] --> B{"Does the session hold a task?"}
  B -->|"no"| R["The command runs"]
  B -->|"yes"| C{"Is the plugin folder the session runs now there, and its lem-hook where Codex names one?"}
  C -->|"yes"| R
  C -->|"no"| D{"Is it a command of the hand-over?"}
  D -->|"yes"| R
  D -->|"no"| E["It refuses with plugin-gone, the folder that is gone and the steps of the hand-over"]
  E --> F["The session hands the task to a fresh session, whose hooks run"]
```

### Today and after

Today:

1. Task A's session was opened by Lem 0.4.32 on the keg's folder, and `brew upgrade` removes it.
2. Each hook runs `/bin/sh "$CLAUDE_PLUGIN_ROOT/hooks/run" ... || :`, finds no file, and allows the call.
3. A builder of task A edits a file of the main checkout, and nothing stops it.

After:

1. The same session, after the same upgrade.
2. The next `lem` command of the session or of its builder refuses with `plugin-gone`.
3. The session waits for its builders, commits, writes `handoff.md` and runs `lem session next A --same`.
4. The fresh session opens on Homebrew's `opt` link (`kernel.paths.lasting`), its hooks run, and the reach guard stops the edit again.

## Tasks

1. **The refusal of a session whose hooks are gone** (criteria 1 to 4; tests after, because the patch's code fixes where the cases call in). Take `src/lem/cli/plugin_gone.py` and the change of `src/lem/__main__.py` from `.claude/reviews/2026-12-13/after-384/repair-after-merge-review.patch`, and the docstring of `src/lem/hooks/reloads.py`. Check them against the code: `where.slug_of` reads `LEM_TASK`; `reloads.plugin_now` is the plugin folder the session runs now (`LEM_PLUGIN_ROOT`, or the `root` of a newer reload); a 0.4.32 session has `LEM_PLUGIN_ROOT` in its shell (the session-start hook of 0.4.32 writes it, `hooks/session.py`, `keep_root`). Take only an absolute plugin folder for the check, as the patch does for `LEM_HOOK_BIN`, so a relative value can never refuse. Each command named in the refusal's steps must exist with the options it names (`lem session next SLUG --same`, `lem session handoff SLUG --check`, `lem probe remove SLUG`, `lem session close SLUG --session ID`). Keep the import-linter layers: `lem.cli` may import `lem.hooks` and `lem.app.sessions`. The refusal's `why` says in plain words that an update of Lem removed the folder and that the task's work is kept (criterion 1); the patch's `WHY` names only the folder and the hooks.
2. **The plugin module writes its folder at each load** (criteria 5 and 6; tests after, because the module's shape decides where its cases call). Take the change of `hooks/mod/reloader.ts` and `hooks/mod/reload.ts` from the patch: `Reloader.checkIn` writes `root` over any record that is not this run's pending try, and a record of the status `loaded` where the session has none, only when Lem's home holds `lem-state.json`. Check that `triedOf` counts no try for `loaded`, that `readTry` reads a `loaded` record, and that the Python readers (`src/lem/hooks/reloads.py`: `root_of`, `untaken`) ignore any status but `pending` for the line and read `root` of every record.
3. **The tests** (the tester; criteria 1 to 6). Take the cases of the patch: `tests/hooks/test_host_versions.py` (the case renamed to `test_each_command_answers_whatever_the_two_versions_until_the_plugin_folder_goes`, its HANDING and WORK rows and `assert_cut_off`, and `test_a_codex_task_session_whose_lem_hook_is_gone_refuses_its_work`), the removal of `test_no_lem_command_refuses_with_version_on_a_build_of_main_or_another_app` from `tests/unit/cli/test_version_guard_on_main.py` with its docstring, and the case `a reload the person types:` of `tests/unit/hooks/reloader.test.ts` (named so, without the patch's prefix `criterion 9,`). Break each rule in a throwaway copy and show that its case fails: `refusal` that always returns None, `refusal` that refuses a standing folder, a hand-over command that refuses, and `checkIn` that writes `root` only over a pending record. Bring the lines of `docs/plans/2026-12-13-live-sessions-take-a-new-release-without-a-stop.md` (its "The first release of this change", item 3, and its list of replaced cases) in line, as the patch does.
4. **The document** (the writer). `docs/update.md`, "A task session during an update": a task session that Lem 0.4.32 or older opened uses the folder of that release, which the update removes; its `lem` commands then stop with `plugin-gone`, but the commands of the hand-over, and the session gives its task to a new session of the same phase. The patch's paragraph is a draft in ASD-STE100; check the page at the phone widths, a tablet's and a desktop's.

## Decisions of the plan

- The refusal keys on the folder the hooks need, not on the version: what breaks the guard is the missing `hooks/run` or `lem-hook`, and a version stop is gone by the owner's word of 2026-12-13. Rests on the hooks of `hooks/hooks.json`, each `/bin/sh "$CLAUDE_PLUGIN_ROOT/hooks/run" ... || :`.
- It refuses only in a task's session (`LEM_TASK`): only there a builder works under the reach guard, and only there a hand-over exists. The owner's own session goes on.
- The steps of the hand-over are in the refusal's `fix`, whole: the stage files of the old session went with its keg. Rests on decision 43 of task live-sessions-take-a-new-release-without-a-stop, the maintaining session's A1 in the owner's name ("Worst case - Lem will fix the blocked work").
- A builder that meets the refusal ends its work and says so; only the session hands over, as with the old `version` refusal.
- The window between the upgrade and the next `lem` command stays unguarded: a builder that edits files in it meets no hook. A watch of the board's server for a session whose plugin folder is gone would close it, and is not built here: it adds a duty to the server for a case only sessions of 0.4.32 meet once (criterion 6 of #384 puts later sessions on Homebrew's `opt` link), and a builder runs a `lem` command (its test runs under `lem fence`, its state lines) within minutes. The persona developer named this gap in the first read; the session that makes the next release can tell the owner to upgrade while no builder works, as the merge review of #384 offers; this task writes no release text.

## What this plan will not verify

- A real `brew upgrade` under a live 0.4.32 session: only the release that ships this shows it, on the owner's Mac. The cases remove a folder that stands for the keg.
- A live `/reload-plugins` typed by a person: the module's cases hold the record it writes; the reload itself is Claude Code's.
