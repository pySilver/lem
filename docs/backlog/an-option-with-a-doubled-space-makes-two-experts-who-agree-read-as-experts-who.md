---
worth: later
where: src/lem/model/decisions/log.py:taken_of
added: 2026-12-22
---
# an option with a doubled space makes two experts who agree read as experts who split

A lead logs a decision of the experts whose brief gave an option with two spaces in a row or a line break. taken_of saves the chosen option with single spaces (`text(asked.chose)`) and each expert's pick as the brief gave it. experts.settled then compares the two, finds them unequal and leaves the decision to the owner, and the pull request's row lists the picks as if the experts split. The harm is limited to a merge that waits for the owner and a wrong row; no merge goes ahead by it.

Seen outside the change by review round 1 of task expert-answers-are-counted (2026-12-22); the base commit has it.
