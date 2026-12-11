---
worth: no
where: tests/unit/addons/flow/told.py
added: 2026-12-11
---
# A helper module of the unit level that no test imports

`tests/unit/addons/flow/told.py` is a helper module of the unit level that no test file imports:
the test files of `tests/unit/addons/flow/` import `release_0426`, `runs` and `test_corrections`
of that folder, and a search of `tests/` finds no import of `told`, so its code runs in no case.

Decided against: only a reader of the tests meets it, and the open task tests-cut-to-breaks-worth-catching deletes the file.
