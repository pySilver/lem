---
worth: yes
where: src/lem/app/asks/checked.py:checked
added: 2026-12-05
---
# A plain answer of a task that ends answered sends nothing to the owner's Inbox

A question task asks how often Lem's guard wakes a stopped session. Its investigator answers it:
after 45 minutes with no sign of work the session gets `lem: SLUG status`, and 10 minutes later a
fresh session opens beside it (`prompts/session.md`). The answer leaves the owner no choice. The
session shows the answer in its terminal, moves the task to `answered` with the answer as its
line, and closes. The board shows that line on the task. The owner is away from the Mac, and the
task's thread in his Inbox holds no message.

Step 4 of `skills/lem/stages/investigate.md` sends only a choice through `ask-owner`, before the
move to `answered`. A plain answer has no command to go out by: `lem ask put` refuses a file with
no question block (`checked`, through `faults_of` and `model/asks/checks.py`), and
`prompts/session.md` says a session sends nothing to his Inbox but its own questions. An answered
task waits for nobody (`ENDED` in `model/owner/need.py`), so the board's server sends nothing
either.

The fix: a command of the app that sends one message with no question to the task's thread, as
the task's session, and the paths *not a bug* and *answer* of step 4 send the plain answer by it.

Surfaced in the proof of 2026-12-03 (F5), by task `inbox-link-opens-on-phone`, whose choice for the
owner stayed in its terminal. Task `answered-task-asks-its-choice` (2026-12-07) sent such a choice
through `ask-owner`, and left this part.
