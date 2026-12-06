---
worth: yes
where: src/lem/model/landing/begin.py:line_of
added: 2026-12-06
---
# A new round of an open task says "the base moved" when a gap or a repair started it

`line_of` writes "the base moved: the checks run again" for every new round of a task in `open`
that is not conflicting and not called careful. A round that the merge agent's gap started, or a
repair after a must-fix, gets the same line, and the board and the journal show it as a base move.

The run of one-question-one-place (pull request 226) on 2026-12-06:

1. 10:40 UTC: the merge agent's read of `f4a46e223` says `call` with a gap (the `stopped` line of
   `lem ask page`), and its builder commits the fix.
2. 11:06: the new round's state line is "the base moved: the checks run again". The base had not
   moved for that round; the gap's commit started it.
3. 11:33: the checks end with "origin's base moved to 1535c5d9c with a conflict": this one is a
   real base move.

What a reader gets wrong: counting the line as base moves. The maintaining session did, and told
the owner that a moved base had cost four runs of the checks that day, when at least one of the four
was a gap's round; it then proposed a skip of the second run after a safe base read, which the
merge agent's `Base: safe.` read already gives (`a-merge-train-for-the-tasks-that-wait-to-merge.md`).

Fix: `line_of` names what started the round (the merge agent's gap, a repair the session started
over, the owner's careful word, a base that moved), from the record the start already reads; a test
for the gap's round.

Surfaced by the maintaining session on 2026-12-06, from the journal of one-question-one-place.
