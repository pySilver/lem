---
worth: later
where: src/lem/board/views/criteria/glance.py:changed
added: 2026-12-14
---
# The Criteria overview counts criterion positions, not distinct criteria

With approved criteria A, B and C, a removal of criterion 1 (A) and then of criterion 1 again (B, now at position 1) gives len({one.criterion for one in changes}) = 1, so the verdict says 1 changed after while the fold shows two removals.

Seen outside the change by review round 2 of task artifacts-shows-one-map (2026-12-14); the base commit has it.
