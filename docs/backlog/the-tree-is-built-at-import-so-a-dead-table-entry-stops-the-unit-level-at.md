---
worth: no
where: tests/unit/criteria/test_texts.py
added: 2026-12-11
---
# The tree is built at import, so a dead table entry stops the unit level at collection

With ("dead", "lem.cli.land.dead") added to the verbs of land, the module's TREE = shapes.tree() raises the not-whole refusal at collection and pytest stops the level before any case runs.

Seen outside the change by review round 1 of task suite-command-line (2026-12-11); the base commit has it.

Decided against: the level is red either way and the traceback names the missing module; only a maintainer meets it
