# The board's inner spaces, one look for every box

careful: no, because the change is the board's style and templates, a view that writes no record, pushes nothing and decides nothing; I read each of the thirteen topics of `.lem/settings.toml` against the three tasks and none is reached.

## Acceptance criteria

Size: full, because every view of the board is looked at, and the style of many kinds of box and row changes with tests that hold each one.

1. A closed criterion row or decision row shows its number or icon and its text on one line inside its card, with space between the colored bar and the text and between the text and the right edge; a text too long for the line ends in "…", and the open row shows it whole.
   1. The owner opens task docs-and-site-after-plannotator, tab "Criteria and decisions", at 1440 px.
   2. Criterion 1, "The landing page says where each thing happens, in the owner's words: …", shows "1." and its text on the same line, ending in "…" before the card's right edge.
   3. The decision "out of scope: the trial of step 11 on the Mac mini" starts its text after the green bar, with the same space as criterion 1.
   4. A click on criterion 1 opens it, and its whole text shows, inside the same side space.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py` in `tests/browser/test_panel_rows.py`
2. A row of an event shows its icon, its text and its time on one line, as the rows of the Activity view do: the personas' read row of the criteria ("2 of 9 criteria flagged · read by 3 of 3 personas …", "18:23") and the rows of the "Checks and review" tab, at desktop width.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py` in `tests/browser/test_panel_rows.py`
3. A card's title and the line that goes with it read as one head: on the "Criteria" card of docs-and-site-after-plannotator, the line "standard track, because the site's charts move …" stands at the title's left edge, not at the far side of the card with an empty gap.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py` in `tests/browser/test_panel_rows.py`
4. The line under an artifact has the same left space as the artifact's text above it: "It is at criteria-read.md in the task's folder." starts where the heading "The personas' read of the criteria (first read)" starts.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py` in `tests/browser/test_panel_rows.py`
5. The foot of the sidebar lines up with the sidebar above it: the machine box ("macbook-pro-slvr", "lem") and the line "Lem 0.4.24" have the same left edge and side space as the rows of "Views", in the open sidebar and in the narrow rail.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_feet.py` in `tests/browser/test_feet.py`
6. The link to older tasks at the foot of a column is a quiet row: the "Done" column's "66 older" shows dim text with the clock icon, no underline and no visited color, with the same side space as the cards above it, and takes the accent color when the pointer is on it. The way back on the page of older tasks has the same look.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_feet.py` in `tests/browser/test_feet.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_activity_older.py` in `tests/unit/board/views/test_activity_older.py`
7. One look for the whole board: each view (Tasks, Waits for you, Backlog, Activity, the page of older tasks, the machine switcher, and each tab of a task's panel: Overview, Criteria and decisions, Checks and review, Timeline, Artifacts), opened on the real tasks of this repository, gives the same kind of box (a card, a row, a list item, a column) the same inner space everywhere, and shows no text that touches an edge or a colored bar.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_inner_space.py` in `tests/browser/test_inner_space.py`
8. The same holds at a phone width: criteria 1 to 7 hold at 375 px and at 430 px wide, as at desktop width.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py tests/browser/test_feet.py tests/browser/test_inner_space.py` in `tests/browser/test_panel_rows.py`, `tests/browser/test_feet.py`, `tests/browser/test_inner_space.py`

## Why it broke

The rows lost their style in two steps, and no test looked at their geometry (`scout.md` in the task directory):

1. Commit `0ae95c28a` (2026-11-25) drew the criterion and decision rows with a `<summary>` that has no rule.
2. The sweep of #154 (commit `789923837`, 2026-12-02) removed `.dec-head`, `.dec-main`, `.dec-top`, `.dec-chose`, `.dec-by` and `.dec-mark` as unused.
3. The text of each row now starts at x=0 of the card, on the 3 px colored bar.

The same holds for other classes with no rule today: `.ev` rows built by the `row` macro of `parts.html` (no `.row` class), `.art-where`, `.art-tally`, `.older-row`, `.older-back`, `.dec-choice`, `.option`, `.story`, `.card-sub`, `.fact`, `.st-facts`, `.a-doc`, `.ws-group`. **Each task below adds, beside its fix, a browser check of the geometry, so a later sweep that removes a rule fails a check.**

## Tasks

1. **The rows and heads of a task's panel** (criteria 1, 2, 3, 4, and 8 for these places). A style for `.app details.dec > summary`: a grid on one line, side space after the actor's bar and before the right edge, the text cut with "…", the open row wrapping it whole; `.dec-body` loses the 44 px of the old icon column and takes the summary's left space. The `row` macro's rows take the grid of the Activity view's `.row` rows (icon, text, time on one line). A card head's `<p>` line stands at the title's left; a time or a link in a head keeps the far side. `.art-where` and `.art-tally` take the side space of `.av-body` (16 px, 12 px on a phone). Files: `skills/lem/assets/board.css`, `src/lem/board/templates/parts.html`, `src/lem/board/templates/task/decision.html`, `src/lem/board/templates/task/criteria.html`, `src/lem/board/templates/task/checks.html`, `src/lem/board/templates/task/artifacts.html`, `tests/browser/test_panel_parts.py`. The class `.dec-what` stays on the row's text: `skills/lem/assets/vendor/board-app.js` reads the chart viewer's title from it.
2. **The sidebar's foot, the column's foot and the way back** (criteria 5, 6, and 8 for these places). The machine box and "Lem 0.4.24" take the left edge and side space of the `.views` rows; in the rail the foot's arrow stands on the axis of the rail's icons. `.older-row` and `.older-back` become a quiet row: dim text with the clock icon, no underline, no visited color, the cards' side space, the accent color on hover. Files: `skills/lem/assets/board.css`, `src/lem/board/templates/sidebar.html`, `src/lem/board/templates/switcher.html`, `src/lem/board/views/older.py`, `tests/browser/test_views.py`, `tests/browser/test_old_page.py`, `tests/unit/board/pages/test_sections.py`.
3. **Every view on the real tasks, at 1440, 375 and 430 px** (criteria 7 and 8, and a last look at 1 to 6). Open each view and each tab of criterion 7, and the page "All workspaces", on a copy of this repository's real task records, at the three widths; give each kind of box with no rule or an odd inner space the inner space of its kind (the classes the scout listed and any other the look finds); add one browser check that walks each view of the tests' board at desktop and phone widths and fails when a text box's left or right edge touches its box's edge or a colored bar; take the pictures for the report. Files: `skills/lem/assets/board.css`, the templates of `src/lem/board/templates/` the look names, a new browser test file in `tests/browser/`.

The tasks run one after the other: all three change `skills/lem/assets/board.css`.

No document of the repository describes the board's inner spaces (`docs/board.md` describes what the board shows, not its spacing), so the plan has no documentation task; the landing's polish pass checks this.

## Decisions

1. **In the narrow rail, the foot shows only its arrow, as it does today, and the arrow stands on the axis of the rail's icons** (criterion 5). The rail hides every part of the foot but the arrow on purpose (`skills/lem/assets/board.css:95-99`), and a 56 px rail has no room for a machine name. The criterion's "in the narrow rail" is held by what the rail shows: the arrow lines up with the icons of the views above it. Rests on the grilling's two reads of that place.
2. **A head's line of text stands at the title's left; a head's time or link keeps the far side** (criterion 3). `.card-head` is one rule for every card head (`board.css:254`). The heads with a `<p>` line are Criteria, Decisions, Checks and Review (`task/criteria.html`, `task/checks.html`); the heads with a time (`p.when`, the merge review and the breaker on Overview) or a link (`older-back` on the older page) keep it at the far side.
3. **A decision row cuts the text of what was decided and what was chosen with "…"; who chose and the mark stay in view at the row's right end, and a decision row gets no new number or icon** (criterion 1). A decision has neither today (`task/decision.html:4`); the criterion's "number or icon" is what the row has. Its case step 3 asks only that its text starts after the green bar with the same space as criterion 1.
4. **A row with no time keeps its icon and text on the line, with the time's place empty; a row's sub-lines (the reasons a pull request is not green) wrap under its first line, inside the text's column** (criterion 2). `ended_run` gives no time (`src/lem/board/views/checks/commands.py:73-88`), and a proposal can list several reasons (`task/checks.html:23-25`).
5. **The way back on the older page takes the clock icon too** (criterion 6). `newer_link` gives no icon today (`src/lem/board/views/older.py:69-74`), and "the same look" includes the icon. The clock says "time" for both directions; no new icon enters the sprite.
6. **The browser checks hold each place on the tests' made-up board; the real tasks are checked by the pictures of task 3** (criteria 1, 3, 4, 7). The real task records live only in this machine's state folder, which git ignores (`.lem/.gitignore`), so no check in git can open them.
7. **The pictures on the real tasks come from a copy of the state, served by the browser tests' own server, never from a server on the real repository** (criterion 7). A board server runs its duties on the tasks it serves (the cleanup of a landed task, a wake of a session), so a second server on the real records could act on them; the tests' server (`tests/browser/server.py`) runs on a fake terminal and a fake forge.

## What the plan will not verify

- The owner's own board at port 4536 runs the installed release 0.4.24, so he sees the fix there only after the next release; the plan's pictures come from the branch's code.
- A dark scheme gets no picture of its own: the change moves spaces, not colors.
