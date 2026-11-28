# A test run fails only on what it writes itself

careful: yes, because it changes when a test run fails ("A pull request says green when it should not: a check failed ... or the bar went lower"): task 2 removes the before-and-after listing of the checkout's state, and a run that wrote there must still fail.

## Acceptance criteria

Size: full, because the guard moves from a listing after the run to the writers themselves, and the landing's record of a red run changes too.

1. A test run fails only on what its own cases write into the checkout's Lem state, not on what another task does there meanwhile.
   1. The landing of task A starts `.venv/bin/python -I -B tests --level full` in its worktree at 01:42.
   2. At 02:04 task B, in its own session, takes a landing step and leaves `tasks/B/step.lock` in the main checkout's `.lem/state`; task C opens, with its folder, `task.json` and `sessions.jsonl`.
   3. The run ends with every case passed, and it exits 0.
2. A case that writes into the checkout's Lem state through Lem still fails the run, and its failure names the path it reached. A case whose own code writes a file into that folder by a path it builds itself is not caught; the pull request says so.
   1. A case opens a task through the store, a command of Lem or the session hook, with the checkout's `.lem/state` as its place.
   2. The write does not happen: the case fails with "a test reached PATH, outside its own folder ROOT".
   3. The run exits 1, and its lines show that case as FAIL.
3. A landing check that is red although every case passed keeps the reason in its record, so that a repair builder sees why it is red.
   1. A command of the checks prints `total: 120 collected, 120 passed, 0 failed` on standard output, then `FAIL the run left a lock behind` on standard error, and exits 1.
   2. The check's record gives its last line as `FAIL the run left a lock behind`, not the line of the totals, and the pull request's list of checks and the board show that line.

## Tasks

1. **Every writer of a state folder holds the test root.** Sweep `src/lem` for each write into a repository's `.lem/state` that does not pass `lem.kernel.folders.inside_test_root` (through `lem.store.guard` or directly): the session hook's append to `tasks/SLUG/sessions.jsonl` in `src/lem/hooks/session.py` is one, on the standard library only, so it reads `LEM_TEST_ROOT` itself and writes nothing outside that root. Close each one found, and write the sweep's list (each writer and how it is fenced) in the report. Serves criterion 2. Files: `src/lem/hooks/session.py` and what the sweep finds; tests in `tests/unit/core/test_guard.py` and the hook's unit tests.
2. **The entry drops the listing.** Remove the before-and-after listing of the checkout's state from `tests/__main__.py` and `tests/levels.py` (`real_state`, `listing`, `changed`). Replace `test_a_run_that_changes_the_checkouts_own_state_fails_and_names_what_changed` in `tests/unit/core/test_runner.py` with two cases of the entry in a scratch checkout: a second process adds `tasks/b/step.lock`, a folder `tasks/c` with `task.json` and `sessions.jsonl` to the checkout's state while a case of the run waits for it, and the run exits 0; a case that opens a task with the checkout as its place, through Lem, fails, and the run exits 1 with that case's FAIL line naming the path. Serves criteria 1 and 2. Files: `tests/__main__.py`, `tests/levels.py`, `tests/unit/core/test_runner.py`.
3. **The red reason reaches the check record.** Find what `last` of a command's `Outcome` (`src/lem/app/landing/checks_run.py`) holds when a command writes its totals on standard output and a last line on standard error, then exits 1, and make it that last line. The output is one file for both streams (`lem.kernel.procs`), so the line may already be there: then the test pins it, and the report says so. Read what a repair builder is given of a red run (`checks_repair.py`, `checks_red_run.py`) and check that it gets the line and the output file's path. Then show that the pull request's list of checks (`src/lem/app/landing/pr_checks.py`) and the board's line of a failed check (`src/lem/board/views/activity/tell_checks.py`) give that same line, in a test each. Serves criterion 3. Files: `src/lem/app/landing/checks_run.py` and the tests of the three, others only if the read shows a gap.

## Decisions

- **The fence at each writer replaces the listing after the run** (by the lead). The listing compares the checkout's live state before and after a run of an hour, and that state is shared with every live task of the checkout, so it cannot tell a case's write from a live task's write: no form of it is correct, and a narrower list still fails on a task opened during the run. The fence, `LEM_TEST_ROOT`, faults inside the case that writes, with the path, before the write happens; the store, Lem's home writer and the commands already hold it (commit `268b5816`). What it gives up: a case whose own test code writes a raw file into the checkout's state, by a path it builds itself, is no longer caught. No case does that but the one test of the listing, which task 2 replaces. Undo: put the listing back (`git revert` of task 2's commit). The pull request says the gap through the decision `a case whose own code writes a raw file into the checkout's state is not caught`, which the lead logs, so criterion 2's last sentence needs no code.
- Criterion 3 is about any command of the checks, not only the test entry: the listing's FAIL line goes away with task 2, and the entry keeps other red lines after its cases (`the test process exited before pytest returned`).

## What it will not verify

- The full run under real load with live tasks: criterion 1's test makes the second process's acts at a known moment inside the run, which is the case the full run met on 2026-11-28.
