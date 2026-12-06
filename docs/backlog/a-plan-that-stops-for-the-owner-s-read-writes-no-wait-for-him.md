---
worth: later
where: src/lem/model/task/holds.py:moved
added: 2026-12-06
---
# A plan that stops for the owner's read writes no wait for him

The task export-notes goes alone with "go alone, plan only". Its lead commits the plan and stops,
as step 3 of `skills/lem/stages/plan.md` says: `lem task move SLUG planned` with the line "the owner
reads the plan". The stage text says that the board's server then sends him the one message he
reads, in the task's thread of his Inbox. No message comes, and "Waits for you" on the board has
no row for the task.

The cause: no code writes the owner's wait on a plan, `OwnerHold(on="plan")`. The writers of an
`OwnerHold` are `holds.waiting` (called by `model/task/investigation.py` for `fact`, and by
`model/task/read.py` for `order`, `criteria`, `interview` and `request`) and
`model/criteria/waits.py` for `criteria`. The move to `planned` goes through `holds.moved`, whose
`left` keeps no hold but a release stop on a drop, so the task stands in `planned` with no hold.
`model/owner/held.py` (`hold_rows`) and `addons/inbox/source.py` (`facts`) read the hold, so
neither has a row or a message for the plan. A task opened with "plan only" or `/lem plan` waits
the same way, with or without a "go alone". Found in the plan talk of the task
later-go-alone-runs-to-a-pull-request (question 1), whose reviewer ran both records through
`waiting.rows`.

The repair writes a wait at the stop. It reaches the stop of a plan only asked at the open, the
plan talk's own `planned`, and the board. A later "go alone" that clears the stop his "go alone,
plan only" set (`model/task/alone_word.py`, `worded`) must clear that wait too, and "build it"
(`model/task/build_word.py`) already moves the task out of `planned`.
