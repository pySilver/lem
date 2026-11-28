---
worth: later
where: src/lem/app/landing/checks_red_run.py:lacking
added: 2026-11-28
---
# The check of the criteria refuses a test whose script is a folder

The check of the criteria (`lem criteria red`, and the landing's check of the criteria) asks for
each test's script file on the base commit, with `Path.is_file()` in `lacking` of
`src/lem/app/landing/checks_red_run.py`. A script that is a folder, which Python runs through its
`__main__.py`, is not a file, so the check takes it as missing. In this repository, `AGENTS.md`
writes the test entry as `.venv/bin/python -I -B tests --level unit PATHS`, and `tests/__main__.py`
is on the base. On 2026-11-28, in the task `worktree-setup-installs-eslint` at base `e8d4576c`, a
criterion test written that way was refused with "its script file tests is not on the base commit".
The lead had to change the plan's test line twice (commits `413ef699` and `65b7b4fc`) and start the
entry as `tests/__main__.py` before the check passed.
