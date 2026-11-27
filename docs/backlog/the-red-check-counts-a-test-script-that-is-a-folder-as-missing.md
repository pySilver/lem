---
worth: later
where: src/lem/app/landing/checks_red_run.py:lacking
added: 2026-11-28
---
# The red check counts a test script that is a folder as missing

A plan's criterion names its test as `.venv/bin/python -I -B tests --level journeys
tests/journeys/landing/test_no_github.py::test_a_dropped_task_is_cleaned_where_github_does_not_know_the_repository`,
the form `AGENTS.md` gives under "Checks". `lem criteria red SLUG` refuses that line with "its
script file tests is not on the base commit", though `tests/` is on the base. `lacking` looks for
the script with `(place / name).is_file()`, and `tests` is a folder that Python runs through its
`__main__.py`, so every test line in that form counts as missing. The builder of the task
`dropped-task-cleans-without-github` (2026-11-28) had to write each line as `tests/__main__.py`
to pass the check.
