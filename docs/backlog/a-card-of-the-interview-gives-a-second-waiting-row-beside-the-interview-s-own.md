---
worth: later
where: src/lem/model/owner/open_cards.py:folded
added: 2026-12-03
---
# A card of the interview gives a second waiting row beside the interview's own

A task is in its interview: its hold is `owner: interview`, and the interview's questions still
run (no ended span `interview`). The idle session puts one question of the interview on a card
through `ask-owner` (`skills/lem/stages/interview.md`, step 2). `lem waiting --task SLUG` then
gives two rows for that one question: the row keyed `held:SLUG` (`hold_rows` in
`src/lem/model/owner/held.py`, of kind `held` while the questions run) and the card's row keyed
`card:SLUG:ID` (`card_rows` in `src/lem/model/owner/open_cards.py`). `going_rows` in
`src/lem/model/owner/waiting.py` adds both, while the list has one row for each thing the owner
does. `folded` there takes a card into the criteria's row only once the questions ended, as the
task `one-row-for-criteria-question` asked.

Seen outside the change by the builder of task one-row-for-criteria-question (2026-12-03); the base commit has it.
