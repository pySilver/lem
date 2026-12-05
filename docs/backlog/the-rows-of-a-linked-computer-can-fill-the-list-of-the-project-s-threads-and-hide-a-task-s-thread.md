---
worth: no
where: src/lem/app/asks/inbox_words.py:rows
added: 2026-12-05
---
# The rows of a linked computer can fill the list of the project's threads and hide a task's thread

The board server's look, and a session's `lem ask show`, list the project's Inbox threads with one
`read_thread` call whose limit is the count of the repository's tasks that did not end plus 20
(`app/asks/inbox_words.py` `limit_of`), and then drop each row of another computer the Inbox is
linked to (`rows`: `row.machine is not None`). Plannotator puts the rows of linked computers into
the same limit (`mergedThreadRows`, `inbox-mcp-far-find.ts`). With 3 tasks open the limit is 23.
When the linked computer has 23 threads with newer activity than a task's thread, the list holds
no row of this computer, and the owner's "go alone" reply in a thread that no ask's receipt names
(a thread with only a plan message of the server's) is not read at that look.

Decided against: his reply gives the task's thread the newest activity, so 23 threads of the other
computer must get newer activity between his reply and the next look; a thread that an ask's
receipt names is read whatever the list holds.
