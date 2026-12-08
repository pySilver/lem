---
worth: later
where: src/lem/board/templates/task/artifacts.html
added: 2026-12-08
---
# The record link of the artifact viewer shows in the browser's default blue

On a task's panel, tab "Artifacts", the owner opens a `.json` or `.jsonl` record that a tab of the
panel shows readable. Under the record's text, the viewer shows the link to that tab: "Criteria
and decisions", "Checks and review" or "Timeline" (`record_of` in
`src/lem/board/views/artifacts/lines.py`). `artifacts.html` draws it as
`p.href(body.record, native)` with no class, straight in `.av-body`, and no rule of `board.css` or
`lem.css` colors a link there (`.md a`, `.facts a` and the `.app .now-body a` group name other
parents). So it shows in the browser's default blue, purple once visited, and not in the board's
`--accent-ink` with the faded underline of the panel's other links. That blue is none of the six
hues that criterion 8 of `docs/plans/2026-11-27-board-views-tight-like-linear.md` keeps ("no new
color comes in"), and the owner reported the same look on the panel's decisions line as
"unstyled at all, looks odd" (task board-clock-icon-and-decisions-link, 2026-12-07).

Seen outside the change by the builder of task board-clock-icon-and-decisions-link (2026-12-08); the base commit has it.
