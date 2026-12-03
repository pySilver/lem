---
worth: later
where: src/lem/app/landing/item_carry.py:gathered
added: 2026-12-01
---
# A run of the checks on the tip file made drops the items after the review, so the review no longer covers it

A task's review reads tip T1. Lem's `file` commits the backlog item the review found, as T2, and
`filing.py` adds the item's path to `items_after` of the `Checked` of T1. A run of the checks then
runs on T2 with no rebase. That run writes a new `Checked` with tip T2 and no `items_after`. On the
next look at the world, `item_carry.gathered` returns at once (`not checked.items_after or tip ==
checked.tip`), so `World.item_chain` is empty, and `review_cover.covers` finds no cover for the
review of T1: T1 is not the tip, no rebase carried it, and `world.items_from(T2)` is false.
`review.holds` then asks for a new review of a change the review already read, which costs a full
run of the reviewers, and the proposal after it ends the owner's approval because no review covers
the change. Read in the code on 2026-12-01, and again on 2026-12-03; no test runs this path to its
end.
