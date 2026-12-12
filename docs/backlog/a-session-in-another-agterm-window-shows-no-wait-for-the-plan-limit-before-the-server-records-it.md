---
worth: no
where: src/lem/app/sessions/listing.py:read_now
added: 2026-12-13
---
# A session in another agterm window shows no wait for the plan limit before the server records it

The session of `export-notes-in-order` runs in a second agterm window, not in the window of the command that lists the sessions. At 15:10 its turn ends on the plan limit. `lem session list` reads its signs only while `look.shown.carries` finds the pane in the command's window, so its `limit` is null and `waits_of` finds no wait for it until the board server's look, which reads every window, writes the session into the record of the wait (`plan-limit.json`). Until that look, the card of `export-notes-in-order` shows no chip of the plan limit.

Decided against: the chip is missing only until the board server's next look, which records the wait from any window.
