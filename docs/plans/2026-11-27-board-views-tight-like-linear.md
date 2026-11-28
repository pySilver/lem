# The board's views, tight like Linear

careful: yes, because the topic "A change bends a ruling of the owner" is in reach: tasks 2 and 3 restyle every page for the owner, and the ruling "The monitor is required ... as beautiful as it is now or better" is a judgment only his eye makes; task 3 also changes when the merge sheet's text scrolls, which turns its Approve on (`tools/board-kit/controllers/sheet.js`), so a person merges it.

## Acceptance criteria

Size: full, because it restyles the two shared stylesheets, `lem.css` and `board.css`, and with them every page Lem shows the owner.

1. Every page that links `lem.css` (the board's four views and a task's panel, a question page, the hand-over page) has body text of 13 px and uses five text sizes or fewer in all. Example: `board.css` uses 19 sizes today, among them 13, 12.5, 12, 11.5 and 11 px; after, the board, a question page and `handover.html` together use five sizes or fewer, the 13 px body among them. A text field the owner types into on the phone stays 16 px and counts as one of the five, so that iOS does not zoom in when he types a note. On the phone the body text is 14 px, also one of the five, and browser zoom still makes every page larger.
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_every_page_for_the_owner_uses_five_text_sizes_and_the_13_px_body` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_a_field_the_owner_types_into_on_a_phone_is_16_px` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_type.py::test_every_page_for_the_owner_draws_five_text_sizes_or_fewer` in `tests/browser/test_type.py`, `tests/browser/test_kept.py`, `tests/browser/test_cards.py`, `tests/browser/test_sheets.py`, `tests/browser/board_ui.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_type.py::test_each_field_the_owner_types_into_on_a_phone_is_16_px` in `tests/browser/test_type.py`, `tests/browser/test_kept.py`, `tests/browser/test_cards.py`, `tests/browser/test_sheets.py`, `tests/browser/board_ui.py`
2. Every border and divider is 1 px wide. Example: a task card, a row of "Waits for you" and a tab have 1 px lines, where today the board also has lines of 1.5, 2, 2.5 and 3 px. The colored actor bar on the left of a task card stays 3 px, since it marks who acts and is no border, and the ring that shows the keyboard focus stays visible. The current tab and the selected card show by a fill or a color, not by a thicker line, and the 1 px lines stay visible in dark.
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_every_line_is_1_px_but_the_actors_bar_and_the_focus_ring` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_the_marks_that_are_no_line_are_there` in `tests/unit/board/pages/test_scale.py`
3. All padding, margins and gaps are in steps of 4 px, and corners use three radius values or fewer, the full round of a pill among them. Example: a task card's padding of 10, 12, 11 and 14 px today becomes values such as 8 and 12 px; the 12 radius values of today become three.
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_every_padding_margin_and_gap_is_a_step_of_4_px` in `tests/unit/board/pages/test_scale.py`
   - test: `.venv/bin/python -I -B tests/__main__.py --level unit tests/unit/board/pages/test_scale.py::test_corners_take_three_radii_the_pill_among_them` in `tests/unit/board/pages/test_scale.py`
4. On a phone, each button and each row the owner taps stays as large as today, 40 to 44 px high, while the text, lines and spacing around it follow criteria 1 to 3. Example: on a 390×844 phone the act buttons of a sheet, such as Approve and Drop, are still 44 px high, and an icon button is still 40×40 px.
   - no test: a guard of what must not get worse, which passes on the base by design; held in the suite the checks run by `tests/browser/test_room.py::test_each_thing_the_owner_taps_on_the_phone_keeps_today_s_size`
5. On the computer, a screen shows at least as many tasks and rows as today, and no text is cut that is whole today.
   1. The owner opens the board at 1440×900 with 8 tasks in one column and 15 backlog items.
   2. Today the column shows N cards whole and the Backlog view M items.
   3. After, the column shows N cards or more and the Backlog view M items or more, each with its title, its ask, its actor and its acts.
   4. N and M are counted on today's pictures of the same list, the actor and the wait time of a card stay as easy to see at a glance as today, and a board with one task looks complete.
   - no test: a guard of what must not get worse, which passes on the base by design; held in the suite the checks run by `tests/browser/test_room.py::test_the_long_list_shows_as_many_cards_and_items_whole_as_today_and_cuts_no_text`
6. Every act and every way in stays, in light and dark, at the three phone widths, a tablet and a computer. Example: Approve, Build, Drop, Help, Park, Skip, "start a task", the note field and the keys T, W, B and A all work after the change as before.
   - no test: a guard of what must not get worse, which passes on the base by design; held in the suite the checks run by `tests/browser/test_kept.py::test_every_act_and_way_in_works_at_each_width_in_light_and_dark`
7. A merge sheet whose text is longer than the screen still turns on Approve only after the owner scrolled to its end. Example: on a 390×664 phone a merge review with four reasons does not fit, and Approve stays off until he reaches the fourth reason.
   - no test: a guard of what must not get worse, which passes on the base by design; held in the suite the checks run by `tests/browser/test_sheets.py` and `tests/unit/board/pages/test_scale.py::test_the_merge_sheets_body_ends_in_8_px_of_padding_on_a_phone`
8. The six hues of the palette stay, in light and dark: a page may change the shade of a line or a background, but no new color comes in and none goes. Example: each of the six hues keeps its value in `lem.css`, so the board's colors for a careful task or a green pull request are the ones of today. Each colored mark keeps at least today's contrast against its background, in light and dark.
   - no test: a guard of what must not get worse, which passes on the base by design; held in the suite the checks run by `tests/browser/test_kept.py::test_each_mark_in_a_hue_keeps_its_contrast_of_today_in_light_and_dark` and `tests/unit/board/pages/test_scale.py::test_the_six_hues_keep_their_values_in_light_and_in_dark`
9. A visitor of the landing page and the docs sees the board as it now is: the pictures in `assets/screens/` (board, task, backlog and phone, light and dark) are made again from the new look, and each alt text still says what its picture shows. The pictures show the example tasks of the demo afternoon, with no real task, branch or person, and they stay in Lem's own repository.
   - no test: the pictures and their alt texts; `tests/browser/test_showcase.py` writes the pictures and `tests/unit/guides` reads them by path, but only an eye can say that a picture shows the new look and that an alt text says what it shows
10. Each act and each link shows once in one card, one row or one bar of the board, and a task's panel shows "Open the session" once. Example: today the "Now" card of a task's panel can show "Open the session" in its answer and again in its footer, and the panel's header can show it a third time; after, the panel shows it once, and the session still opens from there.
   - test: `.venv/bin/python -I -B tests/__main__.py --level browser tests/browser/test_once.py::test_each_act_and_link_shows_once_in_its_card_row_bar_and_panel` in `tests/browser/test_once.py`, `tests/browser/test_kept.py`, `tests/browser/test_sheets.py`, `tests/browser/board_ui.py`, `tests/fixtures/board/beside.py`

## How it works

The four tasks run one after another, and each one reads what the one before it left.

```mermaid
flowchart TD
  A["Task 1: the long demo list, the counts and pictures of today"] --> B["Task 2: the shared scale in lem.css, the question page and the hand-over page"]
  B --> C["Task 3: the board under the scale, at every width"]
  C --> D["Task 4: the pictures of the landing page and the docs, and the pictures after"]
  A -->|"N, M and the pictures before"| C
  A -->|"the pictures before"| D
```

## Tasks

1. **The measure of today.** Serves criteria 4, 5, 6 and 8, and gives the evidence of 1 to 3.
   - A demo list longer than the screen, beside the demo afternoon in `tests/fixtures/board/`: 8
     tasks in one column and 15 backlog items, each with demo words only (no real task, branch or
     person). Every card of the list has an ask, a state line and at least one chip, and every
     item has tags and a place, so that each part the count names is there on every row. The demo
     afternoon itself stays as it is, since the pictures of criterion 9 show it.
   - A browser test that opens that list at 1440×900 on today's stylesheets and counts the rows
     each view shows whole, in the state the view opens with. A card (`article.tc` of
     `tasks.html`) is whole when its box lies inside the visible box of its `.col-body`, and its
     title, ask, state line, time, chips and actor bar are inside the card and not cut. A Backlog
     item is the closed `details.bl-item` of `backlog.html`, as the view opens: whole when its
     `summary` (title, tags, place) lies inside the view's visible box and is not cut. An item's
     acts (Start a task, Drop) are in its body, which opens on a tap; the test of criterion 6
     opens an item and finds them. The test writes N and M into the test as constants and asserts
     "N or more" and "M or more". It also asserts that no text of a card or a row is cut (no clamp
     that hides a word the card shows whole today, no overflow past its box).
   - A browser test for criterion 6: at 375×812, 390×844, 430×932, a tablet of 820×1180 and
     1440×900, in light and dark, each act and way in of the example (Approve, Build, Drop, Help,
     Park, Skip, "start a task", the note field, the keys T, W, B and A) is there, visible, and
     works. Reuse what `tests/browser/test_views.py`, `test_keys.py`, `test_sheets.py` and
     `test_cards.py` already open; add only what they do not reach.
   - A browser test for the contrast of criterion 8. A mark's surface is the computed background
     of the box it sits on, and `board.css` paints most of them through its own tokens (`--tile`,
     `--tile-hi`, `--tray`, `--side`), each a `color-mix` of `lem.css`'s: a light task card is
     `--tile`, which is `--bg` today. In light and dark, on each view and a task's panel, the test
     finds each mark in one of the six hues (the actor bar's inset shadow, a dot, a chip, a count,
     a state's text) and computes its contrast against the computed background under it. It runs
     on the base commit and writes the value of each mark into the test as a constant, by the
     mark's place (its card or row, and its kind); after the change each mark keeps at least its
     own value, since criterion 8 says "each colored mark" (logged decision 10). A card moved from
     `--tile` to `--card-hi` lowers its actor bar's value, and the test fails.
   - A browser test for the tap targets of criterion 4: at 390×844 on the base commit it measures
     the rendered height and width of every element the owner taps on each view, a task's panel
     and a question page, found by its role (a link, a button, a `summary`, a tab, a text field):
     `.wi`, `.vbtn`, the act buttons of a sheet, `.btn`, `.ibtn`, `.sr`, the task tabs
     `.app .ptab` (`#ptabs` of `src/lem/board/templates/task/panel.html`) and a question page's
     `.hd-btn` among them. It writes the values into the test by each element's place; after the
     change each keeps at least that (task 3 names why a stylesheet count cannot hold it;
     logged decision 9).
   - These tests pass on the base commit by design: they guard "at least as many", "every act
     stays" and "at least today's contrast", and the restyle of tasks 2 and 3 must not make them
     red. They are no criterion's test line (decision 5).
   - The pictures of today, into the task directory's `media/` (not into git): each view
     (Tasks, Waits for you, Backlog, Activity, a task's panel) at 1440×900 and 390×844 in light and
     dark, the long list at 1440×900, a question page and `handover.html`. Name each by what it
     shows, flat in `media/` and ending in `-before.png` (`media/tasks-light-1440-before.png`): the
     board's pair matcher (`PAIR` in `src/lem/board/views/panel/shots.py`) pairs
     `media/NAME-before.png` with `media/NAME-after.png` by the name before `-before` or
     `-after` (logged decision 7).
   - A count of today into the task directory's `measure-before.md`: the distinct text sizes, the
     border widths, the spacing values and the radii of `lem.css`, `board.css`, `push.css`,
     `skills/lem-ask/runtime/ask.css` and the style of `handover.html`, with the command that made
     it.
   - Files: `tests/fixtures/board/` (a new module), `tests/browser/` (one or two new test files,
     and `server.py` or `board_ui.py` only when the list needs a way in).
2. **The shared scale.** Serves criteria 1, 2, 3 and 8 for every page but the board.
   - First, before any value of the scale is chosen, load the `frontend-design` skill: the owner
     named it for this work (`directions.md`). It is the plugin `frontend-design@claude-plugins-official`;
     where the session lists it, the Skill tool's `frontend-design:frontend-design`, else its
     `SKILL.md` read by its path in that plugin's folder, which `~/.claude/plugins/installed_plugins.json`
     names. The lead's brief names it, and `directions.md` by its path: a builder loads only the
     skills its brief names (`agents/lem-builder.md`).
   - In `skills/lem/assets/lem.css`: the tokens of the scale. Five text sizes in all, the 13 px
     body, the 14 px body on the phone (below 701 px, the board's phone breakpoint) and the 16 px
     of a text field among them, so two sizes are free for the builder (for example 11 and 12 px,
     for a label and a meta line); no size above 16 px. The spacing tokens in steps of 4 px. Three
     radii, the pill among them. One line width, 1 px, with line colors that stay visible in dark.
     The shared parts (`.btn`, `.card`, `.tabs`, `.tab`, `.chip`, the header) take the tokens.
     The six hues keep their values; a background or a line may change its shade only when each
     hue keeps at least today's contrast against it, in light and dark (criterion 8).
   - The comment at the top of `lem.css` says what the look is after the change (it says "text at
     16 px" and "No text is smaller than 12 px" today; `outside.md` names the second as false).
   - `skills/lem/assets/handover.html` takes the scale.
   - The question page, `skills/lem-ask/runtime/ask.css`, takes the same sizes, line width,
     spacing steps and radii. Its colors stay its own (it reads the agterm theme), since it does
     not link `lem.css` (decision 1 below).
   - A unit test that reads the stylesheets and holds the rules: the text sizes of `lem.css`,
     `ask.css` and `handover.html` together are five or fewer, 13, 14 and 16 px among them; every
     border width is 1 px; every padding, margin and gap is a multiple of 4 px; three radii or
     fewer. It names its allowed exceptions by selector (the actor bar's 3 px, the focus ring) and
     no others. Task 3 adds `board.css` to it. A unit test for criterion 8: the six hues' values in
     `lem.css`. The contrast of criterion 8 is task 1's browser test.
   - A device's inset is no spacing value of Lem's. The board's `head` macro
     (`src/lem/board/templates/assets.html`) sets `viewport-fit=cover`, and `board.css` adds
     `env(safe-area-inset-top)` or `env(safe-area-inset-bottom)` to a length in seven rules, such as
     `padding: 12px 16px max(12px, env(safe-area-inset-bottom)) 18px` on the phone sheet's
     `.cf-foot`. In `max(A, env(...))` and `calc(A + env(...))` the test checks the term A against
     the 4 px steps and skips the `env()` term; every `env()` term of today stays, so that a sheet's
     foot never lies under the phone's home bar.
   - Once task 3 adds `board.css`, the test also asserts that the bottom padding of the merge
     sheet's scrolling body (`.app .cf-sheet[data-js-sheet] .cf-body`) is 8 px or more (logged decision 8).
   - Files: `skills/lem/assets/lem.css`, `skills/lem/assets/handover.html`,
     `skills/lem-ask/runtime/ask.css`, a new test in `tests/unit/` (beside the tests of the board's
     assets).
3. **The board under the scale.** Serves criteria 1 to 8 and 10 for the board's views and a task's panel.
   - First, load the `frontend-design` skill as task 2 does, before any layout is chosen.
   - Each act and each link once (criterion 10, the owner's word in the build, decision 6). A task's
     panel can show "Open the session" three times today: in a way of the "Now" card
     (`ways` in `src/lem/board/templates/forms.html`, `way.jump`), in that card's footer
     (`now.foot.jump` in `src/lem/board/templates/task/now.html`) and in the panel's header
     (`head.acts.session` in `src/lem/board/templates/task/head.html`), and a fact can carry one
     more (`fact.jump` in `src/lem/board/templates/task/shared.html`). Find where the view models
     of `src/lem/board/views/` set each of these, and keep one for each place the owner sees at one
     time: the panel shows "Open the session" once, where the owner acts, and the session still
     opens from there (criterion 6). Look in each view, each row of "Waits for you", each card and
     each sheet for any other act or link that shows twice in one card, row or bar, and keep one.
     A browser test opens the demo afternoon's tasks in each view and a task's panel, in each
     state the demo has, at 1440×900 and 390×844, and asserts that no card, row, bar or panel
     holds two acts or links with the same name and target; it fails on the base commit, so it is
     criterion 10's test line. The unit tests of the view models that set a `jump` change with
     them.
   - `skills/lem/assets/board.css`, `skills/lem/assets/push.css` and, where a class or a wrapper is
     needed, the templates of `src/lem/board/templates/`: the density and the exactness of Linear,
     on the tokens of task 2. The `head` macro of `src/lem/board/templates/assets.html` loads
     `lem.css`, `board.css` and `push.css` on every board page, and `push.css` styles the rows of
     `push.html` in "Waits for you" and in the phone's drawer (`.push-top b` at 14.5 px, a gap of
     14 px today). Both layers of `board.css` (the base rules from line 1, the `.app` rules of the
     served board from line 544) follow the scale; an edit of only the first layer may have no
     effect.
   - The current tab and the selected card show by a fill or a color, not by a thicker line. The
     actor bar stays `inset 3px 0 0`.
   - On the phone (below 701 px) the tap targets keep today's heights: `.wi`, `.vbtn` and the act
     buttons 44 px, `.btn` 40 px, `.ibtn` 40×40 px, `.sr` 48 px, the task tabs `.app .ptab` (about
     43 px from their padding, border and text), every other element the owner taps, and a
     question page's `.hd-btn`, whose phone rule in `ask.css` sets padding and no height. A stylesheet count cannot see a
     height that padding and type make, so task 1 measures each of these in the browser at 390×844
     on the base commit (the box's rendered height and width) and writes the values into a browser
     test (task 1's); after the change each keeps at least that. `check_layout` in
     `tests/browser/test_cards.py` accepts 24 px, and it is not this test.
   - Every text field the owner types into renders at 16 px on the phone, read in the browser:
     the note field (`.act-field input, textarea`), the search field (`.search-field input`), the
     backlog's filter (`.bl-bar input`, which takes `font: inherit`, 14 px today) and a question
     page's note (`.hd-text textarea`). The test reads the computed `font-size` of every `input`
     that takes text and every `textarea` a page shows at 390×844; the backlog's filter makes it
     fail on the base commit, so it is a test line of criterion 1.
   - The sheet of a merge review: at 390×664 a review with four reasons still does not fit, and
     `tests/browser/test_sheets.py` passes unchanged. Its
     `test_merge_approval_requires_a_read_to_the_end_and_resets_after_a_new_proposal` asserts that
     the body scrolls for the first proposal, for the new one with four reasons and for the one
     with three. `read` in `tools/board-kit/controllers/sheet.js` takes a body that ends within
     `SLACK` (4 px) of the bottom as read, so the builder reads each of the three bodies in the
     browser after the restyle and reports by how many pixels each overflows. When one of them
     fits, or overflows by `SLACK` or less, that is a conflict with criterion 7's example: stop and
     report it, and change neither the test's reasons nor `SLACK`. The bottom padding of the
     scrolling body (`.app .cf-sheet[data-js-sheet] .cf-body`, 18 px today) stays above `SLACK`,
     8 px or more, so that an overflow of `SLACK` or less is padding and never text; task 2's
     stylesheet test asserts it (logged decision 8).
   - `tests/browser/test_joined_switcher.py` pins a 13 px host name: it stays true with the 13 px
     body.
   - The tests of task 1 pass: N cards or more and M items or more, and every act at every width.
   - The unit test of task 2 reads `board.css` and `push.css` too.
   - The pictures after, into the task directory's `media/`, each with the name of its before and
     `-after.png` in place of `-before.png`, the same size and the same data, and `measure-after.md`
     with the same count. The builder's report links each pair by its path, and the lead's report
     shows them under "What the owner gets" (`skills/lem/stages/build.md`, "The report"), which
     the task's "Done when" asks for.
   - The chart's base size of decision 4: `tools/board-kit/charts.js` and the built
     `skills/lem/assets/vendor/board-app.js`.
   - A rendered count of text sizes (logged decision 11): a browser test reads the computed `font-size`
     of every text that the board's four views, a task's panel, a question page and
     `handover.html` show, in light and dark, at 1440×900 and 390×844, and asserts five sizes or
     fewer in all, 13, 14 and 16 px among them. It skips every text inside an `svg` (each chart and
     diagram of the board and of the question page, inline or open in `.cl-pane`, where `copyOf`
     in `tools/board-kit/controllers/chart.js` puts its copy) and the question's samples
     (`.hd-sample`). Sizes set by a script or an inline style outside an `svg` count. It fails on
     the base commit, so it is a test line of criterion 1.
   - Files: `skills/lem/assets/board.css`, `skills/lem/assets/push.css`,
     `tools/board-kit/charts.js`, `skills/lem/assets/vendor/board-app.js`, templates in
     `src/lem/board/templates/` where the look or criterion 10 needs them, the view models of
     `src/lem/board/views/` that set a duplicate act or link, the tests named above.
4. **The pictures for a visitor.** Serves criterion 9; the documentation task.
   - Make `assets/screens/` again from the new look with the command in the docstring of
     `tests/browser/test_showcase.py` (`UPDATE_LEM_SCREENS=1`), which writes board, task, backlog
     and phone, light and dark, from the demo afternoon.
   - Read each alt text and caption that shows them: `landing/index.html`, `docs/index.md`,
     `docs/phone.md`, `docs/when-lem-needs-you.md` (and any other page that a search for
     `assets/screens` or `screens/` finds). Each still says what its picture shows; correct the
     words that the new look makes false.
   - Correct each other text the change makes false: a guide or `tools/board-kit/README.md` that
     describes the board's sizes or room, and `docs/settings.md` if it names a size. Build the docs
     (`.venv/bin/zensical build --clean`) and look at the pages that show the pictures at a phone
     width and a computer width.
   - Files: `assets/screens/*.png`, and the pages above where a word is false.

## Decisions of the plan

1. **The question page takes the scale, and keeps its colors.** The approved criterion 1 names "a
   question page" among the pages that link `lem.css`, but `src/lem/cli/ask/html.py` builds that
   page with `skills/lem-ask/runtime/ask.css` inline and no `lem.css`, and its colors come from
   the agterm theme. The plan gives `ask.css` the same sizes, line width, spacing and radii, and
   leaves its colors and its link as they are. It rests on the owner's "y" to Q1 ("every Lem
   page") and on the criterion's example, which counts a question page among the five sizes.
   Linking `lem.css` there would bring Lem's palette into a page that shows the agterm theme
   today, a change of colors criterion 8 does not ask for. The missing link is a defect against the
   ruling "A page for the owner has the board's look", outside this request: `outside.md`.
2. **The focus ring is no border.** Criterion 2 asks that the ring "stays visible", not that it is
   1 px: it keeps today's width.
3. **The phone's breakpoint stays at 701 px**, and the 14 px body is below it, so that the phone
   size of criterion 1 and the tap targets of criterion 4 apply to the same widths.
4. **What counts as a text size** is each `font-size`, and the size of each `font` shorthand, in
   the stylesheets the pages load, in px, also inside a media query, and the size the browser uses
   for each text of the page's own look. Two kinds of text are drawings, which the counts of
   criteria 1 to 3 leave out, and the rendered count of task 3 skips them (logged decision 11): every
   text inside an `svg`, and the question's samples:
   - the text inside a chart's SVG (`.chart-svg`, and its open copy in `.cl-pane`), which Pele draws from one base size and scales
     by 0.875 and 0.75 for its own parts, and which the owner pans and zooms. Its base size moves
     from 13.5 px (`draw` in `tools/board-kit/charts.js`) to the 13 px body, so that a chart's
     main text is the page's; task 3 builds `skills/lem/assets/vendor/board-app.js` again with
     `npm --prefix tools/board-kit run build -- --keep-icons`;
   - a sample that a question's spec asks the owner to judge (the `type`, `radius` and `gap`
     previews that `block` in `skills/lem-ask/runtime/ask.js` draws at the spec's own values, such
     as the 19 px sample of `skills/lem-ask/templates/design-tokens.json`). It shows a value he
     picks, and drawn at the page's sizes it would show him a wrong one.
5. **Criteria 4 to 8 are guards, and their tests are no criterion's test line.** Their tests
   (task 1's count, acts, tap targets and contrast, and `tests/browser/test_sheets.py`) hold what must not get worse, so they pass on the base commit by design. A test
   line under a criterion must fail on the base commit: `lem criteria red` refuses one that passes
   there (`problem_of` in `src/lem/model/landing/checks_red.py`). So at the end of the build each
   of criteria 4 to 8 gets `- no test: a guard of what must not get worse, which passes on the base
   by design; held in the suite the checks run by TEST`, with each test that holds it by its file
   and name. Criteria 1 to 3 get the tests that fail on the base commit (the stylesheet count of
   task 2, and the rendered text fields and the rendered count of text sizes of task 3), and criterion 9 gets `- no test:` with its
   reason, the pictures and their alt texts.

## What this plan will not verify

- That the new look is "perfect" and as dense and exact as Linear: only the owner's eye can say
  it, so the call is careful and he merges.
- That iOS Safari does not zoom in on a 16 px field: the tests read the size in Chromium, not on an
  iPhone.
- That the guards of decision 5 run at the landing: `.lem/settings.toml` names `bash tests/all.sh`
  as the checks' one command, and the branch holds no `tests/all.sh` (an outside defect for the
  report, not this plan's to repair).

## Plan talk

### Who argued the plan

- The reviewer: Codex, GPT 6.2 Sol at high effort, as its pane's status line showed it ("GPT 6.2
  Sol high"). Its seat is `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`. It sat alone, with
  no stand-in.
- The defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed it
  ("Opus 5.5 high"). The two are of different families.

Seven turns, ten questions, all in the reviewer's first list. Agreement carries no authority: the
review before the pull request reads each settled position as a claim.

### The list and how each question ended

1. **What evidence Lem accepts for the guard criteria** (decision 5; `problem_of` in
   `src/lem/model/landing/checks_red.py`). Settled: criteria 4 to 8 are guards whose tests pass on
   the base by design and get a `no test:` line that names them; the whole suite in the checks is
   their proof (`skills/lem/stages/build.md`, step 1), and a missing `tests/all.sh` fails the
   checks (`passed=not code` in `outcome_of`, `src/lem/app/landing/checks_run.py`). Repair
   b14bf392, a change of decision 5; the reviewer: closed, at the cause. Settled by the two, not
   checked by the review.
2. **`push.css` is outside the work and the count** (the `head` macro of
   `src/lem/board/templates/assets.html`). Settled: tasks 1 to 3 take it. Repair 4427499d.
   Settled by the two, not checked by the review.
3. **What a whole row is in the before count** (`backlog.html`, `tasks.html`). Open, a design
   choice. The plan (repair c667d598): a row is whole in the state the view opens with, a card
   inside its `.col-body` with its parts uncut, a Backlog item as its closed `summary`; the acts
   of an item are found by criterion 6's test. The reviewer: the open item's text (`.bl-text` in
   `.bl-body`) is text whole today by criterion 5, and a clamp on it passes both tests. The
   ladder: the gate judged it cheap (one assertion, which nobody sees before the merge, and the
   owner merges), so the kept decision stands: logged decision 12, option A. The judge recommended
   B.
4. **What keeps the read gate when a merge sheet nearly fits** (`SLACK` and `read` in
   `tools/board-kit/controllers/sheet.js`). Open, a design choice. The plan (repair 08d1713f, and
   a refutation): the builder reads the overflow of the test's three bodies and stops when one
   fits or overflows by `SLACK` or less; a bottom padding of 4 px or more on `.cf-body` (18 px
   today, `board.css` line 1166) keeps an overflow of `SLACK` or less inside the padding. The
   reviewer: task 3 leaves that padding open and 0 is on the scale, so another review can end
   4 px under the fold and be read at scroll 0 while the demo checks pass. The ladder: the gate
   judged it checkable by `read` and criterion 7: logged decision 8, option B, a bottom padding of
   8 px or more, asserted by the stylesheet test.
5. **What the size count includes after the browser renders the page** (decision 4; `draw` in
   `tools/board-kit/charts.js`, `block` in `skills/lem-ask/runtime/ask.js`). Open, a design
   choice. The plan (repair 0d73ccb8, a change of decision 4): a chart's SVG text and a
   question's samples are drawings outside the counts, and the chart's base moves to 13 px. The
   reviewer: closed at the cause as a decision, but no task runs the rendered count that
   decision 4 defines, and `.chart-svg` does not name the copy that `copyOf` in
   `tools/board-kit/controllers/chart.js` puts in `.cl-pane`. The ladder: the gate judged it
   checkable (sizes set by script: `charts.js` line 125, `ask.js` lines 186 and 328): logged
   decision 11, option B, a rendered count in task 3 that skips every text inside an `svg`.
6. **How the contrast test covers the surface under a mark** (`--tile` in `board.css`). Open, a
   design choice. The plan (repair e7cdf2cf): a browser test reads each mark in one of the six
   hues against the computed background under it, with a floor for each kind of mark. The
   reviewer: a floor per kind hides a loss on one mark (the light green task bar from 3.31 to
   2.84 on `--card-hi`, the teal one at 2.81; the defender did not recompute these), and
   criterion 8 says "each colored mark". The ladder: the gate judged it checkable by criterion
   8's words: logged decision 10, option B, a floor for each mark by its place.
7. **What checks a phone control's size as rendered** (`.hd-btn` in `ask.css`, `.bl-bar input`).
   Open, a design choice. The plan (repairs 808977e6 and c983c917): task 1 measures the rendered
   boxes of `.wi`, `.vbtn`, a sheet's act buttons, `.btn`, `.ibtn`, `.sr` and `.hd-btn`, and
   every text field renders at 16 px on the phone. The reviewer: the task tabs, `.app .ptab`
   (`board.css` line 738, about 43 px high today), are a tap target the list leaves out. The
   ladder: the gate judged it checkable by criterion 4's "each": logged decision 9, option B,
   every element the owner taps, found by its role, `.ptab` among them.
8. **A device's inset in a length** (`env(safe-area-inset-bottom)` on `.cf-foot`). Settled: the
   test checks the term beside `env()` and every `env()` term stays. Repair 0eeb94fb. Settled by
   the two, not checked by the review.
9. **How the report shows the pairs of pictures** (`PAIR` in
   `src/lem/board/views/panel/shots.py`). Open, a design choice. The plan (repair f3474f5c): flat
   names `media/NAME-before.png` and `media/NAME-after.png`, linked from the reports. The
   reviewer: the pairs work, but the plan's clause "finds no picture in a subfolder" is false,
   since `.+` takes a slash. The ladder: the gate judged it checkable, and `shots` gave one pair
   for `media/phone/tasks-before.png` and `media/phone/tasks-after.png`: logged decision 7,
   option B, the clause removed.
10. **Which brief tells a builder to load `frontend-design`** (`agents/lem-builder.md`, the rule on
    skills). Settled: tasks 2 and 3 load it first, and the lead's brief names it. Repair
    eb97e5ec. Settled by the two, not checked by the review.

### Mechanisms, raised and refused

- No repair added a guard, a job, an invalidation, a cache, a flag, a sync or a retry to the
  product. Two repairs changed a decision of the plan: question 1 (decision 5, closed at the
  cause) and question 5 (decision 4). No decision was named by two questions.
- No question was raised after the first turn, and no addition was refused as unpriced.

### What changed in the plan

- Task 1: the demo list gives every row each counted part (3); a whole row in the state each view
  opens with (3); the browser tests of contrast (6) and of the rendered tap targets (7) move
  here; the pictures go flat into `media/` as pairs (9); the count reads `push.css` (2); its
  tests are no criterion's test line (1).
- Task 2: loads `frontend-design` first (10); the hues' values only in its unit test, contrast in
  task 1 (6); a device's inset in a length (8).
- Task 3: loads `frontend-design` first (10); `push.css` and the `.app` layer from line 544 (2);
  the rendered tap targets, `.hd-btn` among them, and the 16 px text fields on the phone (7); the
  stop on the three bodies of the merge test and `SLACK` (4); the chart's base size, `charts.js`
  and the built `board-app.js` (5); the pictures after and their links in the reports (9).
- Decisions: decision 4, the drawings outside the count (5); decision 5, the guard criteria (1,
  7); "What this plan will not verify": the missing `tests/all.sh` (1).
- After the talk, the ladder's picks (each by the gate, level 0): task 1's pair names (7) and
  floor for each mark (10) and tap targets found by role (9); task 2's padding floor of the
  merge sheet (8); task 3's padding floor (8), `.ptab` (9) and rendered count of text sizes (11);
  decision 4's skip list (11). Question 3 kept the plan (12).
