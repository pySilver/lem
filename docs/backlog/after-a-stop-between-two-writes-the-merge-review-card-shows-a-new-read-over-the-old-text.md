---
worth: no
where: src/lem/board/views/panel/review.py:review
added: 2026-12-03
---
# After a stop between two writes the merge review card shows a new read over the old text

Task A's proposed tip T has a read R1 on record, and `merge-review.md` holds R1's text. A fresh
merge agent answers with R2. `lem land merge-review` writes R2 into the task's record, then writes
its text into `merge-review.md` (`src/lem/app/landing/mergeread.py:act`). When the process stops
between the two writes, the merge review card of the task panel shows R2's header and `why`, from
the record, over R1's text, from the file, until the next read writes the file again.

Decided against: only a process that stops between two writes meets it, and the next read repairs it
