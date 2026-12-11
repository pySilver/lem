# The measures of the cut

Criterion 10 of `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching.md`: the count of
`def test_*` functions, and the collected cases and the time of each level, for the base and the
branch, by the same commands.

## The base

Measured on 2026-12-11, the last level done by 04:40 UTC, in the task's worktree at f8ef5c6ab (gates)
and b11843e06 (the other levels), whose `tests/` is the base's, 2c698fcc4 (`git diff --stat
2c698fcc4 HEAD -- tests` prints nothing). No
other agent of the task ran meanwhile; other tasks of the machine did, and the load gives that.

**Test functions: 1,667**, from the checkout's root:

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
the level's last line, `total: collected N, passed N, skipped N, failed N`.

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

## The branch

Measured on 2026-12-11 by task 7, in the task's worktree at a00c70297, by the same two commands,
one level at a time, each started through `lem fence --`. No other agent of the task ran
meanwhile; other tasks of the machine did, and the load gives that.

**Test functions: 463**, by the same `inventory.py list | wc -l`: the 463 lines `kept` of the
record. The unit level ran again at 39624e5eb, after the unit case of decision 22 came back;
the other levels are as at a00c70297.

| Level | Load at start (1, 5, 15 min) | Collected | Passed | Skipped | Failed | `real` (s) | Result |
|---|---|---:|---:|---:|---:|---:|---|
| gates | 6.07 5.67 6.74 | 8 | 8 | 0 | 0 | 11.94 | passed |
| unit | 12.20 12.02 12.54 | 531 | 531 | 0 | 0 | 23.54 | passed |
| model | 8.23 7.12 7.25 | 35 | 35 | 0 | 0 | 11.22 | passed |
| histories | 5.91 6.71 7.08 | 18 | 18 | 0 | 0 | 0.86 | passed |
| contract | 5.33 6.48 6.98 | 6 | 6 | 0 | 0 | 5.05 | passed |
| journeys | 9.45 7.30 7.26 | 75 | 75 | 0 | 0 | 75.77 | passed |
| hooks | 9.52 8.06 7.56 | 14 | 14 | 0 | 0 | 6.73 | passed |
| browser | 9.83 8.29 7.66 | 7 | 7 | 0 | 0 | 19.33 | passed |
| release | 13.50 9.45 8.11 | 2 | 2 | 0 | 0 | 1.38 | passed |

All nine levels: 696 collected cases and 155.82 s of `real`, the sums of the table. Without
`release`: 694 cases.

The base ran at a load of 9.67 to 24.09 (1 minute) and the branch at 5.33 to 13.50, both below
the load gate of 40: a part of each level's drop in time is the lower load, and these two runs do
not tell how much. The counts do not depend on the load.

## Base and branch

| Level | Cases, base | Cases, branch | `real` (s), base | `real` (s), branch |
|---|---:|---:|---:|---:|
| gates | 8 | 8 | 33.70 | 11.94 |
| unit | 2,271 | 531 | 94.46 | 23.54 |
| model | 59 | 35 | 17.45 | 11.22 |
| histories | 34 | 18 | 1.89 | 0.86 |
| contract | 45 | 6 | 21.58 | 5.05 |
| journeys | 134 | 75 | 300.92 | 75.77 |
| hooks | 19 | 14 | 10.63 | 6.73 |
| browser | 30 | 7 | 70.26 | 19.33 |
| release | 2 | 2 | 0.74 | 1.38 |
| all nine | 2,602 | 696 | 551.63 | 155.82 |

Test functions: 1,667 on the base, 463 on the branch.
