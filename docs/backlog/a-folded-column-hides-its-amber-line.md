---
worth: later
where: skills/lem/assets/board.css:.col.folded .col-line
added: 2026-12-01
---
# A folded column hides its amber line

On a computer the owner can fold a column of the Tasks view. A folded column shows only its name,
turned on its side: `.col.folded .col-line { display: none }`. The line under "Checks and review"
that says "1 not green" in amber is then out of view, and so is the amber "not green" chip of a card
in a folded "Waits for you". The task that made the column lines (pull request 149) said in its ask
that a pull request that is not green is "never folded away".

The merge agent's read of pull request 149 named it, and the builder offered the repair: an amber
dot on the head of a folded column whose line holds an amber part. The owner merged the pull request
as it was on 2026-12-01 and sent the dot here. The fold is his own act, so nothing is hidden that he
did not hide.
