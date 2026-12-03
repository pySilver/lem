---
worth: no
where: tests/unit/board/views/test_cases_merge.py
added: 2026-12-03
---
# The cases of the merge say each names its old case and some name none

The module docstring of `tests/unit/board/views/test_cases_merge.py` says that each test names
the old case it stands for, while several of its older cases name none. A reader who looks for the
old case of such a test finds no name.

Decided against: only a reader of the code meets it
