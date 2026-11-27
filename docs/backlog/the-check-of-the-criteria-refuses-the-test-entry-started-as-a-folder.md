---
worth: later
where: src/lem/app/landing/checks_red_run.py:lacking
added: 2026-11-28
---
# The check of the criteria refuses the test entry started as a folder

The check of the criteria, `lem criteria red`, takes the word after `python` in a criterion's test
line for a script file, and checks it with `is_file()` (`lacking()` in
`src/lem/app/landing/checks_red_run.py`, through `Command.script()` of
`src/lem/model/landing/checks_red.py`). The test entry that `AGENTS.md` documents,
`.venv/bin/python -I -B tests --level unit PATHS`, starts the folder `tests`, which holds
`__main__.py`. `is_file()` is false for a folder, so the check reports each such test as not on
the base commit, though the folder is there. In the task docs-light-and-dark-schemes
(2026-11-28), every criterion of the plan was refused this way, and the plan's test lines had to
name `tests/__main__.py` instead.
