---
worth: no
where: src/lem/model/criteria/headings.py:FIX
added: 2026-12-11
---
# The fix of a refused heading of criteria names The whole feature as if every feature needs it

A criteria file whose part headings are wrong, such as a heading `### save-endpoint: the server
saves an item` with no criterion under it, is refused with the fix of `FIX`: "in criteria with
headings, each criterion is under one ### heading, one for each part and ### The whole feature,
each heading once and with a criterion under it". Since the task lem-proposes-the-split, `lem task
split` takes a feature whose every criterion belongs to a part, with no `### The whole feature`
heading (`model/task/parts.py`, whose `FORM` says "when there is one"), so this fix reads as if
that heading were required. A lead that follows it adds a heading the split does not need. Seen by
the polish pass of lem-proposes-the-split (2026-12-11).

Decided against: only an agent reads the fix, and a heading the owner did not approve is refused by the split with the criterion it moved
