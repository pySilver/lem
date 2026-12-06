---
worth: no
where: tests/fakes/outside.py:FakeJudge
added: 2026-12-06
---
# The fake judge counts both kinds of Jev's call in one list

In `tests/fakes/outside.py`, `FakeJudge.same_items` (is an item of the backlog the same defect)
and `FakeJudge.over_bar` (is the defect over the bar) both append the defect to the one list
`FakeJudge.asked`. A test of `lem land file` whose judge gives 0.77 for an item and names no alike
item finds two entries of that defect in `asked`, one for each kind of call. So a test that wants
to show that `over_bar` was called once across `file` and `propose` cannot count `asked` alone:
it has to tell the two kinds apart by another fact, and a count that mixes them passes or fails
for the wrong call.

Seen by the builders of task jev-worth-before-the-last-review, and filed by its polish pass
(2026-12-06).

Decided against: only a writer of a test meets it, and no test of today counts the wrong kind.
