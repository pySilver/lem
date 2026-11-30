# A card on the board opens at once

careful: yes, because tasks 2 and 4 change how the board reads a branch's tip and the project's settings: the open panel's Merge offer reads the tip ("The landing lets through a change that should not land"), and the board's view of who lands reads `.lem/settings.toml` from the base branch ("Lem reads a project's settings wrong").

## Acceptance criteria

Size: full, because the board server gets a watch of its own and pushes, and the board's stream, its click and its tabs change in the browser.

1. A click on a card opens its panel in less than 250 ms, measured from the click to the panel on the screen, also when the server's last look is older than 5 s and also in a page that was open for hours: the owner's board has had 500 pushes since it loaded, he clicks the card of `gift-note-in-export`, and its panel shows in less than 250 ms, as fast as in a fresh page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_kept_board.py::test_a_task_frame_reads_git_for_its_own_task_alone_and_asks_no_terminal_settings_or_peer` in `tests/unit/board/acts/test_kept_board.py`, `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_old_page.py::test_page_refreshes_keep_no_old_copy_of_the_page` in `tests/browser/test_old_page.py`, `tests/browser/server.py`, `tests/browser/test_pushes.py`
2. When the panel is not ready, the clicked card shows "Loading ..." in less than 100 ms, and the sign goes away when the panel shows: he clicks `gift-note-in-export` while the server still reads it, sees "Loading ..." on that card at once, and then the panel.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_loading.py::test_a_click_shows_loading_on_the_card_until_its_panel_shows` in `tests/browser/test_loading.py`, `tests/browser/server.py`, `tests/browser/test_pushes.py`
3. The server watches the tasks, their branches, the agterm sessions and the joined computers by itself, and pushes only the changed card or panel to each open tab, with no reload of the whole page:
   1. The board is open on the "Tasks" view.
   2. A builder pushes one more commit to `fix/gift-note-in-export`.
   3. Within 5 s, the card of `gift-note-in-export` shows the new commit, and no other part of the page loads again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_pushes.py::test_a_commit_on_one_branch_pushes_that_card_alone` in `tests/unit/board/acts/test_pushes.py`, `tests/unit/board/acts/test_kept_board.py`, `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pushes.py::test_a_commit_on_a_branch_reaches_its_card_and_no_other_part_loads_again` in `tests/browser/test_pushes.py`, `tests/browser/server.py`
4. The open panel's Merge offer uses the branch tip read at the click that opened it: a builder pushed a commit to `fix/gift-note-in-export` 3 s ago, he opens its panel, and the panel shows the new tip, with no Merge offered for the tip the merge agent read before.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_kept_board.py::test_the_panels_merge_follows_the_tip_read_at_the_click_not_the_kept_one` in `tests/unit/board/acts/test_kept_board.py`, `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_kept_board.py::test_a_click_whose_tip_read_finds_no_branch_offers_no_merge_and_says_why` in `tests/unit/board/acts/test_kept_board.py`, `tests/fakes/git.py`
5. The board uses the project's settings as the base branch has them now: a commit on `main` changes `branch.land` from `agent` to `owner` in `.lem/settings.toml`, and within 5 s the board shows that the owner lands.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_kept_board.py::test_a_commit_on_the_base_changes_the_kept_settings_at_the_next_tick_on_another_branch` in `tests/unit/board/acts/test_kept_board.py`, `tests/fakes/git.py`
6. A click while a push comes in opens the card that was clicked: a push for `serve-restart-verb` reaches the tab 100 ms before he clicks `gift-note-in-export`, and the panel of `gift-note-in-export` shows, with its address in the browser.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_stream_holds.py` in `tests/unit/board/service/test_stream_holds.py`, `tests/unit/board/service/stream_holds.mjs`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_loading.py::test_a_refresh_visit_about_a_click_never_takes_the_clicked_panel_away` in `tests/browser/test_loading.py`, `tests/browser/server.py`, `tests/browser/test_pushes.py`
7. A board tab that is not shown holds no stream, so many tabs never block a click:
   1. He has seven board tabs open, and six are behind other tabs.
   2. He clicks a card in the seventh tab, and its panel shows in less than 250 ms.
   3. He shows one of the six again: it shows "Loading ..." and then the current board.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_loading.py::test_six_hidden_tabs_let_a_seventh_open_a_panel_and_one_shown_again_loads_the_board` in `tests/browser/test_loading.py`, `tests/browser/server.py`, `tests/browser/test_pushes.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_stream_holds.py::test_a_hidden_tab_holds_no_stream_and_shows_loading_when_shown_again` in `tests/unit/board/service/test_stream_holds.py`, `tests/unit/board/service/stream_holds.mjs`
8. A joined computer that does not answer never slows a click, and its rows say that they are not current: the Mac mini is off, he clicks a card of this Mac's board, its panel shows in less than 250 ms, and the Mac mini's rows carry a sign that they are from its last answer.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_peer_looks.py::test_a_page_and_the_workspaces_page_ask_a_silent_peer_nothing_and_show_its_last_answer` in `tests/unit/board/acts/test_peer_looks.py`, `tests/fakes/peers.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_peer_rows.py::test_each_peer_row_carries_its_last_answer_and_says_when_it_is_old` in `tests/unit/board/pages/test_peer_rows.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_peers.py::test_a_look_that_times_out_says_why_the_rows_are_old` in `tests/unit/addons/outside/test_peers.py`

## How it works

Today each request of a page or of the task frame gathers the whole workspace again: every task's
branch through two or more `git` calls each, the agterm sessions and the merge bases after 5 s, the
settings through `git show` on each request, and the joined computers with a wait of up to 0.6 s
(`measurement.md` in the task directory, 2026-11-29). After this plan the server keeps each
workspace's board in memory, a watch in the server's life keeps it current, and the stream sends
each open tab only the parts of its page that changed. A click draws the panel from the kept board,
with the clicked task's own branch read at the click.

```mermaid
sequenceDiagram
  participant W as The server's watch
  participant S as The board server
  participant T as A board tab
  W->>S: a task, a branch, agterm or the Mac mini changed
  S->>T: the changed card, pushed
  T->>S: the owner clicks a card
  Note over T: "Loading ..." when the panel is not ready
  S->>T: the panel, from the board in memory and the tip of this click
```

## Tasks

1. **The measurement before, and the cause of the old page.** A kit in the task directory
   (`measure/`, never in git) that opens the board of a throwaway workspace with ten tasks in
   headless Chromium (and in WebKit when it starts), clicks a card and reports the time from the
   click to the panel's paint, as `measurement.md` measured it: in a fresh page, with the server's
   live read older than 5 s, and in a page that took 500 pushes first. The builder runs it on this
   branch's base and writes the numbers and the cause of a slower old page, when the old page is
   slower, into its report. It changes no file in git. Serves criterion 1 (its "before").
2. **The kept board.** The server keeps one board for each workspace in memory, read by a watch
   that runs in the server's life (`board/life.py`) in place of the read at each request: the
   tasks' files by their stamps (`board/watched.py`), all branch tips by one
   `git for-each-ref refs/heads` (a new method of the `Git` port, with its stand-in in
   `tests/fakes/git.py`), the settings again when one of their inputs changes (the decision
   on the settings names them), and the agterm sessions and the merge bases in the background. A page or a task frame
   draws from the kept board, and runs no `git` call for a task it does not show; the one
   exception is a request for a task the kept board does not hold yet whose record is on disk
   (one a terminal just opened), which reads the board again as a tick would. An act of the
   board reads its workspace's board again before it answers. The task frame
   reads its own task's tip and newest commit at the request, and its Merge offer uses that tip.
   The click path is exactly this: a request with `Turbo-Frame: task` draws only the panel
   (`fragment.html` shows nothing else), so it skips the switcher rows, the counts of every
   workspace (`board/counts.py`, `Counts.of`), the peers, the settings read and every agterm call
   that `provider.inputs` makes for a whole page today. At the request it runs one `git.tip` of the
   task's branch and passes that sha to `branch.head_of` and `branch.filed_of`, which take a sha
   and never resolve the branch name again (today each calls `git.tip` itself), for that one task:
   its merge base, its commit range, its changed paths and the backlog files it adds. Nothing of
   it is kept between clicks: those reads took a median of 59.7 ms (decision 7 of the task, the
   ladder's pick for questions 3 and 7). The counts of the other workspaces, which a whole page's
   switcher shows, are the watch's, never a request's. (Question 3 of the plan talk.)
   Serves criteria 1, 4 and 5. Files: `board/pages/observations.py`, `board/pages/workspace.py`,
   `board/pages/provider.py`, `board/pages/source.py`, `board/pages/snapshot.py`,
   `board/pages/stamps.py`, `board/views/gather.py`, `board/views/branch.py`, `board/views/merge_state.py`, `board/life.py`,
   `board/app.py`, `ports/git.py`, `adapters/git_cli_shell.py`, `tests/fakes/git.py`, and their
   tests under `tests/unit/board/` and `tests/contract/`.
3. **The joined computers never hold a request.** No page or frame request waits for a peer: the
   watch starts each due look in the background, a request shows each peer's last answer, and a
   peer's rows whose last answer is older than its look interval carry the time of that answer.
   Each peer row carries the time of its last answer, and the browser's clock
   (`tools/board-kit/controllers/clock.js`, which moves the `data-ago` times each second today)
   shows the sign once that time is older than the look interval: the sign comes with no push, on
   this Mac's board and on a board relayed from another one alike. On this Mac's board the
   switcher's peer rows are a push part too (task 4), so a peer that comes or goes reaches an open
   tab. On a relayed board the rows are the entry server's, sent once in `Lem-Spaces` when the
   relay opens (`addons/peers/routes.py`, `spaces`; `relay.py`, `forwarded`): there they change at
   the page's next load or its stream's next open, and their clock sign stays right in between.
   The relayed case needs a third computer: with two joined, a relayed board is the other
   computer's own, and when that computer stops, its stream fails and the page says
   "reconnecting" (`controllers/stream.js`). (Question 6 of the plan talk.)
   Serves criterion 8. Files: `addons/peers/registry.py`, `addons/peers/look.py`,
   `addons/peers/rows.py`, `board/pages/joined.py`, `board/templates/switcher.html`,
   `board/templates/workspaces.html`, `tools/board-kit/controllers/clock.js`, and their tests.
4. **Pushes of the changed parts.** When the kept board changes, the stream of each open tab draws
   that tab's page from the kept board, compares each element with an `id` that the page marks as a
   push part (a card, a column's body, a row of "Waits for you", the open panel's frame) with what
   it sent that tab last, and sends a Turbo Stream `replace` with `method="morph"` for each part
   that changed, with no fetch of the page. A part that appears or goes takes the replace of the
   part around it. The page's own `refresh` stays only for a tab that may have missed a change
   (`?since=`).
   What a tab shows is set by its address and its cookie (`board/pages/viewer.py`, `viewer_of`:
   the route, the task, the tab, `in`, `key`, `words`, and the `lem_board` preferences), so the
   stream draws from those, never from a version. The stream's open names the page's whole address
   (`location.pathname` and `location.search`, a new `at=` beside `rendered=` or `since=`), and
   its `rendered=` is the oldest version token the page shows (the page's and the open panel's,
   which differ after a click drew the panel at a newer version than the cards), so a page whose
   cards are older than its panel gets the `refresh` (decision 6 of the task), and
   the server reads the cookie of that open. At the open the server draws the page of that address
   from the kept board: that draw is the stream's first "sent" for each part. A change between the
   tab's render and the open is covered by today's rule, which stays: when the `rendered` token
   the page names is not the kept board's version, or the open says `since=`, the stream sends one
   `refresh` first (`board/stream.py`, `owes`;
   `tests/unit/board/service/test_repairs.py`,
   `test_a_file_changed_after_the_kanban_render_owes_a_refresh_at_stream_open`, keeps holding).
   A push is a morph, so a part that the page already shows as sent costs a replace and changes
   nothing. Because the address sets the draw, the page opens its stream again at each change of
   its address (`controllers/stream.js`, `onVisit`, now on any change of `location`, a tab of the
   same task too, not only on a change of the task), and at each write of its preferences
   (`controllers/prefs.js`, `write`, tells the stream; a fold or an expand of the panel's head
   would otherwise come back as it was at the open with the next push of the panel, since
   `task/head.html` reads `viewer.head_open` and `viewer.full`). Two tabs on one task with two
   panel tabs are two streams with two addresses. (Question 1 of the plan talk.)
   A change is a change of a part's own HTML, and no part holds another: the parts are each card
   (`#card-SLUG`), each column's tab and count (`#ktab-KEY`) and each column's head with its count
   on a computer (`.col-head` in `tasks.html`, given an id; decision 6 of the task), each row of
   "Waits for you", the
   open panel's frame, and a column's body (`#col-body-KEY`) only when the set or the order of its
   cards changed; else its cards go alone. The version tokens move out of the parts into small
   hidden elements of their own (today `data-stream-rendered` sits on `#stage` in `page.html` and
   on `#panel` in `task/panel.html`), each a part, so a new version alone pushes only its token and
   no card or panel. The card shows its branch's newest commit, which criterion 3 asks for and no
   card shows today (`board/inputs/tasks.py`, `TaskCard`), as one more chip: the commit's first 7
   characters and how long ago it came (`a1b2c3d · 2m 05s ago`), its message in the chip's hover,
   on every card whose branch has a commit of its own (in "Building" and in "Checks and review");
   each new tip, a commit or a rebase, changes it (decision 8 of the task, the ladder's pick). The
   `Chip` input already has an age, `when` (`board/inputs/parts.py`), which the `chip` macro of
   `parts.html` does not draw yet; the browser's clock moves it (`data-ago`), with no push. So the
   watch reads, for each branch whose tip changed, its newest commit's message and time (one
   `git log -1` for that branch), and the kept board holds them beside the tip. (Question 5 of the
   plan talk.)
   Serves criteria 3 and 6. Files: `board/stream.py`, `board/watched.py`,
   `board/templates/*.html` (the push marks), `board/views/chips.py` and `board/views/cards.py` (the commit chip), `tools/board-kit/controllers/stream.js` and
   `tools/board-kit/controllers/prefs.js` (the open's address and the opens again), and
   `tests/unit/board/`.
5. **The browser: the loading sign, the click during a push, and the tabs that are not shown.**
   A click on a card puts "Loading ..." on that card at once and takes it away when the task frame
   loads. The page's address decides which render may change the panel: a render drawn for
   another address never lands. So a click on a card (the `#task` frame's fetch starts) cancels a
   refresh visit that already runs (`tools/board-kit/refresh.js` marks it, `REFRESH`), since that
   visit fetched the address before the click; the measurement's lost clicks were this order
   (`measurement.md`, cause 4). A refresh or a push that comes while the frame's fetch runs is
   held, and when the frame's fetch ends it is dropped, never rendered, since both tasks' panels
   share the id `#task` (`board/templates/fragment.html`). The fetch ends by its load
   (`turbo:frame-load`) or by an error (a network error fires no load: Turbo's
   `turbo:fetch-request-error` on the frame), and either end drops the held renders and takes the
   "Loading ..." sign away; after an error the card stays as it was and the page owes a change
   (decision 6 of the task). A click that cancelled or dropped one leaves the
   page owing a change, so the stream's open for the new address (task 4) says `since=`, and the
   server sends what the page missed, drawn for the new address. (Question 2 of the plan talk.) A tab that is hidden closes its stream; shown
   again, it shows "Loading ..." over the board and opens its stream as one that may have missed a
   change. The bundle is built again with `tools/board-kit`. Browser tests: a click shows
   "Loading ..." before the panel, a push 100 ms before a click opens the clicked task with its
   address, and seven tabs of which six are hidden let a click in the seventh open its panel.
   Serves criteria 2, 6 and 7. Files: `tools/board-kit/controllers/stream.js`,
   `tools/board-kit/refresh.js`, `tools/board-kit/controllers/panel.js` or a new controller,
   `skills/lem/assets/board.css`, `skills/lem/assets/vendor/board-app.js`, and
   `tests/browser/`.
6. **The measurement after.** The builder runs task 1's kit on the branch and writes the numbers
   beside the ones before. When the old page is still slower than a fresh one, it finds the cause
   and fixes it. A browser test pushes 500 changes into an open page and then clicks a card, and the
   panel shows the clicked task. Serves criterion 1.
   The kit measures every limit of the criteria, before (task 1, where the case can run on the
   base) and after, and the builder's report gives them as one table, each case with its
   numbers and its limit: the click to the panel's paint in a fresh page, with the live read
   older than 5 s, and after 500 pushes (criterion 1, 250 ms); the click to "Loading ..." on the
   card (criterion 2, 100 ms); the click in the seventh tab with six hidden (criterion 7, 250 ms);
   the click with a joined computer that does not answer, a peer address whose port takes the
   connection and never answers (criterion 8, 250 ms); a commit on a task's branch to the card on
   the screen (criterion 3, 5 s); and a commit of `.lem/settings.toml` on the base to the board
   on the screen (criterion 5, 5 s). Each time is the median of five tries, with the slowest
   beside it. A case that misses its limit is a defect of this task: the builder finds its cause
   and fixes it before the report. The suite asserts no time (`AGENTS.md`, "Checks"); the kit
   and its numbers are the evidence. (Question 9 of the plan talk.)
   Serves criteria 1, 2, 3, 5, 7 and 8 (their times).
7. **The documents the change makes false.** `docs/board.md` says how the board updates (the watch
   and the pushes, the "Loading ..." sign, a hidden tab); `skills/lem/SKILL.md`, "The board", says
   that the server "draws it from the state folder at each request", which becomes false; the
   docstring of `board/app.py` says "every page reads the files at its request". Serves no
   criterion.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`). One reviewer sat; no stand-in.
  Another family than the defender.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

Seven turns over nine questions (the bound is 38). The turns are in the task directory,
`talk-turns.md`.

The list, as the reviewer gave it, and how each question ended:

1. **The first "sent" of a stream, and a change between the render and the open** (task 4).
   Design choice. Repaired in `52eebb5e`: the open names the page's address, the server draws
   that address at the open as the first "sent", today's `rendered`/`since` rule covers the gap,
   and the page opens its stream again at each change of its address and of its preferences.
   It held: after a frame visit the panel's token is B while the cards may still show A (the old
   stream's push for B can land after the frame's load closes it), so the new stream starts at B
   for every part. No refutation. The two positions: the kept decision (server-drawn part
   pushes, `directions.md`, criterion 3) with its mechanisms, against the reversed decision. The
   decision of step 5 is in `## Decisions`.
2. **Which render may change the panel and its address** (task 5). Design choice. Repaired in
   `30f19546`: the address decides; a click cancels a refresh visit that runs, a render held
   during the frame's fetch is dropped at its load, and the page owes a change. It held: a
   frame fetch that errors fires no `turbo:frame-load`, so the sign and the held renders stay. No
   refutation. The decision of step 5 is in `## Decisions`.
3. **What stays on the click path** (task 2). Design choice. Repaired in `270fb286`: a task
   frame draws the panel alone, with one `git.tip` and `head_of`/`filed_of` for that task when
   its tip is not the kept one. It held: `head_of` and `filed_of` read the tip again, so a kept
   entry can hold B under key A, and a branch that goes back to A reuses B. The refutation
   (today's `gather.py`, `seen_of`, reads the tip twice too; the offer reads `head.sha` from one
   read) did not close it: the kept entry can keep the disagreement. The decision of step 5 is in
   `## Decisions`.
4. **Which inputs define a change of the settings** (decision on the settings). Settled, repaired
   in `c4dbaec9`: every branch tip from the tick's `git for-each-ref`, `.git/HEAD`,
   `.git/refs/remotes/origin/HEAD`, and the stamps of the files the settings' load reads; the
   reviewer's hold on `machine.toml` was refuted, as the load's own list holds it
   (`settings/reading.py`, `read`; `settings/places.py`, `path_of`). Settled by the two, not
   checked by the review.
5. **What a change of a pushed part is, and which card field shows the commit** (task 4). Design
   choice, and the card field open. Repaired in `27df0ef6`: parts do not nest, a column's body
   goes only when the set or order of its cards changed, and the version tokens are parts of
   their own. It held: the desktop count in `.col-head` (`tasks.html`) is outside every part. No
   refutation. Which field of a card shows its branch's newest commit (criterion 3; `TaskCard`
   has none) is what a person sees, open in the talk. The decisions of step 5 are in
   `## Decisions`.
6. **How a joined computer's change reaches a relayed board** (task 3). Settled, repaired in
   `0a43604e`: a peer row carries its answer's time, and the browser's clock shows the sign;
   on this Mac's board the switcher's peer rows are a push part. Its hold (a peer that comes
   back stays old on a relayed board) was refuted: the case needs three computers, and this
   machine's table holds one peer (`lem serve peers`, 2026-11-29). Settled by the two, not
   checked by the review.
7. **What the panel uses when the click's tip read finds none** (decision on the panel's tip).
   Design choice. First refuted (today's fallback, `merge_state.py`, `proposal_refusal`; Lem
   deletes a local branch only for an ended task, `model/landing/clean.py`); it held, as
   `commit_at` gives None on any error. Repaired in `c7d883fa`: no Merge offer without a tip this
   click read. It held: the refusal's reason reaches only the Merge confirmation
   (`panel/merge_said.py`, `why_not`), not the overview a click opens. The decision of step 5 is
   in `## Decisions`.
8. **What makes the watch publish when only an act's result changes** (the watch decision).
   Settled, repaired in `73d1155b`: each tick reads `board/pages/live.py`, `revision`. Settled
   by the two, not checked by the review.
9. **Where the report records each limit's time** (tasks 1 and 6). Settled, repaired in
   `94d16780`: the kit measures every limit of the criteria, before and after, in one table.
   Settled by the two, not checked by the review.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The stream's open names its address, and the page opens its stream again on a change of its
  address or its preferences (question 1): on "Pushes are Turbo Stream replaces by element id,
  drawn on the server", cited by `directions.md` and criterion 3; "holds, layer over" it.
- A click cancels a running refresh visit, and a render held during the frame's fetch is dropped
  (question 2): on the same decision and on `controllers/stream.js`, `onRender`; "holds, layer
  over" it.
- The version tokens as parts of their own (question 5): on the same decision; "holds, layer
  over" it.
- The kept `head` and `filed` by tip (question 3): on "The panel's tip is read at the request",
  cited by criterion 4; "holds, layer over" it.
- No Merge offer without a tip this click read (question 7): on the same decision; "holds, layer
  over" it.
- A peer row's sign from the browser's clock (question 6): on task 3's "a request shows each
  peer's last answer", cited by criterion 8 and `controllers/clock.js`; "closed", a layer over it
  that stays.

Two decisions were named by more than one question: the server-drawn part pushes (questions 1,
2 and 5) and the panel's tip read at the request (questions 3 and 7).

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by task: task 2, the click path (3), the inputs of the settings (4) and
no Merge without a tip read (7); task 3, the peer row's clock sign and the switcher as a push part
(6); task 4, the stream's address, its opens again and what a change of a part is (1, 5); task 5,
the address decides which render lands (2); task 6, every limit measured (9); the decisions on the
watch (8), the settings (4) and the panel's tip (7).

## Decisions

- **One watch for each workspace in the server's life, by a short tick** [the lead]. The tick
  reads the file stamps that `board/watched.py` reads today and one `git for-each-ref`, every
  second, and the agterm sessions and the merge bases every two seconds: an unmeasured estimate
  inside the 5 s of criteria 3 and 5. Today each open stream reads the stamps every 0.5 s
  (`board/stream.py`, `TICK_SECONDS`), so one shared tick reads less than two open tabs do now.
  No file-watch library: the agterm sessions and the joined computers have no file to watch, so a
  tick is needed in any case. Each tick also reads the server's own results of the owner's acts and
  of the duties, `board/pages/live.py`, `revision` (the merge notes, the duties' problems, what
  runs, what the server said), as `board/pages/stamps.py`, `acts_of`, gives them to each stream
  today: a merge that answers "The base moved" after the last file write changes only that, and
  the board changes with it (`tests/unit/board/pages/test_stream.py`,
  `test_merge_refusal_refreshes_after_the_last_file_write`, keeps holding). It is memory, read
  under its lock, with no file and no `git`. (Question 8 of the plan talk.)
- **Pushes are Turbo Stream replaces by element `id`, drawn on the server** [the lead]. The
  owner's direction names Hotwire's server events (`directions.md`). Most parts already carry an
  `id` (`board/templates/tasks.html`, `sidebar.html`). Jinja takes 1 to 2 ms and the views 2 to
  4 ms (`measurement.md`), so a draw for each open tab at each change costs little.
- **The panel's tip is read at the request, the other tasks' tips come from the kept board**
  [the lead]. Criterion 4 asks for the tip of the click. The landing checks the tip again when it
  merges (`model/landing/merge.py`, `changed_tip`), so an old tip on another card can show a wrong
  offer but cannot merge a moved branch. When the click's read of an open task's tip finds none
  (no local branch, or `git rev-parse` failed: `adapters/git_cli_shell.py`, `commit_at`, gives
  None on any error), the panel offers no Merge and says on its overview, where the Merge would be
  (`board/views/panel/acts.py`, `head_acts`, as well as the confirmation's
  `panel/merge_said.py`, `why_not`), that the branch's tip did not read (decision 7 of the task), in
  place of today's fall back to the proposal's tip (`board/views/merge_state.py`,
  `proposal_refusal`, `tip = seen.head.sha if seen.head else proposed.tip`): a Merge is offered
  only for a tip this click read. `proposal_refusal` serves the board alone (`offers.py`,
  `panel/merge_said.py`). (Question 7 of the plan talk.)
- **The settings are read again when one of their inputs changes, not on each request** [the
  lead]. The keys the board shows stay the base branch's (`settings/base.py`); criterion 5 gives
  5 s. The inputs are every fact `settings/base.py` (`bases`, `team_text`, `committed`,
  `followed`) and the settings' load read: the tip of every branch under `refs/heads`, from the
  same `git for-each-ref` the tick runs (so a change of any candidate base, of the base a
  committed file names, or of the one it follows counts, whichever branch it is), the files
  `.git/HEAD` and `.git/refs/remotes/origin/HEAD`, and the stamps of the settings files the load
  reads (the team's `.lem/settings.toml`, `.lem/settings.local.toml`, and the developer's file in
  Lem's home folder). A builder's commit then reads the settings again too: two `git show` calls,
  about 15 ms (7.7 ms a call, `measurement.md`), off any request. (Question 4 of the plan talk.)
- **No HTTP/2** [the lead]. A hidden tab closes its stream (criterion 7), which removes the block
  of six connections on HTTP/1.1. The server keeps `http="h11"` (`board/server.py`).
- **The measurement kit stays in the task directory, and the suite asserts no time** [the lead].
  `AGENTS.md`, "Checks", forbids a timing assertion on a step under one second. The browser tests
  assert what shows and in which order; the times are the kit's, in the report.
- **The pushes of parts stay, with the three holes the talk found closed** [the gate, decision
  6 of the task; plan talk questions 1, 2 and 5]. Approved criterion 3 asks for "only the changed
  card or panel" and "no other part of the page loads again", which a pushed `refresh` of the
  whole page breaks. The holes: the open names the oldest version token the page shows (task 4);
  the hold and the sign end when the panel's fetch ends by any path (task 5); the desktop column
  head is a part (task 4).
- **A click reads its task's branch from one tip, and nothing of it is kept** [the gate, decision
  7 of the task; plan talk questions 3 and 7]. The git reads of one click on a live branch took a
  median of 59.7 ms, at most 75.0 ms, over 7 runs (`perf/board-card-opens-at-once` against
  `main`, this Mac, 2026-11-29), under criterion 1's 250 ms. With no tip read, no Merge, and the
  reason on the panel's overview; no fall back to the proposed tip ("No silent fallbacks",
  `~/.agents/AGENTS.md`).
- **A card shows its branch's newest commit as a chip** [the dialectic, decision 8 of the task;
  plan talk question 5]. The commit's first 7 characters and its age on the card's face, its
  message in the chip's hover, so it shows on a phone too. The personas split (the developer
  for the chip, the newcomer for the message in the stage line); the dialectic found no break.
  Not green at the pull request, as a pick of the dialectic.

## What it will not verify

- Safari, the owner's browser, unless Playwright's WebKit starts in this venv (`measurement.md`).
- Whether agterm tells a board page in a companion that is not on the screen that it is hidden.
  Criterion 7 rests on the page's `visibilitychange`; the owner's look after the merge checks it.
- The tailnet door, which may give the browser HTTP/2: the measurement tested loopback only.
