---
worth: later
where: src/lem/hooks/reach_place.py:kind_of
added: 2026-12-12
---
# As it will merge, the reach hook of main refuses an edit and a changing git command in a task's probe

On main (8a4d3c257) kind_of takes only .lem/worktrees/$LEM_TASK as the task's own and reach_edit.free lets an edit through only there, so after the rebase a builder's Write into .lem/worktrees/export-notes.probe-1 or git -C that probe checkout HEAD~1 is refused with 'Make the change in the task's worktree', against rule 1's new exception 'The one exception is a probe you made'.

Seen in the change by review round 1 of task no-clone-in-a-task-folder (2026-12-12), as a should over the bar.
