---
worth: later
where: src/lem/board/templates/backlog.html
added: 2026-12-08
---
# The held-by link of a backlog item shows in the browser's default blue

In the board's Backlog view, the owner unfolds an item that an open task builds. Its actions row
shows "Copy start command", then the task's slug as a link to its panel, then "(building) builds
this item." (`held_holds` in `src/lem/board/views/backlog/holds.py`). `backlog.html` draws the slug
as `p.href(entry.holds.held_by, native)` with no class, in `.bl-actions`, and no rule of
`board.css` or `lem.css` colors a link there (`.bl-actions` styles only its `code`). So the slug
shows in the browser's default blue, purple once visited, and not in the board's `--accent-ink`
with the faded underline of the panel's links. That blue is none of the six hues that criterion 8
of `docs/plans/2026-11-27-board-views-tight-like-linear.md` keeps ("no new color comes in"), and
the owner reported the same look on the panel's decisions line as "unstyled at all, looks odd"
(task board-clock-icon-and-decisions-link, 2026-12-07).

Seen outside the change by the builder of task board-clock-icon-and-decisions-link (2026-12-08); the base commit has it.
