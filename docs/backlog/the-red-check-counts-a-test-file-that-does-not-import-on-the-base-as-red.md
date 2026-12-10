---
worth: later
where: src/lem/model/landing/checks_red.py:NOT_STARTED
added: 2026-12-08
---
# The red check counts a test file that does not import on the base as red

`lem criteria red` counts a test whose file does not import on the base commit as red. `NOT_STARTED`
in `src/lem/model/landing/checks_red.py` holds only the exits 126 and 127, so a test run on the
base that ends with exit 1 and "not collected 1" (an import of a module the branch adds) is taken as
a test that fails on the base. On 2026-12-08, in the task one-contract-autonomous-from-the-start,
six criteria's test lines passed the red check this way before the task's report 8 repaired the
tests, so the check took as the proof of a criterion a test that never ran its cases on the base.
