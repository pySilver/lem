---
worth: no
where: tests/unit/cli/reading.py:texts
added: 2026-12-12
---
# The scan of the texts for command lines has no caller

texts, prose, spans, is_call, marked, mark_line and the constants only they read have no caller on the base 66cc3a848 or the tip; the docstring says so

Seen outside the change by review round 2 of task tests-cut-to-breaks-worth-catching (2026-12-12); the base commit has it.

Decided against: only a reader of the tests meets it, and the docstring names it
