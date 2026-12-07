---
worth: later
where: src/lem/board/views/frame/notices.py:blocked
added: 2026-12-07
---
# The notice of the review's stop says Blocked in the look of a failure

A task stops at the review's stop after three review rounds in a row with a must-fix: its hold is
a `Blocked` hold whose `why` opens with "the review stopped the task at round 3". The board's row,
the panel's head, the status words and the picker say that the task waits for the owner's answer.
The task's notice still comes from `blocked`: the head "Blocked:", the look `bad` and the alert
icon, the notice of a machine failure, over the line that names the stop and his three answers
Repair, Merge or Drop. So the board shows him a red failure next to "Waits for you" for a decision
that is his. Seen outside the change by the build of task review-rounds-stop-after-three
(2026-12-07), whose change gives the hold that notice once it merges.
