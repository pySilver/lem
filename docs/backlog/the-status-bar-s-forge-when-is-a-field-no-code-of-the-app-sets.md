---
worth: no
where: src/lem/board/inputs/layout.py:Statusbar.forge_when
added: 2026-11-30
---
# The status bar's forge_when is a field no code of the app sets

`Statusbar.forge_when` in `src/lem/board/inputs/layout.py` is a field of the status bar's input
that no code of the app sets: `statusbar` in `src/lem/board/views/frame/status.py` builds the
status bar with no `forge_when`, so it is always `None` on a real board, which
`tests/unit/board/views/test_frame.py` asserts. Only a test of the input's shapes
(`tests/unit/board/inputs/test_shapes.py`) sets it.

Seen by a builder of task board-looks-at-open-pull-requests (2026-11-30).

Decided against: only a reader of the code meets it
