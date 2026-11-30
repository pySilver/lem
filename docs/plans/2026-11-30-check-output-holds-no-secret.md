# A secret of the developer's shell reaches no test and no check's output

careful: yes, because the change cuts the environment that every test of the landing's own check command gets ("A pull request says green when it should not"): a cut that takes a variable a case needs would skip or change that case, and the landing could still say green.

## Acceptance criteria

Size: full, because the change is careful: it changes the environment of the landing's own check command.

1. A variable of the developer's shell whose name says it holds a secret reaches no test: a name with `TOKEN`, `TOKENS`, `SECRET`, `SECRETS`, `KEY`, `KEYS`, `PASSWORD`, `PASSWD`, `CREDENTIAL`, `CREDENTIALS` or `AUTH` as one of its parts between underscores, in any case, is removed before the first case runs.
   1. The developer's shell has `CLAUDE_CODE_MESSAGING_TOKEN=fake-secret-value` and `GH_TOKEN=fake-gh-value`.
   2. He runs `.venv/bin/python -I -B tests --level unit`.
   3. No test finds either name in its environment, nor in the environment of a process it starts.
   4. A case that fails and prints its whole environment prints neither `fake-secret-value` nor `fake-gh-value`.
2. A variable whose name says no secret still reaches the tests as before: with `UV_CACHE_DIR=/tmp/uv-cache` and `KEYBOARD_LAYOUT=us` in the developer's shell, a test still finds both, since neither name has such a part, and a run takes the same cases and skips the same cases as before the change.

## Decisions

- **A rule on the name, not a list of the names that may pass.** A list of allowed names would also remove what the developer gives a run on purpose: `UV_CACHE_DIR` and `NPM_CONFIG_CACHE` (without them `tests/journeys/test_task_proofs.py` skips), `UPDATE_LEM_SCREENS`, `BOARD_SHOTS`, `SITE_LAYOUT_SHOTS`. The name rule keeps each of them. What it rests on: a token, a key or a password of a tool in common use has one of those words in its name (`GH_TOKEN`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `AWS_SECRET_ACCESS_KEY`, `NPM_TOKEN`, `CLAUDE_CODE_MESSAGING_TOKEN`). A secret under a name with none of them (a password inside a `DATABASE_URL`) still passes; nothing in Lem's tests reads such a variable.
- **The rule is one function, which the entry applies before pytest's process starts, and `isolate()` applies again.** A removal from `os.environ` inside a process leaves that process's own environment block as it started: on macOS `psutil.Process().environ()` still reads the removed value (the reviewer's probe, 2026-11-30). The levels with no xdist workers (`parallel()` in `tests/levels.py`: every level but `unit` and `journeys`) run their cases in the child that `run_in_child()` of `tests/__main__.py` starts, so that child must start with the cut environment: `run_in_child()` gives `subprocess.Popen` an `env` without the secret names. The function lives in `tests/levels.py`, which both the entry and `tests/conftest.py` import already. `isolate()` of `tests/conftest.py` applies it too, beside `CLEARED_PREFIXES` and `CLEARED_NAMES`, so that a direct run of pytest, which no entry starts, gets the same cut of `os.environ` and of every process it starts. `tests/__main__.py` keeps its cut of the `PYTEST_*` variables, which must go before pytest starts.
- **A part is a whole word between underscores.** `KEYBOARD_LAYOUT` has the part `KEYBOARD`, not `KEY`, so it stays. `SSH_AUTH_SOCK` has the part `AUTH` and goes: no test of Lem uses ssh.

## What it will not verify

- A secret under a name that says nothing of it (the first decision). The review reads each diff for a secret already.
- A check's output written by a tool that is not a test (ruff, pyrefly, ESLint): none of them prints the environment.

## Tasks

1. The name rule as one function of `tests/levels.py`, applied by `run_in_child()` of `tests/__main__.py` to the `env` of pytest's child and by `isolate()` of `tests/conftest.py` (the second decision), with its unit test beside `test_the_entry_ignores_the_callers_pytest_variables` in `tests/unit/core/test_runner.py`: a run of the entry with the two fake secrets and the two plain variables of criteria 1 and 2 in its environment, whose cases check `os.environ`, the process's own environment block (`psutil.Process().environ()`) and a child process's environment, and one case that fails and prints `os.environ` and that block, whose output holds no fake value. The run takes a level with no xdist workers (`scratch(tmp_path, "contract", ...)`), where the cases run in the entry's own child: an xdist worker starts from the controller's `os.environ` after `isolate()`, so a run of the unit level would pass without the entry's cut. The test fails on the base commit. The line of `AGENTS.md`, "Checks", that says what the entry sets ("The entry sets its own home, `TMPDIR` and `LEM_SERVE=off`") says that it also removes a variable whose name says it holds a secret. The docstring of `isolate()` and the comment over the two lists say the same. The task removes the backlog item `docs/backlog/a-failed-server-journey-prints-the-whole-environment-a-token-among-it-into-the-check-s-output.md`. Serves criteria 1 and 2. Files: `tests/levels.py`, `tests/__main__.py`, `tests/conftest.py`, `tests/unit/core/test_runner.py`, `AGENTS.md`, the backlog item.
