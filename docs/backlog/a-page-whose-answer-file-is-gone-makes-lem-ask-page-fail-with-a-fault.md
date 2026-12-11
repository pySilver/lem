---
worth: no
where: src/lem/adapters/plannotator_process.py:decision
added: 2026-12-11
---
# A page whose answer file is gone makes lem ask page fail with a fault

An annotate page of an ask has no end on record, its program is gone, and the `answer.json` beside
its `question.md` in the ask's folder is gone too (the folder removed by hand, or its files lost).
`lem ask page` for any ask of that task checks that no other page runs (`page_start.none_runs`),
which calls `page_stop.runs`, then `PlannotatorEnds.annotated`, then `plannotator_process.decision`.
`decision` reads `files.answer` with no guard, so `FileNotFoundError` ends the command as a fault
(exit 3) with a traceback in `lem.log`, while `runs` catches only `Unanswered`. `decided` in the
same module guards the same read and returns False.

Decided against: only a page whose own files were removed by hand meets it.
