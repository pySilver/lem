---
worth: later
where: src/lem/model/landing/carry.py:latest
added: 2026-12-06
---
# A clean rebase after two unusable answers of the merge agent starts a fresh read for his merge

A task's tip T1 is proposed on base X. The merge agent answers twice with no verdict on its first
line, and the base did not move, so `merge_said.unrecorded` settles the second answer as a read
with `attempts` 2 and no verdict: the merge goes to the owner. He says merge. Origin's base moved
to Y in the meantime, so Lem refuses the merge and keeps his approval. `base` rebases T1 onto Y
with no conflict, to T2, and the checks pass. The proposal of T2 keeps his approval: git's merge of
T1 onto Y is the tree of T2 (`carry.proposed_carries` with `Facts.approved_onto`).

No read goes with it. `carry.latest` gives None for a read with no verdict, so
`carry.read_carries` carries nothing onto T2, and no read of T2 is on record. `phases.opened` then
finds no read that covers T2 on Y and none kept there (`merge.kept`), and names `merge-review`; the
board's row waits on `reads` (`merging.proposed_wait`), ahead of his approval that stands. A fresh
merge agent reads T2 before the board's server merges it. His ruling says that a merge that is his
stays his when origin's base moves, and that no fresh read of the merge agent runs for it
(2026-12-03, 2026-12-05). Here one runs, and his merge waits for it.

The task `approval-stands-through-a-clean-rebase` (2026-12-06) left this case out of its change,
since a read carries only with its real verdict, and main did the same before it over a review's
carry.
