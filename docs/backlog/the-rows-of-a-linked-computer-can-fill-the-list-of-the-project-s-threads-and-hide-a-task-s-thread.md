---
worth: no
where: src/lem/app/asks/inbox_words.py:rows
added: 2026-12-05
---
# The rows of a linked computer can fill the list of the project's threads and hide a task's thread

The board server's look, and a session's `lem ask show`, list the project's Inbox threads with one
`read_thread` call of the most rows the Inbox gives, 100 (`app/asks/inbox_words.py` `rows`,
`ports/plannotator_list.py` `MOST_ROWS`), and then drop each row of another computer the Inbox is
linked to (`rows`: `row.machine is not None`). Plannotator puts the rows of linked computers into
the same limit (`mergedThreadRows`, `inbox-mcp-far-find.ts`). When the linked computer has 100
threads with newer activity than a task's thread, the list holds no row of this computer, and the
owner's "go alone" reply in a thread that no ask's receipt names (a thread with only a plan
message of the server's) is not read at that look.

Decided against: his reply gives the task's thread the newest activity, so 100 threads of the other
computer must get newer activity between his reply and the next look; a session's `lem ask show`
reads a thread that an ask's receipt names whatever the list holds, though the server's look reads
only the threads the list holds.
