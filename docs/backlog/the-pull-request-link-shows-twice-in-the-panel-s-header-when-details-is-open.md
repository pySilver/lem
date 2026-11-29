---
worth: later
where: src/lem/board/templates/task/head.html
added: 2026-11-29
---
# The pull request link shows twice in the panel's header when Details is open

Open the board's task page `/tasks/refund-line-on-receipt` at 390 by 844 and tap "Details". The
panel's header then links the pull request `acme/shop#44` twice: once in the key line, `.p-key` in
`.p-sum`, which `src/lem/board/views/panel/keyline.py:key_line` makes, and once in the "Pull
request" fact of `.p-more`, which `src/lem/board/views/panel/places.py:pull_fact` makes. Both set
`link=pull_link(pull, whole=True)`, and `src/lem/board/templates/task/head.html` draws both. The
same happens on a computer while an HTML page is open among the artifacts (`.panel.page-open`):
`skills/lem/assets/board.css` shows `.p-more` there by `.app .panel.page-open .p-head.open
.p-more`, as `.app .p-head.open .p-more` does on a phone. `tests/browser/test_once.py` sees only
the closed header. The base has the same duplicate (review 2 of the task
board-views-tight-like-linear, finding 1, after review 1's should 2, against criterion 10 of
`docs/plans/2026-11-27-board-views-tight-like-linear.md`).

A fix chooses which of the two gives way in the open state, `.p-key` or the "Pull request" fact,
and is checked in a browser at a phone width and with a page open among the artifacts on a
computer.
