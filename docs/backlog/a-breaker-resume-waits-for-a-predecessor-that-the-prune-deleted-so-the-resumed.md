---
worth: later
where: src/lem/model/task/resumes.py:breaker_task
added: 2026-12-14
---
# A breaker resume waits for a predecessor that the prune deleted, so the resumed task cannot start

task B queued after A starts, A lands, B drops with a breaker; A goes at state.keep_days since needed.waiting_for reads only tasks that have not ended; /lem resume B copies after=(A,) into B-2, behind.waited reads A as no task, and B-2's start is refused with no way on but a new ask

Seen in the change by review round 2 of task ended-task-goes-whole-after-keep-days (2026-12-14), as a should over the bar.
