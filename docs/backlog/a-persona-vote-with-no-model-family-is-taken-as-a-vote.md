---
worth: no
where: src/lem/model/decisions/ladder.py:one_pair
added: 2026-12-11
---
# A persona vote with no model family is taken as a vote

`lem decisions log SLUG --by personas --chose A --vote "Ania=A" --vote "Bob=A"` takes both votes,
though neither has the form `PERSONA, FAMILY=OPTION` that `VOTE` of
`src/lem/model/decisions/log.py` asks for. `one_pair` accepts a label with no comma, and
`ladder.voter` reads it as a persona with an empty name in the family `ania` or `bob`, so two
labels with no model family settle the decision as two votes.

Seen by the builder of task 3 of small-landing-defects-from-the-suite-designs (2026-12-11).

Decided against: only the lead types the votes, and `stages/ladder.md` gives it the form with the family
