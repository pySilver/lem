---
worth: no
where: src/lem/addons/proposals/planning.py:passed_items
added: 2026-12-05
---
# A verdict run again writes its passed item whole and drops the owner's notes in it

The retro's reviewer runs `lem proposals verdict` on `night of 2026-12-06 #1` and `#2`, which
pass into one item of the area `board`, and a cut-off stops the run after the item's write and
before the verdicts are on record. The next retro's reviewer judges the same two proposals again.
`passed_items` finds the item of that set of proposals in `existing` and writes its text whole
again from `item_text.passed_text`, so a part that the item held after the first write, such as
`## The owner's notes` (`addons/proposals/note_items.py`), would be gone.

Decided against: no note reaches such an item today. A note comes only through a told file, and
`lem proposals tell` writes a told file of a record only when every proposal of it has a verdict
on record (`told_plan.held_of`), so the proposals of a cut-off run are held and their item gets
no note before the retry.
