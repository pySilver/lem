---
worth: no
where: src/lem/board/views/frame/notices.py:stopped
added: 2026-12-09
---
# The board's stopped notice holds a copy of the ended set that no test sees

`src/lem/board/views/frame/notices.py:stopped` decides whether a task ended with the inline set
`{"landed", "answered", "dropped"}`, not with a top-level `ENDED`. Row X021 of
`tests/unit/task/test_moves.py` sweeps `src/lem` for each top-level `ENDED` and holds each equal
to `model/task/table.py:ENDED`, so it does not see this copy. Today the inline set equals the
table's. When a fourth ended status joins the table, `stopped` still counts a task in it as not
ended, and the board can show a blocked notice for a task that has ended.

Decided against: the two sets are equal today, so no one meets it until the table changes.
