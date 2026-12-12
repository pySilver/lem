---
worth: later
where: tests/journeys/landing/test_fast_track.py:test_the_fast_track_checks_its_criterion_once_and_lands
added: 2026-12-12
---
# The fast track's journey looks in the pull request's body for the criterion and the filed items

At bc8ef5428 on `main`, `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_fast_track.py`
ends with `total: collected 4, passed 2, skipped 0, failed 2`. Both failures are
`test_the_fast_track_checks_its_criterion_once_and_lands`, after its checks passed and its proposal
said green: `[clean]` stops at line 254, `assert f"1. {CRITERION}" in body`, and `[with-item]` at
line 245, `body.index("## Filed in the backlog")`, with `ValueError: list.index(x): x not in list`.
Since 50490429e the pull request's body is a short frame, and the criteria and the notes' items
are in the details, which the case does not read. The journeys level runs whole only each night on
`main` and before a release, so the full run of a release is red on it. The same cause as
`docs/backlog/five-journey-cases-look-in-the-pull-request-s-body-for-lines-its-short-frame-no.md`,
whose five cases are in `test_skeleton.py` and `test_review.py` and do not name these two.
