---
worth: no
where: src/lem/model/asks/file_said.py:plain
added: 2026-12-05
---
# The first line of his note loses a > that he typed at its start

his note '> as the review said' is written '> > as the review said', and plain(['> > as the review said', 'more']) gives 'as the review said\nmore'; removeprefix('> ').removeprefix('>') takes his own > too, on the base on every line

Seen outside the change by review round 1 of task note-reply-fault-holds-one (2026-12-05); the base commit has it.

Decided against: one > mark at the start of his note is lost and his words stay
