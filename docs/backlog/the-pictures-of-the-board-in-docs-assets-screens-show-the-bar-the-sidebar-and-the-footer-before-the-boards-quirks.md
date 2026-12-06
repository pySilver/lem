---
worth: later
where: docs/assets/screens
added: 2026-12-06
---
# The pictures of the board in docs/assets/screens show the bar, the sidebar and the footer before the board's quirks

The pictures of the board in `docs/assets/screens/` show the board before the task
board-quirks-copy-mark-and-spacing. `board-light.png` and `board-dark.png` (shown on
`docs/index.md` and `landing/index.html`) and `task-light.png` and `task-dark.png` (shown on
`docs/when-lem-needs-you.md`) show "Tasks  land on main" in the bar above the view, "Lem 0.4.7" at
the sidebar's foot, a sidebar of 252 px, and a footer with "live" and no release. `phone-light.png`
and `phone-dark.png` (shown on `docs/phone.md` and `landing/index.html`) show "land on main" in the
bar and a footer with no release. After that task's merge, the board shows the bar with the view's
name only, the sidebar at 200 px, and "Lem 0.4.25" at the footer's right end, so the docs show a
board that is not the current one, against "Documentation describes the current state" of
`AGENTS.md`. `UPDATE_LEM_SCREENS=1 .venv/bin/python -I -B tests --level browser
tests/browser/test_showcase.py` writes the pictures again.
