---
worth: later
where: src/lem/model/landing/filing_plan.py:places_of
added: 2026-12-22
---
# an over defect gets no item when an earlier round called it under and Jev scores it low or is off

The owner of a task whose first round left a must-fix meets it when round 1 calls a defect under the bar and round 2 gives the same place, title and run as over. One run of `lem land file` places both, the over finding takes the path of the item planned for the under one, and Jev's score of 0.32, or no answer, drops that item: r2.1 becomes a line of "Seen, not filed" (run on the base commit). The review prompt tells a later round to keep the earlier call word for word, and the line still shows the defect.

Seen outside the change by review round 1 of task jev-raises-only-recorded-use (2026-12-22); the base commit has it.
