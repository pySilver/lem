"""`BEFORE`, the release just before this one: the release whose records this release still reads
(AGENTS.md, "a change of the form of a record takes two releases").

The code of Lem names no release before since no release stops a task (the owner's ruling of
2026-12-08, "The task runs on"), so the suite keeps it here. A release moves it (AGENTS.md, "A
release") with `.venv/bin/python -I -B tests/unit/store/move_before.py RELEASE`, which also takes
the three files of `records/` again with the code of the tag `vRELEASE`; C087 of
`test_release_before.py` fails when a release forgets to, and C084, X024 and C085 of
`test_release_pair.py`, X027 of `tests/contract/test_settings_source.py`, and, through
`before_tree.py` and the fixture `release_src` of `tests/contract/conftest.py`, the cases of `tests/contract/test_open_line_read_by_release.py`,
`tests/contract/test_split_read_by_release.py`, `tests/contract/test_review_read_by_release.py`,
`tests/contract/test_explainer_read_by_release.py` and
`tests/contract/test_again_read_by_release.py` read the tag it names.
"""

BEFORE = "0.4.32"
