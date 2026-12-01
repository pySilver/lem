---
worth: later
where: src/lem/model/owner/held.py:card_rows
added: 2026-11-30
---
# Criteria asked on a card give two waiting rows for one question

On 2026-11-30 the criteria of `probe-folder-stays-off-workspaces` waited for the owner's yes, asked
on a card in the task's live session. `lem waiting --task probe-folder-stays-off-workspaces` then
gave two rows for that one question: the criteria row of the owner's hold, keyed
`held:probe-folder-stays-off-workspaces` (`hold_rows` in `src/lem/model/owner/held.py`), and the
card row of the same question, keyed `card:probe-folder-stays-off-workspaces:ID` (`card_rows`
there). `going_rows` in `src/lem/model/owner/waiting.py` adds both, while the module's docstring
says the list has one row for each thing the owner does.
