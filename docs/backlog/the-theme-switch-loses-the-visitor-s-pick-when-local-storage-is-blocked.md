---
worth: later
where: docs/assets/lem-scheme.js:pick
added: 2026-12-13
---
# The theme switch loses the visitor's pick when local storage is blocked

With local storage blocked, a visitor on a dark device who picks light stays dark, because picked reads system again after the failed write.

Seen outside the change by review round 1 of task landing-page-sells-lem-in-its-own-design (2026-12-13); the base commit has it.
