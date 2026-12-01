---
worth: later
where: src/lem/model/task/first_steps.py:fast
added: 2026-12-01
---
# The first line says he did not approve a criterion that he approved

A task on the fast track is read with `--someone-else --wait criteria`. The owner types y, and
`lem criteria approve SLUG --file criteria.md` puts `by: owner` on record. After that the
`first_line` of `lem task show SLUG` says "Nothing waits for you but the pull request, which calls
you: you did not approve its criterion." `fast` reads only `shape.someone_else` and the status,
never who approved. Seen on criteria-wait-line-says-it-waits on 2026-11-30: its pull request was
green and the merge agent merged it, so the line was false and nothing else followed from it.

The task first-line-sees-owner-approval built the repair: commit 3b0bd265e on the branch
`fix/first-line-sees-owner-approval`, 12 lines of `fast` that read the newest approval, with two
unit cases (676 passed in `tests/unit/task` and `tests/unit/sessions` on its base). Its landing
stopped at the bar for one `# fmt: skip` in a test, which took the task to the standard track and
an interview. The owner dropped it on 2026-12-01 with release 0.4.6, which stops tasks begun on
0.4.4. A repair takes that commit onto the base of its day; `tests/unit/task/test_queue.py` has
changed since.
