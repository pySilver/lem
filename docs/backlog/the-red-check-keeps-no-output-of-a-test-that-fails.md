---
worth: later
where: src/lem/app/landing/checks_red_run.py:Run.test
added: 2026-11-28
---
# The red check keeps no output of a test that fails

On 2026-11-27 at 23:32:39Z, `lem land polish dropped-task-cleans-without-github --done` ran the
tests of the criteria in fresh worktrees and refused the pass: `.venv/bin/python -I -B
tests/__main__.py --level journeys
tests/journeys/landing/test_no_github.py::test_an_answered_task_is_cleaned_where_github_does_not_know_the_repository`
failed on the branch with exit 1. `Run.test` starts each test with its output to `os.devnull`,
and the record of the run keeps only the exit, so neither the lead nor the builder could read
why. A builder then made a fresh worktree of the same tip, 943c82b0, ran `uv sync --locked` and the
same command: it passed 16 times of 16, alone, as the whole file, and 8 at once. The refusal's fix
sends a builder to look for the commit of the polish pass that broke the test, and with no output
nothing tells a failure of the change from one of the machine.
