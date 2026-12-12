---
worth: no
where: tests/contract/gh_standin.py
added: 2026-12-12
---
# Five stand-in modules have no importer or launcher on the base or the tip

tests/contract/gh_standin.py, tests/contract/gh_issues_standin.py, tests/contract/agterm_standin.py, tests/contract/plannotator_program.py and tests/browser/site_server.py have no reference outside themselves at 66cc3a848 and at 0d5959dd5; the tests that launched them were gone before the base

Seen outside the change by review round 2 of task tests-cut-to-breaks-worth-catching (2026-12-12); the base commit has it.

Decided against: only a reader of the tests meets a module that no test runs
