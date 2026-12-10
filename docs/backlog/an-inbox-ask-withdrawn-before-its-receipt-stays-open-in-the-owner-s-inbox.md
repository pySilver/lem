---
worth: later
where: src/lem/model/asks/kept.py:unsent
added: 2026-12-10
---
# An Inbox ask withdrawn before its receipt stays open in the owner's Inbox

A session of the task gift-note puts an Inbox ask (a fact the owner must give, past his yes) with
`lem ask put`. The ask and its idempotency key go on record, and the send reaches the owner's
Inbox, but the session stops before the receipt is written, so the ask has no receipt. The task is
then parked, and `lem ask close gift-note ASK --why "parked"` withdraws the ask: since it has no
receipt, `owed.settled` keeps the withdrawal's words as `held_withdrawal` until a receipt puts them
due (`model/asks/held.py`). But `kept.unsent` lists only an Inbox ask with no receipt whose
questions still wait, so no `lem ask show` and no pass of the board server sends the withdrawn ask
again, no receipt comes, and the withdrawal never runs. The question stays open in the task's
thread of the owner's Inbox; when he answers it there, no session reads his answer, since the ask
no longer waits. The moved ask of a talk has the repair (`moved.held_back`, which `kept.unsent`
sends again with its key); an ordinary Inbox ask has none.
