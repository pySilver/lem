---
worth: later
where: src/lem/app/landing/checks_red_run.py:Run.setup
added: 2026-11-29
---
# A failed setup of the red check keeps no output

`Run.setup` runs each command of `checks.setup` (in this repository `uv sync --locked` and
`npm ci`) in the fresh worktrees of the check of the criteria, with its output to `os.devnull`.
When one fails, the refusal says only "`uv sync --locked` of checks.setup failed in a fresh
worktree of the branch (exit 1), so no test could run there", and the worktree is removed, so
neither the lead nor the builder can read why it failed. The output of a criterion's test that
fails on the branch is kept in the task's folder; the output of a setup command is not.
Seen outside the change by the builder of task red-check-keeps-test-output (2026-11-29); the base
commit has it.
