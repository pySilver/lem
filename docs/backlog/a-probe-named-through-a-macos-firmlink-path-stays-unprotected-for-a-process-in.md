---
worth: later
where: src/lem/app/tasks/probes_looked.py:inside
added: 2026-12-17
---
# A probe named through a macOS firmlink path stays unprotected for a process in its subfolder

A developer who types lem --repo /System/Volumes/Data/Users/NAME/shop probe remove export-notes while another process works in /Users/NAME/shop/.lem/worktrees/export-notes.probe-2/src gets that probe removed by Git: Path.resolve() keeps the long prefix, psutil gives the short one, and inside compares only at the probe's depth. Only a typed firmlink path meets it, and a process in the probe folder itself is still found.

Seen outside the change by review round 3 of task keep-busy-probes (2026-12-17); the base commit has it.
