---
worth: later
where: src/lem/board/views/panel/inbox.py:inbox_of
added: 2026-12-04
---
# With no tailnet address, a task's page gives no link to its Inbox thread, at the Mac too

A developer runs the Plannotator Inbox on his Mac and does not publish it over a tailnet. A task
of his waits for him, and its question went to the task's thread in the Inbox (a task's session
sends every question there since questions-on-plannotator). At the Mac he opens the task's page
on the board. The server's record says `running` and has no `tailnet_url`, with the `why` "no
tailnet address" (`addons/inbox/door.py`), so `inbox_of` takes `closed`: the page says "The Inbox
has no tailnet address, so the phone cannot open it." and gives no link to the thread. At the Mac
the Inbox's local address, `record.url`, opens that thread, and `opened` would link it there.
Seen by the builders of tasks 6 and 7 of questions-on-plannotator.
