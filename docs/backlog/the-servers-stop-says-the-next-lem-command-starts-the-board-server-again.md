---
worth: later
where: skills/lem/SKILL.md
added: 2026-12-05
---
# The server's stop says the next lem command starts the board server again

The bullet "The server's stop" of the plain words in `skills/lem/SKILL.md` says that after `lem
serve stop` "the next `lem` command of any session starts it again". Only `lem board`, `lem serve
ensure`, `lem serve restart`, the door commands and the SessionStart hook of the plugin start the
board server (`src/lem/board/ensure.py:ensure` and its callers). The owner asks his session to stop
the board's server; the session tells him, from that bullet, that the board comes back with his
next `lem` command; his next `/lem` word that runs no `lem board` or `lem serve ensure` leaves the
board down. `skills/lem/stages/status.md` said the same and was corrected by the polish pass of
task docs-and-site-after-plannotator. The same sentence stood in the row `serve stop` of the table
of words, which task fewer-lem-commands replaced by that bullet.

Seen by the lead of task docs-and-site-after-plannotator (2026-12-05).
