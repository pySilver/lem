---
worth: later
where: src/lem/app/update/offer.py:planned
added: 2026-12-18
---
# the overlay says Lem is up to date when only Lem in Codex is behind and the Codex list does not read

The owner whose sidebar says Lem in Codex is behind clicks Update while a Codex list fails or passes its 60 s; codex_part gives no Codex install and a refusal, news finds every other install current, and planned returns None before it reads the refusal, so the overlay shows the up-to-date body; the sidebar's notice stays, and a click after Codex answers shows the update.

Seen outside the change by review round 2 of task board-update-waits-for-codex (2026-12-18); the base commit has it.
