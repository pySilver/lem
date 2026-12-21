# Show the repair question where the board says how to answer

careful: no. The change is text of the board on where the owner answers; it makes Lem take no merge, push or record write, so no topic of `flow.topics` is in reach (checked against each of the thirteen).

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change itself is one rule of one function.

1. After the owner answers Repair with no note on the merge question of an open pull request, the task's panel sends him to the question of what to repair in the task's Inbox thread, in its "Waits for" and in its large card, and neither tells him to merge.
   1. Task gift-note is open with pull request 41, and its merge agent called the owner.
   2. He picks Repair in the Inbox and writes no note.
   3. Lem asks in the task's thread what to change.
   4. The sidebar row, the panel's "Waits for" and the large card each say "Answer the question of what to repair in the task’s thread in your Inbox.", or, when the large card shows the Inbox's way with its link to the thread, the card shows that way alone.
   5. No text of the three says "Merge the pull request on GitHub".
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule, and is no journey of a main path; the builder checks the three views with disposable records. No picture: the landing's sandbox lets no board listen on a loopback port (`bind` fails with `Operation not permitted`) and starts no browser (Playwright's Chromium stops at its Mach port check-in, Google Chrome at its profile's socket folder); the evidence is the run of `.lem/state/tasks/show-the-repair-question/check_views.py`, which prints the words of the sidebar, "Waits for" and the large card at the base and at the tip, with and without a linked thread.
2. When the task's session has ended and the board shows how to open it again, the panel first says how to open the session, then sends the owner to the question of what to repair in the Inbox thread, and never tells him to merge.
   - no test: the change reaches no topic of `flow.topics` and no compatibility rule; the builder checks it with a disposable record. No picture: as for criterion 1, no board listens and no browser starts in the landing's sandbox; the evidence is the same run, its cases of a gone session row and of the guard's stop, with and without a linked thread.
3. An open task with no repair question still tells the owner to merge; a task whose merge call has no reply still tells him to check the pull request on GitHub; an answered investigation whose choice waits still sends him to pick an option in the Inbox thread.
   - no test: the change keeps these behaviors; the suite holds them, and the builder checks the three views with disposable records. No picture: as for criterion 1, no board listens and no browser starts in the landing's sandbox; the evidence is the same run, whose five cases of this criterion print the same words at the base and at the tip.

## The decisions of the plan

- The fix is in `fixed_of` of `src/lem/board/views/where.py`, which both the panel's "Waits for" (`elsewhere` in `src/lem/board/views/panel/waiting.py`) and its large card (`where_of` in `src/lem/board/views/panel/now.py`) read. It takes each row's place from `fixed_where`, which the sidebar already reads and which knows the repair key (`repair_key` of `src/lem/model/owner/merges.py`). This rests on the code: `fixed_where` returns `REPAIRING` for the repair row and `FIXED[kind]` for the other kinds, so the kinds of `FIXED` keep their words. No new kind of row and no new text.
- The large card keeps its rule that a linked Inbox way says the place already (`linked` in `now.py`): with the thread's link, the card shows the Inbox's way; without it, the card says `REPAIRING`.

## What it will not verify

- The look of the views on a phone: the change alters no layout and adds no text; it swaps one existing sentence for another existing one.

## Tasks

1. `fixed_of` of `src/lem/board/views/where.py` gives the place of each of its rows by `fixed_where`, so that a repair row (`repair_key`) gives `REPAIRING` and the kinds of `FIXED` keep their words; its docstring names the repair question. Serves criteria 1, 2 and 3. Files: `src/lem/board/views/where.py`, and the docstrings of `where_of` in `src/lem/board/views/panel/now.py` and `elsewhere` in `src/lem/board/views/panel/waiting.py` where they name only the answered task's choice. Check: with disposable records built as `tests/unit/landing/test_owner_repair_word.py` builds them (`called`, `repair` with `--reply`), the board's views (`where.where`, `waiting.waits_for`, `now.now`) give the words of criterion 1 with and without a linked Inbox thread, those of criterion 2 with a session row, and those of criterion 3 for the three other cases; run the unit files of `tests/unit/landing/test_owner_repair_word.py` and those of the board views that read `fixed_of`. Remove `docs/backlog/the-panel-of-a-task-whose-repair-question-waits-tells-the-owner-to-merge.md` in the same branch once the check holds. Tests after: no criterion takes a test, so the tester has nothing to write.
