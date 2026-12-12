---
worth: later
where: src/lem/app/tasks/probes_gone.py:chosen
added: 2026-12-12
---
# The refusal of a named probe that does not stand tells the agent to remove every probe of the task

With export-notes.probe-1 of builder A and export-notes.probe-2 of builder B, B's second lem probe remove export-notes --probe export-notes.probe-2 (or one with a typo) is refused with the fix 'or run lem probe remove export-notes with no --probe', which removes A's idle probe and its scratch, against the plan's rule that no fix of a lem probe refusal names the whole task.

Seen in the change by review round 1 of task no-clone-in-a-task-folder (2026-12-12), as a should over the bar.
