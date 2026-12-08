# The verdict icon sits on its line, and the panel's plain links take the board's look

careful: no, because the change is the style of one board page and the class of a few links: it decides no green, writes no record, reads no setting and touches no branch, so no topic of `flow.topics` is in reach (checked against all 13, as the scout's part 4 did).

## Acceptance criteria

Size: full, because the ask holds two rules: the place of the icon in the box that says green or not green, and the look of the panel cards' plain links.

1. On a task's panel, the icon before the words of the box that says whether the task is green sits level with the first line of those words, at a desktop's width and at a phone's.
   1. Four tasks: one with no pull request yet, one green, one not green for 2 reasons, and one not green with no reason on record.
   2. The owner opens the panel of each at 1280 px wide and at 375 px wide.
   3. The clock of "not proposed yet:", the check of "green:" and the warning icon of "not green, for 2 reasons:" and of "not green: no reason is on record" each have their middle level with the middle of the first line of their words.
   4. On the task not green for 2 reasons, the list of the 2 reasons stays under the words, in the place it has now; the task with no reason on record shows no list, as now.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_parts.py::test_the_verdict_icon_sits_level_with_the_first_line_of_its_words` in `tests/browser/test_panel_parts.py`
2. The line "N important decisions wait for a look" shows in the board's own link look, in light and dark mode: on a task with 5 important decisions, it reads "5 important decisions wait for a look" in the board's link color with the faded underline of the links in the panel's box of what happens now (not the full underline of the links inside a document), its warning icon in the board's warning color with a space before the "5", and a click on it still opens the tab "Criteria and decisions".
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_parts.py::test_the_decisions_line_takes_the_board_link_look_in_light_and_dark tests/browser/test_panel_parts.py::test_the_decisions_line_opens_its_tab_and_keeps_its_color_once_clicked` in `tests/browser/test_panel_parts.py`
3. Every other link on the panel's cards that has no style of the board's own today, and so shows in the browser's default blue or purple, shows in the same link color and underline as the decisions line, with a space between its icon and its words: the link "Artifacts" in the card "Earlier events", the link to the file in the card "The merge review", and the links in the card "The build stopped" (its document, its handoff, and the link "Inbox" beside a way to answer when his Inbox holds the thread), whether that card waits for the owner or the task is parked. A link that has a style of the board's own today (the links inside a document, the links of the reasons) keeps it.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_parts.py` in `tests/browser/test_panel_parts.py`
4. The cards stay whole at a phone's width and at a desktop's: at 375 px and at 1280 px, no word of the box that says green or not green, or of a changed link, runs out of its card, and no line breaks between an icon and its first word.
   - no test: the change keeps behavior; the suite holds it

## Tasks

1. The verdict card's icon sits level with the first line of its words, and every plain link of a panel card takes the board's link look. In `skills/lem/assets/board.css`, the verdict card (`#verdict`, drawn by the `tab.verdict` block of `src/lem/board/templates/task/overview.html`) places its icon so that the icon's middle meets the middle of the first line, for each of its three icons, with the reasons list still under the words. The plain links of the panel's cards (`tab.building.important`, `tab.pruned.artifacts`, `tab.review.artifact`, `tab.breaker.artifact` and `.handoff` in `overview.html`, and `way.link` in `src/lem/board/templates/ways.html`) get one class through the `cls` argument of `parts.html:href`, and that class joins the faded-underline rule of `board.css:946` (`--accent-ink`, underline in `--accent` at 45%), with a gap between icon and words that no line break can split; the decisions line's warning icon takes the board's warning ink, `--you` mixed 58% toward `--fg`. The `href` macro itself stays as it is, since chips and other links share it. Browser cases in `tests/browser/test_panel_parts.py` for each criterion, with the fixtures they need in `tests/fixtures/board/panel.py`. Screenshots of the panel before and after into the task directory's `media/`. Serves criteria 1 to 4.

## Decisions

- One class passed through `href`'s `cls`, not a selector such as `.building > a`: the class `building` sits on six cards (scout, part 3), and a structural selector would also reach a link added later to any of them, while the `Inbox` link of `ways.html` sits inside `.answer-way` and a child selector would miss it.
- The look is the existing rule of `board.css:946`, which criterion 2 names ("the faded underline of the links in the panel's box of what happens now"); no new color or underline is made.
- The warning color is `--you`, and a mark in it takes the board's warning ink, `color-mix(in srgb, var(--you) 58%, var(--fg))`: every other warning icon or text of `board.css` takes that mix (the verdict card's icon through its `--ink`), and the raw `--you` colors only fills and borders. On the decisions line's icon the raw `--you` read 2.86 to 1 against its card in light mode (review 2, finding 1).
- A visited link keeps the board's color: an author rule on the class sets `color` on the link in every state, so the browser's visited purple never shows (the developer persona's note in `criteria-read.md`, third read). A browser case clicks a link once and checks its color after.
- The published screens of `assets/screens/` are not drawn again in this task: the showcase test compares only their size in a normal run (scout, part 3), and drawing all eight again would bring in every other change since they were last drawn. The landing's polish pass judges whether a screen now shows a false look.

## The bar

- tests/browser/today/marks.json: the contrast guard's values of today for four light marks go down, `light|panel|building|icon|ic` from 8.93 to 5.95, `light|panel|building|text|1 important decision waits for a` from 8.93 to 5.94, and `light|panel|merge-review|icon|ic` and `light|panel|merge-review|text|merge-review.md` from 8.93 to 5.94. The old 8.93 measured the browser's default link blue, which criteria 2 and 3 replace by the board's link color (`--accent-ink`) and, on the decisions line's icon, by the board's warning ink (`--you` mixed 58% toward `--fg`); that blue is none of the six hues that criterion 8 of `docs/plans/2026-11-27-board-views-tight-like-linear.md` keeps ("no new color comes in"), so the guard held a color the palette does not have. The new values are what those colors give elsewhere in the same file (`light|panel|fact-pr|text|acme/shop#44`: 5.94), so the guard still holds each of the four marks at the board's own color. The dark values only go up (`dark|panel|building|icon|ic` from 6.66 to 7.85) or stay.

## What it will not verify

- Any browser but the Chromium of the browser level.
- The look on the owner's own board before the release: the screenshots come from the browser level's fixtures.
