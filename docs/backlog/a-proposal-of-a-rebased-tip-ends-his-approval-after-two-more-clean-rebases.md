---
worth: later
where: src/lem/model/landing/carry.py:proposed_carries
added: 2026-11-30
---
# A proposal of a rebased tip ends his approval after two more clean rebases before the next proposal

With a review of T and a proposal of T1 (T rebased once, his approval standing), origin moves twice and base makes R2 then R3 with no conflict; at R3 carry.source gives T, which is not proposed.tip T1, based.before is R2, and item_carry.proposed finds no chain from T to T1, so proposed_carries is false and the proposal ends his approval; the base commit does the same

Seen outside the change by review round 1 of task approval-stands-through-clean-rebase (2026-11-30); the base commit has it.
