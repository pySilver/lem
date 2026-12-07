---
worth: no
where: skills/lem/assets/board.css:.ring-center
added: 2026-12-07
---
# The words plan tasks touch the stroke of the progress ring

The Progress card's ring is 80 px wide (`.ring-wrap` and `.ring` in
`skills/lem/assets/board.css`), and the small words under its number (`.ring-center span`, "plan
tasks", at `var(--text-xs)`) take nearly its whole inner width. In the pictures of the card taken
in the task progress-steps-fit-a-phone on 2026-12-07, at 390 px and at 1440 px, "plan tasks"
touches the ring's stroke on both sides, in the narrow card and in the wide one.

Decided against: the words still read in full; only the gap to the stroke is gone.
