---
worth: no
where: tests/levels.py
added: 2026-11-30
---
# The test entry names no fix when it runs on a Python without Lem

`tests/levels.py` imports `own` from `lem.adapters.git_cli_shell` when the module loads, and
`main()` in `tests/__main__.py` runs `import levels` before its check of the interpreter. So a run
on a Python 3.14 that is not the checkout's `.venv` (a fresh clone before `uv sync --locked`, or
`/opt/homebrew/bin/python3.14 -I -B tests --level unit` from `/tmp`) ends with
`ModuleNotFoundError: No module named 'lem'`, and the line "FAIL the tests run on
.../.venv/bin/python, not on ...: run uv sync --locked at the root of the checkout" never prints.
The run still exits with a status that is not zero. Importing `own` inside `levels.git_line`, as the
entry imports its other `lem` names inside the functions that need them, would bring the line back.

Decided against: only a maintainer of Lem who skips the first line of "Checks" meets it, and the run still fails, naming the missing package.
