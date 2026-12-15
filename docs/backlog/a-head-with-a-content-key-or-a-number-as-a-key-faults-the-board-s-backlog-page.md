---
worth: later
where: src/lem/board/views/backlog/head.py:parse
added: 2026-12-15
---
# A head with a content key or a number as a key faults the board's backlog page

An item of docs/backlog whose head holds content: x or 1: x makes frontmatter.loads raise TypeError, which parse does not catch (only yaml.YAMLError and ValueError) and read.entry does not catch (only OSError), so the backlog page's read fails in place of the item that says it cannot be read; the base has the same code

Seen outside the change by review round 3 of task backlog-counts-only-its-folder (2026-12-15); the base commit has it.
