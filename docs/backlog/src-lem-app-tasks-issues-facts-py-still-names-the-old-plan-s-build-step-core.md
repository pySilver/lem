---
worth: later
where: src/lem/app/tasks/issues/facts.py
added: 2026-12-18
---
# src/lem/app/tasks/issues/facts.py still names the old plan's build step `core`

Criterion 2 says no docstring or comment in src/lem points to a plan; at the tip the module docstring ends 'they go into the port when `core` takes them.' (line 4), and `core` names only a build step of docs/plans/2026-11-25-lem-built-again.md (its note was notes/core.md), nothing in src/lem; the same repair commit dbf087a42 removed `core` as a pointer from cli/rules/ranged.py and board/inputs/ruff.toml, and tracker_gh_facts.py now reads 'when the port takes the methods that give them'; the base has the same word; the repair: 'they go into the port when it takes them.'

A must-fix of the change of task cut-the-docstrings, which review round 3 found (2026-12-18); the owner chose to merge the change with it open, filed as this item.
