---
worth: later
where: tools/board-kit/controllers/tip.js
added: 2026-12-10
---
# The short words of two stage bands that begin minutes apart print over each other on the time card

On the time card of a task whose stages begin minutes apart (stage T1 at 09:50 and stage T2 one minute later, both wide), the short words of the two stage bands print over each other and read "TT2". The fit of the tip's script hides a band's label only when the label is wider than its own band, and each band puts its label 8 px from its own left edge, so two wide bands that start close together each keep a label at nearly the same place.

Seen by the builders of task a-tester-writes-the-tests (2026-12-10) in the picture of its time card; the base commit has it.

The owner reads the time card on the board, and a garbled label such as "TT2" names no stage; the landing of a-tester-writes-the-tests called it over the bar for that reason.
