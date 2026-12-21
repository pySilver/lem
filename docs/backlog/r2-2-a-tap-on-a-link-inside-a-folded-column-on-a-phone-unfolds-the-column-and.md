---
worth: later
where: tools/board-kit/controllers/fold.js:column
added: 2026-12-21
---
# r2.2 a tap on a link inside a folded column on a phone unfolds the column and does not open the link

the owner folded Waits for you in this browser and then opens the board at phone width, where board.css shows a folded column's body; his tap on See all waits, or on a card's link in that column, reaches the section's click->fold#column, which calls preventDefault for every click inside a folded column and unfolds it, so he stays on Tasks; the base does the same for every card link; a second tap opens the link

Seen outside the change by review round 2 of task link-to-the-current-waits (2026-12-21); the base commit has it.
