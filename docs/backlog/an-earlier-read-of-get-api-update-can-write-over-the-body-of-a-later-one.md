---
worth: later
where: tools/board-kit/controllers/update.js:load
added: 2026-12-18
---
# an earlier read of GET /api/update can write over the body of a later one

The owner who closes the update overlay while a slow read runs and opens it again can see the second read's commands replaced by the first read's late refusal, since close leaves the first read running and both write the same body; a third click shows the right body.

Seen outside the change by review round 2 of task board-update-waits-for-codex (2026-12-18); the base commit has it.
