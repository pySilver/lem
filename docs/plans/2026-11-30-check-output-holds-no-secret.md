# A secret of the developer's shell reaches no test and no check's output

careful: yes, because the change cuts the environment that every test of the landing's own check command gets ("A pull request says green when it should not"): a cut that takes a variable a case needs would skip or change that case, and the landing could still say green.

## Acceptance criteria

Size: full, because the change is careful: it changes the environment of the landing's own check command.

1. A variable of the developer's shell whose name says it holds a secret reaches no test: a name with `TOKEN`, `TOKENS`, `SECRET`, `SECRETS`, `KEY`, `KEYS`, `PASSWORD`, `PASSWD`, `CREDENTIAL`, `CREDENTIALS` or `AUTH` as one of its parts between underscores, in any case, is removed before the first case runs.
   1. The developer's shell has `CLAUDE_CODE_MESSAGING_TOKEN=fake-secret-value` and `GH_TOKEN=fake-gh-value`.
   2. He runs `.venv/bin/python -I -B tests --level unit`.
   3. No test finds either name in its environment, nor in the environment of a process it starts.
   4. A case that fails and prints its whole environment prints neither `fake-secret-value` nor `fake-gh-value`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_runner.py::test_no_secret_of_the_callers_shell_reaches_a_case_or_its_output` in `tests/unit/core/test_runner.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_runner.py::test_a_name_with_a_secret_word_as_one_of_its_parts_says_it_holds_a_secret` in `tests/unit/core/test_runner.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_runner.py::test_a_secret_word_in_mixed_case_or_in_any_place_says_a_secret` in `tests/unit/core/test_runner.py`
2. A variable whose name says no secret still reaches the tests as before: with `UV_CACHE_DIR=/tmp/uv-cache` and `KEYBOARD_LAYOUT=us` in the developer's shell, a test still finds both, since neither name has such a part, and a run takes the same cases and skips the same cases as before the change.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_runner.py::test_no_secret_of_the_callers_shell_reaches_a_case_or_its_output` in `tests/unit/core/test_runner.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_runner.py::test_a_name_whose_secret_word_is_no_whole_part_and_every_name_a_test_reads_stay` in `tests/unit/core/test_runner.py`

## Decisions

- **A rule on the name, not a list of the names that may pass.** A list of allowed names would also remove what the developer gives a run on purpose: `UV_CACHE_DIR` and `NPM_CONFIG_CACHE` (without them `tests/journeys/test_task_proofs.py` skips), `UPDATE_LEM_SCREENS`, `BOARD_SHOTS`, `SITE_LAYOUT_SHOTS`. The name rule keeps each of them. What it rests on: a token, a key or a password of a tool in common use has one of those words in its name (`GH_TOKEN`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `AWS_SECRET_ACCESS_KEY`, `NPM_TOKEN`, `CLAUDE_CODE_MESSAGING_TOKEN`). A secret under a name with none of them (a password inside a `DATABASE_URL`) still passes; nothing in Lem's tests reads such a variable.
- **The rule is one function, which the entry applies before pytest's process starts, and `isolate()` applies again.** A removal from `os.environ` inside a process leaves that process's own environment block as it started: on macOS `psutil.Process().environ()` still reads the removed value (the reviewer's probe, 2026-11-30). The levels with no xdist workers (`parallel()` in `tests/levels.py`: every level but `unit` and `journeys`) run their cases in the child that `run_in_child()` of `tests/__main__.py` starts, so that child must start with the cut environment: `run_in_child()` gives `subprocess.Popen` an `env` without the secret names. The function lives in `tests/levels.py`, which both the entry and `tests/conftest.py` import already. `isolate()` of `tests/conftest.py` applies it too, beside `CLEARED_PREFIXES` and `CLEARED_NAMES`, so that a direct run of pytest, which no entry starts, gets the same cut of `os.environ` and of every process it starts. `tests/__main__.py` keeps its cut of the `PYTEST_*` variables, which must go before pytest starts.
- **A part is a whole word between underscores.** `KEYBOARD_LAYOUT` has the part `KEYBOARD`, not `KEY`, so it stays. `SSH_AUTH_SOCK` has the part `AUTH` and goes: no test of Lem uses ssh.

## What it will not verify

- A secret under a name that says nothing of it (the first decision). The review reads each diff for a secret already.
- A check's output written by a tool that is not a test (ruff, pyrefly, ESLint): none of them prints the environment.

## Tasks

1. The name rule as one function of `tests/levels.py`, applied by `run_in_child()` of `tests/__main__.py` to the `env` of pytest's child and by `isolate()` of `tests/conftest.py` (the second decision), with its unit test beside `test_the_entry_ignores_the_callers_pytest_variables` in `tests/unit/core/test_runner.py`: a run of the entry with the two fake secrets and the two plain variables of criteria 1 and 2 in its environment, and with `dev_password=fake-password-value` and `My_Api_Key=fake-key-value` beside them, a lower-case name and one of mixed case with secret words other than `TOKEN`, whose cases check `os.environ`, the process's own environment block (`psutil.Process().environ()`) and a child process's environment, and one case that fails and prints `os.environ` and that block, whose output holds no fake value. A unit case of the function gives it each word of criterion 1, as the whole name, as the first, a middle and the last part, in upper and in lower case (`AUTH`, `x_auth`, `A_PASSWD_B`, `credentials_x`), and each goes; and names where the word is no whole part (`KEYBOARD_LAYOUT`, `TOKENIZER_PATH`, `MONKEY_BAR`, `AUTHOR_NAME`), and each stays. The run takes a level with no xdist workers (`scratch(tmp_path, "contract", ...)`), where the cases run in the entry's own child: an xdist worker starts from the controller's `os.environ` after `isolate()`, so a run of the unit level would pass without the entry's cut. The test fails on the base commit. A unit case of the function itself gives it each name a test of Lem reads from the caller's shell (a search of `tests/` for `os.environ` on 2026-11-30), and each stays: `PATH`, `UV_CACHE_DIR`, `NPM_CONFIG_CACHE`, `PLAYWRIGHT_BROWSERS_PATH`, `XDG_CACHE_HOME`, `XDG_BIN_HOME`, `GH_CONFIG_DIR`, `TAILSCALE_BE_CLI`, `UPDATE_LEM_SCREENS`, `BOARD_SHOTS`, `BOARD_SHOTS_SIDE`, `BOARD_INDEX_SHOTS`, `SITE_LAYOUT_SHOTS`, `JOIN_WORDS_SCREENSHOTS`, and `KEYBOARD_LAYOUT` of criterion 2. No name a test reads has a secret word as a part. The one skip of the suite that reads a variable's name is `test_lems_own_setup_installs_the_suite_in_its_new_worktree` (`UV_CACHE_DIR`, `NPM_CONFIG_CACHE`); every other skip reads `PATH`, the load, the file system or the user id. For criterion 2's "the same cases and the same skips", the builder runs `.venv/bin/python -I -B tests --level full` in the task's worktree twice in one shell, with `UV_CACHE_DIR` and `NPM_CONFIG_CACHE` set to caches that hold the locked packages and with the fake secrets of criterion 1 set: once before its first edit, and once after its last. It keeps both outputs in the task directory and compares the case names and whether each case skipped, never the skip reasons (decision 4: a reason may hold a measured value, as the load of `test_a_selector_takes_at_most_55_ms_at_p95` in `tests/hooks/test_cost.py`). The only difference allowed in the names is the new cases of this task. A case that skips in the second run and not in the first fails the task, unless its reason names no variable of the environment (a load, `PATH`, the file system) and it passes when the builder runs it again alone. The report gives both `total:` lines and each case whose skip differs, with both reasons.
   The line of `AGENTS.md`, "Checks", that says what the entry sets ("The entry sets its own home, `TMPDIR` and `LEM_SERVE=off`") says that it also removes a variable whose name says it holds a secret. The docstring of `isolate()` and the comment over the two lists say the same. The task removes the backlog item `docs/backlog/a-failed-server-journey-prints-the-whole-environment-a-token-among-it-into-the-check-s-output.md`. Serves criteria 1 and 2. Files: `tests/levels.py`, `tests/__main__.py`, `tests/conftest.py`, `tests/unit/core/test_runner.py`, `AGENTS.md`, the backlog item.

## Plan talk

Who argued the plan:

- reviewer: Codex, GPT 6.2 Sol, effort high (its pane's status line), on the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; other family than the defender.
- defender: Claude Code, Opus 5.5, effort high (its pane's status line).

Five turns: the list, one repair of each question, the reviewer's answers, the close. The list, as the reviewer numbered it:

1. **`isolate()` runs too late for the levels with no xdist workers.** A removal from `os.environ` leaves the process's own environment block, which `psutil.Process().environ()` still reads on macOS; the cases of `contract`, `hooks` and the other levels with no workers run in the child that `run_in_child()` starts with the caller's environment. Settled: repaired in a7ad3974, which changed decision 2 (the entry cuts the child's `env` before Python starts, `isolate()` cuts again for a direct run, and the probe runs at the contract level and reads the process's block). Cite: `run_in_child()` of `tests/__main__.py`, `parallel()` of `tests/levels.py`, the reviewer's probe on this Mac. Settled by the two, not checked by the review.
2. **Nothing checks that the existing cases and skips stay the same (criterion 2).** The scratch cases pass even if the setup journey skips for a lost `NPM_CONFIG_CACHE`. Repaired in c77ba4b8: a unit case of the names the tests read, and a full run before the first edit and after the last, in which a changed `SKIP` line fails the task. The reviewer held the repair: a `SKIP` line holds its reason, and the reason of `test_a_selector_takes_at_most_55_ms_at_p95` in `tests/hooks/test_cost.py` holds the measured load, so the line changes while the case's skip does not; the check needs the case names and their skip status. The defender had no refutation (`tests/hooks/test_cost.py`, lines 129 to 131; `Lines.say_result()` of `tests/conftest.py`). A design choice: the whole `SKIP` lines, as the plan held after its repair, against the case names and their skip status. The ladder's decision 4, settled at the gate as checkable: the case names and their skip status, since approved criterion 2 compares "the same cases" and "the same cases" that skip, not their reasons. Tasks, item 1, says it.
3. **The probe covers neither case nor the words other than `TOKEN`.** Both fake secrets were upper-case `_TOKEN` names. Settled: repaired in 8d5b5b4d (two more fake secrets, `dev_password` and `My_Api_Key`, and a unit case of each word in each place and case, with names where the word is no whole part). Cite: Tasks, item 1. Settled by the two, not checked by the review.

Mechanisms a repair added: the cut of the child's `env` in `run_in_child()` (question 1). It sits on decision 2, which it changed; the reviewer's word: closed, at the cause.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task:

- Question 1: decision 2 rewritten; task 1 names the function in `tests/levels.py`, its use in `run_in_child()` and `isolate()`, the probe of `psutil.Process().environ()` at the contract level, and two more files (`tests/levels.py`, `tests/__main__.py`).
- Question 2: task 1 has the unit case of the names the tests read and the full run before and after.
- Question 3: task 1 has two more fake secrets and the unit case of each word, place and case.

Agreement carries no authority: the review before the pull request reads each settled position as a claim.
