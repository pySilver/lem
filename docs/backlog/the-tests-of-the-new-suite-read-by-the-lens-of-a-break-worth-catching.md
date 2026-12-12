---
worth: later
where: tests/
added: 2026-12-11
---
# The tests of the new suite read by the lens of a break worth catching

The task tests-cut-to-breaks-worth-catching reads each test function on `main` at 2d18132a2, 1,873
of them by the AST count of `def test_*`, and keeps one only when it catches a break of a topic of
`flow.topics`, reads a record of the release before (the two-release rule), or is a guard that
`docs/rulings/history.md` names; every other test goes
(`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching.md`). It does not read the tests that
`feature/new-suite-from-the-merged-list` and its part branches write from the merged list of
2026-12-08: the owner's pick of 2026-12-11 was "Main now, the suite later — a second task reads the
suite branch after its last part".

So when the suite's last part lands on `main`, its tests have been read by no one against that
lens. A landing then runs each of them, whether or not it guards a break worth catching.

The read is the queued Lem task `suite-tests-read-by-the-lens`, queued after
new-suite-from-the-merged-list. It starts after the suite's last part lands, and reads each test
that the suite brought to `main` by the same chart, with the scripts and the record's form of
`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/` (`inventory.py`, `check_record.py`), and
deliberate breaks that show a kept test still fails for each topic. This item leaves the backlog
when that task lands.
