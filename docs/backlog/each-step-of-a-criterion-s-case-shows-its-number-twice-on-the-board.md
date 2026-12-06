---
worth: later
where: src/lem/model/criteria/lines.py:worded
added: 2026-12-06
---
# Each step of a criterion's case shows its number twice on the board

On the board, task docs-and-site-after-plannotator, tab "Criteria and decisions", the open
criterion 3 shows each step of its case as "1. 1. The Mac mini …", then "2. 2. …". The parser
keeps each step line whole with its own number (`worded` stores `line.strip()` for a line that
`STEP` matches), and the `cases` macro of `src/lem/board/templates/task/criteria.html` puts each
step in an `<ol class="case">`, which numbers it again. A label between two runs of a case
("After:") becomes a numbered step of that list too. Every criterion with a case shows this, in
the tab the owner reads before his yes.
