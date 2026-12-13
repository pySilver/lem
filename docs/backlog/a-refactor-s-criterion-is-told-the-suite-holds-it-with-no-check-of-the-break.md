---
worth: later
where: agents/lem-tester.md
added: 2026-12-13
---
# A refactor's criterion is told the suite holds it, with no check of the break

Rule 2 of "The rules of a test" in `agents/lem-tester.md`, and step 1 of
`skills/lem/stages/plan.md`, give a criterion whose change keeps behavior (a rename, a version
bump, a refactor) the line `- no test: the change keeps behavior; the suite holds it`, with no
check that the suite holds it. The same rule's part "The break first" (the owner, 2026-12-12)
asks a writer of a test to break the code first, and to write a new test when no test on the base
catches the break. So a refactor whose change reaches a topic gets two answers. In task
one-order-rule-for-the-merge-line-and-the-queue (2026-12-13), a refactor of the merge line's
order, a break of each of its criteria 1, 2, 3 and 5 passed every test on the base (834 and 942
cases in the plan talk), so "the suite holds it" was false. Rule 1 also refuses a test that
passes on the base, which leaves a refactor that adds no new unit no form for a test of a
behavior that is already there. The plan talk held the question twice, and the ladder had to
decide it (that task's decision 13): unit cases of the task's new module, which fail on the base
only by an import error.
