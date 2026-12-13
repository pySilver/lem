---
worth: later
where: src/lem/addons/proposals/planning.py:refuted_items
added: 2026-12-13
---
# The reviewer still writes a worth: no item for each refuted proposal

The reviewer of the retro of 2026-12-20 refutes its proposal "retro of 2026-12-20 #3", whose move
is "Add a lesson on the plan talk", with the reason "a first-time lesson", and
`lem proposals verdict` writes `.lem/state/backlog/add-a-lesson-on-the-plan-talk.md` with
`worth: no` and that reason, which the board's Backlog view
shows under "Decided against". The owner's pick A3 of 2026-12-13 says a defect under the bar gets
no backlog file, and the task under-bar-defects-get-no-file stopped that file for every landing,
builder and polish pass, but kept it for the reviewer for one release: Lem 0.4.31 takes a reply
whose note marks a refuted proposal with no item as "the item of retro of 2026-12-20 #3 is gone"
and loses the note (`note_writes.Shelf.noted`, then `took`). The release that carries that task,
the first after 0.4.31, keeps such a note in `.lem/state/refuted-notes.json`
(`addons/proposals/refuted_notes.py`), and `lem proposals list` gives it with the notes of its
proposal. This step waits until that release is out, so that a note on a report that this step's
release tells still lands in a process of the release before.

The step: stop the file in `planning.py` (`refuted_items`, `refuted_item`, `fresh_name`), and keep
`Judgment.decided_against` as an empty tuple, so the release before still reads a judgment. Keep
the readers of the older files (`heads.refuted_items`, `notes_listed.refuted_items`,
`told_plan.py`), since a state folder still holds the `worth: no` items written before. Change the
told messages that promise an item for each proposal. For the night's and the retro's sends
(`addons/proposals/told_text.py`, `HEAD` and `refuted_of`, whose "no item on disk" becomes the
refuted proposal's normal line; `told_message.py`, `message_of`), a note on a refuted proposal is
kept with the proposal, and only in a thread Lem reads (`notes_open.opened`). For the scan's
(`addons/scan/told.py`, `INTRO` and `message_of`), a refuted proposal has no item, with no
promise of a note, since the scan's notes are never imported (`told_plan.TOLD`, `docs/scan.md`).
Change the texts that say a refuted proposal becomes a `worth: no` item:
`skills/lem/prompts/proposals.md`, `skills/lem/stages/learn.md`, `skills/lem/stages/status.md`,
`docs/night.md`, `docs/board.md` and `docs/free-hour.md`.
