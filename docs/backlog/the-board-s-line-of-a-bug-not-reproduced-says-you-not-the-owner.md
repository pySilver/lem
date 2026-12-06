---
worth: no
where: src/lem/board/views/panel/now_parts.py:FOUND
added: 2026-12-06
---
# The board's line of a bug not reproduced says you, not the owner

The task's large card on the board shows, for an investigation whose call is `not-reproduced`,
the line "Not reproduced: Lem asks you for one more fact" (`FOUND` of
`src/lem/board/views/panel/now_parts.py`). Three builders of one-question-one-place listed it,
since the rule of `AGENTS.md` says that a text for a person says "the owner". The board speaks to
the owner as "you" on every card: "You act" in `who_acts` of the same file, and "your Inbox" in
`src/lem/board/views/panel/held.py` and `src/lem/board/views/panel/ways.py`. So the line reads as
its page does.

Decided against: the board addresses the owner as "you" on every card, and this line matches it.
