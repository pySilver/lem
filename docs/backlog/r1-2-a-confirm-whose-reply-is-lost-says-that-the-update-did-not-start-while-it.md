---
worth: later
where: tools/board-kit/controllers/update.js:confirm
added: 2026-12-21
---
# r1.2 a confirm whose reply is lost says that the update did not start while it may run

an owner confirms from a phone and the connection drops after the server started lem update and before its answer comes; the overlay says The update did not start and enables the confirm again, and the next open shows those words once more over the offer; the update goes on, and a second confirm finds the lock and follows the run that holds it

Seen outside the change by review round 1 of task show-the-latest-update (2026-12-21); the base commit has it.
