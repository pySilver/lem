# A hung test run ends at its time limit and frees its place

careful: yes, because a test run that Lem stops at its limit must count as failed: "A pull request says green when it should not: a check failed" (the read of the request named this topic; the plan keeps it, since task 1 changes the exit of `lem fence` and `lem serial`).

The rule is the owner's answer of 2026-12-10 in the Inbox thread "Check of the 10 PRs Codex
merged": "A test run gets a time limit (for example 30 minutes, as a test level), then it ends and
frees its place". It replaces the part of criterion 3 of
`docs/plans/2026-12-10-queued-task-waits-while-runs-wait.md` that says a run with a live process
holds a queued task "with no time limit".

## Acceptance criteria

Size: full, because the runs of `lem fence` and `lem serial` get a time limit, a new exit and a new line for the agent, and the docs and the rulings change with them.

1. When a test run of an agent runs past 30 minutes, Lem stops it and every process it started, and the next test run on that Mac can start.
   1. Task A runs `lem fence -- uv run pytest tests/slow`, and the run takes test place 1.
   2. A test waits for an answer that never comes, and a worker process it started waits too.
   3. At 30 minutes, Lem stops the test and the worker.
   4. Test place 1 is free, and `places.log` has its free line.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_test_run_limit.py::test_a_run_past_its_limit_stops_with_every_process_and_frees_its_place` in `tests/unit/landing/test_test_run_limit.py`, `tests/unit/landing/machines.py`
2. A test run that Lem stopped at its time limit counts as failed: its agent reads "lem fence: the test ran past its time limit of 30 minutes, so Lem stopped it" on standard error, and the run exits with 124, never with 0.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_test_run_limit.py::test_a_fence_past_its_limit_says_so_and_exits_with_124` in `tests/unit/landing/test_test_run_limit.py`, `tests/unit/landing/machines.py`
3. `lem serial -- COMMAND`, when my agent starts it alone and not inside the landing's checks, has the same 30-minute limit, prints the same line with the name `lem serial`, and exits with 124.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_test_run_limit.py::test_a_serial_past_its_limit_says_so_with_its_name_and_exits_with_124` in `tests/unit/landing/test_test_run_limit.py`, `tests/unit/landing/machines.py`
4. A test run inside the landing's own checks, such as its serial step, does not get the 30-minute limit, so a step of 40 minutes there runs to its end and gives its own exit code.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_test_run_limit.py::test_a_landings_serial_step_runs_past_the_limit_with_no_places tests/unit/landing/test_test_run_limit.py::test_a_fence_inside_a_held_place_runs_past_the_limit` in `tests/unit/landing/test_test_run_limit.py`, `tests/unit/landing/machines.py`
5. A queued task waits behind hung test runs no longer than their limit.
   1. Two test runs of task A hang and hold both test places of the Mac.
   2. A test run of task B waits in the line for a place.
   3. Task C is queued, and the board starts it only when no checks or test runs wait on the Mac.
   4. At 30 minutes, Lem stops the two runs of task A, and their places are free.
   5. The run of task B takes a place and leaves the line, so no run waits, and the board starts task C at its next look.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_test_run_limit.py::test_a_queued_task_waits_behind_hung_runs_no_longer_than_their_limit` in `tests/unit/landing/test_test_run_limit.py`, `tests/unit/landing/machines.py`

## How it works

```mermaid
flowchart TD
  A["A test run of lem fence or lem serial starts"] --> B{"Does it run inside the landing's checks or another Lem run?"}
  B -->|"yes"| C["It runs to its end, with no limit of its own"]
  B -->|"no, an agent started it"| D{"Does it end within 30 minutes?"}
  D -->|"yes"| E["It gives the test's own exit and frees its place"]
  D -->|"no"| F["Lem stops it and every process it started"]
  F --> G["The agent reads the time-limit line, the exit is 124"]
  G --> H["The place is free, and the next run in the line takes it"]
```

## Tasks

1. **The time limit of a test run that an agent starts** (criteria 1 to 5). `checks_group`
   gets a wait with a limit: past it, the run first stops the command and then writes its line on
   standard error (criterion 2's words, with `lem serial` in place of `lem fence` for a serial
   run), so that a write that blocks on a full pipe never keeps the command alive (question 6 of
   the talk). The stop: the command's whole
   group (`procs.stop_group` with `whole_group=True`, as a landing's command stops in
   `checks_output.grouped`: a term, then a kill only for a group still there after the term's
   grace), and gives the exit 124. The term's grace at the limit is longer than the whole stop of a
   `lem serial` or `lem fence` nested in the command (a term, `GRACE`, a kill, `GRACE`), one second
   more: so a nested wrapper, which holds its own command in a session of its own, ends that
   command's group before the outer kill can reach the wrapper (question 1 of the talk). A term
   of the agent that comes while the group's stop runs (at the limit, or after the command ended)
   cuts that stop, since `checks_stop.Stopper` raises at the first term: the stop then runs again,
   whole, before the error goes up, as `rebuild_run.ended` does, so the place is never free with
   the group alive (question 3 of the talk). `fence_run.ran` and
   `checks_serial.ran` pass the limit unless the run is one of Lem's own: a command that Lem
   started itself, or one under it, carries a mark in its environment, which
   `procs.start_group` writes into the environment it passes (that is the one start of every
   command of Lem's own checks: `checks_output.grouped` for a landing's and a sync's commands and
   their serial step, `checks_red_run.exit_of`, `rebuild_run.ended` and `app/tasks/setup.py`). A
   run with the mark, or inside a run that holds a place (`checks_place.inside`, which
   `Gate.passed` reads first and returns on), passes no limit (criterion 4), also on a Mac with
   `load.slots = 0`, where no landing holds a place (question 2 of the talk). Any other run gets
   the limit, on a Mac with `load.slots = 0` too (decision 5). An agent's session is no command
   of `procs.start_group`, so its runs carry no mark. The limit is
   one module constant of 1800 seconds, which the tests' runner sets short as it sets
   `checks_gate.LOOK`. The free of the place stays the one it is (`Gate.freed` in the `finally`).
   Correct the docstrings that the limit makes false: `fence_run.py`, `checks_serial.py`,
   `checks_group.py`, `checks_place.py` ("holds it for the run's whole life"),
   `model/landing/checks_line.py` ("A run holds its place until it ends") and
   `board/duties/queue.py` ("holds the turn with no time limit"). Correct the deny's reason of
   `hooks/load_fence.py`, `denied`, which the agent reads ("then gives the test's own output and
   exit code"): past 30 minutes Lem stops the test and the exit is 124 (question 6 of the talk).
   Tests first, in a new `tests/unit/landing/test_test_run_limit.py`, with the real `lem` processes
   and the runner of `tests/unit/landing/test_places.py` (import its `Machine` and fixtures or
   share them through a small helper module; no copy of the runner): one case for each criterion,
   each with a limit of a few seconds, never under one second, and the `REACH` bound for each event.
   Criterion 1's case fences a shell line that starts a worker which ignores a term, beside a
   `lem serial` whose command is such a worker too, and reads after the limit that no process of
   either is left.
   Criterion 4's case runs on a Mac with `load.slots = 0`: it starts `lem serial -- COMMAND` the
   way a landing's serial step starts it (`checks_output.ended` with the argv of
   `checks_run.serial_of`), with a command that runs past the short limit, and reads the
   command's own exit and no time-limit line; a second case holds a place in the test's own
   process, so that the `lem fence` it starts is inside a holder.
   Criterion 5's case reads `checks_queue.waits` of the line, the read the board's queue duty
   makes, before and after the limit. The case holds the order of its events, and no start speed
   decides it (question 7 of the talk, decision 10 of the gate): the runner takes the limit of each
   run from the run's own environment (A's two runs short, B's long), and for a run whose
   environment names a start file it wraps the limit's wait, as it already wraps `Gate.looked`,
   so that the limit's clock starts only when that file exists. The case reads, while A's runs
   hold both places, that B is in the line and that `checks_queue.waits` says a run waits; then it
   writes A's start file and adds A to `Machine.ending`. Before that an end of A's runs fails the
   case at once (`Machine.reached`). After the limit it reads A's two free lines with the exit 124,
   B's take, and `checks_queue.waits` empty.
   Files: `src/lem/app/landing/checks_group.py`, `fence_run.py`, `checks_serial.py`,
   `src/lem/kernel/procs.py` (the mark, question 2), `src/lem/hooks/load_fence.py` (the
   reason's words), the docstrings named above, `tests/unit/landing/test_test_run_limit.py`.
2. **The documents** (no criterion: the change makes them false). `docs/settings.md`, the row of
   `load.slots` ("A run holds its place until it ends"): a test run that an agent starts ends at
   30 minutes, counts as failed and frees its place; a run inside a landing's checks has no limit
   of its own. `docs/flow.md`, the part on test runs and the
   queued task (lines 154 to 167): the same, in one or two sentences, and that a hung run holds a queued task
   for its 30 minutes, the few seconds of its stop, and the next look of the line and of the
   board; never "30 minutes at most", since a load at or above `load.start` still holds the run
   that waits behind it, as it does today (question 5 of the talk). `docs/rulings/rulings.md`: the owner's
   rule as one bullet under "The review, the pull request and the merge", right after the
   bullet on the places, with his words and the day 2026-12-10. `AGENTS.md` keeps its line that
   the test entry does not enforce the level's limit: that is the entry, not `lem fence`.
   `skills/lem/harness/claude-code/task-session.md`, the paragraph on `lem fence -- COMMAND`
   ("runs the command, whose output and exit are its own"): the same limit, its line and the exit
   124, in one sentence (question 6 of the talk).
   Files: `docs/settings.md`, `docs/flow.md`, `docs/rulings/rulings.md`,
   `skills/lem/harness/claude-code/task-session.md`.

## Decisions

- **The limit is a constant of 30 minutes, with no key of the settings.** The owner's words give
  30 minutes "as a test level", the limit `AGENTS.md` names for a level. A key adds a part to Lem
  that every developer can meet; a project whose single test run needs more than 30 minutes runs
  a smaller part of its suite. Undo: one constant.
- **The exit is 124.** It is the exit of coreutils `timeout`, which a shell, a CI log and an agent
  read as a time-out, and it is never 0. Undo: one constant.
- **Each run that is not inside a landing's checks or another run has the limit** (decisions 3
  and 5). A `lem serial` or `lem fence` inside a landing's checks, or inside another run, holds
  no place, and its time is the holder's: a limit there would cut a landing's serial step that is
  slow on a loaded Mac and make the landing red for no fault of the change. A run on a Mac with
  `load.slots = 0` holds no place either, and still gets the limit, so the criteria's words hold
  there too. "Inside Lem's own checks" is read from the mark that `procs.start_group` writes,
  beside the held place: with `load.slots = 0` no landing holds a place, so a held place alone
  would give a landing's serial step the limit (question 2 of the talk). The mark is an
  environment variable, which the builder names; `lem fence` keeps it in its command's
  environment, unlike `LEM_LANDING`. Undo: the mark's one write and its one read.
- **The landing's own checks get no limit in this task.** They run through another runner
  (`checks_output.py`), hold a landing's place and not a test place, and a landing's command of
  Lem's own repository takes about 17 minutes (median 1,035 s, `places.log`, the plan of
  test-runs-do-not-wait-behind-landings), so a 30-minute limit there is the owner's call. A hung
  landing command also holds a place with no end: the report names it as an outside defect, and
  the landing's polish pass files it.

- **The stop at the limit waits for the whole group, with a term's grace of `2 × GRACE + 1`
  seconds (7 s, an unmeasured estimate).** The stop of today (`whole_group=False`) sends the kill
  as soon as the command's first process ended; a nested `lem serial` is then still in its own
  stop of its command's session, and the kill ends it before that stop's kill, so a worker there
  that ignores a term runs on with the place free. Criterion 1 asks that Lem stops "every process
  it started". The stop of an agent's term keeps today's form: this task does not change it.
  Undo: the old arguments of one call.

## What it will not verify

- The 30 minutes themselves: each case sets the limit to a few seconds, and the constant's value
  is read in the review.
- A real agent's Bash tool that reads the line: the case reads the run's standard error.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line: "GPT 6.2 Sol high"), the
  seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; another model family than the defender;
- the defender: Claude Code, Opus 5.5 at high (its pane's status line: "Opus 5.5 high").

Seven turns, under the bound of 30 (4 × 7 questions + 2). The turns are in the task's
`talk-turns.md`.

The reviewer's list, and how each question ended:

1. **The stop at the limit reaches one process group.** Repaired (03f3a59ff): the stop at the
   limit waits for the whole group, with a term's grace of 7 s, so a nested `lem serial` ends its
   own command's session before the outer kill. The reviewer held it a second time: a fence
   inside a fence inside a fence, or a worker that starts a session of its own (as
   `tests/contract/plannotator_program.py`, `Program.inbox`, starts its server), is still out of
   reach. My refutation: no hook or brief makes a doubly nested fence
   (`skills/lem/harness/claude-code/task-session.md`: "A part that runs `lem` ... is none"), and a
   process that leaves its group is outside every stop of Lem
   (`checks_place.py` docstring: "the smaller failure of the two"). **A design choice**: a stop of
   the command's group (the plan) against a stop that also reaches the groups the test starts.
   The ladder: decision 8, the gate (cheap): the plan stands, a stop of the command's group.
2. **A landing with no place gets the limit.** Repaired (199cee3ee): a mark that
   `procs.start_group` writes into the environment of each command of Lem's own checks exempts a
   run, beside the held place. The reviewer held it a second time: a checks command that starts
   `env -i ... lem serial` drops the mark, and with `load.slots = 0` no place is held. My
   refutation: `LEM_LANDING` already rests on the same inherited environment
   (`checks_lender.py` docstring), and the input needs both a stripped environment and no places.
   **A design choice**: the exemption rests on the inherited mark with `load.slots = 0` (the
   plan) against a sign that a command cannot drop. The ladder: decision 9, the gate (cheap): the plan stands, the inherited mark.
3. **A term during the stop cuts it short.** Repaired (8588f7840): a term that cuts the group's
   stop runs it again, whole, before the error goes up, as `rebuild_run.ended` does. Closed by the
   reviewer, settled by the two, not checked by the review.
4. **A test that the hook lets run bare has no limit.** Refuted: out of the plan's scope as it
   was read (the chart starts at "A test run of lem fence or lem serial starts";
   `docs/settings.md`, `load.slots`: "A test that runs another way is not counted"). Closed,
   settled by the two, not checked by the review.
5. **"30 minutes at most" is not a bound.** Repaired (ca856c08c): Task 2's words name the stop's
   seconds, the next looks of the line and of the board, and the load that still holds a run.
   Closed, settled by the two, not checked by the review.
6. **The line at the limit can delay the free.** Repaired (805c266c9): the run stops the command
   before it writes the line, and the deny's reason of `hooks/load_fence.py` and the
   `lem fence` paragraph of `task-session.md` name the limit. The reviewer held it a second time:
   one write to a full pipe still keeps the place and the serial lock until its reader resumes.
   My refutation: the gate already writes to that same stream while it waits
   (`checks_tellers.Spoken.told`, `fence_run.GONE_LINE`), and the agent's Bash tool reads its
   stream to the end. **A design choice**: the line written before the place is free (the plan)
   against a free that no write can delay. The ladder: decision 7, the gate (cheap): the plan stands, the line before the free.
7. **Criterion 5's case races the limit.** Repaired (04f466a5a): the limit comes from each run's
   environment, and the case adds A to `Machine.ending` only after it read B in the line. The
   reviewer held it a second time: B's start still races A's short limit on a loaded Mac, a false
   red (`test_places.py` records a start that missed a 60-second bound). My refutation: the
   builder sets A's limit so that one start fits, and a red case is loud, never a false green.
   **A design choice**: a case that rests on elapsed time (the plan) against one that holds the
   order of its events. The ladder: decision 10, the gate (checkable, by the ruling "A check of Lem's repository that fails is never run again in order to pass"): the case holds the order of its events; Task 1 says how.

Mechanisms the repairs added:

- the whole-group stop at the limit with a grace of 7 s (question 1): it changes the decision
  "stops the command's group as a stop does today", a choice of the planner on existing code;
  the reviewer: held at the cause;
- the mark of `procs.start_group` (question 2): it changes decision 3, whose ground is criterion 4;
  the reviewer: held at the cause;
- the second, whole stop after a term that cut the first (question 3): a layer over the stop of
  `checks_group.started` (existing code), with `rebuild_run.ended` as its cite; the reviewer:
  closed, a layer over that stop.

Questions 1 and 3 both name the stop of `checks_group.started`.

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan: Task 1 (questions 1, 2, 3, 6 and 7: the whole-group stop, the mark,
the second stop, the line after the stop, the hook's reason, and the order of criterion 5's
case), Task 2 (questions 5 and 6: the words of `docs/flow.md` and the harness paragraph), and
the decisions (questions 1 and 2).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim, not as a fact.
