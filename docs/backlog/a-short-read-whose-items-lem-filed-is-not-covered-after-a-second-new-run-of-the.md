---
worth: no
where: src/lem/app/landing/item_carry.py:starts
added: 2026-12-11
---
# A short read whose items Lem filed is not covered after a second new run of the checks

Review A, Lem's item B, a failed run and new checks on B, a short read at B whose defect Lem files as C, then a failed run and new checks on C: starts gives A (carry.newest skips reads of of resolution), so filed_since does not take the short read at B and a new review of the change is due; the base gives the same STALE

Seen outside the change by review round 1 of task green-again-after-a-backlog-only-tip (2026-12-11); the base commit has it.

Decided against: it needs two failed runs on two of Lem's item commits in a row, and it costs one review round, never a wrong green
