---
worth: later
where: src/lem/app/landing/checks_red_run.py:lacking
added: 2026-11-28
---
# lem criteria red reads a test line that starts a folder's __main__.py as not on the base

A plan's test line starts Lem's own test entry the way `AGENTS.md` writes it:
`.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_scale.py`. `tests` is a
folder with a `__main__.py`, which Python runs. `lem criteria red` asks
`checks_red.Command(...).script()` for the script file, which gives `tests`, and `lacking` checks it
with `(place / name).is_file()`. A folder is no file, so the line reads as "not on the base commit"
though `tests/__main__.py` is there on both sides. The task board-views-tight-like-linear
(2026-11-27) had to write `tests/__main__.py` in each of its 9 test lines to pass the check.
