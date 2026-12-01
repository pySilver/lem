---
worth: later
where: src/lem/app/asking/saved.py:keep
added: 2026-12-01
---
# A first yes on a session card carries no mark of the criteria it showed

The interview's step 6 puts the criteria to the owner on a page through `ask-owner`
(`skills/lem/stages/interview.md`). The card keeps the digest of the page's HTML
(`saved.keep`, `Question.digest` of topic `card`), not of `criteria.md`. On his yes the session
runs `lem criteria approve SLUG --file criteria.md` with no `--shown`, and no change of the
criteria is on record yet, so `approve` has no mark to compare. A `criteria.md` edited between
the page and the yes is approved as his.

After a change of the criteria the record holds the mark, and `approve` checks it
(`stopped.page_mark`). The board's own button passes the mark of the file it showed. Only the
first yes through a session card has the gap.

Found by a review of the branch `repair/three-gates` (GPT 6.2 Sol, 2026-12-01). Left as an item
because the repair is more than a small change: the card's form (`app/asking/shape.py:Card`)
gets the mark of the criteria file it showed, the command that saves a card takes the file, the
`lem-ask` skill and the interview's step 6 pass it, and `approve` finds the newest answered card
of the task that showed the criteria and compares. That touches the ask command and its skill,
which belong to every page, not only the criteria's.
