---
worth: later
where: src/lem/board/views/folder.py:listed
added: 2026-12-12
---
# The panel lists the files of a task folder that is a link, while the stamp reads none of them

a task folder tasks/trial linked to a folder that holds task.md gives listed ['task.md'] and task_files [], so an edit of task.md there redraws no open panel

Seen outside the change by review round 2 of task blocked-feature-panel-opens (2026-12-12); the base commit has it.
