# A run that waits at the gate starts when its place frees

careful: no, because the change only ends the pause between two looks of a waiting run sooner; the look under `load.lock` that decides a start, the take, the order of the line and every record and file in Lem's home stay as they are, so no check, review, record, setting or merge is reached (`flow.topics`, read in the main checkout's settings).

## Acceptance criteria

Size: full, because it changes the wait of every run at the gate, a landing's checks among them, and the order of the line and the release before must still hold.

1. A run that waits at the gate for a place starts less than one second after that place frees, not at its next 15-second look.
   1. Builder A's `lem fence` holds the one test place (`load.slots = 1`).
   2. Builder B's `lem fence` waits behind it.
   3. A's test ends at 10:00:06.0 and frees the place.
   4. B's test starts before 10:00:07.0.
   - no test: the change only ends a waiting run's pause sooner; the look under load.lock still decides every start, so no check result, review, record, setting or merge changes, and no topic or compatibility rule is reached; the builder's wake measurement (measure/wake.py, "end") shows the time
2. The same holds for every wait at the gate: `lem fence`, `lem serial`, a landing's checks and the polish check. Task feat-a's landing checks wait behind task fix-b's; fix-b's checks end at 10:00:00, and feat-a's checks start before 10:00:01.
   - no test: lem fence, lem serial, a landing's checks and the polish check share the one pause of Gate.looked; a start sooner changes the time of a check, not its result, its record or the merge, so no topic is reached
3. A run that waits behind another waiting run starts less than one second after its turn comes and a place is free.
   1. `load.slots = 2`: runs A and D hold the two places, and B, then C, wait in the line.
   2. A ends at 10:00:00, and B starts before 10:00:01.
   3. D ends at 10:00:05, and C starts before 10:00:06.
   - no test: a run behind a waiting run looks again when the run before it leaves the line, a sign of the timing only; who starts is still checks_line.look under load.lock, so no topic is reached; the builder's measure/wake.py "behind" shows the time
4. A place that a killed run frees starts the next run less than one second later too. Builder A's `lem fence` is killed with `kill -9` at 10:00:00 while it holds the place, and no "free" line is written; builder B's waiting run starts before 10:00:01.
   - no test: the end of a killed holder's process is one more sign that ends the pause; the place is freed by the system as today and the look decides the start, so no topic is reached; the builder's measure/wake.py "kill" shows the time
5. The free place goes to the waiting runs in the same order as today, and no waiting run passes a run before it. B joined the line at 10:00:00 and C at 10:00:03, both test runs; A frees the place, B starts and C waits.
   - no test: the order is checks_line.order under load.lock, which the change does not touch; a test run's look no longer reads the task records, whose mark wanted only a landing's order reads; the order reaches no check result, record or merge, so no topic
6. No run waits longer than today: when a run misses the free, it still looks again within 15 seconds and starts then. A run waits behind A, A frees the place at 10:00:00 and the run misses it; it starts before 10:00:15.
   - no test: the bound is today's LOOK of 15 s, kept as the sum of the steps in checks_gate.paused; a later start delays a run and changes no result, record or merge, so no topic
7. A waiting run still stops as today. Builder B's agent ends while B's `lem fence` waits: B's run ends within 15 seconds and writes that the test did not run. A TERM to B's waiting run ends its wait at once.
   - no test: the stop is today's path (fence_run.Watched raises InterruptedError and writes GONE_LINE; a TERM ends the process), now called after each 0.25 s step; when a wait stops changes no check result, record or merge, so no topic
8. A run of the release before (Lem 0.4.30) and a run of this release share the places, and neither takes a place the other holds. The 0.4.30 run holds the place and this release's run waits: it starts less than one second after the old run ends. This release's run holds the place and the 0.4.30 run waits: it starts at its own next look, within 15 seconds.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_two_counts.py` in `tests/unit/landing/test_two_counts.py`

## How it works

Today a run that waits sleeps 15 seconds (`checks_gate.LOOK`) after each look. After the change, it sleeps in short steps of a quarter second, up to the same 15 seconds, and after each step it reads a few small signs without any lock: a new line of `places.log` of its kind, a holder of a place of its kind (or a lender) whose process no longer runs, a run of its kind in the line that left it or no longer runs. When a sign changed since its look, the pause ends and the run looks at once. The look under `load.lock` still decides who starts, as today.

```mermaid
flowchart TD
  A["A run notes the signs of its kind under the lock"] --> G{"In the same hold, first of its kind, and a place free?"}
  G -->|"yes"| H["It takes the place and starts"]
  G -->|"no"| C["It sleeps a quarter second"]
  C --> D{"A sign changed?"}
  D -->|"yes"| A
  D -->|"no"| F{"15 seconds since the look?"}
  F -->|"no"| C
  F -->|"yes"| A
```

Today and after, for criterion 1:

| Step | Today | After |
| --- | --- | --- |
| A's test ends at 10:00:06.0 and frees the place | a "free" line in `places.log` | the same |
| B sees the free place | at its next look, up to 10:00:21 | at its next quarter-second step, by 10:00:06.25 |
| B's test starts | up to 15 s later | about 0.25 s later, plus one look |

## How it holds the load

The line held 1 to 18 waiting runs. When a place frees, every waiting run of that kind sees the change and looks, one after the other under `load.lock`. Today a look reads every task record of each repository in the line (0.06 to 0.08 s each, the grilling's measurement of 2026-12-12), so 18 looks in a row take about 1.3 s, and the first run in the line can be the last to look. A test run's look needs none of those records: a task waits only for a landing, so the mark `wanted` is never read for a test run. Task 1 drops that read from a test run's look, which leaves a few file reads under the lock (the time of one look and of 18 looks in a row is measured in task 1). A landing's look still reads the records, and few landings wait at once. The signs a run reads in its pause take no lock and write nothing, so 18 runs that read them four times a second hold nobody up (their cost is measured in task 1).

## Tasks

1. **A waiting run looks again within a quarter second after a place of its kind can have freed.** Serves criteria 1 to 8. Files: `src/lem/app/landing/checks_gate.py` (the pause of `Gate.looked`), a new module beside it for the signs, `src/lem/app/landing/checks_wanted.py` (no records read for a test run's look), and the docstrings of `checks_gate.py`, `checks_wanted.py` and `fence_run.py` that name the 15-second look. Tests after: where the test sits depends on the shape of the pause.
2. **The documentation task.** `docs/flow.md`, "Many tasks at once", says "A run that waits looks again every 15 seconds": it now starts less than one second after a place of its kind frees, and looks again within 15 seconds when it misses the free. Remove `docs/backlog/a-queued-test-keeps-its-place-idle-until-its-next-look.md`: it was decided against, and the owner's pick of 2026-12-12 ("Start the next run at once") is this task, which does its whole run.

## Decisions

- The wake is a short pause that reads signs, bounded by today's 15 seconds, and no new path between processes (no pipe, no signal, no file watch). It catches a kill and the end of a 0.4.30 run, which run no code of this release; it adds no file to Lem's home, so the release before counts the places as it does; and its bound keeps criterion 6 when a sign is missed.
- The step is 0.25 s, a guess: it leaves 0.75 s of the one second for the look and for the other runs' looks before it.
- The signs are read under the same hold of `load.lock` as the look, before the look reads the line and the places, so a free that comes during the look or between the look and the pause is not missed (review 1, must-fix 1).
- A holder whose process is a zombie counts as gone, as `fence_run.ended` reads a process.
- A test run's look reads no task records; a landing's look reads them as today.
- The wait of a run that lends its place for the serial lock (`checks_lend.waited`, a look each 15 s) stays out: it is no wait at the gate, as decision 5 says of `fixed_look.py`.

## Not verified

- A start in less than one second on a loaded Mac with 18 real runs: the measurement of task 1 times the looks, and the test of criterion 8 reads the time on a clock of the test's own.
