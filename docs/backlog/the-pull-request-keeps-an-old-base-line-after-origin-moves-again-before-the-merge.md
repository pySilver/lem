---
worth: no
where: src/lem/app/landing/merge_text.py:edited
added: 2026-11-30
---
# The pull request keeps an old base line after origin moves again before the merge

Task A proposes on checks that ran on `main` at X while `main` is at Y; its pull request says "The
checks ran on `main` at X; `main` is at Y now." Before the merge, `main` moves to Z. At the merge,
`merge_text.edited` edits GitHub's body with the merge agent's lines and the moved base's line
only, and does not render the text again, so "`main` is at Y now" stays in the pull request
though `main` is at Z. The line is right again at the next proposal.
Decided against: the merge agent's review, which goes into the same text, names every commit that moved up to the base it read
