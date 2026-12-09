# Test runs do not wait behind landings

careful: yes, because the change moves how a landing's checks take their place and the browser
lock, and a defect there can leave a level unrun while the run reads green ("A pull request says
green when it should not: a check failed").

## Acceptance criteria

Size: full, because the machine's gate changes for landings and for test runs, and a lent place and a spacing of the landings' starts are new.

1. A builder's short test run does not wait for the landings (the checks of a task before its
   pull request) while the load is under its limit: with `load.slots = 2` and a load limit of 40
   (`load.start = 40`), two landings run at a load of 12, and `lem fence -- pytest
   tests/unit/test_x.py` starts at once.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_two_counts.py::test_a_test_run_starts_at_once_while_two_landings_hold_both_their_places` in `tests/unit/landing/test_two_counts.py`
2. Test runs get their own places, as many as `load.slots`, apart from the landings' places, so up
   to four heavy runs go on one computer with the default of 2; a third test run waits with one
   line that says what it waits for, how to change the count for this computer only, and that it
   starts by itself:
   1. `load.slots` is 2 in this computer's own settings (`~/.config/lem/machine.toml`, never the
      repository's), and two landings run.
   2. Two builders run `lem fence` at the same time; both start.
   3. A third builder runs `lem fence`; it waits.
   4. Its line says that it waits for one of the 2 test runs to end, that `lem settings set
      load.slots N --machine` changes the count on this computer only, and that it starts by
      itself.
   5. When one of the two test runs ends, the third one starts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_places.py::test_two_test_runs_start_while_two_landings_run_and_a_third_says_why_it_waits` in `tests/unit/landing/test_places.py`
3. When a landing waits for the tests that run one at a time on a computer (Lem's browser tests,
   a project's `checks.serial`), it gives its place to the next landing in the queue; when those
   tests are free for it, it takes the next free place before any queued landing, and it holds the
   one-at-a-time tests only while it runs them:
   1. `load.slots` is 2. Landings A and B run.
   2. A runs its browser tests.
   3. B reaches its browser tests and waits for A; B's place is free while it waits.
   4. Landing C, which waited in the queue, takes that place and starts.
   5. A's browser tests end, and A and C still run, so no place is free: B waits on, and holds
      neither a place nor the browser.
   6. A ends; B takes the free place and the browser before any landing in the queue, and its
      browser tests run.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_lent_place.py::test_a_landing_that_waits_for_the_browser_lends_its_place_and_takes_one_back_first` in `tests/unit/landing/test_lent_place.py`
4. When several landings wait and the load is under its limit, each starts no sooner than 60
   seconds after the last landing started, the board shows each one that waits as "waits for its
   turn to start", and test runs start with no gap: with `load.start = 40`, three landings that
   wait at a load of 4 start one after the other, 60 seconds or more apart; a landing that comes
   10 minutes after the last start waits for no gap.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_spacing.py::test_three_landings_that_wait_at_a_load_of_4_start_a_minute_apart` in `tests/unit/landing/test_spacing.py`
5. After an update with tasks open, a Lem of the release before reads the queue and the log that
   this release writes on the computer (Lem's own files, none in the repository) with no error,
   because every field the old release reads is still there in both: a log line of a test run
   still has `at`, `act`, `place`, `held`, `places`, `kind`, `task`, `repo` and `pid`, and a file
   of the queue still has `task`, `repo`, `since`, `wanted` and `test`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_two_counts.py::test_each_take_and_free_of_either_kind_reads_in_the_release_before_with_each_key tests/unit/landing/test_two_counts.py::test_a_queue_file_of_either_kind_reads_in_the_release_before_with_each_key` in `tests/unit/landing/test_two_counts.py`
6. The pull request says why the picture-gallery browser test
   (`browser.test_pictures.test_a_picture_whose_gallery_is_read_does_not_open_over_the_tab_shown_after_it`)
   failed by its 15-second limit on a busy computer; if this change removes the cause, the test
   passes on a busy computer, and if the cause lies outside this change, the test stays unchanged
   (not skipped, and no longer limit) and one backlog item names the cause, the area it belongs to
   and the two failed landing runs.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_pictures.py::test_cmd_k_as_soon_as_the_files_tab_shows_opens_the_search_on_a_busy_computer` in `tests/browser/test_pictures.py`

## How it works

The look of one run at the gate, after this change:

```mermaid
flowchart TD
  A["A run comes to the gate"] --> B{"A landing or a test run?"}
  B -->|"a test run"| C{"First of the test runs in the line?"}
  B -->|"a landing"| D{"First of the landings in the line?"}
  C -->|"yes"| E{"A test run's place free and the load under the start number?"}
  D -->|"yes"| F{"A landing's place free, the load under the start number, and no landing started in the last 60 s?"}
  E -->|"yes"| G["It takes its place and runs"]
  F -->|"yes"| G
  G --> H{"It waits for the serial lock?"}
  H -->|"yes"| I["Its place is lent: it holds neither the lock nor a place while it waits"]
  I --> J["The lock and a place are free: it takes both at once, before the line, and runs on"]
  H -->|"no"| K["It runs to its end and frees its place"]
  J --> K
```

## Tasks

1. **Two counts.** A test run (`lem fence`, `lem serial`, `kind` `test` in `places.log`) takes a
   place of the test runs, and a landing's checks, a sync's checks and the polish pass's check take
   a place of the landings; each count is `load.slots`, and a test run is never behind a landing
   in the line: each kind looks at the first of its own kind. The test runs' places live in a
   folder the release before does not read as places (it globs `places/*.lock`, so
   `places/test/N.lock` is out of its sight), and a test run's wait says which count it waits for.
   The order key "a landing first" goes, since it orders nothing between two counts; the value
   `"landing"` of `Behind` in `checks_said.py` stays readable, since the journal holds waits of
   the release before with it (AGENTS.md, the two-release rule). The position a run tells
   (`checks_wanted.Seen.position`, which `checks_said.fenced` and the journal's `CheckWait`
   carry) counts only the runs of its own kind, by the same filter as the look: a test run behind
   one queued landing, with both test places held, says "no run waits before this one", and a
   test proves it (question 8 of the talk). A test reads a queue file and a `places.log` line of
   today's form with the new code. The test of the form decodes each line and file the new code
   writes (a take and a free of a test run's place, of a landing's place, a lend and a return of
   task 2, the queue file of each kind) with a copy of the types of 0.4.27
   (`checks_place.Logged`, `checks_line.Entry`) kept in the test, and checks each key that
   criterion 5 names, in the JSON with its value. The queue file writes `wanted` and `test`
   always, also when they are false (its one type encodes its defaults, where every other record
   leaves them out: `records/base.py`, `Frozen` with `omit_defaults`); 0.4.27 reads an explicit
   false as a missing one (question 4; decision 13 of the ladder, by the gate on the two-release
   rule of AGENTS.md). Serves 1, 2
   and 5. Files: `src/lem/model/landing/checks_line.py`, `src/lem/app/landing/checks_place.py`,
   `src/lem/app/landing/checks_gate.py`, `src/lem/model/landing/checks_said.py` and
   `src/lem/app/landing/checks_tellers.py` (the wait's words), `src/lem/settings/machine.py`
   (docstrings and the key's description), and their tests under `tests/unit/landing/` and
   `tests/journeys/landing/`.
2. **The lent place.** The lend is made in `checks_serial.holding`, the one wait for the serial
   lock that `lem serial` and the browser level of Lem's own test entry (`tests/__main__.py`,
   `Run.held`) both take. The process that waits there is not the process that holds the place:
   a landing's serial command is a `lem serial` of its own (`checks_run.serial_of`), and the
   browser level waits in the test entry, a child of the landing's command; the place is held by
   the landing's `lem` process (`checks_place.Held`).
   - **Who may lend** (question 2). A wait lends only when nothing else of its run goes on while
     it waits: when its own process holds the place (a `lem serial` that passed the gate itself),
     or when the place's holder is a landing, whose commands run one after another
     (`checks_run.every`, then `checks_run.serials`) and whose test entry runs its levels one
     after another (`Run.level`). The landing's checks mark that in the environment of their
     commands with one variable, `LEM_LANDING`, which holds the task and the run (`SLUG RUN`);
     `lem fence` takes it out of its command's environment. A sync's checks and the polish
     pass's check set none, and lend nothing. A `lem serial` under a `lem fence` (`lem fence --
     sh -c 'lem serial -- pytest tests/browser & pytest tests/unit; wait'`) lends nothing, as
     today. Under a landing, a `lem serial` lends only when its own parent process holds the
     place: a landing starts each command of `checks.serial` with no shell
     (`checks_run.serial_of`, `checks_output.ended`), so a `lem serial` that a shell line of
     `checks.commands` starts beside other tests lends nothing. Lem's test entry lends on the
     marker, since its levels run one after another. The one under-count left is a project's
     whole-suite command that starts Lem's test entry beside other tests: accepted (decision 14
     of the ladder, with fable's narrower form).
   - **The lend** (question 1). The waiting process finds the place it lends: its own, or that of
     its nearest ancestor that holds one (the holders `checks_place.inside` reads, with their
     numbers). Under the hold of `load.lock` it makes the file `lent/N.lock` in the folder of
     that place's count, holds it with `flock` for its wait, and writes into it its process id,
     the place N, the process id of the place's holder and the path of the serial lock it waits
     for. A lend counts only while that holder still holds place N (`holders` reads the holder's
     id from the place's file): after a hard kill of the landing's process, its place's file goes
     free, the lend counts for nothing, and the run that takes the file is counted (question 1,
     decision 14). The release before globs
     `places/*.lock` only, so it sees no lend and counts the place as held: it waits longer and
     never passes its count.
   - **The count** (question 1). `room` counts a place as held when its file is held and no live
     lend names it. A take takes the first free file of `1 … places + live lends`: a number is a
     file's name, and the count is the rule. So landing C takes the file `places/3.lock` while
     B's landing still holds `places/2.lock` and B's wait lends it.
   - **The return reserves its place** (question 3, decision 14). Of the lends that name one
     serial lock, only the oldest (by the moment its lend began) reserves: at each look of
     another run, under the hold of `load.lock`, that lend counts as held while its serial lock
     is free (the look tries that lock as `holders` tries a place), so a place that frees while
     B's lock is free goes to B: D reads "2 of 2 are held" and waits. The other lends on that
     lock reserve nothing, so no two lends wait for each other. B's wait looks every `LOOK`
     seconds under the same hold: when the serial lock is free and the places held by the others
     (B's own not counted) are fewer than `places`, it takes the serial lock with a try and ends
     its lend at that one moment, with no look at the load (it passed the load gate at its
     start). In criterion 3, step 6, A ends while C runs: the others hold 1 of 2, and B goes on.
   - **A wait that ends another way** (question 1). The lend's `flock` goes with its process, so a
     stop or a kill of the wait ends the lend, and the holder's place counts as held again, also
     while C holds the file it took: the machine counts 3 held of 2 until a run ends, and no run
     starts meanwhile. The count may go over for that time, never under, and no level goes
     unrun.
   - **The log** (question 4). A lend is a line of `places.log` with `act` "free" and the new key
     `lend` "lend"; a return is a line with `act` "take" and `lend` "return". The type of 0.4.27
     reads each `act` as what it does to the count, and passes over the new key (`Frozen` forbids
     no unknown field). Task 1's test of the form decodes both lines with that type.
   - **What the owner sees** (question 6). A landing's wait for the lock is a `CheckWait` of the
     run that `LEM_LANDING` names, which the waiting process writes into the task's journal
     (`checks_waits.noted`, with the state folder of the worktree as `lem serial` reads it
     today): the release before's `reason` "load" and the new key `serial` "wait". The return
     writes one with `serial` "end". `checks_waits.latest` and the board's `telling.waiting` read
     the newest of them: a `serial` "wait" says "waits for the browser tests"
     (`telling.checks_wait`, and `checks_waits.shown` for `--status`), and a `serial` "end" says
     no wait, so the card does not keep the wait until the run ends. No new span name: `SpanName`
     is a `Literal` that the release before reads (`records/work.py`). A test reads a journal with
     the wait and then the end, and the card's line after each. A test run's wait says it on
     standard error, as today.
   A test reads a place folder of today's form, with no `lent` folder. Serves 3 and 5. Files:
   `src/lem/app/landing/checks_serial.py`, `checks_place.py`, `checks_gate.py`,
   `checks_waits.py`, `checks_ready.py` (the variable, at `gated`), `fence_run.py`,
   `src/lem/records/journal/landing.py` (`CheckWait`), `src/lem/board/views/telling.py`,
   `src/lem/board/views/activity/tell_landing.py` (`waits_for`: the Activity view and the task's
   timeline read every `CheckWait` through `journal_told.landing_told`; it says "for the browser
   tests" for `serial` "wait" and tells the end as the end of that wait; question 6, decision 12
   of the ladder),
   `tests/__main__.py`, and their tests. Runs after task 1, on its commits.
3. **The spacing of landings.** A landing's start writes the moment of its start into the file
   `load.last` of Lem's home, under the hold of `load.lock`, as seconds of the epoch with their
   fraction (the gauges' clock, never the whole seconds of `places.log`'s `at`), and its task,
   also when the machine counts no places (`load.slots = 0` with `load.start = 40`). This is the
   record `checks_line.LastStart` that d4f50fe1f (#141) removed with the spacing (question 5). A
   landing that is first in the line, with a place free and the load under the start number,
   waits while that moment is less than 60 seconds ago, and looks again when the gap ends
   (`min(LOOK, seconds left)`); with no start number and no places the gate stays off, as
   today. Its wait, and the wait of each landing behind it while the first waits for the gap
   alone, says "waits for its turn to start" with the seconds left; a landing behind a first that
   waits for a place or the load says that it waits behind it, as today (question 7). The
   journal writes it as a `CheckWait` with the release before's own `reason` "after" and `after`
   the task that started last, which the release before reads and the board already draws
   (`telling.checks_wait`); the words become "waits for its turn to start" with the seconds left,
   which go in a new key beside (question 6). Test runs are not spaced. Serves 4. Files:
   `src/lem/model/landing/checks_line.py`, `src/lem/app/landing/checks_gate.py`,
   `checks_waits.py`, `telling.py`, `activity/tell_landing.py` (`waits_for` says "for its turn to
   start" with the seconds left, in place of "a minute after ... started"; question 6, decision 12
   of the ladder), the wait's words, and their tests. The 60 seconds are measured on the wall
   clock, the gauges' `time.time`, as the removed spacing measured them (question 5, decision 11
   of the ladder). Runs after task 2.
4. **The browser case.** Read the two failed runs (the logs `r3-1-793c70547e67.log` of task
   secret-scan-in-the-pre-push-hook and `r2-1-b051be9cddb7.log` of task criterion-case-number-once,
   in Lem's state folder of each task), find which step of the case's 15,000 ms wait runs out on a
   loaded Mac and why, and fix the cause (a wait for the wrong signal, a step that a loaded Mac
   makes slower than the wait, a race). A longer timeout alone is no fix of a cause. The boundary
   of criterion 6 (question 9): a cause in this repository (the board's code under
   `tools/board-kit/`, the case itself) is fixed in this change, so this change removes it and the
   case passes; only a cause outside this repository (Chromium, Playwright, macOS) lies outside
   this change. Then file it as a backlog item that names the cause and its area and copies the
   error text of the two runs, and leave the case unchanged (not skipped, and no longer limit).
   The reviewer's read of the two logs, a lead to check first and not a finding: the Files tab
   passed its check and the search stayed closed after one `Control+k`, and
   `tools/board-kit/controllers/pictures.js` stops a key with Control while `opening` is set. The fix is checked under a load like that of the two runs. Serves 6. Files:
   `tests/browser/test_pictures.py` and what the cause names. Independent of tasks 1 to 3.
5. **The documents.** The texts that say one count and "a landing first": `docs/settings.md`
   (`load.slots`, `load.start`), `docs/flow.md` (the paragraph on places), the form part of the
   ruling "Landings run in parallel, and a counted place decides …" in `docs/rulings/rulings.md`
   (its form is the session's; the bold rule stays word for word), `skills/lem/stages/land.md`,
   `skills/lem/stages/init.md` and `skills/lem/harness/claude-code/task-session.md` where they
   name the count, and the module docstrings tasks 1 to 3 did not reach. Runs last.
6. **The places case under load.** `tests/unit/landing/test_places.py::test_three_runs_with_two_places_start_two_and_the_third_when_one_ends`
   reads `time.monotonic` and failed on a loaded Mac (criterion-test-output-on-the-branch-kept,
   `r3-1-5febd59bce77.log`, during the trial of 2 places). It holds its rule with no tight wall-clock
   bound: a fake clock, or the events of the runs, with a bound of 600 s, ten times the 60 s that
   ran out, only to end a case whose event never comes, so that the check of the criteria sees the
   base red and does not wait without end. A member of the class of criterion 6, added
   after the plan talk by the lead (decision 25), from the maintaining session's note. Files:
   `tests/unit/landing/test_places.py`. Runs after task 3, beside task 5.

## Decisions of the plan

- **No new key of `[load]`.** The test runs' count is `load.slots` too: two counts of the same
  number. The owner's one number keeps its meaning per kind, and nobody learns a new key. The
  cost: a machine where test runs need another number has none to set; a key can come when one is
  measured.
- **The load gate stays for both kinds**, as the ruling's bold part says ("with the load as a
  second condition"). A test run can still wait for the load while landings drive it high; the
  spacing of task 3 is what keeps the load down, and `places.log` measures it.
- **60 seconds between two landings' starts** is a guess, from the one-minute load average that
  the gate reads (`os.getloadavg()[0]`), not a measurement. Against a landing of 17 minutes
  (median 1,035 s, places.log, the ask) it is about 6% of one run.
- **A returning run goes first and skips the load look, and takes the lock and its place at one
  moment**: it passed the load gate at its start, and it holds no lock while it waits, so the
  browser is never held while nothing runs on it (criterion 3, the developer's read).
- **The lent place is Lem's serial lock only.** Lem knows no project's locks; a project whose
  tests take a lock of their own gets no lend, as today.

## What it will not verify

- The x10 of the owner's ask: a task's whole time depends on the tasks that run, so the change is
  measured after its release, from `places.log`, by the same script
  (`.claude/reviews/2026-12-08/speed/analyze.py`), not by this task's tests.
- The load a real burst of landings gives with the spacing: the tests check the 60 seconds with a
  clock of their own, not a load of 164.

## Plan talk

Who argued the plan:

- The reviewer: codex, `gpt-6.2-sol`, effort high (its pane's status line: "GPT 6.2 Sol high"),
  the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. Another family than the defender.
- The defender: claude, Opus 5.5, effort high (its pane's status line: "Opus 5.5 high").

The talk took 7 turns, under its bound of 38 (4 × 9 + 2). The turns are in the task directory's
`talk-turns.md`.

The reviewer's list, and how each question ended:

1. **Who owns the place while the serial child waits or exits?** (task 2; `checks_place.Held`,
   `checks_serial.holding`, `checks_run.serial_of`, `tests/__main__.py` `Run.held`). Repaired in
   d289eb40f (the lent file, the count, the end by `flock`); the reviewer: holds, a layer over the
   lend in `checks_serial.holding`, since a SIGKILL of B's landing process leaves its child's lend,
   which hides the live place of the landing D that takes B's file, so a landing E starts: three
   landings on two places. The defender's refutation (`checks_place.py`'s docstring accepts a kill
   that leaves a child with the place free) held: that failure is the orphan's own work, and this
   one also hides D's. **A design choice**: decision 14, which no level of the ladder settled (the gate held it; the
   personas leaned to the reverse; the dialectic confirmed two breaks of the reverse; the experts
   split, fable for the kept lend and astra for neither), so the plan's lend stands with the
   guards of task 2, and the pull request is not green for it.
2. **When is the whole run idle?** (task 2, who may lend). Repaired in d289eb40f (`LEM_LANDING`,
   lend only under a landing or by the holder itself); the reviewer: holds, at the cause, since a
   project's whole-suite command in `checks.commands` runs in a shell and may start a serial child
   beside a unit-test child, both with the marker. The defender's refutation (serial tests go in
   `checks.serial`, `docs/settings.md`) held: the docs allow a whole-suite command. It names the
   decision of question 1. **A design choice**: decision 14, which no level of the ladder settled (the gate held it; the
   personas leaned to the reverse; the dialectic confirmed two breaks of the reverse; the experts
   split, fable for the kept lend and astra for neither), so the plan's lend stands with the
   guards of task 2, and the pull request is not green for it.
3. **What gives B the next free place?** (task 2, the return). Repaired in d289eb40f (a lend whose
   lock is free reserves its place); the reviewer: holds, a layer over the return's priority, since
   the return counts B's own place and so needs one place more than criterion 3, step 6 gives, and
   several lends on one lock reserve against each other, so none returns. The defender had no
   refutation. **A design choice**: decision 14, which no level of the ladder settled (the gate held it; the
   personas leaned to the reverse; the dialectic confirmed two breaks of the reverse; the experts
   split, fable for the kept lend and astra for neither), so the plan's lend stands with the
   guards of task 2, and the pull request is not green for it.
4. **What bytes does the previous release read?** (tasks 1 and 2; `checks_place.Logged`,
   `checks_line.Entry`). Repaired in d289eb40f (the key `lend` beside today's `act`; the test
   decodes with 0.4.27's types); the reviewer: holds, at the cause, since criterion 5 says the
   queue file has `wanted` and `test` and a landing's row leaves both out. The defender's
   refutation (0.4.27 itself leaves them out, `Frozen` with `omit_defaults`) held. **A design
   choice**: decision 13, by the gate (cheap, and the two-release rule of AGENTS.md: its test
   "finds each old key in one the new code writes"), chose the reverse: the queue file writes
   `wanted` and `test` always (task 1).
5. **What records the last landing start?** (task 3). Repaired in d289eb40f (`load.last` with the
   fraction, also with no places); the reviewer: holds, a layer over the start gap, since
   `time.time` can step forward and let B start before 60 seconds pass. The defender's refutation
   (the removed spacing used the same clock, d4f50fe1f) held. **A design choice**: decision 11,
   by the gate (cheap: a step of the clock lets one landing start as every landing starts today),
   kept the wall clock (task 3).
6. **What tells the board that a serial wait starts and ends?** (tasks 2 and 3; `CheckWait`,
   `telling.py`). Repaired in d289eb40f (`serial` "wait" and "end"; the gap as `reason` "after");
   the reviewer: holds, a layer over the journal wait, since the Activity view and the timeline
   (`activity/journal_told.landing_told`, `tell_landing.check_wait`) read the serial wait and its
   end as a wait for the load and keep the old words of the gap. The defender had no refutation.
   **A design choice**: decision 12, by the gate (checkable: criterion 4 and
   `tell_landing.waits_for`), kept the journal's keys and added the Activity reader to tasks 2
   and 3.
7. **What does the third landing show during the start gap?** (task 3). Settled: closed, at the
   cause, by the repair in d289eb40f (each landing behind a first that waits for the gap alone says
   "waits for its turn to start"); settled by the two, not checked by the review.
8. **Does the test run's position use its own line?** (task 1; `checks_wanted.Seen.position`).
   Settled: closed, at the cause, by the repair in d289eb40f (the position counts the run's own
   kind); settled by the two, not checked by the review.
9. **Which cause sends the browser case to the backlog?** (task 4, criterion 6). Settled: closed,
   at the cause, by the repair in d289eb40f (a cause in this repository is fixed in this change;
   only one outside it is filed); settled by the two, not checked by the review.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The lent file `lent/N.lock` and its count (question 1): on the decision "the lend is made in
  `checks_serial.holding`", which rests on criterion 3 and on the wait in a child process
  (`checks_run.serial_of`, `Run.held`); the reviewer: a layer over that decision, held.
- The variable `LEM_LANDING` (question 2): on the same decision; the reviewer: at the cause, held.
- The reserve of a returning lend (question 3): on the decision "a returning run goes first"
  (Decisions of the plan, criterion 3, step 6); the reviewer: a layer over it, held.
- The key `lend` of `places.log` (question 4): on the two-release rule of AGENTS.md; the
  reviewer: at the cause for the log, held for the queue file.
- The file `load.last` (question 5): on criterion 4; the reviewer: a layer over the start gap,
  held.
- The key `serial` of `CheckWait` (question 6): on criterion 3's line on the board; the reviewer:
  a layer over the journal wait, held.

Raised after the first turn: none. Refused as unpriced: none.

What changed in the plan, by question and by task: task 1, the position by kind (8) and the test
of the form with 0.4.27's types (4); task 2, who may lend (2), the lent file, the count and the
end by `flock` (1), the reserve of a return (3), the log's lines (4), the journal's `serial` wait
and its end (6), and the files it names; task 3, `load.last` with the fraction and with no places
(5), the gap's wait for each landing behind the first (7), the gap as `reason` "after" (6); task 4,
the boundary of criterion 6 and the reviewer's lead in the logs (9).
