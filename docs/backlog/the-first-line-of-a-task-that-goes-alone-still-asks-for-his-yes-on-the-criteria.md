---
worth: later
where: src/lem/model/task/first_steps.py:interview
added: 2026-12-07
---
# The first line of a task that goes alone still asks for his yes on the criteria

The task board-clock-icon-and-decisions-link of 2026-12-07 went alone by the owner's word before
its read (`lem task show` gave `alone: true`, `alone_by: word`), on the standard track with an
interview. Its first line, which `lem task read` composes through `interview` in
`src/lem/model/task/first_steps.py`, said "an interview here now, then acceptance criteria for your
yes" (seen at 13:51 UTC). The interview took Lem's guesses, and `lem criteria approve --alone` froze
the criteria without him, so the owner read a wait for his yes that never came. `interview` reads
neither the approvals nor the task's mode; `fast` in the same file reads the approvals and says
"Nothing waits for you but the pull request" in that case.
