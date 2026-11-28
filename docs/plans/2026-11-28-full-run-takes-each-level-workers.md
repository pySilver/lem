# The full level runs each level with the workers it takes alone

careful: yes, because the full level is this repository's landing check, so a run that loses a failed level from its `total:` line or exits 0 after one failed makes a pull request say green when a check failed (topics 1 and 7 of `.lem/settings.toml`).

## Acceptance criteria

Size: full, because the one test entry changes how its landing check runs, counts and stops, and the change is measured before and after.

1. A full run runs each level the way that level runs alone: the unit and journeys levels on four workers, every other level in one process, one level after the other in the order gates, unit, model, histories, contract, journeys, hooks, browser.
2. A full run prints one line for each level and ends with one line that adds up its levels: a run whose unit level collects 3 cases and whose model level collects 2 prints `level unit: collected 3, passed 3, skipped 0, failed 0` after the unit level, `level model: collected 2, ...` after the model level, and `total: collected 5, ...` as its last line, and no other line of its output starts with `total:`.
3. A failed case in one level fails the whole run, the levels after it still run, and the last line names the level.
   1. The model level has one failing case.
   2. The levels after it, up to browser, still run.
   3. The last line says `failed 1 (model 1)`, and the run exits with status 1.
4. A level that collects no case, or a test file that does not collect, fails the full run, as it fails that level alone.
5. One full run at a time on a machine: a full run holds `/tmp/lem-full-run.lock` from its first level to its last, and a second full run waits for it and says that it waits.
6. A full run that is stopped stops and says so, also while it waits for the lock.
   1. A SIGTERM, the stop Lem's checks send, comes during the unit level.
   2. The unit level ends, no later level starts, and no worker process of the run stays.
   3. The last line says `stopped during unit`, and the run exits with status 143, the usual status of a SIGTERM.
   4. A SIGTERM while the run waits for the lock ends it with status 143 and no level run.
7. In a full run the ESLint gate fails when `node_modules` is missing, where any other level skips it, as today.
8. A full run takes less time than before, and the pull request shows by how much: one run on the base commit and one on this branch, back to back on an idle machine, and one run on this branch while other work keeps the machine busy, beside the busy runs of 61 and 72 minutes of 2026-11-27/28, each with its time, its load and its log.

## How it works

The entry takes the lock once, then runs one child process for each level, each with that level's own selection and workers, and adds up their counts.

```mermaid
flowchart TD
  A["--level full starts"] --> B["It takes the machine's full-run lock"]
  B --> C["It lists the checkout's own Lem state"]
  C --> D["It runs the next level as that level runs alone"]
  D --> L["It prints one line for that level"]
  L --> E{"Stopped?"}
  E -->|"yes"| F["No later level starts: the last line says stopped during that level, exit 143"]
  E -->|"no"| G{"A level left?"}
  G -->|"yes"| D
  G -->|"no"| S["It compares the checkout's own Lem state with the list and prints what changed"]
  S --> H["It prints one total line of all the levels as the last line, with each failed level named"]
  H --> I{"A failed case, a problem or changed state?"}
  I -->|"yes"| J["Exit 1"]
  I -->|"no"| K["Exit 0"]
```

## Tasks

1. **The full level runs level by level.** Serves criteria 1 to 7. `tests/__main__.py` runs `--level full` as one child pytest process for each level of `levels.FOLDERS`, gates first, each with the selection `levels.selection` gives that level and the workers `levels.parallel` gives it, all inside one `levels.lock_of("full")` and one state listing (`levels.real_state`, `levels.listing`, `levels.changed`) around the whole run. The levels a full run takes are the levels today's full selection takes: gates, and each level of `FOLDERS` whose folders exist (`levels.folders_of`, with `BESIDE`). The entry calls `selection` only for those levels, so `WrongCall` cannot come in the loop. A level of `FOLDERS` with no folder prints `level NAME: no folder, not run`, adds nothing to the total and fails nothing, as today, when the full selection leaves it out. The line makes that visible in every run's output. The levels then go on. Each child tells the entry its counts and problems through a file in its own temporary root (beside the `completed` mark), never by a parse of its printed lines. `Lines.pytest_sessionfinish` writes that file, and `run_pytest` writes the `completed` mark after it. A level has a result only when all three agree: the child exited, the `completed` mark is there, and the counts file reads. Every other end (a case that calls `os._exit`, as the hard-exit probe of `test_runner.py` does, a child killed by a signal, a file that is missing or does not read) is a level with no result. The entry catches its own error of the read, so the later levels still run. Such a level counts as failed. Its line says `level NAME: no result (exit N)` plus the reason (no completed mark, or no counts). The `total:` line adds its cases to no count, as for a file that does not collect today. It ends with a `no result N (NAME)` part, and the run exits 1. A green run therefore always has a result for each level it ran. In a full run the child's own last line does not start with `total:`: after each level the entry prints `level NAME: collected N, passed N, skipped N, failed N`, and at the end the one `total:` line, with collected, passed, skipped and failed summed, each level with a failure named after them (`failed 1 (model 1)`), and a `not collected N` part when a file did not collect. The state check (`levels.changed`) runs after the last level and before the `total:` line. Its `FAIL the run changed the checkout's own Lem state` line is flushed before the total is printed, and the total then ends with a `state changed` part. So the `total:` line stays the last line of the output that the landing joins and reads (`checks_run.outcome_of` takes the last line). Today the state line comes after the total (`/tmp/lem-cleanup/full-ecf6d880.log`). A stopped run is the one other end: its last line is the stop's line. It exits 1 when any level failed, had a problem, or the state changed. Each child still knows it is part of a full run, so `tests/gates.py` keeps failing the ESLint gate there. The stop (criterion 6) works the same way for its two callers:
   - **Who gets the signal.** Each level's child stays in the entry's process group, as today, so the landing's stop, a SIGTERM to the whole group (`procs.stop_group` through `checks_output.grouped`), reaches the entry, the child and its xdist workers at once, and a Ctrl-C from a terminal reaches all of them as today. A SIGTERM sent to the entry alone (a `kill PID`) the entry passes on to the running child, as `run_in_child` does now. No level gets a process group of its own: the landing's kill after its grace would then miss that group.
   - **How a level ends on a stop.** `run_pytest` makes SIGTERM in the child do what SIGINT does (`signal.default_int_handler`), so pytest takes it as a Ctrl-C: xdist's controller ends its session and its `teardown_nodes` ends the workers (`group.terminate(EXIT_TIMEOUT)`, which kills a worker still there after 10 s, `xdist/workermanage.py`). The workers keep the default SIGTERM, which ends them at once when the landing's group signal reaches them. This holds for a single level too, which gains the same clean stop.
   - **How the entry knows it was stopped.** By its own flag, never by the child's exit status: an ordinary collection error also exits 2 (`test_runner.py`, the collection error case). One SIGTERM handler and one SIGINT handler are in place from before the lock to the last line. Each sets the flag; the SIGTERM handler also passes the signal to a running child. When no child runs (the wait for the lock, or between two levels), the handler raises the entry's own stop exception, so a blocking `flock` does not go on waiting (Python retries a call cut by a signal only when the handler returns). The loop also reads the flag before it starts each level.
   - **What it prints.** After a stop, no later level starts, the last line is `stopped during NAME` (or `stopped while it waited for the lock`), and the entry exits 143 for a SIGTERM and 130 for a SIGINT. Criterion 6's test starts a unit level of four workers whose case writes its worker's pid to a file and sleeps, sends SIGTERM to the entry alone, and checks that no pid of the file is alive when the entry has exited.

   `--snapshots` with `--level full` keeps one process per level. Files: `tests/__main__.py`, `tests/levels.py`, `tests/conftest.py`, the cases in `tests/unit/core/test_entry.py` and `tests/unit/core/test_runner.py`, and the "Checks" section of `AGENTS.md`. That section says today that `full` is "every level at once". It will say that `full` runs every level one after the other, each with the workers it takes alone, under the one lock, and ends with one `total:` line. No page of `docs/` says how the full level runs: `docs/free-hour.md` names only its command. Its tests run the entry on small throwaway test trees (as `test_runner.py` does now), never the real suite. A full run in such a tree takes the tree's own lock, never `/tmp/lem-full-run.lock`. `scratch` writes its copy of `levels.py` with `FULL_LOCK` set to a file of the tree, and it fails when the text it replaces is not there exactly once. Without that, a case of the unit level that runs a scratch `--level full` waits for the real full run that runs it, and it fails at its 60-second limit in every landing. The entry gets no new variable or option for the lock's path: only the copy in the test tree changes.
2. **The measurement.** Serves criterion 8. First the busy run: one `.venv/bin/python -I -B tests --level full` in this task's worktree while other work keeps the machine busy, with its log as `measure/full-after-busy.log` in the task directory. Then, when no full run holds `/tmp/lem-full-run.lock` and the load average of 1 minute is under 10 on the 10 cores, the idle pair: the same command in a worktree of the base commit, then at once in this task's worktree, as `measure/full-before.log` and `measure/full-after.log`. Each run goes under `/usr/bin/time -p`, with `uptime` before and after. Three rules make the runs comparable:
   - **The same gate inputs.** Before any run, `npm ci` runs in each worktree that runs, the base's and this task's, because the worktree's setup installs only Python (`.lem/settings.toml`, `setup`). Without it the full run fails its ESLint gate (criterion 7). Each log must show `ok   gates.test_eslint_holds_the_javascript_to_its_style`, as the old log of 2026-11-27/28 does.
   - **No time in the queue.** Each log holds the run's standard error too. A log with the line `waits for the full run that holds` timed a wait for the lock, and it does not count: that run goes again. For the idle pair, both runs go again, back to back.
   - **The skipped cases named.** The measurement writes both `total:` lines of the idle pair. When their skipped counts differ (the hook timing cases of `tests/hooks/test_cost.py` read the load when they run), it names each `SKIP` line that is in one log only. Write each time, the load around it, its `total:` line and its commit into this plan under `## Measurement`, beside the busy runs of 61 and 72 minutes of 2026-11-27/28 (the check of board-answered-question-closes and `/tmp/lem-cleanup/full-ecf6d880.log`), with the command and the log path each comes from. Files: this plan.

## Plan talk

Who argued the plan:

- The reviewer: Codex, `gpt-6.2-sol` at `high` effort, as its pane's status line showed ("GPT 6.2 Sol high"), on the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. It was the only reviewer, with no stand-in.
- The defender: Claude Code, Opus 5.5 at `high` effort, as its pane's status line showed.

The talk had 7 turns and 7 questions, under its bound of 30. The turns are in `talk-turns.md` in the task directory.

The list, numbered as the reviewer gave it:

1. **The stop reaches every worker, for both callers.** Open, a design choice. Repaired in 506c1b73 (task 1, "The stop"), a layer over the decision "one child per level", which rests on criterion 1. The reviewer refuted the repair's own text twice. The defender's refutation of a second KeyboardInterrupt held: the landing's stop sends SIGTERM to the whole group and then SIGKILL (`procs.stop_group` with `whole_group=True`, from `checks_output.grouped`). Two points of the reviewer's stood. First, a SIGTERM sent to the entry alone, between the fork and the return of `Popen`, finds no child reference, so the handler raises while pytest starts, and the lock goes with pytest alive (`tests/__main__.py`, `run_in_child`, which today records the stop and passes it on after `Popen` returns). Second, the probe's one case reaches one worker only (`xdist/scheduler/load.py`, `LoadScheduling.schedule`), so it cannot show four workers gone. The two positions: the plan as written (cite: criterion 6 and `procs.stop_group`, which covers the landing), against a stop that covers the child's start and a probe that checks every worker's pid (cite: `run_in_child` and the xdist scheduler). `stages/plan.md`, step 5, takes it.
2. **A level with no result.** Settled, closed by the reviewer as a layer over the decision "the counts reach the entry through a file", which rests on existing code (the `Lines` plugin and the `completed` mark of `run_pytest`). Repaired in 53c77f00 (task 1). Settled by the two, not checked by the review.
3. **The lock of a full run in a throwaway tree.** Settled, at the cause. Repaired in 7157fba4 (task 1: `scratch` writes `FULL_LOCK` as a file of the tree). Settled by the two, not checked by the review.
4. **A level with no folder.** Settled, at the cause. Repaired in a8c8032b (task 1: the levels of today's full selection, and a `level NAME: no folder, not run` line). The reviewer held it once, against criteria 1 and 4. It closed on the refutation: a missing folder is a wrong call before collection (`tests/__main__.py`, `parser.error`), and `tests/unit/core/test_entry.py`, `test_gates_runs_the_gates_file_and_full_every_level_with_a_folder`, holds today's rule. Settled by the two, not checked by the review.
5. **The state check before the total.** Settled, at the cause. Repaired in f4fe23f7 (task 1 and the chart), so the `total:` line stays the last line that `checks_run.outcome_of` reads. Settled by the two, not checked by the review.
6. **The timed runs are comparable.** Open, a design choice. Repaired in 5ea72b7a (task 2: `npm ci` in both worktrees, no time in the queue, and the skipped cases named), a layer over the decision "the idle pair waits for an idle machine; the busy run does not", which rests on the owner's pick of the proposals (decision 2). The reviewer held the skip rule twice. Equal skip counts can hide two different skipped sets of the five load-bound timing cases (`tests/hooks/test_cost.py`, `test_a_selector_takes_at_most_55_ms_at_p95`). The p95 budget does not bound one slow call below the helper's 30-second timeout (`tests/hooks/claude_code.py`). The two positions: name the skip differences only when the counts differ (cite: five cases of 30 hook runs each, against full runs of minutes, and both logs keep every `SKIP` line), against always compare the skipped names of the idle pair (cite: the p95 rule of `p95` and the 30-second timeout). `stages/plan.md`, step 5, takes it.
7. **The "Checks" section of `AGENTS.md`.** Settled. Repaired in c55ac3b4 (task 1's files). Settled by the two, not checked by the review.

The mechanisms the repairs added:

- Task 1, the stop's handlers from before the lock to the last line: a layer over "one child per level" (criterion 1), still open as question 1.
- Task 1, the rule of a level with no result: a layer over "the counts reach the entry through a file" (existing code), closed.
- Task 1, the scratch copy's own lock: at the cause.
- Task 2, the three rules of comparison: a layer over "the idle pair waits for an idle machine" (decision 2), still open as question 6.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan: task 1 took the repairs of questions 1, 2, 3, 4, 5 and 7, and the chart took question 5. Task 2 and "What this does not verify" took question 6.

## Decisions

- **Sequential levels, not levels at the same time.** The ask asks for each level's own workers. Two levels at once would add the load the lock exists to keep down (two full runs at once took the load over 400: the comment on `FULL_LOCK` in `tests/levels.py`). The time saved is the four workers of unit and journeys and no other change of how a case runs. An unmeasured estimate from the times in the ask: gates 12 s, unit about 140 s, model about 50 s, histories 55 s, journeys 368 s, hooks about 25 s, browser 79 to 461 s, and contract unmeasured, about 12 to 20 minutes against 41.5 to 72 minutes.
- **The counts reach the entry through a file, not the printed lines.** A line format is a contract with no type; the `Lines` plugin already holds every count, and a file in the child's root goes away with that root.
- **The lock stays.** The ask keeps one lock. The ruling "Landings run in parallel, and the machine's load decides when checks start" (2026-11-20, 2026-11-22) stands beside it as today; this task shortens what each landing holds, and reopens nothing.
- **The idle pair waits for an idle machine; the busy run does not.** Five landings wait on the lock now. A run of the old level takes about an hour of that lock (41.5 to 72 minutes on 2026-11-27/28, from the ask), so the idle pair waits until no full run holds it and runs back to back. The busy run of the new level is short and is compared with the busy runs of 2026-11-27/28, at the owner's pick of the proposals (decision 2).
- **A case run at the cross of two levels is not looked for.** In one process today, a `unittest.TestCase` imported into a test file of another level fails as a duplicate. Run by level, that duplicate is caught inside a level only. The failure it would add is a case run and counted twice, never a red run read as green. Test files import helpers across levels today (`unit.landing.worlds`, `contract.agterm_standin`, `unit.guides`: 37 import lines that cross a level folder, by a grep of `tests/` on 2026-11-28); task 1's builder checks once that none of them brings a `unittest.TestCase` into a test file of another level, and says what it found in its report. Left out.

## What this does not verify

- The time of a full run on a loaded machine, as a before and after on the same load: the busy run of this branch is set beside the busy runs of 2026-11-27/28, whose load differed, and only the idle pair runs back to back.
- The state guard's false red when another task writes into `.lem/state` during a run: the task `full-run-guard-ignores-other-tasks` fixes it, and the measurement may hit it; its `total:` line still gives the counts and the time.
