---
worth: later
where: src/lem/model/criteria/alone_approval.py:asked_of_him
added: 2026-12-09
---
# A night's task may still put its criteria ask to the owner's Inbox

`alone_approval.asked_of_him` returns None when `alone.night_path(task)` holds, so in a night's
task `lem ask put SLUG --criteria` (`app/asks/criteria_put.py`, `model/asks/placed.py:criteria_kept`)
is not refused and sends the criteria's ask to his Inbox. The texts say the opposite:
`docs/phone.md` ("Criteria never go to the Inbox"), `docs/when-lem-needs-you.md` ("An autonomous
task and a task of the night do not ask for your yes"), and
`skills/lem/harness/claude-code/ask-owner.md` ("`lem ask put` refuses every ask with
`autonomous`"). `tests/unit/asks/world.py:NIGHTS` keeps the exception in its comment: "the one
task whose criteria wait for his yes there". No stage gives a night's task a criteria wait, so only the
stage text holds the contract; the maintaining session ruled on 2026-12-08 that the rulings
bullet ("asks him nothing until its pull request") stands and the code follows it. Found by
review 2 of the second landing of one-contract-autonomous-from-the-start, should 4.
