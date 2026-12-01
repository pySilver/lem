---
worth: later
where: src/lem/board/views/panel/facts.py:careful_fact
added: 2026-12-01
---

# A careful reason with double underscores shows a bold word in the task panel

The task panel renders the small line of each fact as inline Markdown (the `inline` filter of
`src/lem/board/pages/printing.py`, CommonMark), and a review's careful reason is plain prose. For
task check-output-holds-no-secret the reason starts "tests/__main__.py:run_in_child and
tests/conftest.py:isolate ...", and the panel's Careful fact shows "tests/", a bold "main" and
".py": the double underscores became strong emphasis, so the owner reads a path that is not the one
in the code.

Seen outside the change by the builder of task long-card-values-sit-well (2026-12-01); the base commit has it.
