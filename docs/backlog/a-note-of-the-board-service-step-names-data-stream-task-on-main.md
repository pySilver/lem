---
worth: no
where: docs/plans/2026-11-25-lem-built-again/notes/board-service.md
added: 2026-11-30
---
# A note of the board service step names data-stream-task on main

The note says "The layout puts it on `main` with `data-stream-task=""` for the workspace or the
slug for a full task page". After task board-card-opens-at-once, the page's version token is a
hidden element of its own, `<i id="stream-page">` inside `main`, the open panel's is
`<i id="stream-panel">`, and the stream controller reads every `[data-stream-rendered]` element
and no `data-stream-task`.

Decided against: a note of a finished step of 2026-11-25, true of its day; a plan keeps its history.
