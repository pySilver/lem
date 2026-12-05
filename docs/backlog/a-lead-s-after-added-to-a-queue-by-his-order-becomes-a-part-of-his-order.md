---
worth: no
where: src/lem/model/task/read.py:queued
added: 2026-12-05
---
# A lead's --after added to a queue by his order becomes a part of his order

gift-note queued after first (building) by the order 'after first', read with --after first --after third, keeps the order over both; after first lands and while third builds, a read with no --after is refused with order, as on the base

Seen outside the change by review round 2 of task met-order-lifts-the-queue (2026-12-05); the base commit has it.

Decided against: it needs a lead that adds its own need to a queue the owner ordered, which no task has shown, and the refusal asks his word, never takes his order without him
