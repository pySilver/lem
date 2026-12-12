# The measures of the cut

Criterion 10 of `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching.md`: the count of
`def test_*` functions, and the collected cases and the time of each level, for the base and the
branch, by the same commands.

The task has had three bases. Its first, 2c698fcc4, is the one criterion 10 names ("the base has
1,667 functions"); the branch was rebased onto 20d124433 (Lem 0.4.29), which holds 1,813
functions, and then onto 1d26d3571 (Lem 0.4.30), the base it merges onto, which holds 1,828
functions and which the record reads (criterion 1). The first two are measured by the same
commands, and so is the branch (decision 27); of 1d26d3571 only the functions are counted, with
no run of its levels (decision 28).

## The commands

**Test functions**, from the checkout's root (for a copy of a base, `list FOLDER` reads
`FOLDER/tests`):

```bash
.venv/bin/python -I -B docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/inventory.py list | wc -l
```

**Each level**, from the checkout's root, one at a time, each as its own line, with NAME the
level:

```bash
lem fence -- 'sysctl -n vm.loadavg; /usr/bin/time -p .venv/bin/python -I -B tests --level NAME'
```

The load is the line `sysctl -n vm.loadavg` printed inside the fence, after its wait (the load
averages of 1, 5 and 15 minutes). The time is the `real` of `time`, in seconds. The counts are
the level's last line, `total: collected N, passed N, skipped N, failed N`. No other agent of the
task ran a test while a level ran; other tasks of the machine did, and the load gives that.

## The first base, 2c698fcc4

Measured on 2026-12-11, the last level done by 04:40 UTC, in the task's worktree at f8ef5c6ab
(gates) and b11843e06 (the other levels), whose `tests/` is the base's, 2c698fcc4 (`git diff
--stat 2c698fcc4 HEAD -- tests` prints nothing).

**Test functions: 1,667.**

| Level | Load at start (1, 5, 15 min) | Collected | Passed | Skipped | Failed | `real` (s) | Result |
|---|---|---:|---:|---:|---:|---:|---|
| gates | 24.09 31.29 35.17 | 8 | 8 | 0 | 0 | 33.70 | passed |
| unit | 23.40 31.83 34.74 | 2,271 | 2,271 | 0 | 0 | 94.46 | passed |
| model | 17.12 25.75 31.14 | 59 | 59 | 0 | 0 | 17.45 | passed |
| histories | 18.86 23.17 29.49 | 34 | 34 | 0 | 0 | 1.89 | passed |
| contract | 14.32 21.25 28.42 | 45 | 45 | 0 | 0 | 21.58 | passed |
| journeys | 10.15 22.71 26.59 | 134 | 134 | 0 | 0 | 300.92 | passed |
| hooks | 21.08 23.67 25.69 | 19 | 19 | 0 | 0 | 10.63 | passed |
| browser | 20.24 23.08 25.25 | 30 | 30 | 0 | 0 | 70.26 | passed |
| release | 9.67 16.81 22.25 | 2 | 2 | 0 | 0 | 0.74 | passed |

All nine levels: 2,602 collected cases and 551.63 s of `real`, the sums of the table. Without
`release`, which a full run does not run: 2,600 cases, the count of the full run of 0.4.28.

The gates level ran on the branch's checkout, with `inventory.py` and `check_record.py` in it,
which ruff and pyrefly hold; its eight cases are the base's.

## The base the branch merges onto, 20d124433

Measured on 2026-12-11, the first level started after 18:00 UTC and the last done by 19:32 UTC,
in a clone of the repository at 20d124433, detached, with its own `.venv` (`uv sync --locked`)
and its own `node_modules` (`npm ci`): the levels and the gates are the base's whole. The count
of functions read that clone's `tests/` with `inventory.py list FOLDER`; it is the count of
`inventory.tsv`.

**Test functions: 1,813.**

| Level | Load at start (1, 5, 15 min) | Collected | Passed | Skipped | Failed | `real` (s) | Result |
|---|---|---:|---:|---:|---:|---:|---|
| gates | 20.23 17.14 13.32 | 8 | 8 | 0 | 0 | 30.46 | passed |
| unit | 19.56 16.51 14.82 | 2,430 | 2,430 | 0 | 0 | 161.07 | passed |
| model | 18.83 25.26 22.62 | 59 | 59 | 0 | 0 | 23.83 | passed |
| histories | 12.15 17.84 20.26 | 34 | 34 | 0 | 0 | 2.32 | passed |
| contract | 36.76 25.35 21.79 | 64 | 64 | 0 | 0 | 42.27 | passed |
| journeys | 20.16 21.11 20.85 | 134 | 134 | 0 | 0 | 500.82 | passed |
| hooks | 9.61 15.03 19.34 | 26 | 26 | 0 | 0 | 12.78 | passed |
| browser | 6.49 12.57 16.72 | 30 | 30 | 0 | 0 | 74.85 | passed |
| release | 8.46 8.61 12.80 | 2 | 2 | 0 | 0 | 0.69 | passed |

All nine levels: 2,787 collected cases and 849.09 s of `real`, the sums of the table. Without
`release`: 2,785 cases.

## The base the branch merges onto, 1d26d3571

Counted on 2026-12-12 with `inventory.py list FOLDER` on a copy of its `tests/` (`git archive
1d26d3571 tests`); it is the count of `inventory.tsv`. Its levels did not run (decision 28).

**Test functions: 1,828.**

## The branch

Measured on 2026-12-12, the first level started after 02:39 UTC and the last done by 02:51 UTC,
in the task's worktree at 23a2588ba, after `uv sync --locked` gave its `.venv` the Lem 0.4.30 of
the checkout. The commits after it change only `measures.md` and the plan's criteria lines, which
no level reads as a test.

**Test functions: 589**, the 589 lines `kept` of the record.

| Level | Load at start (1, 5, 15 min) | Collected | Passed | Skipped | Failed | `real` (s) | Result |
|---|---|---:|---:|---:|---:|---:|---|
| gates | 34.15 31.04 33.30 | 8 | 8 | 0 | 0 | 26.05 | passed |
| unit | 33.77 31.56 33.40 | 676 | 676 | 0 | 0 | 34.95 | passed |
| model | 35.16 35.38 34.80 | 35 | 35 | 0 | 0 | 14.79 | passed |
| histories | 32.69 34.60 34.53 | 18 | 18 | 0 | 0 | 1.95 | passed |
| contract | 32.69 34.60 34.53 | 18 | 18 | 0 | 0 | 18.04 | passed |
| journeys | 32.20 34.38 34.45 | 78 | 78 | 0 | 0 | 220.51 | passed |
| hooks | 38.74 40.82 37.37 | 17 | 17 | 0 | 0 | 8.67 | passed |
| browser | 25.07 37.00 36.13 | 7 | 7 | 0 | 0 | 16.79 | passed |
| release | 15.25 31.95 34.29 | 2 | 2 | 0 | 0 | 0.89 | passed |

All nine levels: 859 collected cases and 342.64 s of `real`, the sums of the table. Without
`release`: 857 cases.

The fence starts a run when the load of the last minute is below the gate of 40, and each level of
the branch started so (15.25 to 38.74); the average of 5 minutes was 40.82 at the start of hooks.
Other tasks of the machine ran their own tests, and the branch's times are slower for it by an
amount these runs do not tell. The bases ran at 6.49 to 36.76. The counts do not depend on the
load.

## Bases and branch

| Level | Cases, 2c698fcc4 | Cases, 20d124433 | Cases, branch | `real` (s), 2c698fcc4 | `real` (s), 20d124433 | `real` (s), branch |
|---|---:|---:|---:|---:|---:|---:|
| gates | 8 | 8 | 8 | 33.70 | 30.46 | 26.05 |
| unit | 2,271 | 2,430 | 676 | 94.46 | 161.07 | 34.95 |
| model | 59 | 59 | 35 | 17.45 | 23.83 | 14.79 |
| histories | 34 | 34 | 18 | 1.89 | 2.32 | 1.95 |
| contract | 45 | 64 | 18 | 21.58 | 42.27 | 18.04 |
| journeys | 134 | 134 | 78 | 300.92 | 500.82 | 220.51 |
| hooks | 19 | 26 | 17 | 10.63 | 12.78 | 8.67 |
| browser | 30 | 30 | 7 | 70.26 | 74.85 | 16.79 |
| release | 2 | 2 | 2 | 0.74 | 0.69 | 0.89 |
| all nine | 2,602 | 2,787 | 859 | 551.63 | 849.09 | 342.64 |

Test functions: 1,667 on 2c698fcc4, 1,813 on 20d124433, 1,828 on 1d26d3571, 589 on the branch.
