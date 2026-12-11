---
worth: no
where: tests/unit/owner/alone_world.py:sent_as_before
added: 2026-12-11
---
# No test calls sent_as_before of the owner's alone world

`tests/unit/owner/alone_world.py` defines `sent_as_before(world, slug)`, which writes an ask of
Lem 0.4.23 and its receipt, and no test calls it: `git grep sent_as_before` finds only its
definition, on the branch `feat/question-page-is-the-inbox-thread` and on its base 2c698fcc4.

Decided against: only a reader of the tests meets it.
