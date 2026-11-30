# The load fence on a task's test runs

careful: yes, because the plan adds a `PreToolUse` hook on Bash to the plugin, in reach of "Lem as a plugin ... brings a hook or a command he did not install", it reads `[checks]` of the settings ("Lem reads a project's settings wrong"), and it changes a ruling's bullet ("A change bends a ruling of the owner").

## Acceptance criteria

Size: full, because the change adds a Bash hook to the plugin, a key of the settings, a command that waits in the line of the load gate, and a change of that line's order.

1. A test run of a task's agent does not start while the load is at or above the number of `[load] start`, and the agent reads why and how to wait. A test run is a Bash command that starts with an entry of the list `[checks] tests` of the project's settings.
   1. The settings say `tests = [".venv/bin/python -I -B tests"]`, and `[load] start` is 40.
   2. The load is 118.
   3. A builder of the task export-notes runs `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_checks.py` in its worktree.
   4. The command does not start. The builder reads one line: the load is 118, above 40, and the same test can wait in the background as `lem fence -- .venv/bin/python -I -B tests --level unit tests/unit/landing/test_checks.py`.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_load_fence.py` in `tests/hooks/test_load_fence.py`, `tests/hooks/claude_code.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_load_fence.py` in `tests/unit/sessions/test_load_fence.py`
2. A test run in the background waits until the load is below the number, then runs, and gives the agent the test's own exit code.
   1. The builder starts the `lem fence` line of criterion 1 in the background at a load of 118.
   2. The load comes down to 31.
   3. The test starts, and it ends with 1 failed case.
   4. The builder gets exit code 1 and the test's output, the same as a run with no fence.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_fence_run.py` in `tests/unit/landing/test_fence_run.py`
3. A waiting test never blocks its agent, and the agent can stop the wait; a stopped wait leaves the line and holds no other run back. The builder edits `src/lem/model/landing/checks_line.py` and runs `ruff check` while its test waits, then stops the wait; a landing that waited behind it starts with no wait for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_fence_run.py` in `tests/unit/landing/test_fence_run.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_fence.py` in `tests/journeys/landing/test_fence.py`
4. While a test waits, it tells the load and the runs ahead of it again every 5 minutes, as a landing's wait does today: "the load is 96, above 40; 2 runs wait before this one".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_fence_line.py` in `tests/unit/landing/test_fence_line.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_fence_run.py` in `tests/unit/landing/test_fence_run.py`
5. A landing's checks that wait start before a builder's test that waits, whatever came first. The checks of task gift-note wait since 18:40, and a builder's test of task export-notes waits since 18:35; when the load goes below 40, the checks of gift-note start first.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_fence_line.py` in `tests/unit/landing/test_fence_line.py`
6. Below the number, or with `[load] start = 0`, a test run starts at once, as typed. At a load of 12 the builder's test of criterion 1 runs at once, and the builder reads no line about the load.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_load_fence.py` in `tests/hooks/test_load_fence.py`, `tests/hooks/claude_code.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_load_fence.py` in `tests/unit/sessions/test_load_fence.py`
7. A command that is no test run starts at once at any load. At a load of 118, `git status`, `ruff check src` and `.venv/bin/zensical build --clean` run at once.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_load_fence.py` in `tests/unit/sessions/test_load_fence.py`
8. The fence holds only the agents of a task's session. At a load of 118 the owner runs `.venv/bin/python -I -B tests --level unit` in his own session in the main checkout, and it runs at once.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_load_fence.py` in `tests/hooks/test_load_fence.py`, `tests/hooks/claude_code.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_load_fence.py` in `tests/unit/sessions/test_load_fence.py`
9. The fence reads the list `[checks] tests` from the main checkout's settings, never from the task's branch. A branch that removes the list in its own `.lem/settings.toml` still has its test runs fenced while it is not merged.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_load_fence.py` in `tests/hooks/test_load_fence.py`, `tests/hooks/claude_code.py`
10. With no list `[checks] tests`, the fence holds no command, and `lem doctor` says that the project names no test commands. `/lem init` proposes the list from the commands of `[checks] commands`: for `.venv/bin/python -I -B tests --level landing` it proposes `.venv/bin/python -I -B tests`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_project.py tests/unit/settings/test_load.py tests/unit/settings/test_init.py` in `tests/unit/settings/doctor/test_project.py`, `tests/unit/settings/test_load.py`, `tests/unit/settings/test_init.py`
11. The docs say what the fence holds and what it does not, and the rulings list holds the owner's ruling of 2026-11-30 in place of the session's choice of 2026-11-21 that did not take a load gate for a builder's tests. `docs/settings.md` has the row of `[checks] tests`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_docs.py tests/unit/guides/test_rulings.py` in `tests/unit/settings/test_docs.py`, `tests/unit/guides/test_rulings.py`

## How it works

The hook reads each Bash call of a task's agent before it starts. The command `lem fence` waits in
the machine's one line of the load gate, behind every landing that waits.

```mermaid
flowchart TD
  A["An agent runs a Bash command"] --> B{"Is the session a task's session?"}
  B -->|"no"| R["It runs at once"]
  B -->|"yes"| C{"Does a part of it start with an entry of the test list?"}
  C -->|"no"| R
  C -->|"yes"| D{"Is the load below the number?"}
  D -->|"yes"| R
  D -->|"no"| E["The call does not start, and the agent reads the load and the lem fence line"]
  E --> F["The agent starts lem fence in the background, or works on"]
  F --> G{"Is the run first in the line and the load below the number?"}
  G -->|"no, every 5 minutes"| H["It tells the load and the runs ahead"]
  H --> G
  G -->|"yes"| I["The test runs, and the agent gets its output and its exit code"]
```

The line today orders by "another task waits for it", then by the start of the wait. After this
change, a landing's run always goes before a test run, and the rest of the order stays.

1. The checks of gift-note wait since 18:40, and a test of export-notes waits since 18:35.
2. Today the order is by time, so export-notes is first.
3. After, gift-note is a landing, so it is first. The test of export-notes is second.

## Tasks

1. **The line puts a landing before a test run, and the gate tells a wait in two ways.** Serves
   criteria 4 and 5. `Entry` of `src/lem/model/landing/checks_line.py` takes a new key `test`
   (false by default, so the JSON of a landing's entry stays the form of `BEFORE`). `order` puts
   each entry with `test = false` before each entry with `test = true`, then keeps today's key.
   `why` gives a new reason, `landing`, when the first is a landing and the run is a test, with
   its words in `BEHIND_WHY` of `src/lem/model/landing/checks_said.py`. `Gate` of
   `src/lem/app/landing/checks_gate.py` takes the entry's kind and a teller: today's teller writes
   the journal, as now; a new one writes one line on standard error, in the words of criterion 4
   ("the load is 96, above 40; 2 runs wait before this one"), when the reason changes and every
   `SAY` seconds of the same. `LastStart`, `Look` and `checks_said.Wait` take the same key `test`
   (false by default and left out of the JSON), `checks_wanted.started` writes it from the entry,
   and a landing that waits the minute after a test run's start says "a minute after a test run
   of export-notes started", in the journal and on the board (`board/views/telling.py`,
   `checks_wait`), never "after the checks of export-notes started" (question 8 of the talk).
   Tests: unit cases of `order` and `why` (criterion 5's case), of the words of both starts, and
   of an entry and a last start of the old form read and written (the two-release rule). Files:
   `src/lem/model/landing/checks_line.py`, `src/lem/model/landing/checks_said.py`,
   `src/lem/app/landing/checks_gate.py`, `src/lem/app/landing/checks_wanted.py` where it builds a
   `Look` and writes the last start, `src/lem/board/views/telling.py`, `tests/unit/landing/`.
2. **`lem fence -- COMMAND` waits in the line, then runs the command and exits as it did.**
   Serves criteria 2, 3 and 4; after task 1. A new leaf `src/lem/cli/fence/command.py`, in the
   form of `src/lem/cli/serial/command.py`: the command's output is the output and its exit is
   the exit, with no envelope; a refusal before the wait prints its envelope with exit 1. A use
   case `src/lem/app/landing/fence_run.py` joins the line with `test = true` and the task of
   `LEM_TASK` (or `no task` outside a task's session), waits with the standard-error teller, and
   runs the command with `checks_group.exited` (one word is a line for the shell), which takes a
   keyword that starts it with `close_fds=False` for `lem fence` alone, so the command gets every
   descriptor its shell passed, such as the `/dev/fd/63` of a `<(...)` (the ladder's pick on
   question 5: with `Popen`'s default, `bash -n <(printf 'true\n')` exits 126 through a Python
   subprocess and 0 with `close_fds=False`, run on 2026-11-30); `lem serial` and the landing keep
   today's start. A unit or hooks case runs `lem fence -- bash -n <(printf 'true\n')` below the
   number with exit 0. It leaves the
   line however its wait ends. At its start it keeps the processes above it,
   `psutil.Process().parents()` (psutil is a dependency of the app already), and at each look,
   when one of them no longer runs (`is_running()` false, which also tells a new process that took
   the old id, or its status a zombie), it leaves and exits with the exit of a stop (question 3 of
   the talk: a check of the parent alone misses an outer shell that ends while an inner shell,
   the fence's parent, still waits for it). Register the noun where `lem serial` is
   registered (`src/lem/cli/nouns.py`). Tests: unit cases with the gate's `Gauges` (a load of 118
   then 31: the command runs once and its exit 1 comes back); a hooks or journey case with a real
   `sh -c 'sh -c "lem fence -- sleep 600"; true'` whose outer shell is killed while the fence
   waits, which leaves the line; a stopped wait that a landing's
   look no longer finds. Files: `src/lem/cli/fence/`, `src/lem/app/landing/fence_run.py`,
   `src/lem/cli/nouns.py`, tests beside the ones of `lem serial`.
3. **The plugin's hook holds a test run of a task's agent at a high load.** Serves criteria 1, 6,
   7, 8 and 9. A new selector `load-fence` in `src/lem/hooks/main.py` and its module
   `src/lem/hooks/load_fence.py`, on the standard library only. It reads the `PreToolUse` event's
   `tool_input.command`; finds the main checkout with `where.checkout_here` and reads
   `[checks] tests` with `tomllib` from the team's file that counts, never the worktree's file,
   by the rule of `src/lem/settings/base.py`, `team_text` (question 4 of the talk): the main
   checkout's working file while its `.git/HEAD` names the base, read from the files git keeps
   as `bases` reads them (origin's default branch, then the working file's `branch.base`); else
   the base's committed file by the whole rule of `team_text` (the ladder's pick on question 4):
   `committed`, the first candidate whose newest commit holds the file, then `followed`, the base
   that file names, by `git show refs/heads/BRANCH:.lem/settings.toml` with a timeout of 2
   seconds, at most two, which run only while the main checkout stands on another branch; and the
   working file before any commit of the base holds one (an onboarding), as there. It splits
   the command into its simple commands with a small scanner of its own that follows the quotes
   of the shell (`'...'`, `"..."`, a backslash) and cuts only at an unquoted `&&`, `||`, `;`,
   `&`, `|`, `(`, `)`, `$(`, a backquote and a new line, drops an unquoted `#` that starts a word
   with the rest of its line as bash does (the ladder's pick on question 2), keeping where each part starts in the
   line (question 2 of the talk: `shlex` with `punctuation_chars=True` drops a new line between
   two commands and gives a quoted `';'` the same token as a cut, both checked on 2026-11-30);
   each part then splits into words with `shlex.split`. It calls a part a test run when its
   words, past leading `NAME=value` words, begin with an entry's words, where the entry's first
   word also matches an absolute path that ends in `/` and that word. A part that begins with
   `lem fence` is never a test run. A part that begins with `lem serial` (with `--repo DIR`
   before `serial` or not, and its `--`) is read past those words, so a serial test that a
   builder runs through `lem serial` as rule 4 of `agents/lem-builder.md` says is a test run too,
   and the fence goes outside the serial lock: `lem fence -- lem --repo DIR serial -- TEST`, so
   the test waits for the load with no serial lock held, and a landing that reaches its serial
   suite takes the lock at once (question 6 of the talk: the plan's match missed these runs; the
   owner's pick B, decision 20, which replaced the talk's kept pick of a fence inside the lock).
   A part that begins with `lem serial -- lem fence` is no test run. Then
   it reads `[load] start` of Lem's home `machine.toml` (40 when it names none, the same number as
   `LOAD_START`, which a test pins; 0 is no fence) and the load as the gate reads it,
   `round(os.getloadavg()[0], 1)`, the rule of `checks_gate.load_now`, which a test pins at 39.96
   against 40 for the hook and the gate alike (question 7 of the talk). At or above the number
   it prints the deny JSON of Claude Code's `PreToolUse` (`hookSpecificOutput`,
   `permissionDecision: "deny"`, `permissionDecisionReason`): one line with the load, the number,
   the agent's own line with `lem fence -- ` put at the start of each test part (past its
   `NAME=value` words), so that `cd DIR && TEST | tail -5` comes back as
   `cd DIR && lem fence -- TEST | tail -5`, and that the background command can be stopped. The
   line stays the agent's, read by the agent's own shell as before (question 5 of the talk: a
   line quoted whole for `lem fence` goes to `/bin/sh -c` in `checks_group.argv_of`, and `/bin/sh`
   refuses what bash and zsh take, such as `<(...)`, checked on 2026-11-30). For a line that is
   one simple command this is criterion 1's `lem fence -- COMMAND`. In every other case, and on any
   failure, it prints nothing, so the command runs. `hooks/run` returns at once for `load-fence`
   when `LEM_TASK` is empty, so a session that is no task's starts no Python. `hooks/hooks.json`
   gets a `PreToolUse` entry with the matcher `Bash` and a timeout of 5 seconds. Tests: unit cases
   of the split and the match (criterion 7's three commands, a `cd DIR && TEST` line, `cd DIR`
   and `TEST` on two lines, `printf '%s\n' ';' TEST` and `printf '%s\n' ready # ; TEST` as no
   test run, `NAME=1 TEST`,
   `lem --repo DIR serial -- TEST` and its offer, `lem serial -- lem fence -- TEST` as no test
   run, an absolute
   path, a quoted `lem fence -- '... && TEST'`), of the reason's words, and of each "nothing"
   case; hooks-level cases that run `hooks/run load-fence` with an event: no `LEM_TASK`
   (criterion 8), a worktree whose own settings drop the list (criterion 9), a main checkout on
   another branch whose working file drops the list while the base keeps it (criterion 9), the
   case of `test_the_base_the_defaults_file_names_gives_the_rules_on_another_branch` (origin's
   `main` names `release`, and the list of `release` counts), a start of 0 and a
   load below the number (criterion 6). Files: `src/lem/hooks/load_fence.py`,
   `src/lem/hooks/main.py`, `hooks/run`, `hooks/hooks.json`, `tests/hooks/test_manifest.py`, the
   doctor's check of the hook lines (`src/lem/cli/doctor/hook_entries.py` and its tests).
4. **The settings name the test commands, the doctor says when they do not, and onboarding
   proposes them.** Serves criterion 10 and the row of criterion 11. `Checks` of
   `src/lem/settings/team.py` takes `tests: Lines = ()`, with its description. `docs/settings.md`
   gets its row (the one-to-one test of `tests/unit/settings/`). `lem doctor` gets a project row
   that never fails: with no list, "the project names no test commands, so the load fence holds
   no test run". `src/lem/app/init/template.py` writes `# tests = []`, commented out as
   `# careful = "owner"` is, with its comment in `[checks]`. `skills/lem/stages/init.md`
   proposes the list from `checks.commands`: the start of each command that every test run of its suite shares, as `.venv/bin/python -I -B tests` for
   `.venv/bin/python -I -B tests --level landing`. Lem's own `.lem/settings.toml` does not get
   the list in this branch (question 1 of the talk): the installed Lem reads the main checkout's
   file, and Lem 0.4.4 refuses a key `[checks]` does not know (`settings/files.py`, `keyed`, code
   `settings-key`), so a merge that adds the line stops every `lem` command and every landing of
   this repository until the release that knows the key. Instead the builder files a backlog item
   in `docs/backlog/`: after the release that reads `checks.tests`, add
   `tests = [".venv/bin/python -I -B tests"]` with its comment to Lem's own settings. Files:
   `src/lem/settings/team.py`, `docs/settings.md`, `src/lem/cli/doctor/project_rows.py` (or a row
   module beside it), `src/lem/app/init/template.py`, `skills/lem/stages/init.md`, the backlog
   item, tests.
5. **The docs and the rulings say what the fence holds.** Serves criterion 11; last.
   `docs/flow.md`, "Many tasks at once": a test run of a task's agent waits at the same number,
   a landing goes first, a command that is no test and a session that is no task's run at once.
   `docs/rulings/rulings.md`: the bullet "Landings run in parallel, and the machine's load decides
   when checks start" takes the owner's ruling of 2026-11-30 (the load also holds a test run of a
   task's agent, found by `[checks] tests`, and a landing goes first), and the session's choice
   "Two reviews of the release" drops "a load gate for a builder's tests" from what it did not
   take. `skills/lem/harness/claude-code/task-session.md` and any other page that lists the
   plugin's hooks name the new one. Files: `docs/flow.md`, `docs/rulings/rulings.md`, the pages
   a `grep` for the hook events finds.

## Plan talk

Who argued the plan: the reviewer was Codex, GPT 6.2 Sol at high effort, as its pane's status
line showed (the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, no stand-in). The
defender was Claude Code, Opus 5.5 at high effort, as its pane's status line showed. Two model
families. The talk had 7 turns (the bound is 34) and 8 questions, all in the reviewer's first
list; no question was raised after it, and no addition was refused.

The list, as the reviewer numbered it:

1. **When can Lem's own checkout publish `checks.tests`?** Settled: repaired in task 4 (commit
   7b40dfe1). Lem 0.4.4 refuses a key `[checks]` does not know (`settings/files.py`, `keyed`),
   so Lem's own settings get the list only after the release that reads it, by a backlog item.
   Settled by the two, not checked by the review.
2. **How does the match tell shell separators from data?** Design choice. Repaired once (commit
   0db71fe1: a scanner that follows quotes and cuts at a new line). It held: the scanner does not
   know a comment, so `printf '%s\n' ready # ; TEST` is cut as a test part, against criterion 7.
   The plan's position: the scanner as repaired. The other: the scanner also ends a part at an
   unquoted `#` that starts a word, to the end of its line. The ladder took the other at the gate
   (decision 6, checkable by criterion 7 and a bash run), and task 3 now says so.
3. **What ends the fence if its immediate parent survives the stop?** Settled: repaired in task 2
   (commit 398edd8a), the fence leaves when any process above it no longer runs. Settled by the
   two, not checked by the review.
4. **Which settings count when the main checkout is on another branch?** Design choice. Repaired
   once (commit d7e9fe25: the hook reads the base's committed file by one `git show`). It held:
   `settings/base.py` reads the first candidate's committed file and then follows the base that
   file names (`committed`, `followed`; the case of
   `test_the_base_the_defaults_file_names_gives_the_rules_on_another_branch`). The plan's
   position: the repair as written. The other: the whole rule of `team_text`, up to two
   `git show`. The ladder took the other at the gate (decision 7, checkable by criterion 9 and
   the test of `team_text`), and task 3 now says so.
5. **How does the retry keep the Bash command?** Design choice. Repaired once at the root
   (commit 98a4d5bb: the hook offers the agent's own line with `lem fence -- ` before each test
   part). It held twice: `checks_group.started` starts the command with `Popen`'s default
   `close_fds`, so an argument from `<(...)` reads a closed descriptor (`bash -n <(...)` exits
   126 through a Python subprocess, the reviewer's check), and `TEST > log` truncates the log
   before the wait. The plan's position, with its cite: the runner is the one `lem serial` uses
   today (`checks_serial.ran`, `skills/lem/stages/land.md:176`), and no entry of a test list
   reads a process substitution. The other: the fence keeps the descriptors its shell passes.
   The ladder took the other at the gate (decision 8, checkable by criterion 2 and a run of
   `bash -n <(...)`), and task 2 now says so.
6. **When does the load check apply to a test that waits on the serial lock?** Design choice.
   Repaired once (commit 61483512: the match reads past `lem serial`, and the fence goes inside
   the lock). It held twice: a call below the number still waits on the lock and starts the test
   at a high load, and `checks_run.serial_of` passes a settings command to `lem serial` as one
   word, which the match on words misses. The plan's position, with its cites: criterion 6 ("a
   test run starts at once, as typed") and every brief's unquoted `serial -- COMMAND`
   (`stages/build.md:62`, `prompts/small.md:33`, `prompts/landing.md:134`). The other: the fence
   inside `lem serial` reads the load after the lock, and the match splits a one-word tail as a
   shell line. No level of the ladder settled it (decision 10: gate held; both personas for a wait
   outside the lock; the dialectic confirmed that a wait outside the lock breaks the letter of
   criterion 2; the experts split), so the kept decision stood: the wait inside the lock. The
   brief's check found the cost it kept: while the fence waits for the load inside the lock, a
   landing of the same repository that reaches its serial suite waits behind it. The owner then
   picked the other (decision 20, 2026-11-30, "The builder waits for the load without the lock"):
   the wait outside the lock, and task 3 now says so.
7. **Which load value does the limit compare?** Settled: repaired in task 3 (commit 2e4b46a5),
   the hook rounds the load as `checks_gate.load_now` does. Settled by the two, not checked by the
   review.
8. **What does a landing report after a builder's test starts?** Design choice. Repaired once
   (commit 775805f3: `LastStart`, `Look` and `Wait` take the key `test`). It held twice: the
   board renders its own words from the `CheckWait` journal record
   (`board/views/activity/tell_landing.py`, `waits_for`; `board/views/telling.py`,
   `checks_wait`), and task 1 names neither that record nor that view in its files. The plan's
   position, with its cite: the repair states the outcome "in the journal and on the board", which
   only `CheckWait` can carry. The other: task 1 names `records/journal/landing.py` and both views
   in its scope. The ladder kept the plan at the gate (decision 9, cheap: a builder that meets the
   stated outcome adds the record and the view).

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The check of every process above the fence (question 3): a layer over the decision "A wait
  with a process above it gone leaves the line", which rests on
  `skills/lem/harness/claude-code.md`, "run-in-background" (`TaskStop` may leave the script's
  process running). The reviewer: closed, layer over that decision.
- The read of the base's committed file (question 4), the look past `lem serial` (question 6)
  and the key `test` of the last start (question 8): layers the reviewer held, each now a design
  choice above.

What changed in the plan, by question and by task:

- Task 1: the key `test` on `LastStart`, `Look` and `Wait`, and the words of a wait after a test
  run's start (question 8).
- Task 2: the fence leaves when any process above it ends (question 3).
- Task 3: the scanner (question 2), the settings as the base has them (question 4), the offer of
  the agent's own line (question 5, and a new line under "Decisions"), the look past
  `lem serial` (question 6), the rounded load (question 7).
- Task 4: no edit of Lem's own `.lem/settings.toml`, and a backlog item for it (question 1).

## Decisions

- **The fence matches each simple command of the line, not only the line's start.** Criterion 1
  says "starts with an entry". A builder often writes `cd WORKTREE && TEST` or an absolute path,
  and a check of the line's start alone lets both through. Rests on the builders' own Bash lines;
  undo: match the line's start only.
- **The hook checks the load only, never the line.** Criterion 6 says a test runs at once below
  the number. The line waits only for the minute after a start, so a landing that waits below the
  number starts within that minute.
- **A hook that fails lets the command run.** `hooks/main.py` exits 0 with no output on every
  failure, so a broken fence is today's machine, never a stopped session ("The correction hook
  breaks the developer's session" names the same harm for the other hook).
- **`hooks/run` skips Python with no `LEM_TASK`.** The four questions: it prevents a Python start
  on every Bash call of the developer's own sessions; the input is any Bash call in a repository
  where the plugin loads; that is every call he makes; without it each call pays a Python start
  for a hook that always says nothing. The cost is one `case` line in a shell script.
- **A wait with a process above it gone leaves the line.** The four questions: it prevents an
  orphaned wait that starts a test nobody reads and holds the other test runs; the input is a
  stop of the background command that ends a shell and not the processes under it; that is
  realistic, as the harness file says the same of `TaskStop` and the checks; without it, an
  orphan adds load later. The cost is one `is_running()` of each kept process at each look,
  every 15 seconds. A fence that a signal kills leaves by the lock it loses
  (`checks_queue.held`), with no check of its own.
- **A test run's start counts as a start under the gate,** so a landing waits the minute after it,
  as after any start: the load average needs that minute to show the new run.
- **The new key `test` is left out of a landing's entry,** so `BEFORE` reads every landing's entry
  as today. `BEFORE` reads a test run's entry as a landing's, which matters only on a machine
  that runs two releases of the app at one moment.
- **The words of the hook name no tool of Claude Code's** but "a background command", since the
  agent knows its own tools.
- **The hook offers the agent's own line with `lem fence -- ` before each test part,** never a
  line quoted whole for `lem fence`. The fence then always gets the test's own words, and the
  agent's shell keeps its own syntax, its redirections and its pipes. A redirection of the test
  (`TEST > log 2>&1`) now holds the fence's wait lines too, which say why the log is late.
  Rests on question 5 of the talk; undo: offer one quoted line.

## What this plan does not verify

- A real `PreToolUse` deny in a live Claude Code session and in a subagent: the docs say both
  work (code.claude.com/docs/en/hooks, "Hook locations" and the deny JSON, read through ctx7 on
  2026-11-30), and the tests run the hook's script, not Claude Code. The first task's session
  after the release is the live proof.
- That `TaskStop` ends the `lem fence` process: the parent check holds the case where it does not.
