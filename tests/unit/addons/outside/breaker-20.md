# On a busy Mac, no fixed limit can tell a normal hook from a hook that is 40 ms slower

> [!IMPORTANT]
> **The build of flaky-checks-fixed-not-rerun stopped here, and only this task.** No option keeps criteria 3, 4 and 5 (the hook-cost test: one fixed limit on the hook's time less a bare Python start, a hook with 40 ms more work fails, no skip on a busy machine). Help with the choice below, `/lem park flaky-checks-fixed-not-rerun`, or `/lem drop flaky-checks-fixed-not-rerun`. `/lem resume flaky-checks-fixed-not-rerun` brings it back after either.

**You asked that a red check of Lem is a defect again, never a rerun. The board's lost line is fixed and the ruling is written, but the hook-cost test cannot be made reliable: its time depends on the machine's load more than on the hook.**

## Today and after

**Today**, as the build left it:

1. Tasks 1 and 3 are committed: the board's line stays after a redraw (commit 1d9995fea), and the ruling "a failed check is never run again to pass" is in the list (commit 9d5feed86).
2. `tests/hooks/test_cost.py` is still the old test: a 55 ms limit on the whole hook, measured up to 3 times, skipped on a busy machine.
3. On Shadow CI it fails at random, and an agent that sees it red learns to run it again.

**After**, with the recommendation:

1. The timing test is deleted from `tests/hooks/test_cost.py`, with a comment at its place that says why, and the commit names it.
2. The test that each hook imports only its allowed modules stays: it fails a new import on any machine at any load, the usual way a hook gets slower.
3. A red hooks level on a pull request is a defect again. Nothing checks the hooks' time any more.

## The case that broke

1. The builder wrote the new test as the plan says: each hook line and a bare Python start, 30 times each, p95 of each, the difference against one limit (draft: `reports/02-hook-cost.draft-test_cost.py` in the task folder).
2. This Mac, 10 cores, load average 7.7 to 27.5 from the other sessions: the `corrections` hook with no change took 79.6 ms more than a bare start (run 3, load 17.1).
3. The `stop` hook with 40 ms more work took only 62.1 ms more than a bare start (run 4).
4. So the normal hook is slower than the hook with 40 ms more work, and no limit puts the first under it and the second over it. Criterion 4 cannot hold with criteria 3 and 5.
5. With 100 runs in place of 30: one run gave a window of 9.0 ms, one of 15.6 ms, and together 6.1 ms against the 36.8 ms the plan's margin needs. The 98 pairs of the 14 failed Shadow CI runs also leave no window (`reports/02-hook-cost.md`).

```mermaid
flowchart TD
  A["A hook line and a bare Python start, on a busy machine"] --> B{"Does the load slow both the same?"}
  B -->|"yes"| C["The difference shows the hook's own cost, one limit works"]
  B -->|"no, the hook slows more"| D["The difference grows with the load, no limit works"]
```

The measures show the second branch: `corrections` 36.2 ms over a bare start at a load of 7.0, and 79.6 ms at a load of 17.1, while the bare start's p95 rose only from 17.7 to 21.6 ms.

## The root cause

A fact that only the build could find. One hook line starts several processes (two `/bin/sh`, then Python, and for some hooks git or a worker), and each waits for a free core on a loaded machine. A bare Python start is one process. So the load adds more time to the hook than to the bare start, and the subtraction of criterion 3 does not cancel it. The same cause reaches every timing test of a process tree on this Mac, where agent sessions keep the load over the core count for hours. The plan assumed the subtraction cancels the load; nobody had measured it.

## The options

| | A: Delete the timing test, with its reason | B: Keep it as a measure that never fails | C: Try median times, one limit per hook |
| --- | --- | --- | --- |
| What a person sees | No timing test; the import test stays | The hooks level prints each hook's time, always green | A new timing test, maybe flaky again |
| The criterion | 3, 4 and 5 go (a case deleted, as the ruling allows) | 3 and 4 change: no limit, no fail | 3 changes (median, a limit per hook) |
| Can a later no undo it | Yes, git keeps the old test | Yes | Yes |
| Cost | A slow hook that adds no import is not caught | Numbers nobody reads unless asked | More measures; untested that the load does not move medians too |

- **A: Delete the timing test, with its reason** follows your ask: "Where no root cause is found, delete the case and write down why", and the article's "it deletes the test and writes down why". The cause is found here, but it is a cause in the measure, not in the hook. The branch then goes to the landing with tasks 1 and 3.
- **B: Keep it as a measure** keeps the numbers in each run's log, the pull request's Shadow CI run too, but a check that cannot fail guards nothing.
- **C: Median times** is the builder's pick. On one run of this Mac, 40 ms of work added 35.7 to 41.5 ms to the median. Whether the median also grows with the load was not measured, so it may come back to you.

## The recommendation

> [!TIP]
> **A: Delete the timing test, with its reason.** The measures show that no fixed limit tells a 40 ms slower hook from a busy machine, and a test that cannot tell them apart is the flaky test your ask removes; the import test still catches the usual slow-down on any machine.

What the ladder said: no level ran. Each option changes the rule of criteria 3, 4 or 5, and a change of an approved criterion's rule is no pick a level may take (`stages/breaker.md`).

## The assumptions

- The load of this Mac today (7 to 27 on 10 cores) is its normal day. A quiet Mac might give a window, but criterion 5 asks the test to hold on a busy machine with no skip.
- The runner's side rests on the 98 pairs the old test printed for measures it called busy; the new events of `corrections` and `load-fence` were not measured there.
- If you want the hooks' time guarded, C is the only option that keeps a timing test that can fail, and it needs its own measures first.
