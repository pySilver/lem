---
worth: later
where: src/lem/model/landing/mergeread.py:another_round
added: 2026-11-30
---
# Another round for a tip that already holds the new base loops with no end

Task A's tip T already holds origin's base Y, and its checks covered T. The merge agent reads the
proposal of T and answers `Base: another round.` `phases.opened` names `start`; `begin.again` keeps
the passed run, `base` records `onto` with no new tip, the checks still cover T, and `propose`
proposes T again and keeps the reads. `mergeread.another_round` matches the read by its tip, finds
the same "another round" for T, and names `start` again, so the landing goes round with no end and
no new run that could answer the read. The plan talk of the task
`moved-base-does-not-starve-a-task` found it (its question 1), in the code before that task.
