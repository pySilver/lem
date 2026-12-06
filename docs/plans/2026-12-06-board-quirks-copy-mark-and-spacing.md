# The board's quirks: the copy mark, the spacing, the sidebar and the backlog

careful: no. The one topic in reach is "A change bends a ruling of the owner", and no task bends
one: every new button only copies a line ("no form and no button answers, starts or merges"), and
the icons it uses (`check`, `copy`, `rotate`) are in the Pro subset already, with no new icon. No
task writes settings, git or a pull request: the sidebar's width and the backlog's
folds are the board's cookie, which only the browser keeps. The one change outside the board
(decision 10) lets `lem task open` find an item whose whole ask is its path, as it already finds a
reviewer's item, so a task holds the item it was started from; no other record changes.

## Acceptance criteria

Size: full, because the ask holds thirteen changes of the board's look across the task panel, the sidebar, the footer and the backlog, and two of them add a new act (a sidebar width the owner drags, backlog groups that fold).

1. Every copy icon of the board shows that the copy happened: after a click it turns into a check mark for about 1.5 seconds, then back into the copy icon. A copy the browser refuses shows no check mark. This holds for each copy icon: the Branch line of a task's panel, an artifact's path, a resume command of "Waits for you", the ways page and the backlog's buttons.
   1. The owner clicks the copy icon beside "Branch fix/board-quirks-copy-mark-and-spacing".
   2. The branch name is on his clipboard, and the icon is a check mark.
   3. About 1.5 seconds later it is the copy icon again.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_copy_mark.py::test_each_copy_icon_turns_into_a_check_mark_then_back_into_the_copy_icon` in `tests/browser/test_copy_mark.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_copy_mark.py::test_a_copy_the_browser_refuses_shows_no_check_mark` in `tests/browser/test_copy_mark.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_copy_mark.py::test_a_copy_icon_that_back_puts_again_shows_the_copy_icon` in `tests/browser/test_copy_mark.py`
2. In the Criteria, Decisions, Review and Checks cards of a task's panel, each entry has visible space between it and the next, and each entry's icon and time sit on the line of that entry and inside its box. In image #23, "14:24" belongs to round 1 and the check mark under it is round 2's icon, and after the change no reader can take one round's icon or time for the other's.
   - no test: the base (6d0355dde) already holds it, so a new test would pass there (decision 6); `tests/browser/test_panel_rows.py` keeps each row's icon, text and time on one line and each box inside its card
3. No text of the task panel touches the edge of its box: the numbered criteria of image #21 ("✓ 1. An item that lem land file writes…") and the decisions of image #22 have the same inner space on every side, and the line under an artifact ("It is at docs/plans/… in the task's worktree", image #24) and the count of the artifacts tree ("25 documents, read 16:27", image #26) start where the text above them starts.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_panel_rows.py::test_the_count_under_the_files_starts_where_the_names_of_their_groups_start` in `tests/browser/test_panel_rows.py`
4. The sidebar opens at 200 px wide in place of 252 px, and the owner drags its right edge to any width from 168 to 320 px. The board keeps his width on that device, as it keeps the task panel's width today, also after a reload. The edge shows a resize cursor and adds no new icon.
   1. The owner drags the sidebar's edge to 280 px.
   2. He reloads the board: the sidebar is 280 px.
   3. He drags it to 100 px: it stops at 168 px.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_sidebar_width.py::test_the_sidebar_opens_at_200_px_and_keeps_a_dragged_width_after_a_reload` in `tests/browser/test_sidebar_width.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_sidebar_width.py::test_a_drag_of_the_sidebar_across_the_stages_narrow_line_moves_the_panel_with_it` in `tests/browser/test_sidebar_width.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_service.py::test_the_cookie_keeps_the_sidebars_width_and_an_old_cookie_with_none_still_reads` in `tests/unit/board/service/test_service.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_the_frame.py::test_the_shell_takes_the_sidebars_width_that_the_cookie_keeps` in `tests/unit/board/pages/test_the_frame.py`
5. The collapsed sidebar shows its chevron with the same space on its left and its right (image #29), and the Lem logo has at least 8 px of space below it before the first menu item (image #30).
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_rail.py::test_the_rails_arrow_has_even_space_and_the_logo_room_below_it` in `tests/browser/test_rail.py`
6. The count on a sidebar icon is a small filled pill on the icon's top-right corner, in smaller type, over the icon's corner and not beside it, and it does not move the icon. The backlog icon with 73 items shows "73"; with 120 items it shows "99+".
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_rail.py::test_a_count_is_a_filled_pill_over_its_icons_top_right_corner` in `tests/browser/test_rail.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_the_frame.py::test_a_count_on_a_rail_icon_says_99_plus_above_99` in `tests/unit/board/pages/test_the_frame.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_rail.py::test_a_counts_number_is_in_smaller_type_and_99_plus_fits_its_pill` in `tests/browser/test_rail.py`
7. Lem's version shows on the right side of the footer, on the line of the "live" sign, and no longer in the sidebar's foot. It shows also while the sidebar is collapsed: "Lem 0.4.25" stands at the footer's right end.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py::test_the_release_of_lem_stands_at_the_footers_right_end_on_the_signs_line` in `tests/browser/test_live_sign.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_live_sign.py::test_the_release_keeps_the_signs_line_on_a_phone_with_the_details_and_a_long_warning` in `tests/browser/test_live_sign.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_the_frame.py::test_the_footer_names_the_release_of_lem_and_the_sidebar_does_not` in `tests/unit/board/pages/test_the_frame.py`
8. The Tasks header has no "land on main": it shows "Tasks" and the search button. The sidebar's repository hover still says "lem · tasks land on main".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_the_frame.py::test_the_sidebars_repository_hover_names_the_base_and_the_bar_does_not` in `tests/unit/board/pages/test_the_frame.py`
9. The backlog's filter pills have space between them across and between their lines at every width: at 375 px the second line ("Where no longer resolves 14") does not touch the first (image #32).
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_the_filter_pills_keep_room_across_and_between_their_lines` in `tests/browser/test_backlog.py`
10. "Read again" shows that it reads: its icon turns from the click until the read page arrives, then stops. The key R does the same.
    - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_read_again_turns_until_the_read_page_arrives_through_a_push_and_a_failed_frame` in `tests/browser/test_backlog.py`
    - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_the_key_r_reads_again_and_with_less_motion_it_says_reading` in `tests/browser/test_backlog.py`
11. Each backlog item shows its file path on one line that scrolls sideways when it is longer than the box, and a button "Copy start command" that copies `/lem new PATH`. A reviewer's item that waits has a second button, "Copy drop command", that copies `lem proposals drop PATH`. The buttons only copy: they run nothing. The key S still copies the start command.
    1. The owner opens the reviewer's item `.lem/state/backlog/a-correction-that-comes-back-after-its-item-passed-adds-its-new-cases-to-that-item.md`.
    2. He sees its path on one line, and scrolls it to read the end.
    3. He clicks "Copy drop command": `lem proposals drop .lem/state/backlog/a-correction-that-comes-back-after-its-item-passed-adds-its-new-cases-to-that-item.md` is on his clipboard.
    - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_an_item_shows_its_path_on_one_line_and_buttons_that_only_copy` in `tests/browser/test_backlog.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_sections.py::test_each_backlog_item_shows_its_path_and_buttons_that_only_copy` in `tests/unit/board/pages/test_sections.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_backlog_view.py::test_an_item_whose_name_has_a_space_or_a_quote_gets_both_lines_to_copy` in `tests/unit/board/views/test_backlog_view.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_backlog_view.py::test_a_held_item_keeps_its_task_and_gets_the_start_line_too` in `tests/unit/board/views/test_backlog_view.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_open.py::test_an_item_whose_whole_ask_is_its_path_is_the_tasks_item_whatever_its_name` in `tests/unit/task/test_open.py`
12. The backlog's groups fold. On a device where the owner never folded or opened one, the reviewer's items and Worth doing open expanded, and Later, No verdict and Decided against open collapsed. A group he opens or folds stays so on that device, after a reload and after the server's next update of the page. A search hit, a filter that matches an item, a link to an item and the J and K keys open the group of the item they reach.
    1. The owner opens the backlog for the first time on his phone: Worth doing (8) is open, Decided against (97) is folded.
    2. He opens Decided against and reloads: it is still open.
    3. He follows a link to an item of Later: Later opens, and the item is shown.
    - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_the_groups_open_first_as_the_owner_asked_and_keep_his_folds_on_the_device` in `tests/browser/test_backlog.py`
    - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_backlog.py::test_a_link_the_keys_a_search_and_a_pill_open_what_they_reach_and_store_nothing` in `tests/browser/test_backlog.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_service.py::test_the_cookie_keeps_the_backlogs_folds_and_an_old_cookie_with_none_still_reads` in `tests/unit/board/service/test_service.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_backlog_view.py::test_the_reviewers_items_and_worth_doing_open_first_and_the_others_fold` in `tests/unit/board/views/test_backlog_view.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_backlog_view.py::test_a_group_the_owner_opened_or_folded_is_drawn_as_he_left_it` in `tests/unit/board/views/test_backlog_view.py`
    - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_sections.py::test_each_backlog_group_folds_and_opens_as_the_view_draws_it` in `tests/unit/board/pages/test_sections.py`

## How it works

A backlog group is open or folded by one rule, read in this order at each draw of the page.

```mermaid
flowchart TD
  A["The backlog draws a group"] --> B{"A search or a filter pill is active?"}
  B -->|"yes"| C{"The group holds a hit?"}
  C -->|"yes"| D["Shown open, nothing stored"]
  C -->|"no"| E["Hidden, as today"]
  B -->|"no"| F{"The owner opened or folded it on this device?"}
  F -->|"yes"| G["As he left it"]
  F -->|"no"| H{"Reviewer's items or Worth doing?"}
  H -->|"yes"| I["Open"]
  H -->|"no"| J["Folded"]
```

A link to an item, and J or K that move onto an item, open that item's group on the screen and
store nothing. An update of the page changes no group's open state, also when it moved the item
under the cursor into a folded group: criterion 12 keeps his fold "after the server's next
update of the page" (decision 8).

## How it holds the load

The backlog held 170 items in five groups on 2026-12-06, and Decided against (97) grows with each
retro. The folds are one short list of group keys in the board's cookie (five keys at most), and
the sidebar's width is one number beside the panel's `pw`: the cookie does not grow with the
backlog. A folded group is still drawn by the server, so a search, J and K and a link reach its
items with no new request; at 170 items this is the page of today.

## Tasks

1. **The task panel: the copy mark, the rows and the inner space** (criteria 1, 2, 3). Before any
   change, take screenshots on the base commit of the places of the owner's images #21, #22, #23,
   #24 and #26 (`media/image-1.png` to `image-5.png` of the task directory), and of the Checks
   card, and name what main still shows wrong: commit 6d0355dde changed these rows after the
   owner's release. The pictures come from a copy of the task records in a throwaway workspace,
   served by the browser tests' own server (`tests/browser/server.py`, `serve`, with its fake
   terminal and forge), never from a second board server on this repository: a board server runs
   its duties on the tasks it serves (`src/lem/board/duties/clean.py`, `tick`, cleans a landed
   task), as plan `2026-12-05-board-padding-is-odd.md` decided for the same pictures. Then: the `copy` macro of `src/lem/board/templates/parts.html` gets the check
   icon, and the CSS of `skills/lem/assets/board.css` shows it while `data-js-done` stands, on
   every caller of the macro (the Branch line, the artifacts, "Waits for you", the ways page, the
   backlog); `tools/board-kit/controllers/copy.js` takes the done mark off at a refused copy, also
   one that comes while an earlier check mark still shows; a fallback whose `execCommand` throws
   is a refused copy too (today the throw leaves `copy()` before any mark changes). Its
   `connect()` takes both marks off, so a button that Turbo's cache restored on Back, marked and
   with no timer of its own, shows the copy icon; a browser case copies, goes to another page
   before 1.5 s, goes Back, and sees the copy icon. The vendor bundle is built again
   (`built` in `.lem/settings.toml`). The Criteria, Decisions, Review and Checks cards
   (`task/criteria.html`, `task/decision.html`, `task/checks.html`, `parts.html` `row`) and the
   artifacts (`task/artifacts.html`) get the space criteria 2 and 3 name, for what the base still
   shows wrong. Tests: `tests/unit/board/pages/browser.js`, `tests/browser/test_panel_rows.py`,
   `tests/browser/test_inner_space.py`, or a new browser test file for the copy mark.
2. **The frame: the sidebar's width, the rail, the logo, the badge, the version and the header**
   (criteria 4, 5, 6, 7, 8). The sidebar opens at 200 px; a grip on its right edge, the panel
   splitter's way (`tools/board-kit/controllers/splitter.js`, `prefs.js`), drags it from 168 to
   320 px with a resize cursor and no icon; the width is a new key of the `lem_board` cookie
   beside `pw` in `src/lem/board/prefs.py` (an old cookie with no such key still reads), and the
   server draws it on the shell. The sidebar's limits are two fixed numbers, so its grip does
   not measure the element at pointer-up as the panel's grip does (the panel's limits depend on
   the stage): it keeps the width of the last pointer move, held to 168-320 px, sets that width
   on the shell, and writes that number. A whole-page morph (a refresh when the stream opens
   again) that puts the old width back between the last move and pointer-up then changes nothing
   the cookie gets. The task panel's narrow-stage rules (`board.css` about 765-775,
   now written for a 216 px sidebar under 1100 px) read the stage's own width with a container
   query, so they hold at any sidebar width; under 700 px the sidebar stays the drawer of today.
   None of the widths the tests render makes a drag of the sidebar cross the stage's narrow line,
   so a browser case takes a window of 1000 px with a task's panel open: a drag of the sidebar
   from 200 to 280 px gives the panel the narrow stage's rules (the whole width, no grip), a
   drag back to 200 px gives the panel its column again, and the cookie holds what shows.
   The rail's chevron gets even space left and right, and the logo 8 px or more below it. The
   count on a rail icon (`.rbtn em`) is a filled pill over the icon's top-right corner, `99+`
   above 99. The version leaves `#side-version` of `templates/sidebar.html` for the right end of
   the footer of `templates/status.html`, shown also with the sidebar folded. It stays on the line
   of the live sign when the sign's details are open: on the phone the details take a line of
   their own (`board.css` about 883, `flex-basis: 100%`), so the version stands in the markup
   between `.st-live` and `.st-details`, with `margin-left: auto` and `flex: none`, and the details
   go below the sign's line; on a wide screen the details stand beside the sign, before the
   version (`order`). A long sign or warning wraps inside its own span and leaves the version
   whole. `test_live_sign.py` adds the case at 375 px with the details open and a long warning:
   the version's top is the sign's top. `templates/bars.html`
   loses `land on BASE`, and `Topbar.base` goes where nothing reads it; the sidebar's repository
   hover (`views/frame/sidebar.py`) keeps it. Tests that pin today's places change with it:
   `tests/browser/test_feet.py`, `tests/browser/test_views.py`, `tests/browser/test_live_sign.py`,
   `tests/browser/test_column_lines.py`, `tests/unit/board/pages/test_header_and_lines.py`, and
   `tests/unit/board/test_prefs*` or the test file that holds `Prefs`.
3. **The backlog: the pills, Read again, the path and its buttons, the folds** (criteria 9, 10,
   11, 12). `.bl-filters` gets a gap across and between lines. "Read again" (`backlog.html`, a
   Turbo visit to `?read=1`) is marked busy from the click and the key R until the visit ends, and
   its `rotate` icon turns while the mark stands. The mark follows the Read again visit itself
   (decision 9): `data-js-busy` on the link is set at a `turbo:visit` whose address is the read
   address (`read=1`), which a click and the key R both start (R clicks the link through
   `hotkeys.js`), and taken off at `turbo:load`, or at a `turbo:fetch-request-error` whose
   request is that address; never at `turbo:morph`, which a push of the stream also sends, and
   a push's morph keeps a `data-js-` mark (`app.js`). A Command-click starts no visit in the tab,
   so nothing turns there, and a task frame's fetch error leaves the mark. Browser cases hold the
   read's answer back while a push morphs the backlog and while a task frame's fetch fails, and
   see the icon still turn, then stop when the read page arrives; with reduce motion it does not turn and reads
   "Reading…" (decision 4). Each item shows its path on one line that scrolls sideways, and the
   buttons of criterion 11 with their labels, each through the `copy` macro, so task 1's mark holds
   for them; key S in `backlog.js` still copies the start command. Every item has "Copy start
   command" (decision 7): `src/lem/board/views/backlog/holds.py` gives the start line also for an
   item that a task holds, which keeps its task link and its line beside the button, and for an
   item whose name has a character outside `SAFE_PATH` (a space, a quote). Such a line must still
   name its item when it is run (decision 10): `item_of` of `src/lem/app/tasks/named_item.py` takes
   the whole ask, trimmed, as the item when it is the path of a file of `docs/backlog/` (the checks
   `named_in` makes), before it looks for a path among words, as it already does for a reviewer's
   item through `reviewer_items.relative`; the drop line quotes its path with `shlex.quote`, which
   leaves a name of `SAFE_PATH`'s characters as it is; `SAFE_PATH` and `BAD_NAME` then go. Tests: a
   unit case of `item_of` with `docs/backlog/fix special cases.md` as the whole ask, and one of
   `holds_of` with that name and with a reviewer's item of a quote in its name. The groups become foldable,
   open or folded by the chart under "How it works"; his folds are a key of the `lem_board`
   cookie, so the server draws the first paint right and a morph keeps them; a link to an item
   (`named()`), J and K, and a search or a pill open what they reach and store nothing (decision
   5). An update of the page (`turbo:morph`) opens and folds no group (decision 8): a test folds
   by hand the group of an item a link opened, pushes an update, and sees the group still
   folded. Files: `src/lem/board/templates/backlog.html`, `src/lem/board/views/backlog/`,
   `tools/board-kit/controllers/backlog.js`, `prefs.js`, `src/lem/board/prefs.py`, `board.css`.
   Tests: `tests/browser/test_room.py` (it opens items inside groups that may now fold),
   `tests/unit/board/pages/test_sections.py`, `test_showcase.py`, and new cases for the folds.
4. **The documents** (no criterion). `docs/board.md`: its line 57 says the footer shows one sign;
   it shows Lem's version on its right too. Its Backlog lines (53-54 and 89-90) say how the
   groups fold and which open first, and name the two buttons in place of "the copy lines".
   `docs/free-hour.md` lines 59-61 say "with its lines to copy": name the two buttons. Look for
   any other page that names the sidebar's width, "land on main" in the header, or the version
   in the sidebar, and correct it.

## The bar

- tests/unit/board/pages/test_scale.py: the scale allows one size outside lem.css's five, by its
  selector `.rbtn em` of board.css: the number of a count on a rail icon is 10 px, because
  criterion 6 says the count is "in smaller type", the owner's words, and every count of the board
  was already 11 px, the smallest of the five (decision 14). Any other size under 11 px still
  fails.
- tests/browser/test_inner_space.py: `.bl-path` joins `SIDEWAYS`, the parts whose text may run
  under their box's edge, because criterion 11 asks for an item's path on one line that scrolls
  sideways, the same case as `pre` and `.tbl`. Every other box keeps its inner space.
- tests/browser/test_feet.py: the asserts on `#side-version` go, because criterion 7 takes the
  release of Lem out of the sidebar's foot into the footer; the release's place is now held by
  `tests/unit/board/pages/test_the_frame.py`, `tests/browser/test_live_sign.py` and
  `tests/browser/test_views.py`.

## Plan talk

Who argued the plan: the reviewer, Codex, seat `codex/gpt-6.2-sol:high` from
`.lem/settings.toml` (its status line: GPT 6.2 Sol, high), one reviewer for the whole talk; the
defender, Claude Code (its status line: Opus 5.5, high). Not the same family. 8 messages, 7
questions, within the bound of 30.

The list, as the reviewer gave it:

1. **A start line of an item whose name has a space claims no item** (task 3, decision 7,
   criterion 11): `named_in` finds only `cases.md` in `docs/backlog/fix special cases.md`.
   Settled, repaired at the cause (decision 10, 3baccae25): `item_of` takes the whole ask as the
   item when it is the path of a file of `docs/backlog/`; the drop line quotes its path;
   `SAFE_PATH` and `BAD_NAME` go. Cite: `src/lem/app/tasks/named_item.py`, `item_of`. Settled by
   the two, not checked by the review.
2. **Where the base pictures are served** (task 1, decision 6). Settled, repaired (efa1f55b8): a
   copy of the records served by `tests/browser/server.py`, never a second server on this
   repository (`src/lem/board/duties/clean.py`, `tick`). Settled by the two, not checked by the
   review.
3. **An update hides an item that moved into a folded group** (task 3, decision 5, criterion
   12). The repair (8adf43522) opens the group of the cursor's item at each morph. It held:
   after a link to a Later item, a fold of Later by hand opens again at the next update, since
   `data-js-cur` stays (`tools/board-kit/app.js:14`). Its `?worth=` part was refuted: the one
   item link, `src/lem/board/views/backlog/search.py:55`, carries no query. A design choice:
   the plan's repair against the plan before it. The ladder's gate took the plan before it (decision 8).
4. **The sidebar's width under a whole-page morph before pointer-up** (task 2, decision 3,
   criterion 4). A browser case at 1000 px now drags across the stage's narrow line
   (a685b95c3). The morph race was refuted first, held, and got its one repair (79de69284): the
   sidebar's grip writes the width of its last move, held to 168-320 px, and measures nothing.
   Settled, at the cause. Settled by the two, not checked by the review.
5. **Read again's busy mark** (task 3, decision 4, criterion 10). The repair (ac3907c60) sets
   `data-js-busy` at the click and ends it at `turbo:load` and `turbo:fetch-request-error`,
   never at `turbo:morph`. It held: a Command-click sets the mark where Turbo starts no visit
   (`clickEventIsSignificant` in the vendor bundle), and a task frame's fetch error ends it
   early. A design choice: the mark of the repair against a mark tied to the Read again visit
   itself. The ladder's gate took the mark tied to the visit (decision 9).
6. **A stale check mark** (task 1, criterion 1): a button that Turbo's cache restores on Back,
   and a fallback that throws. Settled, repaired (a918e23e4): `connect()` takes both marks off,
   and a throw is a refused copy. Settled by the two, not checked by the review.
7. **The version leaves the live sign's line on the phone** (task 2, criterion 7). Repaired
   (2b16dda8f): the version stands between the sign and its details. It held (a long sign
   fills the line); refuted with the plan's own outcome and its 375 px test with the `GITHUB`
   warning of `tests/browser/test_live_sign.py`. Settled by the two, not checked by the review.

Mechanisms the repairs added: the open of the cursor's group at each morph (question 3), a layer
over the rule for links and keys of criterion 12, which held, and which decision 8 took out; the
copy controller's clean `connect()` (question 6), a layer over the success mark of criterion 1,
which stayed; the Read again mark's events (question 5), a layer over the visit of criterion 10,
which held, and which decision 9 replaced with the mark of the visit itself. No question was
raised after the list, and no addition was refused.

## Decisions

Each is in `lem decisions list board-quirks-copy-mark-and-spacing`.

- 1 and 2: the examples of criteria 2 and 8 were wrong about today's board; the rule of each is
  the same (`lem decisions changes`).
- 3: the sidebar drags wherever it is a column beside the stage; the panel's narrow rules read the
  stage's width; the phone's drawer stays.
- 4: with reduce motion, "Read again" reads "Reading…" in place of a turn.
- 5: a search or a pill opens its hits' groups and stores nothing.
- 6: task 1 judges images #21 to #24 and #26 on main's board first; a place main already fixed
  gets no new test, and the report shows its picture.
- 7: every backlog item shows "Copy start command", as criterion 11 says: a held item keeps its
  task link beside it, and the copied line, run, gets Lem's refusal that names that task. A
  narrower button would change the approved rule; the owner saw that narrowing on his criteria
  page and answered Yes to the text as written. The gate held it; the brief check showed that
  only this option keeps the rule, so the panel was not asked.
- 8 (plan talk, question 3, by the gate): an update of the backlog page opens and folds no
  group. An item that moves into a folded group while the owner reads it goes out of view until
  he opens that group; criterion 12 keeps his fold after the server's next update.
- 9 (plan talk, question 5, by the gate): Read again's mark follows its own visit, by the read
  address, from `turbo:visit` to `turbo:load` or that visit's fetch error. Criterion 10 asks the
  turn until the read page arrives: a frame's error must not end it, and a Command-click reads
  nothing in the tab.
- 10 (plan talk, question 1): an item whose name has a space or a quote gets the same two buttons,
  and the copied start line, run alone, claims that item: today `named_in` finds only
  `cases.md` in `docs/backlog/fix special cases.md`, and the task opens with no item. The fix is
  at the parser, the rule a reviewer's item already has (the ask alone is the path), so no copied
  line needs a second form. It sits on criterion 11 ("Each backlog item").

## What it will not verify

- The owner's own Mac and phone: the builders render in the test Chromium at 1440, 1100, 820, 430
  and 375 px, light and dark; the owner sees it on his board after the release.
- A drag by a finger on a tablet: the grip is tried with a mouse in the test browser only.
