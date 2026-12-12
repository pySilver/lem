---
worth: later
where: src/lem/cli/version_guard.py:STEPS
added: 2026-12-12
---
# The guard's hand-over lists open spans from lem task show, which prints none

STEPS says to list each span that lem task show gives with no end, and Row of src/lem/app/tasks/listing.py has no spans, so a handoff after an update misses an open span and the fresh session meets span-open.

Seen outside the change by review round 1 of task standing-texts-in-the-system-prompt (2026-12-12); the base commit has it.
