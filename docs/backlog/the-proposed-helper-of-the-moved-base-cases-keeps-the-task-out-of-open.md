---
worth: no
where: tests/unit/landing/test_moved_base.py:proposed
added: 2026-12-03
---
# The proposed helper of the moved base cases keeps the task out of open

The helper `proposed` of `tests/unit/landing/test_moved_base.py` sets the landing's phase to
`open` with a new proposal, and keeps the task's status as the record had it, `landing`, while a
real `lem land propose` moves the task to `open`. A case that steps through a round with the
helper reads the due step of a task whose status is still `landing`; a rule that differs between
the two statuses goes untested by those cases.

Decided against: only a reader of the code meets it
