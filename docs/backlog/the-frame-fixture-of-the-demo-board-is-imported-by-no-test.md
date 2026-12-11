---
worth: no
where: tests/fixtures/board/frame.py
added: 2026-12-11
---
# The frame fixture of the demo board is imported by no test

`tests/fixtures/board/frame.py` defines `SIDEBAR`, `TOPBAR` and `FRAME`, a whole frame of the demo
board, and no test imports any of them since the suite was cut on 2026-12-08: only `SEARCH` of
that file is imported, by `tests/unit/board/views/test_backlog_view.py`. A change of the sidebar's
words, such as the queued part of the switcher's title that task
unreachable-board-card-queue-count (2026-12-10) wrote into `SIDEBAR`, edits the fixture and no
test reads the edit.

Decided against: only a reader of the code meets it, and the new suite may import the frame again
