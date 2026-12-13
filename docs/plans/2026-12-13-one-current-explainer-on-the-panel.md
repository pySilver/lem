# One current explainer on the task panel

careful: no, because the board only reads a task's files and shows one page of them; no task writes a record, a decision, a check or a merge, and criterion 8 edits the owner's ruling on explainers in the words he approved with the criteria (approval 1), so no topic of `flow.topics` is reached; the owner called it not careful at his interview.

## Acceptance criteria

Size: full, because the board gets a rule that picks one page from the task's state, a fold for the other pages, and a style on the explainer pages it serves.

1. A landed task's Overview shows one explainer: the page of its merged commit, the tip that was merged, not the merge commit on the base. `repair-page-keeps-what-did-not-change` has three merge pages; its Overview shows the page of `d43245714` alone, and a landed task with no page for its merged commit shows its newest page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_panel_explainers.py::test_criterion_1_a_landed_task_shows_the_page_of_the_tip_it_merged` in `tests/unit/board/views/test_panel_explainers.py`
2. While a decision waits for the owner, its page is the one Overview shows: the criteria for his yes, a changed criterion, a breaker, a plan to read, or a merge the merge agent calls him for.
   1. A task in its landing has the merge page of round 1 and of round 2.
   2. The merge agent calls the owner on round 2, at tip `ec766e3a3`.
   3. Overview shows the page of `ec766e3a3`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_panel_explainers.py::test_criterion_2_the_page_of_a_decision_that_waits_for_the_owner_is_the_one_shown` in `tests/unit/board/views/test_panel_explainers.py`
3. While a new pull request round runs and its page is not made yet, Overview shows the page before it with the label "last proposal"; once the new page is made, that page shows with no label. A new round on the same tip counts as a new round.
   1. Round 1's page of tip `6f4e727a8` is made.
   2. The landing proposes round 2 at tip `ec766e3a3`, and its page is not made yet.
   3. Overview shows round 1's page, labeled "last proposal".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_explainer_route.py::test_criterion_3_while_a_new_round_has_no_page_yet_the_last_one_shows_as_last_proposal` in `tests/unit/board/service/test_explainer_route.py`
4. Every other explainer page of the task is in a closed fold "Earlier pages (N)" under the one Overview shows, newest first, each row with its purpose (criteria, changed criterion, breaker, plan, merge), the time it was made, and its commit when it has one. A click on a row opens that page over the board, as today. `repair-page-keeps-what-did-not-change` shows "Earlier pages (2)": round 2 (merge, 07:41, `ec766e3a3`) and round 1 (merge, 07:19, `6f4e727a8`); a criteria page has no commit and shows none.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_panel_explainers.py::test_criterion_4_the_overview_shows_the_newest_page_and_folds_the_others_newest_first tests/unit/board/service/test_explainer_route.py::test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one` in `tests/unit/board/views/test_panel_explainers.py`, `tests/unit/board/service/test_explainer_route.py`
5. Each page shows the time it was made, not the time its file last changed: round 1 of `repair-page-keeps-what-did-not-change` shows 07:19 (its `explainer.json` says 06:19:47 UTC), not 07:24, the file's time after the quiz was written in. A page with no record of when it was made shows its file's time.
   - no test: the time a row shows reaches no topic of `flow.topics` and no compatibility rule: the board only reads `explainer.json` and falls back to the file's time, and the owner's ruling on explainers says nothing of a row's time.
6. An explainer opened on the board shows "Markdown for agents" after the story, inside the page's margins, with a text field as wide as the page that shows many lines at once, at the phone widths 375, 390 and 430, a tablet's and a desktop's. It holds for the pages saved before this change: the round 3 page of `repair-page-keeps-what-did-not-change` shows it so.
   - no test: a layout of the explainer page in the copy the board serves, which reaches no topic of `flow.topics` and no compatibility rule; the stored page and its Markdown stay as they are (criterion 7). The screenshots at 390 and 1440 before and after in the task's `media/` and the measures at five widths in `reports/02-markdown-fold-style.md` show it.
7. No file of a task directory changes for this: each round's page stays on disk as it is, and "what changed since you saw it" and `lem task explainer --read` read the same bytes as before. The sha256 of `explainer/d432457145c1bfc2cd53b9433afc530bd73fe5c7/explainer.html` of `repair-page-keeps-what-did-not-change` is the same before and after the board shows it.
   - no test: the change writes no file (`fold_look.served` changes only the bytes of the response of `taskfiles.raw`, and the Overview only reads `explainer.json`); the base writes none either, so a test that the file stays the same passes on the base too. The sha256 before and after is in `reports/02-markdown-fold-style.md`.
8. The owner's ruling on explainers in `docs/rulings/rulings.md` says that the board shows one current page and keeps the others in an "Earlier pages" fold, with his day 2026-12-13; the docs pages that describe the task panel's Overview say the same.
   - no test: a document, the ruling's bullet and `docs/board.md`; the review reads them against the words the owner approved.

## How it works

Which page Overview shows (criteria 1 to 3):

```mermaid
flowchart TD
  A["A task with explainer pages"] --> B{"A decision waits for the owner?"}
  B -->|"yes, with a page"| C["The newest page of a decision that waits"]
  B -->|"no, or its decision has no page"| D{"The task landed?"}
  D -->|"yes"| E{"A page of the merged commit?"}
  E -->|"yes"| F["The page of the merged commit"]
  E -->|"no"| H["The newest page"]
  D -->|"no"| G{"A new round runs with no page yet?"}
  G -->|"yes"| I["The newest merge page, labeled last proposal"]
  G -->|"no"| H
```

Every page that the chart does not pick goes into the closed fold "Earlier pages (N)", newest
first by the time it was made.

## Tasks

1. **The Overview shows one current page and folds the rest** (criteria 1, 2, 3, 4, 5). Tests
   after: the tests of today's list (`tests/unit/board/views/test_panel_explainers.py`,
   `tests/unit/board/service/test_explainer_route.py`, the overview case of
   `tests/browser/test_panel_screens.py`) change with the shape of the rows, which this code
   decides.
   - Files: `src/lem/board/views/panel/explainers.py` (a chooser beside `explainers_of`),
     `src/lem/board/views/panel/overview.py`, `src/lem/board/inputs/explainer.py`,
     `src/lem/board/inputs/task/overview.py`, `src/lem/board/views/previews.py` and
     `src/lem/board/views/world.py` (the board reads each merge page's `explainer.json`),
     `src/lem/board/templates/task/overview.html`, `skills/lem/assets/board.css`.
   - The board reads `explainer/TIP/explainer.json` of each merge page (`records/landing/explainer.py:Page`:
     `at`, `round`, `tip`) through what `previews.wanted_of` names, so `previews.watched` puts
     each of them in the open task's stamp, and the panel redraws when a page is made. No other
     view reads them, and a record that does not read is as no record (criterion 5's fallback).
   - A row carries its purpose, its made time (`Page.at`, else the file's time), its commit (the
     first 9 characters of the tip, merge pages only) and, for a merge page, its round. The time
     shows in the owner's local time, as today's `clock.fixed` gives it (card 5a).
   - The waiting decisions, each with the page its record names: an ask that waits
     (`Ask.explainer`; a changed criterion is an ask with `change`, and its row's purpose is
     "changed criterion"), a breaker that waits (`Breaker.explainer`, as `panel/stopped.py` finds
     it), the owner's hold of a plan to read (`HoldPlace.explainer`), and a merge the merge agent
     calls him for (the page of `proposed.tip`, by the same rule that sets `calls` on the merge
     review card, `panel/review.py`). Several at once: the newest page shows (card 2a). A wait
     whose record names no page, or whose page is not on disk, falls to the next branch of the
     chart.
   - Landed: `landing.merged.merged_head` names the page (`explainer/MERGED_HEAD/explainer.html`),
     never `merged.commit`.
   - "Last proposal": the task's `landing.round` is past the round of its newest merge page, and
     the task has not landed. The label shows from the new round's start until its page is made
     (card O1a): `app/landing/propose_picture.py` refuses a proposal with no page, so that is the
     only time it can show. A new round on the same tip counts, since the page's own `round` is
     the measure, not its tip.
   - The card "Explainers" holds the current row (with the label "last proposal" when it holds),
     then `<details>` closed, "Earlier pages (N)", with the other rows; no fold when N is 0. A
     click on any row opens the page over the board, as today (`addresses.explainer_href`).
   - Shared rule: the Artifacts tab (`src/lem/board/views/artifacts/cards.py`) calls
     `explainers_of` and stays as it is, out of scope: its merge row and its time do not change.
   - Proof: the Overview of `repair-page-keeps-what-did-not-change` on the builder's board shows
     the page of `d43245714` (08:00) and "Earlier pages (2)" with round 2 (merge, 07:41,
     `ec766e3a3`) and round 1 (merge, 07:19, `6f4e727a8`); a screenshot of it in the report.
2. **The board styles the "Markdown for agents" fold of the explainer pages it serves**
   (criteria 6, 7). Tests after: where a test of a served copy belongs follows from the place
   the builder puts the change.
   - Files: `src/lem/board/taskfiles.py` and a module beside it for the served copy's change, a
     style and a small script, kept in one place.
   - The frame is sandboxed and of another origin (`templates/explainer.html`,
     `taskfiles.SANDBOX`), so the board's stylesheet cannot reach the page: the change goes into
     the response of `taskfiles.raw` only, and only for a path that is an explainer page
     (`explainer/` and `views/panel/explainers.kind_of`). Every other HTML file of the task is
     served as stored.
   - The page's fold sits after its story's container, outside its margins (scout, section 2:
     the container of the page of `d43245714` closes at line 483 and the fold starts at line 484).
     In the served copy, the fold moves after the story inside the page's own margins, and its
     `<textarea>` is as wide as that column and shows many lines (a height of its own, resizable).
     A page with no fold (Lem 0.4.26 or before) is served as stored.
   - Shared rule: no byte on disk changes. `explainer_fold.markdown_of`, `lem task explainer
     --read`, `model/landing/read_questions.py:revised`, `app/landing/explainer_since.py` and
     `addons/inbox/page_look.py` read the stored file, which keeps its literal tags
     (`explainer_fold.START`, `END`, `OPEN`).
   - Proof: the round 3 page of `repair-page-keeps-what-did-not-change` over the board at the
     widths 375, 390, 430, a tablet's (768) and a desktop's (1440), with screenshots of 390 and
     1440 in the report, and the sha256 of its file before and after.
3. **The documents say what the Overview shows** (criterion 8). The writer's task.
   - `docs/rulings/rulings.md`, the bullet "A page that needs his read is a short, beautiful
     explainer" (lines 377 to 383): its sentence "The board lists a task's explainers, shows one
     'comfortably expanded to a whole board' and copies its path" becomes that the board shows one
     current page (a decision that waits for him, else the merged commit's page of a landed task,
     else the newest, labeled "last proposal" while a new round runs) and keeps the others in an
     "Earlier pages" fold, with 2026-12-13 added to its days. The bullet of line 388 (a plan he
     asked to read waits with no explainer) stays.
   - `docs/board.md`: the parts that describe the task panel's Overview and its explainers.
   - The site is built and the changed page of `docs/` is looked at on the built site at the
     widths 375, 390 and 430, a tablet's and a desktop's.

## Decisions of the plan

- The word for a breaker's page stays the board's "safety stop", which the rows and the view's
  tag show today (`panel/explainers.py:WORDS`): criterion 4's list names the purposes, and the
  board names a breaker so for the owner everywhere else. Rests on: `WORDS` and the view's tag.
- The interview and question pages keep their purposes in the fold (card 4a): a task that holds
  one lists it with its purpose, though criterion 4's list does not name them.
- Several decisions that wait show the newest page (card 2a); a decision with no page falls to the
  next branch of the chart, as the chart above shows. Rests on: the owner's approval of the cards
  with no note (`cards.md`).
- "Newest" is by the made time of criterion 5, for the current page and for the fold's order.
- The served copy, not the stored file, takes the style (`directions.md`: "The board styles saved
  pages too, and changes no file on disk").

## Not verified

- A page opened from the Inbox keeps its stored look: the Inbox attaches the file from disk
  (`addons/inbox/page_look.py`), out of this task by the criteria's page.
- A new round on the same tip writes over that tip's page on disk (`model/landing/explainer_row.py`);
  the fold then holds one page for that tip, the newest. Today's code, left as it is.

## The bar

- `tests/unit/board/views/test_panel_explainers.py`: the case
  `test_criterion_7_the_overview_lists_each_explainer_newest_first_with_its_title_and_kind` is now
  `test_criterion_4_the_overview_shows_the_newest_page_and_folds_the_others_newest_first`: the
  Overview no longer lists every page, so the case checks the newest page as the current one and
  the others in the fold, newest first; it keeps every row's title, purpose and address, and the
  files that are no explainer page, and adds each row's commit.
- `tests/unit/board/service/test_explainer_route.py`: the case
  `test_criterion_7_the_overview_lists_the_explainers_and_a_click_opens_one_over_the_board` is now
  `test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one`. Its check
  of the heading "Explainers 3" goes: the heading has no count now, and the case checks the fold's
  count, "(3)". Its check of each row's purpose moves to
  `test_criterion_4_the_overview_shows_the_newest_page_and_folds_the_others_newest_first`, which
  checks the purpose of every kind of page. Its merge page with the record of Lem 0.4.26 (no
  `round`) becomes one of the current form: 0.4.26 is older than the release before, and the cut of
  2026-12-11 removed the case of that record for this reason
  (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`). Its
  click, view, frame, raw route and "Copy path" checks stay.
