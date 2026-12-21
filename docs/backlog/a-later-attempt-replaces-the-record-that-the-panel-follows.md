---
worth: later
where: tools/board-kit/controllers/update.js:show
added: 2026-12-21
---
# a later attempt replaces the record that the panel follows

a developer whose board update failed runs lem update in a terminal before the panel's next read; the new run replaces update.json, and the panel, which follows the first attempt's id, shows The update starts. at each read and misses the first attempt's words; a reload of the page or a click on Update shows the board again

Seen outside the change by review round 1 of task resume-codex-after-update (2026-12-21); the base commit has it.
