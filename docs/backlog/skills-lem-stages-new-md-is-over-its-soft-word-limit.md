---
worth: no
where: skills/lem/stages/new.md
added: 2026-12-10
---

# skills/lem/stages/new.md is over its soft word limit

`skills/lem/stages/new.md` counts 8,006 words by `tests/words.py`, against its soft limit of 6,964
in `tests/unit/texts/word_limits.toml` and its ceiling of 13,928. It counted 7,301 on the base
commit 589c3d8ce, before the task after-order-asks-which-task added the read of an autonomous
request's order at the open. Every session that opens a task reads the whole file.

Decided against: the limit is soft by the owner's word of 2026-12-07, the count stays under its
ceiling, and the landing level names the soft band on its last line.
