---
worth: later
where: src/lem/app/landing/trim_carry.py
added: 2026-12-18
---
# The trim takes a named entry without a check that the branch added it

A repair builder after a review whose out_of_reach wrongly names a base test or row (test_x[base]) deletes it; the trim proves only named lines went and the review's cover carries the commit, so the pull request stays green with a base test gone; the review is told to name only tests the branch adds, and the merge agent reads the diff.

Seen outside the change by review round 1 of task fewer-tests-shorter-docstrings (2026-12-18); the base commit has it.
