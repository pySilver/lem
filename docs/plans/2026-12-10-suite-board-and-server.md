# The board's door, routes and duties have their tests

careful: yes, because each new test of this plan can be one that cannot fail, which is the topic "A pull request says green when it should not: ... the bar went lower"; the rows guard the owner's ruling "A newer install replaces the server at once" (X091 with X093) and the ruling held by `tests/unit/board/duties/test_wakes.py::test_after_a_merge_an_open_task_with_no_conflict_waits_as_it_is` (C200), which is the topic "A change bends a ruling of the owner".

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 12 (C186 to C201 without C194 and C195, with the input X086, and X091 with its input X093, and X094) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: a request to the board with the Host `evil.example` gets 403 before any page, and that test goes red when the door skips the Host.
   - test: `.venv/bin/python -I -B tests --level unit "tests/unit/board/service/test_read_contract.py::test_routes_only_read_and_each_page_opens_on_each_state[pages-resumed]" "tests/unit/board/duties/test_server_contract.py::test_duties[X086-runtimeerror]" "tests/unit/board/duties/test_server_contract.py::test_duties[X086-oserror]"` in `tests/unit/board/service/test_read_contract.py`, `tests/unit/board/service/given.py`, `tests/unit/board/duties/test_server_contract.py`, `tests/unit/board/duties/world.py`
   - no test: the other rows are tests of rules that hold today, so no test of theirs can fail on the base; each builder broke each row once in a throwaway edit and saw its case fail, and the report names each row's test and its red run: `tests/unit/board/service/test_read_contract.py` (C186 to C191), `tests/unit/board/service/test_waits_and_stream.py` (C192, C193), `tests/unit/board/duties/test_server_contract.py` (C196 with X086, C197 to C200) with the kept tests of `tests/unit/board/duties/test_wakes.py` (C200), the kept tests of `tests/unit/landing/test_two_counts.py` and `tests/unit/landing/test_places.py` (C201), and `tests/unit/board/test_server_start.py` (X091 with X093, X094)

## How each row proves itself

Each new row ends with one red run, as the part `suite-questions-and-sessions` did it. A red run
is a temporary edit of the source line that holds the row's rule (a condition made false, a call
removed, a check skipped), one run of the one case that holds the row, by its node id
(`FILE::TEST`, and a table test's row by its id, `FILE::TEST[ROW]`), and `git -C WORKTREE checkout
-- FILE` after it. No such edit is committed. The builder's report gives, for each row, the source
line it broke, the node id, pytest's `FAILED` line for that node and its `E` line. A run of a whole
file is no proof: the same edit can turn another case red. A row held by a kept test names that
test and gets a red run all the same.

## Where the rows go

The rows are the merged list's part 2, "12 Board and server", without C194 and C195, which go to
the browser part as BR2 and BR7; the input X086 of C196; and the singles X091 with its input X093,
and X094, of part 3. Each row's behavior, failure and level are in the list; the designs' rows it
names (`F BRD-04`, `O B01`, `S B02`, `A B01`) are in `fable-report.md`, `opus-report.md`,
`sol-report.md` and `astra-report.md` beside it. A row whose "One test" column names a key (`door`,
`routes`, `duties`) is one row of that table test; a row with `-` is a test of its own.

A Codex session wrote a candidate for this part outside Lem, commit `5fb0e51a3` (the local tag
`archive/portable-lem` keeps it on this Mac), with `tests/unit/board/service/test_read_contract.py`
and `tests/unit/board/duties/test_server_contract.py`. It is a source to read (`git show
5fb0e51a3:PATH`), not a commit to take: it was written on another base, its X094 case expects
variables of another terminal, and four of its rows hold only a part of their rule (below). A
builder takes from it what holds on this branch, and checks each case with its own red run. An old
case of the same rule may be read at commit `2b0b24b0c`, the commit before the old suite went.

| Task | Rows | Criterion |
| --- | --- | --- |
| 1 | C186, C187, C188, C189, C190, C191 | 1 |
| 2 | C192, C193 | 1 |
| 3 | C196 with X086, C197, C198, C199, C200 | 1 |
| 4 | C201, X091 with X093, X094 | 1 |

## How it holds the load

The approval counts about 159 new test functions for the whole feature, and a landing's six fast
levels may take 1 to 2 minutes more (the list's unmeasured estimate); the full run of the feature's
last criterion measures the time. This part adds about 15 of them (unmeasured estimate: three
table tests and about twelve tests of their own), all at the unit level, on a state folder in the
test's own temporary folder, with the fakes of `tests/fakes/`. No case listens on a port, opens a
real session or calls the forge or the Inbox. No case waits on a sleep of its own: a stream's ping
is read from the response the stream builds, or from a run whose interval the test sets.

## Tasks

1. **The door, the routes and the task's files.** The table tests `door` and `routes`, and a test
   of its own for C191, in `tests/unit/board/service/test_read_contract.py` (new), on
   `tests/unit/board/service/given.py` (`Board`, `MAC`, `MAIN`, `OWNER`) and its conftest:
   - C186: the door (`src/lem/board/shield.py`, the door's listener) passes his GET with his one
     login and refuses a Funnel request, no login, two logins and another login, each with 403.
   - C187: a missing, a repeated and a foreign Host get 403 before any page, on the board's own
     app: `given.made(tmp_path, None).app`, the app of `src/lem/board/app.py:made` with the
     middleware of `shield.shields`. The foreign Host `evil.example`, the criterion's example, goes
     through `Board.main()` with that `Host` header; the missing and the repeated Host, which the
     test client cannot send, go as one ASGI call each of that same app with the headers of the
     scope as the case writes them. Each refused request gets 403 with the Shield's line
     (`shield.host_refusal`), and the same request with the board's own Host gets the page, 200,
     as the control row. Two red runs: the Host check skipped (`host_refusal` answers None), and
     the Shield left out of `shields`; each turns the `evil.example` row red.
   - C188: a session act (`POST .../tasks/SLUG/session`, `src/lem/board/acts/routes.py`) from a
     foreign `Origin` or from a client that is not local gets 403, the act's function is not called,
     and the task's record reads the same after it; the local page's act passes, as the control row.
   - C189: each route of the board app answers GET and HEAD only, but for the named POST list, and
     no template of `board/pages/render.ENV` holds a `<form`. The named list is a constant of the
     test, each path with the methods it may answer (on this branch `/api/busy` answers GET, HEAD
     and POST, `src/lem/addons/peers/busy_route.py:ROUTE`). The case fails when a route that is not
     in the list answers a method other than GET and HEAD, or a route in the list answers a method
     its entry does not name; it does not require a route of the list to exist. So the case holds
     the rule on both sides of the feature's sync, where commit `1cdc1ce84` of `main` removes
     `/api/busy`, and its entry is then one line the report names as no longer needed. The red
     run: a PUT added to a route of the board that is not in the list.
   - C190: each page and tab answers 200 for each task status (`records.task.Status`), the page
     names its task, and a set of GETs leaves the workspace's files and the board's home as they
     were (each path, its bytes and its modification time). The states include a `shaping`
     record with an empty journal, the form that `src/lem/app/tasks/goes_on.py:as_request`
     publishes for the resume of a task the release stop dropped, and `as_breaker` publishes for a
     task that goes on from a breaker (`carry_activity.eligible` copies no state entry); every other record gets a
     state entry (`tests/fakes/records.py:noted`), as `lem task open` writes one. The Timeline
     tab of that resumed record raises `ValueError` today (`views/timeline/blocks.py:blocks_of`
     pairs an empty list with one end), so the task fixes it in a commit of its own (decision 3);
     the red run takes the fix out.
   - C191: a file request with `..`, with an absolute path that names a file outside the task, or
     with a link that leads out of the task gives "not found", and a plain name below the task gives
     the file (`src/lem/board/taskfile_read.py:read`, through the route of `board/taskfiles.py`).
     `taskfile_read.py` is not changed (decision 2). Each input has its file outside the task
     there, so a read that escapes gets 200. The red runs: for `..`, the check of a leading `.` in
     `read` (`any(part.startswith(".") for part in parts)`) and the containment check of `inside`
     (`if root not in found.parents: return None`) taken out together, since `read` refuses `..`
     before `inside` runs (the gate's pick on question 3 of the talk); for the link, the
     containment check alone; for
     the absolute path, which two lines guard, that check taken out and the path joined whole in
     `read` (`root.joinpath(path)` in the place of the empty parts dropped), in one run. The
     report claims the row's failure, "no file outside the task's folder is read by any of the
     three spellings", and says that `/note.html` reads the task's own `note.html` today, which
     reaches no file outside the task.
   Serves criterion 1. Files: `tests/unit/board/service/test_read_contract.py` (new),
   `src/lem/board/views/timeline/blocks.py` (the fix of decision 3), and helpers in
   `tests/unit/board/service/given.py` when a case needs one.
2. **The waits and the stream.** Two tests of their own in
   `tests/unit/board/service/test_waits_and_stream.py` (new):
   - C192: each wait for him shows once on the waits view, with its links: two tasks that wait,
     each wait one row, and each link of a row is the whole address of its task and its tab, read
     as equal, not as a prefix. The candidate checks a prefix only (`startswith`), which a link to
     another tab of the same task passes; the red run is a link to the wrong tab. A row's links
     include its thread in the Inbox: one of the two waits has a message of its row in the
     server's Inbox record with a thread (`src/lem/board/views/waits/rows.py:wait`, `inbox=` from
     `ways.inbox_link`), and its row shows that thread's address once, read as equal; the other
     wait has none, and its row shows no Inbox link. The red runs: the Inbox link taken out of
     `templates/waits.html:wait_row` (`{% if wait.inbox %}`), and `inbox_link` answered with
     another task's thread.
   - C193: the stream (`src/lem/board/stream.py`) sends a `refresh` when the version changes, sends
     the changed part (a Turbo Stream `replace`) to a stream whose open names its tab's address
     (`at=`), and sends a ping on a quiet stream. The candidate checks only that a ping is set up;
     this case reads a ping the stream sent, from a run of the response with an interval the test
     sets, with no wait of its own over one second and no assertion on how long it took. The
     refresh and the part are read from the generators `refreshed` and `pushing` themselves, with
     a stand-in look whose stamp changes and `stream.TICK_SECONDS` set small. The ping is read
     from a run of the `EventSourceResponse` of `stream.endpoint` with `stream.PING_SECONDS` set
     to a small number above 0 (0 turns the ping off in `sse_starlette`). Each read of a stream
     runs under a bound of its own (`anyio.fail_after`, 10 seconds), since `refreshed` and
     `pushing` loop for ever: an event that never comes ends the case red by that bound, never
     hung. The bound is a stop, not an assertion of time. The red runs: the `yield` of the
     change in `refreshed`, the `yield` of the part in `pushing`, and `ping_message_factory`
     taken out of `endpoint` (the ping then has no `ping` event).
   Serves criterion 1. Files: the new test file, and helpers beside it.
3. **The server's duties.** The table test `duties`, and tests of their own, in
   `tests/unit/board/duties/test_server_contract.py` (new), on `tests/unit/board/duties/world.py`
   and `tests/unit/sessions/world.py:here_of`:
   - C196: one failed duty does not stop the next one of the same tick
     (`src/lem/board/duties/runner.py:ticked`), and the failure is kept as the duty's problem. Row
     X086: one workspace's fault in the Inbox look leaves the next workspace's look
     (`src/lem/addons/inbox/schedule.py:cycle`), and each workspace's report names its own result.
     Its source row, ASK-17 of `fable-report.md`, names "also an error that nobody expects", and
     the case has two rows: an `OSError` and a `RuntimeError` from the first workspace's
     `workspace.tick`. Today `problem_of` catches only `Fault`, `Refusal` and `OSError`, so the
     `RuntimeError` ends the cycle and the second workspace gets no look, at every interval while
     it lasts. Task 3 fixes it in a commit of its own (decision 4, and decision 5 for what the fix
     adds): `problem_of` turns any `Exception` of one workspace's look into that workspace's
     problem line. The case replaces the owner's words step (`schedule.heard_of`, which runs
     `words.steps` and its Inbox status command) with a stand-in, so no Inbox command runs. The
     red runs: `problem_of`'s catch put back to the three kinds (the `RuntimeError` row), and the
     catch taken out (the `OSError` row).
   - C197: the server cleans no task with a hold, a ticket, a feature or a part of one, and no task
     whose landing is not settled (`src/lem/board/duties/clean.py:tick`), one row for each, and one
     control row that it cleans; and it cleans one task at a time.
   - C198: a pull request merged on GitHub is booked once over two looks of the forge
     (`src/lem/board/duties/forge.py:tick`, `forge_book.py`), with `tests/fakes/forge.py:LocalForge`.
   - C199: one merge for each task and one cleanup for each workspace at a time
     (`src/lem/board/duties/memory.py:Kept`, `start_merge`, `start_clean`): a second merge of the
     same task is refused while the first runs, and a merge of another task starts; a cleanup of
     any task is refused while one cleanup runs in the workspace, and starts once it ended.
   - C200, both parts of the rule. "A wake goes once for each head" is held by two kept tests of
     `tests/unit/board/duties/test_wakes.py`: `test_a_conflict_wakes_the_session_once_for_each_head`
     (one wake over two ticks of the same head) and
     `test_a_new_proposal_after_a_conflict_is_woken_again_and_another_head_never` (a new proposal
     after the wake is woken again, so the first wake does not hold back the later ones). "After a
     merge, an open task with no conflict gets no wake" is the ruling that
     `test_after_a_merge_an_open_task_with_no_conflict_waits_as_it_is` guards
     (`docs/rulings/history.md`); that test shows the code no merge, so a new case in
     `test_server_contract.py` does: one task `landed` by a merge and one task `open` whose pull
     request is `MERGEABLE`, in one tick of `src/lem/board/duties/conflict.py:tick`: the open task
     gets no wake, and the landed task gets its end wake as
     `test_a_merge_wakes_the_tasks_session_once_while_its_worktree_stays` sets it up, which shows
     that the tick saw the merge. The three kept tests do not change. The row's "head" is the head
     of a proposal: only `src/lem/model/landing/propose.py` makes a new proposal with its tip and
     its moment, and `conflicted` keys the wake on the proposal's moment; the report says so (the
     gate's pick on question 6 of the talk). The red runs, in
     `conflict.py:conflicted`: the check `wakes.since(...)` taken out (the first test), that check
     read from no moment in the place of `proposed.at` (the second), and `forge.conflicts`
     answered True (the new case and the guard).
   Serves criterion 1. Files: the new test file, `src/lem/addons/inbox/schedule.py` (the fix of
   X086), and helpers in `tests/unit/board/duties/world.py` when a case needs one.
4. **The load line and the server's start.** The kept tests of C201, and tests of their own:
   - C201: held by kept tests, with no new case. The row's three parts and their tests: a full
     slot waits,
     `tests/unit/landing/test_two_counts.py::test_a_test_run_behind_a_queued_landing_with_both_test_places_held_waits_behind_no_run`
     and `tests/unit/landing/test_places.py::test_three_runs_with_two_places_start_two_and_the_third_when_one_ends`
     (the gate's pick on question 2 of the talk: each fills a count of the run's own kind, which
     the place check `room.held >= room.places` of `checks_line.py:look` reads);
     "a landing goes first", which commit `a12b4f431` replaced on `main` with a count of places for
     each kind and no kind first (`src/lem/model/landing/checks_line.py:ours`, its docstring: "a
     test run is never behind a landing, nor a landing behind a test run"), so the rule in force is
     held by `test_two_counts.py::test_the_order_puts_no_kind_first_and_each_kind_looks_at_its_own_first`;
     a dead holder frees its place,
     `tests/unit/landing/test_places.py::test_a_killed_holder_frees_its_place_at_once_and_its_test_runs_on`.
     Each gets its red run on the source line that holds its part (`checks_line.py:look`, `ours`,
     `src/lem/app/landing/checks_place.py`), and the report says that the row's words "a landing
     goes first" are the rule before `a12b4f431`. A new case would repeat a check these make,
     which the review flags (AGENTS.md, "Checks").
   - X091 with X093, in `tests/unit/board/test_server_start.py` (new). This guards the ruling "A
     newer install replaces Lem's server at once" (2026-11-27), so the ruling's own case is a row:
     - X091, a table of `src/lem/board/install.py:replaces`: another package at a higher release
       replaces the server (the ruling), at the same or a lower release keeps it; the same package
       with changed code (another `stamp` or `commit`) or other settings replaces it, and with
       the same code and settings keeps it. The red runs: `release.newer` answered False (the
       higher row goes red), and the same-package comparison answered False.
     - X093, `src/lem/board/handover.py:Handover.look` over real folders: a Homebrew layout in the
       test's temporary folder, `PREFIX/Cellar/lem/OLD/...` with its package folder and its
       manifest, and `PREFIX/opt/lem` a link to that keg. The case moves `opt/lem` to a new keg
       while the old keg stays, the update that `src/lem/board/replaced.py:moved` reads, and looks
       three times: one successor starts, and the reason is the one `replaced.replaced` gave. Then
       it moves `opt/lem` to a third keg, and one more successor starts. `replaced.replaced` and
       `replaced.successor` run as they are; only `handover.launched` is a stand-in that records
       its call and returns a child that ended, so no process starts. The red runs: `moved`
       answered None (no successor starts), and the check `why in self.handed` taken out (a
       second successor for the same reason).
   - X094, in the same file: the server's start drops the variables of the session that started it
     (`src/lem/board/opening.py:detached`, its pattern `SESSION`): an environment with
     `AGTERM_SESSION_ID`, `AGT_SESSION_ID`, `AGT_SOCKET`, `LEM_TASK`, `LEM_PLUGIN_ROOT`, `CLAUDE_PLUGIN_ROOT` and
     `PATH` loses each of the six names and keeps `PATH` and every other name with its value (the
     gate's pick on question 9 of the talk: `detached` removes only the names of `SESSION`, and the
     test's environment holds more than the seven it sets). The candidate's case expects variables
     of another terminal, which this
     branch does not have. The case runs the start itself, `src/lem/board/server.py:run`, on an
     environment it sets (`monkeypatch.setenv`), with `listening.sockets` a stand-in that gives
     one socket bound to port 0 of 127.0.0.1 with no listen, `served` a stand-in that returns at
     once, and `bind` a stand-in that keeps the app; it reads the environment the app keeps
     (`app.state.environ`, `serving.SHARED`). The red runs: the call `opening.detached(os.environ)`
     taken out of `run`, and `LEM_TASK` taken out of the pattern `SESSION`.
   Serves criterion 1. Files: `tests/unit/board/test_server_start.py` (new).

## Decisions

1. **The part builds on the feature branch as it is, and takes in a sync that comes first.** The
   feature branch lacks 11 commits of `main` (from `ec8142bb2` to `201139d78`), two of which change
   code these rows read: `ec8142bb2` the queue and wake duties, `201139d78` the load line. The
   sync of the feature (`lem task sync`) is the feature's own step. Before a builder starts, the
   lead fetches origin; when origin's feature branch holds `main` by then, the lead rebases this
   part's branch onto it first, so that the rows read the code that lands. Otherwise the rows read
   the branch as it is, and the report names each case that reads code `main` changed, for the
   feature's sync to run against. Read with `git diff test/suite-board-and-server origin/main` on
   the rows' files (2026-12-10): `addons/inbox/schedule.py` (X086: `cycle` takes `mac=` and no
   longer takes the owner's words first), `views/waits/rows.py` (C192: a row links the thread
   also when the Inbox received an ask of the task), `duties/runner.py` (C196: `missed` leaves
   `DUTIES`), `duties/wakes.py` (C200: `aimed` takes `problem=`), `views/timeline/tracks.py` and
   `worked.py` (C190's Timeline, not `blocks.py`), `model/landing/checks_line.py` (C201's kept
   tests come with the sync as `main` has them), and `/api/busy`, which `1cdc1ce84` removes
   (C189's case does not require a route of its list to exist). `duties/conflict.py`,
   `duties/memory.py` but a comment, `shield.py`, `stream.py`, `install.py`, `handover.py`,
   `replaced.py`, `opening.py`, `server.py` and `taskfile_read.py` are the same on both. Rests on
   `stages/feature.md`, "The sync", and the lead's rule to change no other branch.
2. **C191 needs no change of `taskfile_read.py`.** The candidate refuses a path that starts with
   `/` (`taskfile_read.py:43` of `5fb0e51a3`). Today `read` drops the empty parts, so `/note.html`
   reads the task's own `note.html`, and an absolute spelling of a file outside the task reads a
   path below the task, which is not there. The row's failure is "another task's file or his file
   reaches the phone", and no input of an absolute path reaches either. The case uses the absolute
   path of a file outside the task; its red run is the one of task 1, C191, which takes out both
   lines that guard it. Rests on decision 4: no input reaches the row's failure.
3. **The Timeline of a record with no state entry draws no block.** A real record has such a
   journal: the resume of a task the release stop dropped publishes its new request as
   `Record(release=..., task=task)` with an empty journal (`app/tasks/goes_on.py:as_request`),
   and its Timeline tab raises `ValueError` in `views/timeline/blocks.py:blocks_of`. That is the
   failure of row C190, "a page that fails on one state", on a real input. So task 1 takes the
   candidate's two lines (`if not noted: return []`, `blocks.py:37` of `5fb0e51a3`) in a commit
   `fix(board): ...` of its own, and the C190 case holds it. Rests on decision 4.
4. **A row whose failure a real input reaches today gets its fix in a commit of its own.** The
   shape says "no change of Lem's behavior", but the criterion asks for a test that fails when the
   row's rule breaks, and a case that leaves out a real input on which the rule breaks today says
   green over a broken rule, which is the careful topic "the bar went lower". So a row whose
   failure (the merged list's "Failure it prevents") a real input reaches today gets the fix in a
   `fix` commit of its own, in the task of that row, and its case holds it; the report names each
   such fix; the part's pull request, and the feature's last pull request and its squashed
   commit, name each fix on a line of its own, with the file and what was wrong (the experts' pick
   on question 1 of the talk, decision 9 of the record, which both experts and the developer
   persona tied to that line). A row whose words name more than its failure, where no input reaches the failure,
   gets no change (decision 2). Rests on the approved criterion and the careful topic of the
   shape.
5. **One workspace's Inbox look turns any error into its problem line.** The fix of X086 in
   `src/lem/addons/inbox/schedule.py:problem_of`: it catches `Exception`, as the duties' runner
   does for each duty (`src/lem/board/duties/seams.py:attempt`), logs its traceback as `attempt`
   does, and words the line as `seams.said_of` does, the error's kind and words, never empty (the
   gate's pick on question 10 of the talk: `str(error)` of an error with no message is an empty
   line, which `src/lem/board/pages/joined.py:with_addons` drops, and today `turns.kept_up` shows
   that error and logs its traceback). It reports that line as
   that workspace's problem, where the board shows it. The traceback stays where it is today:
   after every workspace is looked at and reported, `cycle` raises the first error that is not a
   `Fault`, a `Refusal` or an `OSError`, and `src/lem/board/turns.py:kept_up` logs it at error
   level once in `TRACE_EVERY`, as it does today (decision 16 of the record, after task 3).
   `problem_of` still logs the traceback at debug level, which the server's log does not show:
   ruff's BLE001 takes a catch of any `Exception` only beside a re-raise or a log with its
   traceback, and the gates take no suppression (the repair's choice). The failure it prevents: one workspace's
   error that is not a `Fault`, a `Refusal` or an `OSError` ends the cycle, and every workspace
   after it gets no Inbox look, so the owner's answers in their threads are not taken. The input:
   such an error from one workspace's `workspace.tick`, a defect of Lem's code on one record of
   one repository. Realistic here: ASK-17 names it, and the duties already catch it for the same
   reason; how often it comes is not measured. Without it: while one workspace fails so, no other
   workspace's Inbox is looked at, at every interval. What it sits on: the catch list of
   `problem_of`, existing code that no ruling or criterion fixes; the fix changes that list and
   adds no layer over it, and reaches that one function.

## What it does not verify

- C194 and C195, a card that moves with no reload and a stream that drops and comes back: the
  browser part (`suite-board-in-the-browser`) holds them as BR2 and BR7.
- A real listener, a real tailnet and a real Funnel: the door's cases build the requests; the
  journeys of `tests/journeys/test_server.py` start a real server each night.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.2-sol` at `high` (its status line: "GPT 6.2 Sol
high"), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, one reviewer, no stand-in; the
defender, Claude Opus 5.5 at `high` (its status line: "Opus 5.5 high"). Two families. Seven turns,
eleven questions, all in the reviewer's first list; none raised after it. The turns are in the task
directory's `talk-turns.md`.

The list, as the reviewer numbered it, and how each ended:

1. **C190 and decision 3: a resumed task's empty journal.** Repaired (`b0474fb03`, a root repair:
   decision 3 reversed, decision 4 added). Held twice, so it closes as a design choice. The plan:
   the fix of `blocks_of` is inside the criterion, since a C190 case without the resumed record
   does not prove its criterion (`docs/rulings/rulings.md`, "The review, the pull request and the
   merge": "a weaker test ... one that does not prove its criterion" is a must-fix, 2026-12-08,
   2026-12-10). The reviewer: the shape says the part asks for no change of behavior, and that
   ruling does not say which task repairs a defect of the product; the choice is this part's fix
   or a separate fix before C190 is claimed. Step 5 of `stages/plan.md` takes it.
2. **C201: which load rule the part covers.** Repaired (`56e4fe355`: kept tests, no new case).
   Held: `test_two_counts.py:141` never fills a count of its own kind; `:158` does. No second
   repair, so it closes as a design choice; step 5 takes it.
3. **C191 and decision 2: the red runs.** Repaired (`6725a4031`). Held: `read` refuses `..` by its
   check of a leading `.` before `inside` runs, so the red run of `..` stays green; and decision 2
   keeps `/note.html` as a known exception to the row's words. A design choice; step 5 takes it.
4. **X091 with X093: a real update.** Repaired (`f4842d824`). Closed; settled by the two, not
   checked by the review.
5. **C187: the Shield's wire.** Repaired (`c39d8287a`). Closed; settled by the two, not checked by
   the review.
6. **C200: both parts of the wake rule.** Repaired (`e00ab9c80`); held; refuted with
   `conflict.py:103` (the wake is keyed on `proposed.at`); held again: the kept test at
   `test_wakes.py:177` proves once per proposal, and the row says once per head. A design choice:
   C200 follows the code's rule of one wake for each proposal, or keeps the head as the unit. Step
   5 takes it.
7. **C189 and decision 1: the route test across the sync.** Repaired (`0e8b29b07`). Held: after
   the sync the table still allows POST at `/api/busy`, so a write route put back there passes. A
   design choice; step 5 takes it.
8. **C193: a red run that hangs.** Repaired (`0bb7b4a32`). Closed, a layer over task 2's C193
   case: the bound of 10 seconds ends a case whose event never comes. Settled by the two, not
   checked by the review.
9. **X094: the server's start.** Repaired (`49bf24370`). Held: `monkeypatch.setenv` leaves `HOME`,
   `LEM_SERVE` and the rest of the environment, so "keeps only `PATH`" is false as written. A
   design choice; step 5 takes it.
10. **X086: which Inbox fault.** Repaired (`f294847b9`, decision 5, at the cause). Held: a
    `RuntimeError` with no message gives an empty line, which `pages/joined.py:with_addons` drops,
    and the catch loses the traceback that `turns.kept_up` logs today; `seams.attempt` records the
    error's type and logs its traceback. A design choice; step 5 takes it.
11. **C192: the Inbox thread's link.** Repaired (`29e610fc6`). Closed; settled by the two, not
    checked by the review.

Mechanisms a repair added: decision 5, the catch of any `Exception` in
`addons/inbox/schedule.py:problem_of`, which sits on that function's catch list (existing code, no
ruling or criterion); the reviewer's word: at the cause, and held for its line and its log
(question 10). The bound of 10 seconds of C193's stream reads, which sits on task 2's C193 case;
the reviewer's word: a layer over that case, which stayed (question 8). No addition was refused as
unpriced.

What changed in the plan, by task: task 1, C187 on the board's own app (5), C189's table that
does not require a route to exist (7), C190 with the resumed record and the Timeline's fix (1),
C191's red runs for each input (3); task 2, C192's Inbox link (11), C193's reads under a bound
(8); task 3, X086's two faults and the fix of `problem_of` (10), C200's kept test of a new
proposal and a new case after a merge (6); task 4, C201 on kept tests with no new file (2), X091's
row of the ruling and X093 over a real moved keg (4), X094 through `server.run` (9). Decisions:
1 names main's changes row by row (7), 2 rests on decision 4 (3), 3 reversed (1), 4 and 5 new
(1, 10).

The ladder's picks on the seven design choices, each in `lem decisions list suite-board-and-server`
by its number and written into the plan above:

- Question 1, decision 9: A, this part fixes the two defects in commits of their own and names
  each fix, by the experts (Fable and Astra, two families) after the gate held it, the personas
  split (developer A, teammate B) and the dialectic found one break for the Timeline fix.
- Question 2, decision 4: the kept tests at `test_two_counts.py:158` and `test_places.py:207`, by
  the gate (checkable).
- Question 3, decision 8: the `..` red run takes out `read`'s check of a leading `.` and `inside`'s
  containment check together; decision 2 kept for `/note.html`, by the gate (checkable, and cheap).
- Question 6, decision 7: the code's rule of one wake for each proposal, by the gate (checkable).
- Question 7, decision 6: a listed route need not exist, by the gate (cheap).
- Question 9, decision 5: the six session names go and every other name stays, by the gate
  (checkable).
- Question 10, decision 10: the line in the form of `seams.said_of` and the traceback logged, by
  the gate (checkable).
