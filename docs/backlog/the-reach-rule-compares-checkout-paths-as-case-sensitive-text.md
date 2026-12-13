---
worth: later
where: src/lem/hooks/reach_place.py:inside
added: 2026-12-13
---
# The reach rule compares checkout paths as case-sensitive text

on a case-insensitive volume, realpath of the main checkout's path in another case keeps that case and the file exists, so inside() sees it outside the checkout and the write goes through

Seen outside the change by review round 1 of task codex-seats-must-fix-left-open (2026-12-12); the base commit has it.
