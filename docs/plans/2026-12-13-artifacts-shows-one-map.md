# The Artifacts tab shows one map

careful: no, because the change is a view of the board: it reads a task's folder and its record and writes neither, so no topic of `flow.topics` is in reach (checked against "A task's record is lost or wrong" and "A pull request says green when it should not": the tab writes no record and no check reads it), and it starts no pattern that product code copies.

## Acceptance criteria

Size: full, because the Artifacts tab gets a new first view on every width, its list of files moves into a fold, and the task's page of 2026-12-11 goes.

1. The Artifacts tab opens on a short list of the files a person reads, in this order: the request, the criteria (or the plan when there are no criteria), the report, the proof pictures, the latest pull request text and the merge review, with an entry only for a file the task has.
   1. A landed task's folder holds `task.md`, `report.md`, `media/board-before.png`, `media/board-after.png`, `merge-review.md` and 15 other files, and no `criteria.md`, no plan in a worktree and no pull request text.
   2. The owner opens its Artifacts tab.
   3. The map lists "The request", "The report", the pictures `board-before.png` and `board-after.png`, and "The merge review", in that order.
   4. The map has no entry for the criteria, the plan or the pull request text.
   - no test: a view of the board, no topic; media/map-390-after.png and media/map-1440-after.png (before: media/map-390-before.png, media/map-1440-before.png) show the map in its order, and the browser case `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` in `tests/browser/test_panel_screens.py` holds the order of the refund line's map by rule 9
2. The Artifacts tab no longer has a separate summary page or a link to one; the criteria are on the Criteria and decisions tab, and the explainer pages are on the Overview tab.
   - no test: a removal of the task's page, a view of the board, no topic; media/map-390-after.png and media/map-1440-after.png show the tab with no page and no link to one
3. Every other file of the task is in one fold "All files", closed when the tab opens, with the count of the files in it: the task of criterion 1 shows "All files 15", and opened, the fold lists those 15 files in the sections of today's list (Request, Criteria, Plan, Build, Checks, Review, Pull request, Working files).
   - no test: a view of the board, no topic; media/map-390-after.png and media/map-1440-after.png show "All files 15" closed, and the browser case `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` in `tests/browser/test_panel_screens.py` holds the closed fold, its count and its list of each file once by rule 9
4. A link to a file of the task still opens that file on the tab, and a file that is in the fold opens with the fold open and the file marked.
   1. On the tab Checks and review, the owner clicks the log of a failed check, `checks/landing-1.log`.
   2. The Artifacts tab opens with that log shown.
   3. The fold "All files" is open, and the log is marked in it.
   - no test: a view of the board, no topic; media/log-1440-after.png (before: media/log-1440-before.png) shows the log of a check, `checks/r1-1-000000000001.log`, opened at the address of its link on Checks and review, with the fold "All files" open and the log marked in it, and the browser case `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` in `tests/browser/test_panel_screens.py` holds a file of the fold that opens with the fold open and its link marked (`aria-current`) by rule 9
5. On a wide screen the tab shows a file beside the map from the start: the merge review when the task has one, else the report, else the request; on a phone width the tab opens on the map alone, and a file opened from it shows the link "The files" back to the map.
   - no test: a layout of the board, no topic; media/map-1440-after.png, media/margins-768-map.png and media/margins-1440-map.png show the merge review beside the map, media/map-390-after.png and media/margins-375-map.png to media/margins-430-map.png the map alone, and media/margins-375-file.png to media/margins-430-file.png the link "The files"
6. A task that has no file for the map yet (for example one that holds only `brief.md` and `session.md`) shows the line "Nothing to read yet" where the map would be, with "All files 2" under it, and on a wide screen nothing opens beside it.
   - no test: a view of the board, no topic; the browser case `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` in `tests/browser/test_panel_screens.py` holds the line `#a-nothing` with no map and no file beside it by rule 9; media/nothing-390-after.png and media/nothing-1440-after.png (before: media/nothing-390-before.png, media/nothing-1440-before.png) show a task with two files and none for the map: the line "Nothing to read yet", "All files 2" under it, and no file beside it
7. At widths 375, 390, 430, 768 and 1440, the merge status line above the tabs, the file list, the "All files" section and an opened file all keep the page's side margins, with no text touching the screen edge and no sideways scrolling.
   - no test: a layout of the board, no topic; media/margins-375-map.png to media/margins-1440-map.png and media/margins-375-file.png to media/margins-1440-file.png (before: media/margins-390-before.png, media/margins-1440-file-before.png) show the side margins; media/log-375-after.png to media/log-430-after.png (before: media/log-375-before.png to media/log-430-before.png) show a log with a line of 120 characters wrapped inside them; and media/widths.json holds scrollWidth == innerWidth at each width, for the log too, and at 375, 390 and 430 for an opened file whose line under it names `review-records/review-DIGEST.json` with a digest of 64 digits, that line's scrollWidth equal to its clientWidth

## Tasks

1. **The map and the fold** (criteria 1, 2, 3, 4, 5, 6). Tests after: the browser case of the artifacts screen asserts the page that goes, so its new shape follows the template this task writes.
   - The tab's view with no file named (and the list address `?files=all`) becomes the map: one list of the map's entries, then the fold "All files" with today's sections and working files, minus the map's files. `?files=all` opens the fold open. The tab count beside "Artifacts" stays the count of every listed file (`listing.count`).
   - The map's entries, in this order, each only when the task has it: `task.md` ("The request"); `criteria.md` ("The criteria") when the folder holds it, else the task's plan while its worktree holds it (`listing.plan_of`, "The plan"); `report.md` ("The report"); each picture of `media/` that `model/task/media.py`'s `paired(files, BOARD)` gives, by its file name; the pull request text the record names (`landing.proposed.text`, today `DOCS[PR_DOC]`); `merge-review.md` ("The merge review").
   - With no file named, a wide screen shows the first of merge review, report, request that the task has; this is `tabbed(..., entry, chosen=False)`, so the phone's layout (`.arts:not(.show-file) .arts-view { display: none }`) still opens on the map alone. A named file keeps `chosen=True` and the link "The files".
   - A file named in the address that is in the fold opens the fold (`<details open>`) and marks the file, as the "Working files" fold does today.
   - No file of the map: the line "Nothing to read yet" in the map's place.
   - Remove the task's page and what only it uses: `views/artifacts/page.py`, `templates/task/artifacts_page.html`, the `page` view of `reads.py` and its reads, the link `a-page`, and each of `band.py`, `agreed.py`, `cards.py`, `request.py`, the `Page` and `Band` inputs and their CSS (`.apage`, `.ap-*`, `.a-page`) that no other caller imports (check each with a search before it goes; `docs/rulings/history.md` "A task's artifacts have one map" names `src/lem/board/views/artifacts/` as its place, which stays).
   - Files: `src/lem/board/views/artifacts/` (`tab.py`, `listing.py`, `arrange.py`, `reads.py`, `addresses.py`, `rows.py`, a new module for the map's entries), `src/lem/board/inputs/task/artifacts.py`, `src/lem/board/templates/task/artifacts.html`, `src/lem/board/pages/viewer.py`, the board kit's artifacts controller under `tools/board-kit/` if it names the page.
   - Proof: the tester's edit of `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` in `tests/browser/test_panel_screens.py` (BR10), and screenshots of the map at 390 and 1440 on a landed task of the main checkout's state, before and after, in the task directory's `media/`.
2. **The margins** (criteria 5, 7). Tests after: a layout of the board, proven by screenshots and the widths' scroll check, no case.
   - The line of the merge (`p.note(board.note)` in `templates/task/panel.html`, inside `.tabbody.arts-panel`, whose padding `.app .tabbody.arts-panel { padding: 0 }` takes away), the map, the fold and the opened file's head and body get the page's side margins at every width; the margins of the other tabs are the measure.
   - Files: `skills/lem/assets/board.css` (the rules near lines 471, 656, 920, 1197 to 1258 and 1314 on the base), and the templates of task 1 only where a class is missing.
   - Proof: screenshots at 375, 390, 430, 768 and 1440 of a landed task's tab with the map and with a file opened, beside the owner's `media/image-1.png` to `image-3.png`, and `document.documentElement.scrollWidth == innerWidth` at each width, kept as `media/widths.json` in the task directory.
3. **The documents** (no criterion). The writer:
   - `docs/board.md`, the part of the tab Artifacts (line 154 "opens on the page of the task" and line 176 "The task's page, at the top of the list"): the map, its order, the fold "All files", and the link "The files" on a phone.
   - `docs/settings.md` line 326 ("its whole Artifacts page"): the map of what the task keeps.
   - `skills/lem/prompts/writing.md`, "Where a document goes": the tab opens on the map, and the link "All N files" is the fold "All files".

## Decisions of the plan

- **The task's page goes, and the map is the tab's first view.** The ask says "The tab shows one map" and that the link "The task's page" goes; with the page kept as the first view, a phone would reach it again only by the tab, and the map would repeat its merge review, request and criteria. Astra's research ("Artifacts on the phone": "Use the same map for the primary links and full list") reads the same. The criteria stay on Criteria and decisions and the explainer pages on the Overview, so nothing of the page is lost to the owner.
- **"Criteria or plan" is `criteria.md` when the folder holds it, else the plan while the worktree holds it.** Both are the criteria's document; a landed task of the standard track often has neither in its folder, and its criteria stay on Criteria and decisions.
- **The proof pictures are the before and after pictures of `media/`** (`media.paired`), the pictures the retention of a landed task keeps and the Overview shows; other pictures stay in the fold.
- **The current pull request is the text the record names**, which the retention of a landed task cuts; a landed task then has no such entry, and the panel's head keeps the link to the pull request.
- **A wide screen shows the merge review, else the report, else the request, beside the map.** The tab of 2026-12-11 opened on something to read; the newest verdict is what the owner reads first on a landed task.
- **The fold keeps today's sections inside it, and leaves out a section with no file left**, so a file of 160 stays findable by its step (card 3a, which the owner's yes of 2026-12-14 took with Lem's read).
- **"Marked" in criterion 4 is the selected look an opened file has today** (card 4a), and **a phone is 700 px or less**, the board's breakpoint, with the link "The files" as today (card 5a).

## What it will not verify

- A task with thousands of files (3,307 in the measuring world of lighter-board-server, 2026-12-12): the map reads no file to place its entries but the bodies today's list reads, and this change adds no read; it is not measured again.

## The bar

- tests/unit/task/test_moves.py: the row X021 of `test_moves` no longer names `lem.board.views.artifacts.before` in `COPIES`, since that module and its copy of the ended set went with the task's page (criterion 2); the same row's sweep of `src/lem` still finds every copy that is left.
- tests/browser/test_panel_screens.py: `test_the_artifacts_map_each_file_and_show_its_raw_html_as_text` no longer checks the task's page (`#apage`) and its link to all the files (`#ap-all`), which criterion 2 removes; the case checks the map, the fold "All files" and the line where a task has no file for the map in their place, and keeps its check of raw HTML shown as text.
