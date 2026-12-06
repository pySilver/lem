---
worth: no
where: src/lem/app/owner/busy_left.py:line
added: 2026-12-06
---

# The busy line says Lem tries again a task the release stop holds

The owner types `/lem busy` at 08:00. The task old-export was begun under a Lem two releases
back, and one question of it waits in his Inbox. The sweep reads the task through the release stop
(`alone_acts.before`, `release.checked`), which refuses it, so `busy_task.one_swept` gives
`old-export: WHY` and the line says "The owner is busy since 08:00: every task of this machine
goes alone but old-export (WHY); Lem tries each again when the Inbox answers." The board server's
Inbox poll sweeps the task again at each look while he is busy (`owed.owes` counts the open
question), and the release stop refuses it each time: no try sends it alone, so "Lem tries each
again when the Inbox answers" says a thing that does not come for this task.

Decided against: the why beside the slug names the release stop and its fix, and the question stays his
