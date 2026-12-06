---
worth: later
where: src/lem/settings/personal.py:AutoPick
added: 2026-12-04
---
# The pick by time waits for the count of the waits past his yes

What it did, in Lem 0.4.19 (tag `v0.4.19`). The owner's `~/.config/lem/settings.toml` held
`[auto_pick]` with `on = true`, `minutes = 30` and `while_active = false`. A task past his yes to
its criteria put a card to him whose next step carried an `undo` line (how a later "no" undoes
it). The card waited 30 minutes, he sent no message for 30 minutes (the stamp `heard` in Lem's
home folder, which the prompt hook touched at each message of his), agterm saw no input of his
for as long, and `settings.toml` had not changed for 30 minutes. The card's own waiter (`lem ask
ask` or `lem ask wait`, which ran in the background) then took the card's recommended option,
logged it as a decision `taken` with `waited`, ended with `from: lem`, and wrote `event-N.md` in
the task's folder: what was asked and what Lem took, with two parts that the session wrote (what
was built on the option, and what a change to each other option would cost now). The pull request
was then not green and his to merge, and his Inbox's question closed with the line of what Lem
took. It took nothing for a card with `irreversible`, a task whose criteria he did not approve
himself, a task of the night, a task in its landing, the interview, the criteria, a breaker, a
plan, the one question on a request, or the criterion of a ticket someone else wrote; his answer
after the pick still ruled over it.

Why it is parked: the owner's ruling of 2026-12-03 in `docs/rulings/rulings.md` ("The pick by time
is parked: a question that waits for him waits for his answer ..."), his pick "park" after a
dialectic on 2026-12-03 (step 6 of `docs/plans/2026-12-03-lem-on-plannotator.md`). Its waiter
lived in the card page of `lem-ask`, which the task questions-on-plannotator removed, and it was
about 1,000 lines of source and 970 of tests (the table of that plan, from the dialectic of
2026-12-03).

Where its code stands: whole, with its waiter, in `v0.4.19` and at `498fe26b9`: `skills/lem-ask/`
and `src/lem/cli/ask/` (the card's waiter), `src/lem/app/asking/` (`by_time.py`, `watch.py`,
`event_text.py`, `agterm_idle.py` and the card's form), `src/lem/app/owner/auto_pick.py`,
`src/lem/model/owner/pick.py`, `after_yes.py` and `answer_wait.py`, `src/lem/addons/inbox/taken.py`,
`src/lem/hooks/heard.py`, and the tests `tests/unit/owner/test_pick.py` and
`tests/journeys/test_pick_by_time.py`. At `3a2467e2f` the rules and the stamp stand without the
waiter (that commit removed `cli/ask` and the card pages); `b595d7fc7` removed the rest. What is
left: `[auto_pick]` loads and does nothing (`AutoPick`), `lem doctor` says that the pick by time
is parked while it sets `on = true` (`src/lem/cli/doctor/old_settings.py`), and the readers of a
pick that a record of 0.4.19 holds stay for one release (`src/lem/model/owner/picked.py`, the gate
of `src/lem/model/decisions/event.py`).

When to build it again: step 6 of the plan of 2026-12-03 counts the tasks that waited on a
question past his yes, and how long; that count says when. A new build has no card page to wait
in: its waiter is the ask's, and past his yes an ask's one place is the task's thread in his
Inbox, with no page at the Mac; and it
needs a sign of his last message again, as the `heard` stamp was.
