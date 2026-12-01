# Board status highlights, made clear

careful: no, because the one topic in reach, "A pull request says green when it should not", is reached only as a display: the board reads `landing.proposed.green` from the record and writes no green value, no task here touches a writer of it (`src/lem/app/landing/propose_made.py`, `merge_facts.py`), and criterion 3 pins the not-green display with a test.

## Acceptance criteria

Size: full, because the header and the footer of every board view, the Tasks view's column heads and the stream's live sign change, with the tests that pin them.

1. The header of every board view names the view and holds no status line and no status chips: the Tasks view's header shows "Tasks", the quiet words "land on main", the search button and the New task button, and none of "1 builds, 7 in checks and review, 3 queued", "1 proposed, green", "checked 1m 24s ago" or "14 landed today".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_header_and_lines.py` in `tests/unit/board/pages/test_header_and_lines.py`, `tests/fixtures/board/frame.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_column_lines.py` in `tests/browser/test_column_lines.py`
2. Each column of the Tasks view shows one plain line under its name that says what its tasks do now, and a part whose count is 0 is left out:
   1. "Building 4", with 1 task at work and 3 queued, shows "1 at work · 3 queued".
   2. "Building 2", with 2 tasks at work and none queued, shows "2 at work".
   3. "Checks and review 7", with one pull request open and green, shows "1 pull request open, green".
   4. "Done 28", with 14 tasks landed today, shows "14 landed today".
   5. "Waits for you" shows no line: its cards say what each one needs.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_column_lines.py` in `tests/unit/board/views/test_column_lines.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_header_and_lines.py` in `tests/unit/board/pages/test_header_and_lines.py`, `tests/fixtures/board/columns.py`
3. A pull request that is not green always shows in amber in its column's line: with pull request 121 open and green and pull request 122 open and not green, "Checks and review" shows "1 pull request open, green · 1 not green", and "1 not green" is amber.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_column_lines.py` in `tests/unit/board/views/test_column_lines.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_header_and_lines.py` in `tests/unit/board/pages/test_header_and_lines.py`, `tests/fixtures/board/columns.py`
4. The footer of every view shows one live sign and no other status text: a green dot and the word "live" while the board's stream is connected and its looks are fresh; on hover, or a tap on a phone, it shows "read the state 5s ago · looked at GitHub 1m 24s ago · last change just now". The count "2363 entries" shows nowhere.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_live_sign.py tests/unit/board/pages/test_live_sign.py tests/unit/board/pages/test_permanent_outside_parts.py` in `tests/unit/board/views/test_live_sign.py`, `tests/unit/board/pages/test_live_sign.py`, `tests/unit/board/pages/test_permanent_outside_parts.py`, `tests/fixtures/board/frame.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py` in `tests/browser/test_live_sign.py`
5. The live sign turns amber or red, with words beside the dot, when something is wrong, and goes back to green when it is right again:
   1. A pull request is open and the board has not looked at GitHub for more than 10 minutes: amber, "GitHub not checked for 12m".
   2. The last look at GitHub failed: red, with the failure's own words.
   3. A task's file does not read: red, "1 file does not read", with the file on hover.
   4. The page lost its stream: red, with the stream's own words for it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_live_sign.py tests/unit/board/pages/test_live_sign.py` in `tests/unit/board/views/test_live_sign.py`, `tests/unit/board/pages/test_live_sign.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py` in `tests/browser/test_live_sign.py`
6. The views "Waits for you", "Backlog" and "Activity" follow the same rule: no status line in the header, the counts that their header line shows today in their own section headings, and the same live sign in the footer.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_header_and_lines.py tests/unit/board/pages/test_sections.py` in `tests/unit/board/pages/test_header_and_lines.py`, `tests/unit/board/pages/test_sections.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_live_sign.py` in `tests/unit/board/pages/test_live_sign.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py` in `tests/browser/test_live_sign.py`
7. The new form reads at a phone width (375, 390 and 430 px), a tablet and a computer, in light and dark: each column's line shows under its name, the live sign shows in the footer, and no text is cut or overlaps.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_column_lines.py` in `tests/browser/test_column_lines.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py` in `tests/browser/test_live_sign.py`

## How it works

The live sign shows one state at a time. The worst state wins.

```mermaid
flowchart TD
  A["The page draws the footer"] --> B{"Is the stream down?"}
  B -->|"yes"| R1["Red: the stream's own words"]
  B -->|"no"| C{"Did the last look at GitHub fail, or does a file not read?"}
  C -->|"yes"| R2["Red: the failure's words, or 1 file does not read"]
  C -->|"no"| D{"Did an open pull request get no look for two look intervals?"}
  D -->|"yes"| Y["Amber: GitHub not checked for 12m"]
  D -->|"no"| G["Green: live"]
```

## Tasks

1. **The header names the view, and each column says its own status.** Criteria 1, 2, 3, 6 (the
   header and the section headings) and 7 (the header and the column lines).
   - The bar above every view (`bars.topbar`, `Topbar`, `templates/bars.html`) shows the view's
     title, the quiet words "land on BASE" (no chip, no icon, the dim text color), the search
     button and the New task button. It has no second line and no chips on any view: `summary`
     and `chips` leave `Topbar`, and `forge.chips`, `forge.proposed_chip`, `forge.look_chip`,
     `forge.landed_chip` and `summary.tasks_line` with `PARTS` go where nothing else calls them
     (the window title, `bars.head`, keeps its own count: out of scope, decision 3).
   - Each `Column` of the Tasks view gets its line as parts, each part its words and an optional
     look (`views/tasks.py`, `inputs/tasks.py`, `templates/tasks.html`), drawn under the column's
     name in `.col-head`, and a part whose count is 0 is left out:
     - Building: "N at work" (every task of the column that is not `queued`) and "N queued",
       joined by " · ".
     - Checks and review: "N pull request(s) open, green" and "N not green" in the look `you`
       (amber), from the open tasks' `landing.proposed.green`, the facts `forge.proposed` reads
       today. With no pull request open, the column has no line.
     - Done: "N landed today", on the page's clock, the count `forge.landed_chip` makes today.
     - Waits for you: no line.
   - "Waits for you": the count of its header line moves into a lane head over the stacks, in the
     form of the "Parked N" lane head (`templates/waits.html`): "Now N", with "the most pressing
     first" as its title. With nothing waiting, the view keeps the words "Nothing waits for you".
     The older ended tasks' page puts its count into its card head: "Older tasks N". Backlog and
     Activity lose their fixed header line; their counts are in their own headings and filter
     chips already.
   - Styles in `skills/lem/assets/board.css`: the column line in the dim text, one line, cut with
     an ellipsis and its whole text as the title when the column is narrow; amber from the look
     `you`. On a phone (`max-width: 700px`), where one column shows at a time, its line shows
     under its head.
   - Tests: the unit cases of the column lines (each case of criteria 2 and 3 as a call), the
     header's fields on every view, and the fixtures and cases that pin the old header
     (`tests/fixtures/board/frame.py`, `test_frame.py`, `test_kanban_rules.py:138` and `150`,
     `test_cases_sessions.py:621`, `test_shapes.py`); a browser case that opens Tasks and Waits for
     you at 375, 390 and 430 px, a tablet and a computer, in light and dark, and checks that
     each column's line shows under its name and no text overlaps.
2. **The footer is one live sign.** Criteria 4, 5, 6 (the footer) and 7 (the footer).
   - The footer (`status.statusbar`, `Statusbar`, `templates/status.html`) holds one sign: a dot
     and its words. It carries the server's facts as data on a hidden part of the footer,
     `#status-facts`, beside the sign: when the state was read, when the board last looked at
     GitHub, the look's failure words, the longest wait of the open pull requests a missed look
     starves (`forge_open.starved`, two look intervals, decision 5) with a hover that names them
     and the last failed look when it is newer than the last good one, and what did not read.
     `events` ("2363 entries"),
     `forge`, `forge_title`, `forge_bad` and the unused `forge_when` (`outside.md`) leave
     `Statusbar`.
   - `.st-live` stays the stream's element (its id, `data-turbo-permanent`,
     `data-controller="stream"`), since five browser cases find it by `#status .st-live`. `say()`
     in `tools/board-kit/controllers/stream.js` draws the one sign from the stream's state and the
     facts' data (`document.getElementById('status-facts')`, read again on each tick, so pushed
     facts count at once), by the order of "How it works": the stream's own words in red while
     it is down; the failure's words, or "1 file does not read" with the file on hover, in red;
     "GitHub not checked for 12m" in amber while a missed look starves an open pull request, N
     the longest wait; else a green "live". "connecting…" at the first open stays grey.
   - The details line: "read the state 5s ago · looked at GitHub 1m 24s ago · last change just
     now", as the title on hover and as a line that a tap on the sign shows and hides. With no
     look yet it says "GitHub not asked yet", with no pull request open "no pull request is open;
     the board asks GitHub nothing", and on a board of example tasks "example tasks: no forge is
     asked", in place of the look's part.
   - Build `skills/lem/assets/vendor/board-app.js` again with the command of `[built]` in
     `.lem/settings.toml`, and commit the built file with the source.
   - Styles in `board.css`: the dot green, amber (`--you`) or red (`--bad`), the footer's other
     spans gone, and the phone rules at lines 563-564 and 891-894 made right for one sign.
   - Tests: unit cases of the footer's facts (`tests/unit/board/inputs/test_expected.py:204`,
     `test_shapes.py`, `test_frame.py`); browser cases for green, the amber stale look, a failed
     look, a file that does not read, and a lost stream, with the five cases that find
     `#status .st-live` still green; the footer at the widths and schemes of criterion 7.
   - The footer is no push part, and the sign and its details stand outside every part: Turbo's
     stream renderer puts a copy in place of a permanent element that a pushed part holds, and
     the copy's stream opens behind and takes a refresh of the whole page (decision 19).
     `tests/unit/board/pages/test_permanent_outside_parts.py` holds this for every view.
3. **The board's guide and pictures show the new form.** No criterion.
   - `docs/board.md`, "The views": one or two sentences in STE on the line under each column and
     the live sign in the footer.
   - `assets/screens/board-light.png`, `board-dark.png`, `phone-light.png` and `phone-dark.png`
     show today's header and footer: take them again from a board of example tasks (`lem board
     --demo`) at the same sizes (1440 by 900, 390 by 844), with the server of the worktree and
     `LEM_SERVE=off` for every other `lem` call.

## The decisions of the plan

- **Checks and review counts only its pull requests.** The approved case 2.3 shows "1 pull request
  open, green" for a column of 7, so the line says what the column's total does not; with no pull
  request open the column has no line, as a part of 0 is left out.
- **"At work" is every task of Building that is not queued.** A blocked task and a plan to read
  stand in "Waits for you" (`standing.YOURS`), so the rest of Building is a session at work; case
  2.1 matches today's "1 builds, 3 queued" for Building 4.
- **No view keeps a second header line.** Backlog's and Activity's fixed lines describe the view
  and hold no count; criterion 1 names a header that names the view, so they go.
- **The page's inputs are no record.** `Topbar`, `Statusbar` and `Column` are drawn for each request
  and never written (no `msgspec.json.encode` of a frame input in `src/lem/board`), so the
  two-release rule of `AGENTS.md` does not reach them, and their old fields go in one release.
- **The stream's element draws the sign.** Only the browser knows the stream's state and the time
  that passes; the server gives its facts as data on a part of the footer, which a push or a
  refresh replaces, and the permanent `.st-live`, outside every part, reads them on each tick.
- **The task `board-looks-at-open-pull-requests` changes `status.py` too.** Its fix of the footer's
  words with no pull request open meets this task's new footer; whichever lands second keeps the
  live sign of criterion 4 and that task's rule for its words. It landed first (pull request 132):
  the sign turns amber by its rule of a missed look, `forge_open.starved`, and not by a limit of
  10 minutes of its own (decision 5).

## The bar

- tests/unit/board/inputs/test_expected.py: the case `test_the_status_bar_counts_every_entry_of_the_afternoons_journals` pinned the footer's count of the journals' entries (`Statusbar.events`, "118 entries", and the fixture's `frame.ENTRIES`), which criterion 4 takes off every view ("The count "2363 entries" shows nowhere"); `Statusbar` has no `events` field now, so the case has nothing left to assert. That no count of entries shows is held by `test_the_status_bar_holds_one_sign_and_no_count_of_entries` in `tests/unit/board/views/test_live_sign.py`, by `tests/unit/board/pages/test_live_sign.py` and by `tests/browser/test_live_sign.py`, and the afternoon's footer stays held whole by `tests/unit/board/views/test_frame.py`, which compares the made status bar with `frame.FRAME.statusbar`.

## What it will not verify

- The window title and the sidebar: out of scope (decisions 1 and 3 of the task).
- A real GitHub look that fails: the browser cases give the footer a failure's words through the
  board's state files, not through GitHub.
