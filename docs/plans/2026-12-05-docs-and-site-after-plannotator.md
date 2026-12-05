# Docs and the site after the move to Plannotator

careful: no, because the change is the site's pages, its charts and their tests: no task changes
how Lem lands, merges, records or asks, and no ruling of `docs/rulings/rulings.md` changes (the
topics of `.lem/settings.toml` were read one by one against the three tasks).

## Acceptance criteria

Size: full, because the site's charts move to another renderer with their tests, and six pages of the docs, the README and the landing page change.

1. The landing page says where each thing happens, in the owner's words: a visitor who opens the
   landing page on a phone 390 px wide reads "Plannotator is where you answer, Lem's board is
   where you look, and the terminal is where you talk.", in which "Plannotator" and "Lem's board"
   each link to the page that says what it is, and the README has the same line.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_home.py::test_the_landing_page_says_where_you_answer_look_and_talk_with_two_links` in `tests/unit/guides/test_home.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_guides.py::test_the_readme_says_where_you_answer_look_and_talk_with_two_links` in `tests/unit/guides/test_guides.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_site_opening.py::test_a_phone_reads_where_you_answer_look_and_talk` in `tests/browser/test_site_opening.py`
2. The install page says what Plannotator sends from the computer, and how to stop it: a developer
   who reads `docs/install.md` finds, beside Plannotator and its Inbox under "Required", one line
   that says that Plannotator sends an anonymous daily ping and daily usage totals, that
   `DO_NOT_TRACK=1` stops the usage totals, and that `NO_ANON_PING=1` stops both, with a link to
   Plannotator's own page that says where to set them.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_install.py::test_the_install_guide_says_what_plannotator_sends_and_how_to_stop_it` in `tests/unit/guides/test_install.py`
3. A page of the docs says how a second computer works: a task runs on the computer of the session
   that opened it, and you open another Mac as a remote window of agterm.
   1. The Mac mini has its own agterm, Lem, Plannotator and clone of the repository, as the
      install page tells, and the MacBook reaches it by ssh under its Tailscale name `mac-mini`.
   2. On the MacBook, you type `agtermctl window remote open mac-mini`, and a window of the Mac
      mini opens in your agterm.
   3. In a session of that window, you type `/lem the footer says Terms`.
   4. The task, its worktree and its checks are on the Mac mini, and its questions go to the
      Inbox of the Mac mini. The board of the Mac mini shows the task. The board of the MacBook
      shows it too after you type `/lem serve join mac-mini` on the MacBook one time.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_contracts.py::test_two_computers_has_a_page_that_tells_a_task_on_the_other_mac_before_the_join` in `tests/unit/guides/test_contracts.py`
4. The phone page and the board page describe the board as it is: a developer who reads
   `docs/phone.md` and `docs/board.md` finds that the board sends no notification and that the
   Plannotator Inbox sends them, and finds no word of Web Push.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_contracts.py::test_the_board_and_the_phone_say_the_plannotator_inbox_sends_the_notifications` in `tests/unit/guides/test_contracts.py`
5. "When Lem needs you" describes the words "go alone" and "go alone, plan only" as Lem takes them:
   a reader finds that after "go alone" the task runs to a pull request that he merges and that
   lists each option that Lem took for him, and that after "go alone, plan only" the task stops
   after its plan with one message in the task's thread in his Inbox, which opens with each option
   that Lem took for him.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_contracts.py::test_go_alone_runs_to_a_pull_request_and_plan_only_stops_with_one_message` in `tests/unit/guides/test_contracts.py`
6. Each chart of the site is drawn by Mermaid, from a copy that the site serves itself: a visitor
   opens the page "The merge", its chart draws, and the browser asks no other host for anything,
   unpkg.com too.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_site_charts.py::test_the_merge_page_draws_its_chart_with_the_sites_mermaid_and_asks_no_other_host` in `tests/browser/test_site_charts.py`
7. Each chart of the site reads on a phone: at 375, 390 and 430 px, and at a tablet's 768 px and
   a computer's 1280 px, each chart fits inside the page's width, so that the page does not scroll
   sideways, and the words of the chart are at least 11 px high.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_site_charts.py::test_each_chart_fits_the_page_and_its_words_are_11_px_or_more` in `tests/browser/test_site_charts.py`
8. Each chart takes the page's light or dark look: a click on the header's switch from light to
   dark turns the lines and the words of the chart on the overview page from dark on light to
   light on dark, with no new load of the page.
   - no test: the change keeps behavior, since Pele's charts on the base turned with the header's switch with no new load too (the base's `tests/browser/test_site_scheme.py::test_a_click_of_dark_turns_a_chart_with_no_reload`); the suite holds it, and `tests/browser/test_site_charts.py::test_a_click_of_dark_turns_the_overviews_chart_with_no_new_load` guards it under Mermaid
9. The backlog has one item that asks for an HTML report of what Lem learns: `docs/backlog/`
   holds one new item with that ask, which says what the report shows and when the owner opens it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_guides.py::test_the_backlog_asks_for_an_html_report_of_what_lem_learns` in `tests/unit/guides/test_guides.py`

## Tasks

1. **Mermaid draws the site's charts** (criteria 6, 7 and 8). Files: `zensical.toml`,
   `overrides/main.html`, `docs/assets/` (`lem-charts.js` goes, `pele.js` and `pele-LICENSE.txt`
   leave the site, Mermaid comes in), a vendored copy of Mermaid with its license, `lem-site.css`,
   the two charts of `docs/index.md` and `docs/merge.md` where they need it to fit a phone, the
   guide tests of `tests/unit/guides/` (`test_site.py`, `test_home.py`, `draw.mjs`, `copy.mjs`
   where it names `mermaid`), the site's browser cases (`test_site_scheme.py`, a case for the
   charts at the five widths) and `tests/levels.py` with its unit case where the site's link into
   the board's folders goes.
   - Zensical draws a `pre.mermaid` with its own loader (`zensical_ui` 0.0.43,
     `templates/assets/javascripts/bundle.9e76c64c.min.js`: `L("pre.mermaid",e).map(a=>uc(a))`).
     The loader takes the page's global `mermaid` when one is there, and fetches
     `https://unpkg.com/mermaid@12/dist/mermaid.min.js` only when none is (`function of()`). It
     draws each chart into a `div.mermaid` with a closed shadow root, with the theme's CSS, whose
     colors are the variables `--md-mermaid-*`. So the vendored Mermaid must be the page's global
     before that loader runs, and Lem's palette gives the `--md-mermaid-*` variables in light and
     in dark, in place of the `--pele-*` ones.
   - Vendor Mermaid 12.4.1, the newest 12 on npm on 2026-12-05 (MIT), its `dist/mermaid.min.js`
     and its license, as `pele.js` is vendored, and keep its version and its source in a comment
     or a line beside it. Load it only on a page that has a chart.
   - The words of a chart at least 11 px high on a 375 px phone may need each chart's own front
     matter (the wrapping width, the spacing of the nodes) or shorter words, as Pele's script set
     them for its drawing. A chart's node and edge texts stay in double quotes.
2. **The pages say where each thing happens** (criteria 1 to 5, and 9). Files: `landing/index.html`,
   `README.md`, `docs/install.md`, a new page `docs/two-computers.md`, `docs/phone.md`,
   `docs/board.md`, `docs/when-lem-needs-you.md`, `zensical.toml` (`nav` and the `llmstxt`
   sections), the landing page's list of the docs, each link to the parts that move, the guide
   tests of those pages, and one new item of `docs/backlog/`.
   - The new page "Two computers" takes the parts "Two computers, one address" and "Open a session
     of the other computer" of `docs/phone.md`, and adds the part of criterion 3 before them.
   - Read each claim of `docs/phone.md`, `docs/board.md` and the part "When you go away" of
     `docs/when-lem-needs-you.md` against the code and the stage files, and correct each one that
     the code does not bear out. The part "How a task asks you" stays as it is: the open task
     `one-question-one-place` changes where a question goes, and that page with it.
3. **The look at each width** (criteria 1 to 8 together), after tasks 1 and 2. Build the site,
   run the site's cases of the browser level with `SITE_LAYOUT_SHOTS`, and look at each page that
   tasks 1 and 2 changed at 375, 390 and 430 px, 768 px and 1280 px, in light and in dark. Repair
   what is wrong in a commit of its own. Keep the pictures of the landing page at 390 px and of the
   page "The merge" at 375 px, in light and in dark, in the task directory's `media/`.

## Decisions

- The line on Plannotator's ping says that `DO_NOT_TRACK=1` stops only the usage totals, and that
  `NO_ANON_PING=1` stops both. The ask said that `DO_NOT_TRACK=1` turns both off; Plannotator's own
  reference says otherwise (`apps/marketing/src/content/docs/reference/environment-variables.md`
  and `reference/inbox.md` of `backnotprop/plannotator`, read through Context7 on 2026-12-05).
- The second computer gets a page of its own, "Two computers", and the two parts of
  `docs/phone.md` about a joined computer move there. `docs/phone.md` has 1,426 words (`wc -w`,
  2026-12-05), and the guides aim at under 800 (the owner's ruling, 2026-11-22).
- The words of a chart are at least 11 px high on a phone: Apple's Human Interface Guidelines,
  "Typography", give 11 pt as the smallest text size on iOS (not read again in this task).
- The drawing of each chart moves from the unit level to the browser level: Mermaid measures its
  words in a page, and the unit level has no page. A change of a page of `docs/` runs the site's
  browser cases at a landing (`tests/levels.py`, `SITE_GROUND` and its comment).
- `pele.js` stays in `skills/lem/assets/vendor/` for the board's charts (the plan of
  2026-12-03, part 2); only the site's link to it goes.

## Not verified

- The published site: a release publishes it (`AGENTS.md`, "A release").
- Safari on an iPhone: the browser level runs Chromium at the phone widths.
- GitHub's own drawing of a chart's front matter, when a chart gets one.
- The trial of a task started from a remote window of the Mac mini (step 11 of the plan of
  2026-12-03): criterion 3 is a page of the docs.

## The bar

- tests/unit/guides/draw.mjs: Pele leaves the site, and the drawing of each chart is held by the
  site's browser cases, which a change of a page of `docs/` runs at a landing.
