---
worth: later
where: tools/board-kit/controllers/update.js
added: 2026-12-20
---
# an earlier Update request can replace the answer of a later one

while a Codex list is slow, the owner opens Update, closes the overlay and opens it again; the second request answers first and its body shows, then the first one ends and writes its body or its error over it, since both write the same element and nothing checks which load is current; a third open shows the right body

Seen outside the change by review round 2 of task show-local-board-facts (2026-12-20); the base commit has it.
