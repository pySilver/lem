---
worth: no
where: src/lem/model/landing/filing_plan.py:place
added: 2026-11-30
---
# --again forgets the item an earlier --same chose

A review leaves open empty and lem land file SLUG --same r1.1=PATH records r1.1 as same on PATH; when PATH later says worth: no and propose refuses with item-refuted, lem land file SLUG --again places r1.1 from that run's flags and the review's open, both empty, so the new worth: later item lacks the line that names PATH; the base's place reads the same two values

Seen outside the change by review round 1 of task builder-told-of-other-tasks (2026-11-30); the base commit has it.

Decided against: it needs a --same choice whose item later turns worth: no, and it loses only the line that cites the old item
