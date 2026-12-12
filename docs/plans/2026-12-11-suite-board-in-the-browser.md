# The ten main screens of the board have their browser tests

careful: yes, because each new test of this plan can be one that cannot fail, which is the topic "A pull request says green when it should not: ... the bar went lower"; and the merged list moves the guard of the ruling "The backlog is a part of Lem, and its view is a tab of the board" to BR4, which is the topic "A change bends a ruling of the owner" (decision 3 keeps that guard where it is).

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each of the ten screens BR1 to BR10 of the list (the workspaces index, the board with its columns, the Waits, Backlog, Activity and Done views, the task panel's Overview tab, its Criteria tab, its Checks and Timeline tabs, and its Artifacts tab with one file; with C194, C195, X035 and X097) has one browser test that checks its main parts by their role or data attribute, never by a sentence or a size: a record write moves task export-notes from its column to the next with no reload, and its open panel stays on it.
   - no test: the ten screens' tests are `tests/browser/test_board_screens.py` (BR1 to BR6) and `tests/browser/test_panel_screens.py` (BR7 to BR10); they hold behavior the base has already, so each passes on the base commit too (decision 1), and their proof is the 28 red runs of the tester's run 2, each a temporary edit of the one place that draws one part, restored at once, and each failing at that part's assertion.

## How each screen proves itself

Each test holds behavior the base has already, so it passes on the base commit too, or fails
there only for want of a data attribute of task 3, which proves nothing (rule 1 of the tester's
"The rules of a test": a failure of the test's own setup); the check of the criteria (`lem
criteria red`) cannot show it. The criterion's line is `- no test:` with the red runs as its
proof, as the parts `suite-merge`, `suite-task-record` and `suite-questions-and-sessions` did it
(decision 1).

A red run is a temporary edit of the one place that holds the screen's rule (a template's
attribute or loop, a view's list, a line of the page's script), one run of the one test by its
node id (`FILE::TEST`), and `git -C WORKTREE checkout -- FILE` after it. No such edit is committed.
The tester makes the red runs, as the proof its rule 1 asks of each test ("Your report says, for
each test, why it fails on the base"), which a test of behavior the base has can give only so: a
red run is a probe of its own test, and it leaves no change of the application, which is what the
tester's "You change no file of the application" guards. Before its report `git -C WORKTREE status
--short` shows no file of the application (rule 10 of the builder's standing rules, which the
tester takes). A rule of the page's script is edited where Chromium reads it: the served bundle
`skills/lem/assets/vendor/board-app.js` (`src/lem/board/pages/assets.py`, `FILES`), never
`tools/board-kit/` alone, whose edit reaches no page until a build; the red run names the bundle's
text it changed (for BR7, the silence limit `zc=25e3`, `SILENCE_MS` of
`tools/board-kit/controllers/stream.js`).
The tester's report gives, for each screen, the place it broke, the node id, pytest's `FAILED`
line for that node and its `E` line. A test gets one red run for each part its row names, each in
the one place that draws that part alone, so that no part of a row stays unproved behind another
part's red: one edit that takes out a whole tab or a whole row proves none of the parts it holds.
Each row of the tasks below names its red runs. A run of a whole file is no proof: one edit can
turn another case red.

Each test writes real records with Lem's own store (`lem.store.tasks`) into the board's temporary
home (`tests/browser/server.py`), opens the page in Chromium through the `window` fixture of
`tests/browser/conftest.py`, waits for a visible result with Playwright's `expect` (no fixed
sleep), and checks the parts by their role or data attribute, never by a sentence or a size, as
criterion 1 says. A role is an ARIA role, the element's own or one the template gives it, which
Playwright's `get_by_role` finds, with its `aria-*` state; a data attribute is a `data-*`
attribute of the part. An id may narrow a search to the region that holds the part (`#panel`, a
tab's card), and a class never stands for a part or its state: the part a check reads, and its
state, are found by role or data attribute. BR2's column is its `section`'s
`data-fold-key-param`, not `#col-KEY`. A main part a row names that has neither, or whose state is
only a class, gets a `data-*` attribute in task 3. Each test passes once on the branch with the
browser level's own command before the report.

## Where the screens go

The screens and what each checks are part 4 of the merged list, "The browser set". A Codex
session wrote a candidate outside Lem, commit `15a9647bc` (the local tag `archive/portable-lem`
keeps it on this Mac): `tests/browser/test_main_screens.py`, one test for each screen, and a
change of `tests/browser/conftest.py`. It is a source to read (`git show
15a9647bc:tests/browser/test_main_screens.py`), not a commit to take. Its read of 2026-12-10
(`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-five.md` of the main checkout) and
this plan's read of it found five tests that hold less than their row, each repaired below: BR2
moves another task than the one whose panel is open, BR3 checks the first row's links only, BR6
reads the board's Done column and not the Done view, BR7 sends the page's failure event itself,
and BR10's samples would run nothing if the page ran them.

| Task | Screens | Criterion |
| --- | --- | --- |
| 1 | BR1, BR2 with C194 and X035, BR3, BR4, BR5, BR6 | 1 |
| 2 | BR7 with C195, BR8, BR9, BR10 with X097 | 1 |
| 3 | the `data-*` attributes the checks of tasks 1 and 2 read | 1 |

## How it holds the load

The approval counts about 159 new test functions for the whole feature, and a full run 5 to 8
minutes more (the list's unmeasured estimates); the full run of the feature's last criterion
measures it. This part adds ten browser test functions. The browser level runs only each night,
before a release, and at the landing of a task whose diff changes the file of a case; no fast
level of a landing runs them. Each test starts one Chromium window, as the cases of the browser
level do today; a measure of their time is the full run's, not this part's (decision 4).

## Tasks

1. **The board and its four views.** Six tests in `tests/browser/test_board_screens.py` (new).
   Tests after: the change is the tests themselves, of screens the base has, so no code comes
   before them (decision 2).
   - BR1: each workspace of the home is listed on `/` and links to its own board. Two workspaces
     (the board's own and one more, registered with `lem.board.workspaces`), each listed once; a
     click on the board's own goes to its board. Two red runs: the loop of `workspaces.html`
     drawing one workspace less, and a workspace's link sent to another address.
   - BR2 with C194 and X035: one task in each state of the fixture (`tests/fixtures/board/`), each
     card in its column (the `section` whose `data-fold-key-param` is the column's key) with its
     actor's mark. Then a task named `export-notes`, the criterion's example, written with the store in a state of one column, its panel open; one
     record write moves it to the next column of the board's order; the card shows in that column
     with no reload (the page's `document` is the same object before and after), the old column
     holds no card of `export-notes`, the board holds exactly one (the stream sends each column's
     body as a part of its own, `pushed` of `src/lem/board/pages/parts.py`, so a lost part of the
     old column leaves a second copy), and the panel still names `export-notes`. One red run for
     the columns, one for the move, and one for the copy (`pushed` made to drop the old column's
     body, `col-body-KEY`, so its card stays).
   - BR3: each wait of the fixture shows once (each row's id is its own), and every row, not the
     first only, has its link to the task's session and its link to its Inbox thread, when the
     fixture gives the wait a thread. Where no fixture wait has a thread, the test writes one into
     the server's Inbox record, as the views read it. The fixture's one Inbox entry is the first
     wait's (gift-note-in-export, `INBOX` of `tests/fixtures/board/beside.py`), so the test also
     writes one entry for a wait after the first row, and the red run of the rows after the first
     has an Inbox link to take out. Three red runs in `waits.html`: a row drawn
     twice, the session link taken out of the rows after the first, and the Inbox link taken out
     of the rows after the first.
   - BR4: the items of the workspace's `docs/backlog/` show; a press on the filter chip of a
     worth turns it on and puts its filter into the address, and a second press turns it off and
     takes it out. What the owner sees changes with each press: after the first, each item of
     another worth is hidden (`data-js-out`, set by `filter` of
     `tools/board-kit/controllers/backlog.js`, and not visible) and each item of the chip's worth
     is visible (`filter` opens each group with a hit); after the second, no item has
     `data-js-out`, each group's fold is the one it had before the first press (`filter` sets it
     back to `kept(group)`, and on a fresh browser the Later group opens folded, `opened` of
     `src/lem/board/views/backlog/folds.py`), and each item of an open group is visible. The
     afternoon's items have two
     worths (`later` and `no`, `tests/fixtures/board/beside.py`), so each press has an item to
     hide. The chip and the address alone are the unit guard's (decision 3); the hidden items are
     what only the page's script does. Two red runs: the worth's test taken out of `filter`'s
     `hit` in the bundle, so no item hides, and the chip's address left unchanged by its press
     (the chip's part of the address taken out of `filter`'s follow, or of the template's `href`,
     whichever holds it).
   - BR5: the Activity feed shows the journal's entries of the fixture's tasks, each linked to its
     task. Two red runs in the `feed` macro of `events.html`: the loop drawing one entry less, and
     the task's link taken out of the entries.
   - BR6: the Done column and the Done view, which share one order (`kanban_order.ordered`,
     `newest_first`) and split it at `kanban_order.SHOWN`, 20: the column of the board shows the
     newest 20 ended tasks as cards (`column` of `src/lem/board/views/tasks.py`), and the Done view
     (`/done`, one of `VIEWS` in `src/lem/board/pages/routes.py`) shows the ended tasks after them,
     the newest first (`older` of `src/lem/board/views/older.py`). The afternoon has three ended
     tasks (`RECORDS` of `tests/fixtures/board/beside.py`), so the view has no row of them; the
     test writes 20 more ended tasks with the store, each ended at a time of its own and the
     merged ones with a pull request, so that 23 are ended. It checks that the column holds the
     20 newest, the newest first, and the view the three oldest, the newest of them first, each
     merged one with the link to its pull request. This holds the ruling "The Done column shows
     the newest ended tasks" (part 5 (c), row 10, of the merged list). Three red runs: the column's
     slice (`order[: kanban_order.SHOWN]` made `order`), the view's slice
     (`ordered[kanban_order.SHOWN :]` made `ordered`), and the pull request's link taken out of
     the view's row (`older.html`).
   Serves criterion 1. Files: `tests/browser/test_board_screens.py` (new). A helper that both
   tasks need stays in each file; `tests/browser/board_ui.py`, `server.py` and `conftest.py` are
   not changed unless a test cannot be written without it, which the report then names.
2. **The task panel's tabs.** Four tests in `tests/browser/test_panel_screens.py` (new). Tests
   after, for the reason of task 1.
   - BR7 with C195: the Overview tab shows its head, its progress and its pull request's state.
     With the panel open, the stream drops for real and the test sends no event of the page's own.
     The outage is the one of `test_a_silent_open_stream_reconnects_and_catches_up_both_phone_badges`
     (`tests/browser/test_close_refresh.py` at `2b0b24b0c`, the commit before the deletion):
     `board.stream_silent.set()` stops the open stream's bytes and keeps its connection
     (`stream_link` of `tests/browser/server.py`), and `page.route` aborts each new `/stream` open
     and `/api/server`. The page's live sign shows the drop by its own silence check (`tick` of
     `tools/board-kit/controllers/stream.js`, `SILENCE_MS` of 25 s and a tick of 1 s), so that one
     `expect` takes a timeout of 30 s, as the old case did; the default `WAIT` of 15 s is too short
     for it. A record write while it is down. Then `stream_silent` clears and the route of
     `/stream` goes, while `/api/server` stays aborted to the test's end: the poll's own refresh
     (`tick`, after an answer of `/api/server`) cannot come, so the change can reach the page only
     through the new stream, whose open says `since=` and gets the server's refresh at once
     (`missed` of `endpoint` in `src/lem/board/stream.py`). The test waits for the changed card
     with `STREAM_WAIT` of `tests/browser/board_ui.py`, and checks that the panel stays on its
     task. The live sign back to its live state is no proof of the return: the reopened stream's
     `open` event sets it with no change delivered. One red run for the sign (the bundle's silence
     limit made larger than the test's wait, so the page never takes its stream as down), one for
     the return (`missed` of `endpoint` set to `False`, so the reopened stream sends no refresh),
     and one for each of the tab's head, its progress and its pull request's state, each taken
     out of its own template (`task/head.html`, `task/progress.html`, the pull request's part of
     `task/overview.html`) while the rest of the tab stays.
     BR7 takes about 25 s of silence by design: an unmeasured estimate of its time, which the full
     run measures.
   - BR8: the Criteria tab shows each criterion of the record and its approval state, and holds no
     form and no button that answers, starts or merges. Three red runs, each in
     `src/lem/board/templates/task/criteria.html` or the view that feeds it: the criteria's loop
     drawing one criterion less, the approval state taken out while the rows stay, and a button
     put into the tab while the rows and the state stay.
   - BR9: the Checks tab shows each check command of the record's run with its outcome, and the
     Timeline tab shows the time card from the records. Three red runs: the `tab.commands` loop
     of `src/lem/board/templates/task/checks.html` drawing one command less, a command's outcome
     taken out while its row stays, and the `tab.time` branch of
     `src/lem/board/templates/task/timeline.html` taken out while the checks stay. The time card
     is checked by the part that `tab.time` draws (`#tt` and its marks), not by a selector that
     another part of the tab also matches.
   - BR10 with X097: the Artifacts tab shows the map of the task's files; a task file that holds a
     script tag, an image with an error handler and a link with a script address shows each as
     text, and none of them runs. The file is a Markdown file of the task's folder (`notes.md`):
     `body` of `src/lem/board/views/artifacts/body.py` sends it to `rendered`, and the page's
     markdown reader (`tools/board-kit/entry.js`, its `html` renderer, in the served bundle) shows
     its raw HTML as text. An HTML file of the folder takes another path, a sandboxed frame
     (`pictured` of `src/lem/board/views/artifacts/bodies.py`), and is not this row. The samples
     are raw HTML in the Markdown. The proof is what the file's body holds: each sample's text,
     and no `script`, `img`, `[onerror]` or `a[href^="javascript:"]` element. The image sample
     has an address that does not load and an error handler that sets a mark on `window`, so an
     image drawn as an element sets it, and the test reads that the mark is not set; the script
     and the link set no mark the test relies on, since a script put into a page by its reader
     does not run and a link runs only on a click. Two red runs: the map's loop drawing one file
     less (`task/artifacts.html`), and the `html` renderer's escape taken out of the bundle, so
     the samples become elements and the image's mark is set.
   Serves criterion 1. Files: `tests/browser/test_panel_screens.py` (new).
3. **The data attributes the checks read.** One builder, a code task, tests after: the tests of
   tasks 1 and 2 hold it, and it builds before the tester's run 2 (`stages/build.md`, steps 2 and
   4). For each part a row of tasks 1 and 2 checks, and each state it reads, that has no role and
   no `data-*` attribute, it adds one `data-*` attribute to the template or the script that draws
   it, and changes nothing else of what the page shows or does. The parts read today that have
   neither (each a class or an id only): the card's actor (`a-LOOK` of `article.tc`,
   `tasks.html`), the live sign's state (the classes `ok`, `you` and `bad` that `say` of
   `tools/board-kit/controllers/stream.js` sets), an Activity entry (`div.ev` of `events.html`),
   a criterion's approval state (the row `crit-approved` that `approval_row` of
   `src/lem/board/views/criteria/approved.py` gives and the `tab.reads` loop of
   `task/criteria.html` draws), each criterion's state from its tests (`a-LOOK` of `details.dec`,
   from `state_of` of `src/lem/board/views/criteria/checked.py`, which is no approval), a check
   command's row and its outcome (`task/checks.html`), the Overview's head (`#p-head`,
   `task/head.html`) and progress (`#progress`, `task/progress.html`), the time card
   (`#tl-card`, `task/timeline.html`) and the artifact's body (`#av-body`,
   `task/artifacts.html`). The builder confirms each against the template and adds none where a
   role or a `data-*` attribute is there. The live sign's attribute is set in the script, so the
   bundle is built again: `npm --prefix tools/board-kit ci`, then `npm --prefix tools/board-kit
   run build -- --keep-icons` (the icons stay, and the Pro download is not needed:
   `tools/board-kit/README.md`), once before the edit, to read that the build of the unchanged
   source gives the committed bundle, and once after it. Its report lists each attribute it added
   and the part and state it marks; the tester's brief names that list. Serves criterion 1.
   Files: the templates named, `tools/board-kit/controllers/stream.js` and
   `skills/lem/assets/vendor/board-app.js`.

## Decisions

1. **The criterion's line is `- no test:`, with the red runs as its proof.** The tests hold
   behavior the base has, so each passes on the base commit, and `lem criteria red` refuses such a
   test line ("passes on the base commit too"). A test line over such tests would be the careful
   topic "A criterion's test is taken as its proof when it is not". Rests on
   `src/lem/model/landing/checks_red.py` (`PASSED`) and the three sister parts named above. A test
   that fails on the branch before any edit of a red run shows a defect of the screen today: one
   builder fixes it in a `fix` commit of its own (`stages/build.md`, step 5), and the criterion
   keeps its one form, the `- no test:` line, since a criterion with a test line and a `- no
   test:` line is refused (`refused` of `src/lem/model/criteria/read.py`) and a test line over the
   ten tests is refused for the nine that pass on the base. The line's reason then names that
   screen's test as the one that failed on the branch before the fix and passes after it, and the
   proof is the tester's run 2 report line of that failure, at the screen's own assertion, beside
   the red runs of the other nine. No run on the base is cited: there a test that reads an
   attribute of task 3 stops at that attribute, a failure of setup that proves nothing (rule 1 of
   the tester's "The rules of a test").
2. **The tester writes the tests, and one builder adds only the data attributes they read.**
   Builders write code only (rule 3 of `agents/lem-builder.md`), and the tester writes the tests
   of tasks marked "tests after" in its run 2 (`stages/build.md`, step 4); so tasks 1 and 2 are
   "tests after", and the tester's run 2 writes both, with the candidate and this plan as its
   sources. Criterion 1 asks for checks by role or data attribute, and several main parts carry
   neither today, so task 3's builder adds those attributes first; it is the one code of the
   change. A real defect a test finds goes to one builder (decision 1).
3. **The guard of the backlog ruling stays where it is.** The merged list (part 5, row 10) marks
   `tests/unit/board/views/test_backlog_view.py::test_the_filter_of_the_address_turns_its_chip_on_and_a_second_press_off`
   as covered by BR4, and the Codex read says "replace it". This plan keeps that guard and its line
   in `docs/rulings/history.md`, and adds BR4 beside it. The unit guard runs at each landing; BR4
   runs each night, before a release, and at the landing of a task whose diff changes its file. A
   move would make the ruling's guard run less often, which is the shape's careful topic "a test
   that replaces a guard of a ruling and holds less". Undo: a later task names BR4 in the
   history's line and removes the unit case in one commit.
4. **The shared fixture of `tests/browser/conftest.py` does not change.** The candidate changes
   it to one Chromium for the session and a context for each window. That changes the start of
   each other browser case (15 functions in four files today, `grep -c "^def test_" tests/browser/test_*.py`) for time
   only, and no criterion of this part asks for that time; the full run at the feature's end
   measures the browser level. Undo: a task of its own takes the candidate's change.
5. **Two files, not one.** The candidate puts the ten tests in one file. The landing runs the case
   files a diff changes, so a later change of one panel tab runs four tests, not ten. Undo: join
   the two files.

## What it does not verify

- A phone width, a dark theme and the look of a screen: `tests/browser/test_kept.py` and
  `test_room.py` hold them today.
- The Inbox thread page (`/{host}/{workspace}/inbox/{slug}`): part 4 of the merged list leaves it
  out as a link target.
- The time the ten tests add to the browser level: the full run of the feature's last criterion
  measures it.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.2-sol` at `high` (its status line: "GPT 6.2 Sol
high"), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, one reviewer, no stand-in; the
defender, Claude Opus 5.5 at `high` (its status line: "Opus 5.5 high"). Two families. Seven turns,
nine questions, all in the reviewer's first list; none raised after it. The turns are in the task
directory's `talk-turns.md`.

The list, as the reviewer numbered it, and how each ended:

1. **Decision 2: who edits the files the browser reads for a red run.** Repaired (`0801258f0`):
   the tester makes the red runs as restored probes, and a rule of the page's script is edited in
   the served bundle. Held: the tester's file says "You change no file of the application", and
   no Lem text gives a tester a probe edit. No refutation, so it stays open; step 5 of
   `stages/plan.md` takes it.
2. **BR7: the stream's own return.** Repaired (`e5e803da6`): the real outage of the old case at
   `2b0b24b0c`, the sign's wait of 30 s, `/api/server` aborted to the end so that only the
   reopened stream's `since=` refresh can bring the change, and two red runs. Closed; settled by
   the two, not checked by the review.
3. **BR6: the Done view's rows and the Done column's ruling.** Repaired (`2494ed6fb`): 23 ended
   tasks, the column's newest 20 and the view's rest, three red runs. Closed; settled by the two,
   not checked by the review.
4. **Decision 1: the proof when a test finds a defect.** Repaired (`49ac637f9`, a root repair:
   decision 1's part on a defect changed). Held: the reason cites a base run, which can stop at a
   data attribute of task 3, a failure of setup. Refuted: the proof is the failure on the branch
   before the fix, which the tester's run 2 report gives. Held again: decision 1 still tells the
   reason to cite the base run. A design choice; step 5 takes it.
5. **BR2: a move, not a copy.** Repaired (`6e20cd8b3`): the old column holds no card of
   `export-notes`, the board holds one, and a red run that drops the old column's body. Closed;
   settled by the two, not checked by the review.
6. **BR4: what each press changes on the screen.** Repaired (`a32998dbd`): the items each press
   hides and shows again. Held: the Later group opens folded (`opened` of
   `src/lem/board/views/backlog/folds.py`) and the filter folds it again when it clears, so
   "every item is visible again" fails on a correct page. No refutation, so it stays open; step 5
   takes it.
7. **A red run for each part of BR8 and BR9.** Repaired (`3f100b909`): one red run for each part a
   row names, and the red runs of BR1, BR3, BR5, BR8 and BR9. Held: BR3's probe of the Inbox link
   on the rows after the first leaves the fixture's one Inbox link, which is on the first row; and
   BR7's head, progress and pull request state have no red run. No refutation, so it stays open;
   step 5 takes it.
8. **BR10: which preview path.** Repaired (`0777fe70a`): the Markdown path of `rendered` and the
   markdown reader, the body's elements as the proof, and the image's mark. Closed; settled by the
   two, not checked by the review.
9. **The checks by role or data attribute, as criterion 1 says.** Repaired (`1743b6acf`, a root
   repair: decision 2 changed, task 3 added). Held, at the cause: task 3 names `details.dec` for
   the approval state, whose look comes from the tests (`state_of` of
   `src/lem/board/views/criteria/checked.py`), while `approval_row` of `approved.py` draws the
   approval. Refuted: BR8's red run of the approval state fails a test that reads the wrong part.
   Held again: the builder follows the named place, and the probe finds the gap only after it.
   A design choice; step 5 takes it.

Mechanisms a repair added: task 3, one builder that adds a `data-*` attribute to each checked part
or state that has neither a role nor one, and builds the bundle again. It sits on decision 2, which
rested only on the planner's choice, and on criterion 1's words "by their role or data
attribute"; the reviewer's word: at the cause, and held for its list (question 9). The abort of
`/api/server` to BR7's end sits on the poll of `tick` in `tools/board-kit/controllers/stream.js`;
it is a part of the test, and the reviewer closed it (question 2). No addition was refused as
unpriced.

What changed in the plan, by task: the proof section, the tester's red runs as probes in the
served bundle (1) and one red run for each part (7), and the checks by role or data attribute
(9); task 1, BR1's, BR3's and BR5's red runs (7), BR2's single card (5), BR4's hidden items (6),
BR6's 23 ended tasks (3); task 2, BR7's real outage and the stream's return (2), BR8's and BR9's
red runs (7), BR10's Markdown path (8); task 3, new (9). Decisions: 1's part on a defect (4), 2
changed for task 3 (9).

The ladder's picks on the five open questions, each in `lem decisions list
suite-board-in-the-browser` by its number and written into the plan above:

- Question 1, decision 8: A, the tester makes the red runs as restored probes (the plan as it
  stood), by the gate (cheap: nothing is committed either way, and A starts no extra agent).
- Question 4, decision 9: B, a defect's proof is its failure on the branch before the fix, from
  the tester's run 2 report, and no base run is cited, by the gate (checkable: rule 1 of the
  tester's "The rules of a test"). Commit `e592c8d98`.
- Question 6, decision 10: after the second press, no item has `data-js-out`, each group's fold
  is the one it had before the first press, and each item of an open group is visible, by the
  gate (checkable against "every item is visible again"; cheap among the rest). Commit
  `56449d01b`.
- Question 7, decision 7: B, BR3 writes an Inbox entry after the first row, and BR7 gets a red run
  for its head, its progress and its pull request's state, by the gate (checkable: the plan's own
  rule and `INBOX` of `tests/fixtures/board/beside.py`). Commit `c58204b55`.
- Question 9, decision 6: B, task 3 marks the approval on its own row (`crit-approved`, from
  `approval_row`), and `details.dec`'s look stays the criterion's state from its tests, by the
  gate (checkable: `state_of` and `approval_row`). Commit `00d4a42fe`.
