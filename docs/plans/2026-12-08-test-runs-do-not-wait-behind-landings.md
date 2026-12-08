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
4. When several landings wait and the load is under its limit, each starts no sooner than 60
   seconds after the last landing started, the board shows each one that waits as "waits for its
   turn to start", and test runs start with no gap: with `load.start = 40`, three landings that
   wait at a load of 4 start one after the other, 60 seconds or more apart; a landing that comes
   10 minutes after the last start waits for no gap.
5. After an update with tasks open, a Lem of the release before reads the queue and the log that
   this release writes on the computer (Lem's own files, none in the repository) with no error,
   because every field the old release reads is still there in both: a log line of a test run
   still has `at`, `act`, `place`, `held`, `places`, `kind`, `task`, `repo` and `pid`, and a file
   of the queue still has `task`, `repo`, `since`, `wanted` and `test`.
6. The pull request says why the picture-gallery browser test
   (`browser.test_pictures.test_a_picture_whose_gallery_is_read_does_not_open_over_the_tab_shown_after_it`)
   failed by its 15-second limit on a busy computer; if this change removes the cause, the test
   passes on a busy computer, and if the cause lies outside this change, the test stays unchanged
   (not skipped, and no longer limit) and one backlog item names the cause, the area it belongs to
   and the two failed landing runs.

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
   the release before with it (AGENTS.md, the two-release rule). A test reads a queue file and a
   `places.log` line of today's form with the new code, and finds each old key in what the new
   code writes. Serves 1, 2
   and 5. Files: `src/lem/model/landing/checks_line.py`, `src/lem/app/landing/checks_place.py`,
   `src/lem/app/landing/checks_gate.py`, `src/lem/model/landing/checks_said.py` and
   `src/lem/app/landing/checks_tellers.py` (the wait's words), `src/lem/settings/machine.py`
   (docstrings and the key's description), and their tests under `tests/unit/landing/` and
   `tests/journeys/landing/`.
2. **The lent place.** `checks_serial.holding`, which `lem serial` and the browser level of Lem's
   own test entry both take, lends the place of the run above it while it waits for the lock: the
   place counts as free, and another run may take one. The run waits for the lock and a place
   together, and holds neither while it waits: it takes the two at one moment, under the hold of
   `load.lock`, when the lock is free and a place is free, before any run in the line, with no
   look at the load (it passed the load gate at its start). A lent place goes back to its holder however
   the wait ends (a stop, a kill), as the place's own lock does. `places.log` gets a line for a
   lend and for a return, with the keys of today and the act's new name beside them. While it
   waits, its wait says "waits for the browser tests" (the journal for a landing, standard error
   for a test run), as a new key of `checks_said.Wait`. A test reads a place folder of today's
   form, with no lent file. Serves 3 and
   5. Files: `src/lem/app/landing/checks_serial.py`, `src/lem/app/landing/checks_place.py`,
   `src/lem/app/landing/checks_gate.py`, and their tests. Runs after task 1, on its commits.
3. **The spacing of landings.** A landing that is first in the line, with a place free and the
   load under the start number, still waits while another landing took its place less than 60
   seconds ago; its wait says so, with a new key of `checks_said.Wait` beside the old ones and no
   new value of a `Literal` the release before reads, and with the seconds left to the end of the
   gap. Test runs are not spaced. Serves 4. Files:
   `src/lem/model/landing/checks_line.py`, `src/lem/app/landing/checks_gate.py`, the wait's words,
   and their tests. Runs after task 2.
4. **The browser case.** Read the two failed runs (the logs `r3-1-793c70547e67.log` of task
   secret-scan-in-the-pre-push-hook and `r2-1-b051be9cddb7.log` of task criterion-case-number-once,
   in Lem's state folder of each task), find which step of the case's 15,000 ms wait runs out on a
   loaded Mac and why, and fix the cause (a wait for the wrong signal, a step that a loaded Mac
   makes slower than the wait, a race). A longer timeout alone is no fix of a cause. When the cause
   is outside this repository, file it as a backlog item that names the cause and its area and
   copies the error text of the two runs, and leave the case unchanged (not skipped, and no longer
   limit). The fix is checked under a load like that of the two runs. Serves 6. Files:
   `tests/browser/test_pictures.py` and what the cause names. Independent of tasks 1 to 3.
5. **The documents.** The texts that say one count and "a landing first": `docs/settings.md`
   (`load.slots`, `load.start`), `docs/flow.md` (the paragraph on places), the form part of the
   ruling "Landings run in parallel, and a counted place decides …" in `docs/rulings/rulings.md`
   (its form is the session's; the bold rule stays word for word), `skills/lem/stages/land.md`,
   `skills/lem/stages/init.md` and `skills/lem/harness/claude-code/task-session.md` where they
   name the count, and the module docstrings tasks 1 to 3 did not reach. Runs last.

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
