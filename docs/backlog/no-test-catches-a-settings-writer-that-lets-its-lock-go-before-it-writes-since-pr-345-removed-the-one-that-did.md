---
worth: later
where: tests/unit/settings/test_set.py
added: 2026-12-19
---
# No test catches a settings writer that lets its lock go before it writes, since PR 345 removed the one that did

Task tests-cut-to-breaks-worth-catching (PR 345) removed
`test_two_writers_at_once_each_keep_the_others_line` from `tests/unit/settings/test_set.py`, with
the reason "the same break as
`test_a_second_writer_waits_for_the_lock_and_keeps_the_first_ones_line`", and both of its reviews
held the removal: "the removed one adds only more threads". The removed test is absent on
`origin/main`.

In task test-cuts-checked-against-their-break on 2026-12-19, four fresh testers each judged that
removal, and each found a break of `src/lem/settings/edit.py:applied` whose lock ends before the
write, one line of indentation. On a stand-in of that break the removed test failed 19 of 20 runs
and the kept test none of 20; on the patch `breaks/break-1-lock-ends-before-the-write.patch` the
removed test failed 5 of 5 runs and the kept test passed 3 of 3
(`cuts/pr345-two-writers/report-today.md` and `measurement.md`, row 6, in that task's directory).
With that break, two `lem settings set` calls at once lose one of the owner's lines with no error,
which is the topic "Lem writes over something of the developer's: ... his settings" of
`flow.topics`, and no test on `main` fails.
