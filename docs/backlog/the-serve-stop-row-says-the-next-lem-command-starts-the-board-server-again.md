---
worth: later
where: skills/lem/SKILL.md
added: 2026-12-05
---
# The serve stop row says the next lem command starts the board server again

The row `serve stop` of the table of words in `skills/lem/SKILL.md` says that after `lem serve
stop` "the next `lem` command of any session starts it again". Only `lem board`, `lem serve
ensure`, `lem serve restart`, the door commands and the SessionStart hook of the plugin start the
board server (`src/lem/board/ensure.py:ensure` and its callers). The owner types `/lem serve stop`;
the session tells him, from that row, that the board comes back with his next `lem` command; his
next `/lem` word that runs no `lem board` or `lem serve ensure` leaves the board down.
`skills/lem/stages/status.md` said the same and was corrected by the polish pass of task
docs-and-site-after-plannotator; the row was left because the open task fewer-lem-commands changes
the lines beside it.

Seen by the lead of task docs-and-site-after-plannotator (2026-12-05).
