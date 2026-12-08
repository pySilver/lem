---
worth: no
where: src/lem/board/templates/task/overview.html
added: 2026-12-07
---
# An empty line stands under the important decisions link in the card What we are building

On a task's panel of the board, the card "What we are building" (the block of `tab.building` in
`src/lem/board/templates/task/overview.html`) is a flex column with a gap of 8 px. Its line "no
backlog item filed" is a `<p>` that keeps the browser's own margins, so an empty line stands
between it and the link "5 important decisions wait for a look" above it, at 1280 px and at
375 px. Seen in the screenshots `media/panel-before.png` and `media/panel-after.png` of the task
board-clock-icon-and-decisions-link, 2026-12-07.

Decided against: a gap of one line that leaves every line of the card in its order and whole.
