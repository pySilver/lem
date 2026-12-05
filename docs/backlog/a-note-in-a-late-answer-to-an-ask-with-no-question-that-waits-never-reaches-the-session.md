---
worth: later
where: src/lem/app/asks/inbox_thread.py:unhandled_of
added: 2026-12-05
---
# A note in a late answer to an ask with no question that waits never reaches the session

The ask 2 of the task export-notes holds the one question "Which export form?" with the options A
and B. The owner picks A on the page at the Mac, and the withdrawal of the question in the Inbox
stays due because the Inbox stopped. Later, in his Inbox reply msg_4, he picks B and writes "and
drop the empty rows too" in the reply's own text. `lem ask took export-notes --inbox msg_4` says A
from the page in `before` and marks msg_4 read on 2/1, but its `notes` are empty:
`inbox_thread.unhandled_of` reads only the asks that wait, so a reply after an ask none of whose
questions waits is not in `unhandled`, and `inbox_thread.read` takes the notes only from
`unhandled`. No later take or `lem ask show` gives msg_4 again, so his words "and drop the empty
rows too" never reach the session.

Seen by the polish pass of task answered-reply-clears (2026-12-05), whose late-answer scan made
such a reply reach a take.
