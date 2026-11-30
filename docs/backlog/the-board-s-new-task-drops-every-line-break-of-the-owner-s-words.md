---
worth: later
where: src/lem/board/acts/starting.py:named
added: 2026-11-29
---
# The board's New task drops every line break of the owner's words

The owner opens New task on the board and types an ask on three lines: "Fix the export", then
"- keep the gift note", then "- keep the order of the columns". He presses "Start the task".
`starting.named` runs `" ".join(words.split())`, so the task's ask is one line: "Fix the export -
keep the gift note - keep the order of the columns". The board's Request and the agent of the task
read that one line, and the list he typed is gone. The line that names his images comes after a
line break, so only his own words lose theirs. The slug can still come from the words on one line.
