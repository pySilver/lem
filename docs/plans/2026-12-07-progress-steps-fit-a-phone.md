# The progress of a task fits a phone

careful: no, because the change is the style and the markup of one card of the board, which only reads the record (`src/lem/board/views/panel/progress.py`, `phases.py`); I read it against each of the 13 topics of `flow.topics`, and the nearest, "A task's record is lost or wrong", is out of reach: no line of the change writes a record, a setting, a branch or a pull request.

## Acceptance criteria

Size: full, because how eight steps fit a narrow panel is a choice of layout, and the change reaches the task panel's template, its style and the browser tests that pin it.

1. When the task panel is 520 px wide or less, the Progress card shows the ring at the top, then one line for each step, with its dot, its full name and its short note, and no text covers other text.
   1. A task on the standard track with an investigation is in Build, task 2 of 3.
   2. The owner opens its panel on a phone 390 px wide.
   3. The card shows the ring with "1/3" and "plan tasks", and under it eight lines: "Investigation" with "The cause", "Criteria", "Plan", "Build" with "task 2 of 3", "Checks", "Review", "Proposed", "Landed".
   4. Each name reads in full, and "task 2 of 3" stays on one line.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_progress_column.py::test_a_narrow_panel_shows_the_ring_over_one_line_for_each_step` in `tests/browser/test_progress_column.py`, `tests/fixtures/board/eight_steps.py`
2. On a narrow panel, the column shows which steps are done, which one is current and which are still to come, with the same marks as the row of a wide panel, and a line joins each dot to the next. Example: in the task of criterion 1, the dots of Investigation, Criteria and Plan are filled, the dot of Build has the current step's mark, and the dots of Checks to Landed are empty.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_progress_column.py::test_the_column_keeps_the_marks_of_the_row_and_a_line_from_dot_to_dot` in `tests/browser/test_progress_column.py`, `tests/fixtures/board/eight_steps.py`
3. When a task's panel is wider than 520 px, the Progress card does not change: a ring at the left shows the progress, and the steps stand in one row beside it. Example: the same task at 1440 px wide shows the same card as before the change.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_progress_column.py::test_a_wide_panel_keeps_the_ring_at_the_left_and_the_steps_in_one_row` in `tests/browser/test_progress_column.py`, `tests/fixtures/board/eight_steps.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_kept.py::test_each_mark_in_a_hue_keeps_its_contrast_of_today_in_light_and_dark` in `tests/browser/test_kept.py`
4. A task with fewer steps takes the same column on a narrow panel. Example: a task on the fast track with no investigation, in Checks at 375 px wide, shows five lines ("Change" filled, "Checks" with the current step's mark, "Review", "Proposed" and "Landed" empty), and above them the same ring as its wide card: an empty ring with "–" over "plan tasks".
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_progress_column.py::test_a_task_with_fewer_steps_takes_the_same_column` in `tests/browser/test_progress_column.py`, `tests/fixtures/board/eight_steps.py`

## Tasks

1. **The Progress card turns into a column on a narrow panel, and a browser case holds it at three phone widths and on a computer.** Serves criteria 1 to 4. Files: `skills/lem/assets/board.css`, perhaps `src/lem/board/templates/task/progress.html`, one task in a board fixture of `tests/fixtures/board/` and the pinned tests whose counts it moves, `tests/browser/test_progress_column.py` (new).
   - The cause, read in the code: `.phases { display: flex }` with no wrap, and each `.phase` with `flex: 1 1 auto; min-width: 0` (`skills/lem/assets/board.css`, "the phases"), so at 390 px each of eight steps gets about 41 px (an unmeasured estimate of the scout's) and a name runs into the next one. The one narrow rule is `@container (max-width: 520px)` on `.panel` (`container-type: inline-size`), which today hides `.ring-wrap`, gives `.prog` one column and gives `.stats` two.
   - Inside that container rule only: the ring shows again, at the top of the card; `.phases` stands as a column, one `.phase` on each line, its dot at the left, its name in full and its `<small>` note on the same line, with the note on one line ("task 2 of 3" does not break); the line between two dots (`.phase::before`) runs down from one dot to the next, and the last step draws none, as in the row. The marks stay the row's own rules (`.past`, `.cur`, `.phase i`), so the column takes no color of its own. Nothing outside the container rule changes, so a panel wider than 520 px gets the card of today, byte for byte in its style. Change the template only when the CSS alone cannot lay the column out; a change there must keep the wide card as it is.
   - The fixtures: no board fixture has a task on the standard track with an investigation in Build with a plan's progress of "task 2 of 3" (the scout read `working.py` `CART`, small track, and `ended.py` `why-export-is-slow`, answered; `ROUNDING` in `working.py` is on the standard track and has no investigation). Add the smallest fixture that gives criterion 1's task, by a new task or by a change of one task, and correct each pinned test whose counts or rows it moves (`tests/fixtures/board/columns.py`, `frame.py`, `beside.py` and the like), each in the same commit. For criterion 4, read `working.py` `COUPON` (`coupon-has-a-slug`, fast track, `landing`, a `checks` span) first: use it when its card shows "Change" filled and "Checks" current, else add the task the criterion names.
   - The browser case, `tests/browser/test_progress_column.py`, opens each task's panel with the suite's own window (`tests/browser/conftest.py`, `window(screen, phone=True)`, the widths 375, 390 and 430 of `tests/browser/test_kept.py` `SCREENS`, and `chromium.DESKTOP`): criterion 1 at the three phone widths, by the boxes of the text of `#progress` (the rectangles of its text, which no other text's rectangle crosses; no name clipped; the ring's box above the first step; eight steps with their names; "task 2 of 3" on one line by its height); criterion 2 by the classes and the computed style of each dot and its line (`.past` on three steps, `.cur` on Build, a vertical line under each dot but the last, which reaches the next dot); criterion 3 at 1440 px (the ring at the left of the steps, and every step's top on one line); criterion 4 at 375 px (five steps, the ring's "–" and "plan tasks"). `tests/browser/test_kept.py` reads its marks at the desktop width only (`marks_of` opens `window()` with its default, `chromium.DESKTOP`), so it holds criterion 3's colors and no phone width: the scout's line that it pins the marks at 375, 390 and 430 px is wrong.
   - Take the screenshots of the report with the browser level's tools: the task's Progress card before the change (on the base) and after it, at 390 px, and after it at 1440 px, into the task directory's `media/`.

## Decisions

- The layout of the narrow card is decision 6 (one column) and decision 7 (the ring above it), both on the record; the plan takes them and adds none.
- The rule follows the panel's width, not the device (decision 4), so a narrow panel on the Mac gets the column too: the change stays inside the container rule that measures `.panel`.
- The test reads boxes and computed styles, not a picture compared with a picture: a stored picture of the wide card would fail on each change of a font or of the fixtures' text, and criterion 3's colors are held by `test_kept.py` already.

## What it will not verify

- A real iPhone: the browser level runs Chromium with a phone's viewport and user agent, not Safari. The owner's picture is the one view in Safari.
- The two other narrow-panel parts the owner's picture shows (the stats, "Who works on it"): out of scope (decision 3).
