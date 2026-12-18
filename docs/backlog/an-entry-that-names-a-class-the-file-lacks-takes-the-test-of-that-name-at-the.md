---
worth: later
where: src/lem/model/landing/trim_tests.py:found
added: 2026-12-18
---
# An entry that names a class the file lacks takes the test of that name at the top of the file

A review that names TestCart::test_x in a file whose only test_x is at the top of the file lets a repair builder delete that top-level test: found falls back to it, and the trim is held under the review's cover; the base does the same for a whole-test entry, and it needs a review record with a wrong class name.

Seen outside the change by review round 2 of task fewer-tests-shorter-docstrings (2026-12-18); the base commit has it.
