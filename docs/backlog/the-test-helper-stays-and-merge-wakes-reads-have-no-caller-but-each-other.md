---
worth: no
where: tests/unit/landing/moved_owner.py:stays
added: 2026-12-12
---
# The test helper stays and merge_wakes.reads have no caller but each other

The helper `stays` in `tests/unit/landing/moved_owner.py` checks that the merge agent's read of a
moved base is due for a merge that is the owner's, through `merge_wakes.reads`. No test calls
`stays`: its sibling `stays_his` is called, `stays` is not, on the base bb79ec641 too.
`merge_wakes.reads` in `src/lem/board/duties/merge_wakes.py` has no caller but `stays`, so the two
live only for each other: the merge duty's wake reads `own_step` and `unrested`, never `reads`.
Decided against: only a reader of the code meets it
