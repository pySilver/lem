---
worth: yes
where: skills/lem/stages/investigate.md:A bug and a question
added: 2026-12-05
---
# A task that ends answered leaves its choice for the owner only in its terminal

Task `inbox-link-opens-on-phone` of the proof of 2026-12-03 took the fast track. Its builder found
the criterion already true on the base and stopped at 08:03:36 UTC with "the real fix is a decision
for the owner". The session logged decision 2 in his name ("answered: no change to Lem"), recorded
the call `not-a-bug` and moved the task to `answered` at 08:04:47. `report.md` held "What the owner
has to decide" with three options. At 08:06 UTC his Inbox had no thread for the task and
`lem waiting` said `count: 0`. He was away from the Mac. He saw the choice only because the
maintaining session asked it in another thread, and he answered at 10:33 UTC.

Main still ends this way. The paths *not a bug* and *answer* of step 4 of `stages/investigate.md`
say "tell him" and then `lem task move SLUG answered`. Neither path names `ask-owner`. An answered
task waits for nobody (the table of statuses in `SKILL.md`; `ENDED` in `model/owner/need.py`), so
the board's server sends nothing to his Inbox. The session then closes ("The end" in
`prompts/session.md`). The fast track's step 3 in `stages/new.md` has no branch for a builder that
finds the criterion already true, so the session made up this path.

What a reader could get wrong: release 0.4.20 sends each question of a task to his Inbox, but only
a question that the session puts with `lem ask put`. An answer that the session only tells him in
its terminal goes nowhere.

The fix: an answer that leaves him a choice goes through `ask-owner` before the move to `answered`.
A plain answer goes to the task's thread as one message.

Surfaced in the proof of 2026-12-03 (F5), checked against main at 2c750e697 on 2026-12-05.
