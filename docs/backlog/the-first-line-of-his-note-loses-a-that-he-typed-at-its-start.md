---
worth: later
where: src/lem/model/asks/file_said.py:plain
added: 2026-12-05
---
# The first line of his note loses a > that he typed at its start

his note '> as the review said' is written '> > as the review said', and plain(['> > as the review said', 'more']) gives 'as the review said\nmore'; removeprefix('> ').removeprefix('>') takes his own > too, on the base on every line

Seen outside the change by review round 1 of task note-reply-fault-holds-one (2026-12-05); the base commit has it.

Over the bar: it is the defect of criterion 2 of note-reply-fault-holds-one on his first line, where
that task fixed it on every later line; his own words reach the item with a character lost. Jev read
the earlier `worth: no` as over the bar (0.83), and the landing's second look agreed.
