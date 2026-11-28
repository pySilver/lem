---
worth: later
where: src/lem/app/landing/checks_red_run.py:lacking
added: 2026-11-28
---
# The red check refuses a test that starts Python on a folder

A plan's criterion gives the test line `.venv/bin/python -I -B tests --level unit
tests/unit/core/test_runner.py::NAME`, the form `AGENTS.md` of this repository gives for its one
test entry; Python runs the folder `tests` through `tests/__main__.py`. `lem criteria red` refuses
the test with "does not start on the base commit (exit 1: its script file tests is not on the base
commit)", though the base has the folder: `lacking` checks the script with `(place /
name).is_file()`, and `tests` is a directory. Any refusal with `lacked` set holds, whatever the
exit on the base. The lead of full-run-takes-each-level-workers (2026-11-28) wrote every test line
as `tests/__main__.py` to get past it.
