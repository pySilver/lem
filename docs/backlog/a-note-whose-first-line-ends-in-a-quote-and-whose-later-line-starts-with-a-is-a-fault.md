---
worth: later
where: src/lem/model/asks/file_said.py:quote_ends
added: 2026-12-05
---
# A note whose first line ends in a quote and whose later line starts with > is a fault

Under the heading `### 1. (line 14) Feedback on: "Verdict: filed."`, his note `He wrote "ok"`
then `> and I agree` is written as the lines `> He wrote "ok"` and `> and I agree`. Two lines then
end in a double quote with a `>` line right after them, so `quote_ends` gives two ends and `quoted`
raises the fault "in a form Lem does not read". His note never reaches its item, and each look of
`lem proposals list` names the reply again. The base read it as `('Verdict: filed.', 'He wrote
"ok"\nand I agree')`.

The heading's span, `(line 14)`, is one line, and `entries_of` has it as `first` and `last`: a
quote whose span is one line ends on its first line, so the span could choose the end before a
fault.

Seen by review round 1 of task note-reply-fault-holds-one (2026-12-05) as a should of that change:
its decision 4 chose a fault for a quote whose end two lines could each be, and criterion 2 made a
`>` on his later line his own, which this input meets. Over the bar: his words are held back, not
lost, but the input is a plain quote in a note of more than one line.
