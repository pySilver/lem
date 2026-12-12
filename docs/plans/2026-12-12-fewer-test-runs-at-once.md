# Fewer test runs at once: a test run waits for its place and its turn, not for the load

careful: yes, because the owner called the task careful (decision 2), and the plan changes the gate that wraps the first command of a landing's checks (topic "A pull request says green when it should not"), the owner's ruling on the load gate (topic "A change bends a ruling of the owner"), the default of `load.slots` (topic "Lem reads a project's settings wrong ... a default nobody chose taken for the owner's word") and the journal's wait record that the release before reads (topic "A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the start rule of every test run Lem starts changes, with its settings, its wait records, its docs and a ruling.

1. A test run starts by its turn in the count of its kind: a landing's checks (with sync and polish checks) in one count, an agent's test run (`lem fence`, `lem serial`) in the other.
   1. This Mac has 1 place in each count.
   2. The landing of task A runs its checks, and a builder of task B runs `lem fence`: both run at the same time.
   3. The landing of task C waits, and starts when A's checks end.
2. The load of the Mac decides no start: at a load of 55, a run whose place is free and whose turn it is starts at once, and a run that waits says it waits for a place or for its turn, never for the load.
3. Landings start with no spacing: the landing of task C starts when A frees the place, also when A started less than 60 seconds before.
4. A Mac whose `machine.toml` names no `[load] slots` has 1 place in each count, and a Mac whose file says `slots = 3` has 3 places in each.
5. A `machine.toml` that still says `[load] start = 40` loads with no error and changes no start, and `lem settings show` and `lem doctor` name the count of places and no gate that waits for the load.
6. The board and the records keep reading across the release: a wait that the release before wrote with the reason `load` still shows on the board of this release, and the release before still reads each wait this release writes.
7. The ruling in `docs/rulings/rulings.md` on landings in parallel says that a counted place decides when checks and a task's test runs start, and that the load does not, with the day 2026-12-12.

## How it works

A run looks at the line every 15 seconds (`LOOK` of `src/lem/app/landing/checks_gate.py`), so "at once" and "when A frees the place" in criteria 2 and 3 read "at its next look, within 15 seconds" (decision of the plan, O6a and O11a of the owner's Approve).

```mermaid
flowchart TD
  A["A test run asks to start"] --> N{"This Mac counts places?"}
  N -->|"no, slots = 0"| S["It starts"]
  N -->|"yes"| B{"First of its kind in the line?"}
  B -->|"no"| W["It waits for its turn, and says behind which run"]
  B -->|"yes"| C{"A place of its kind is free?"}
  C -->|"no"| P["It waits for a place, and says how many are held"]
  C -->|"yes"| S
  W -->|"its next look, within 15 s"| B
  P -->|"its next look, within 15 s"| B
```

## How it holds the load

At most one landing and one agent's test run go at once on a Mac with no `[load] slots` of its own (criteria 1 and 4): with `WORKERS = 4` of `tests/levels.py`, 8 pytest-xdist workers of the counted runs on the 10 cores of window B, where two places of each kind let 16 go. The bar is the count in `places.log` (`~/.config/lem/places.log`): no line of a take by the gate (a take with no `lend` key) whose `held` is above 1 while `places` is 1, for each kind; a return after a stopped wait (`lend` "return") may say one over for the seconds its holder takes to end (task 1) (O8a and O9a of the owner's Approve, so no CPU share and no run of the probe, whose `analyze2.py` divides by zero below a load of 40). Test runs outside the count (a test behind `bash -c`, a script or `make test`: 33 of 92 test takes of 2026-12-12 had one beside them, `scout.md`) still run beside it; O3a files them as an item.

## Tasks

The builders write code only; each test this plan names is the tester's.

- Task 1: tests first, because each case of criteria 1 to 3 is one look of the gate with a fake load and clock (the form of `tests/unit/landing/test_two_counts.py`), and a red case tells its builder what to make.
- Task 2: tests first, because criterion 6 is a record of the old form read by the new code and a record of the new form read by the types of 0.4.30, which exist before the code.
- Task 3: tests first, because criteria 4 and 5 are a `machine.toml` in a throwaway home and what `lem settings show`, `lem doctor` and the hook give for it.

1. **The gate decides by place and turn alone** (criteria 1, 2 and 3). `look` of `src/lem/model/landing/checks_line.py` loses its load clause, and `Levels` and the `load` reason of `Look` go where nothing reads them. The spacing of the landings goes whole: `src/lem/model/landing/checks_spacing.py` and `src/lem/app/landing/checks_started.py` are removed, with the gap in `seen` of `checks_gate.py`, `turned` and `pause` in `checks_wanted.seen` and the gate's sleep (it sleeps `LOOK`), and the write of `load.last` in `started`; a `load.last` file left in a home stays and nothing reads it. `levels_of` of `checks_gate.py` gives the count of places alone, and with `slots = 0` every run starts at once, as `looked` does today with both numbers 0 (O5a). The gauges keep their load, which a wait still records (task 2). The take-back of a lent place (`src/lem/app/landing/checks_lend.py`, `checks_lent.py`, O4a): a take-back that runs code waits for a free place, as `Lend.back` does today (`checks_lent.Count.admits`), and that stays. A stop or a kill of the wait runs no take-back: the lend's `flock` ends with its process, and the holder's place counts as held again (`Lend.ended`, and `checks_lent.live`). No operation of the wait can prevent that, so the plan adds no check before a further command of the holder. Every stop Lem makes reaches the holder first and ends the command's whole group with it (`checks_group.py`, `procs.stop_group`; `lem land checks --stop`, the fence's time limit, a term of the agent's shell): the holder frees its place within the stop's grace, and the count is one over only for those seconds. A kill of the waiting process alone, from outside Lem, keeps it over until the holder's command ends, as the docstrings of `checks_lend.py` and `checks_line.py` say today; those docstrings say this in the new words. `checks_place.taken` takes the first free place file with no ceiling from the count of live lends, so a lend that ends between the look's `room` and its `taken` (both under `load.lock`, the kill in another process) starts the run one over, as the kill does, and raises no `Fault`; the look's `room` alone decides a start. `lem criteria red SLUG` (`src/lem/cli/criteria/red.py`) takes a place of the agents' test runs for its whole run, both sides, through a `Gate` with `test` and the teller `checks_tellers.Spoken` (O10a). Only that command makes the `Gate`, and it gives it to `checks_criteria.red` as an argument; the polish pass's check of the criteria (`polish_done.run_of`) and a landing's (`checks_judge.criteria_run`) call `checks_criteria.red` in the process that holds the landing's place, which `checks_place.inside` does not see (it reads the parents only), so they give no `Gate` and take no second place. The docstrings of `checks_gate.py`, `checks_line.py`, `checks_wanted.py`, `checks_lend.py` and `checks_place.py` say the new rule. Files: those, `src/lem/app/landing/fence_run.py` where it names the load. Tests: the cases of criteria 1 to 3 in `tests/unit/landing/`; the files the change makes false, `test_spacing.py` (removed: its rule goes, a line under `## The bar`), `test_two_counts.py`, `test_lent_place.py`, `test_places.py`, `test_browser_place.py`, `test_test_run_limit.py` and `machines.py` where they set or read `load.start`.
2. **The words and the records of a wait** (criteria 2, its words, and 6). `checks_said.Wait` of `src/lem/model/landing/checks_said.py` says a place or a turn, never the load: `starts`, `said`, `level` and `counted` lose their load words, and a test run that waits behind another says "waits for its turn". The journal's record keeps the form of 0.4.30 (O1a, O16a): `wait_of` and `serial_of` of `src/lem/app/landing/checks_waits.py` write `reason` "load" for a wait for a place and for the serial lock, as today, with `load` the load now and `start_below` 0, the form the release before writes on a Mac whose `load.start` is 0, so that `shown` of 0.4.30 finds both keys and its words read "when a place is free". `CheckWait` of `src/lem/records/journal/landing.py` keeps every key and each `Literal` value, so a wait of the release before with the reason "load" and no `held` still reads; `shown` of this release reads it. The board keeps a line for such an old wait (`checks_wait` of `src/lem/board/views/telling.py`, `waits_for` of `src/lem/board/views/activity/tell_landing.py`): it says what the old wait said, and a wait this release writes never reaches it. The deny line of `src/lem/hooks/load_fence.py` says the run waits for a place, with no load. Files: those. Tests: a `CheckWait` of 0.4.30's form with the reason "load" and no `held` shows on the board's two lines; a wait this release writes decodes in the types of 0.4.30 (`tests/unit/landing/test_two_counts.py` holds that form of test for the queue file) with each key `shown` of 0.4.30 reads; no line of a wait for a place or a turn names the load.
3. **The settings, the hook and the doctor** (criteria 4 and 5). `LOAD_SLOTS` is 1 in `src/lem/settings/machine.py` and in the hook's copy in `src/lem/hooks/load_fence.py`. `load.start` still loads with any number of 0 or more, Lem does not change it, and nothing reads it, as `[handoff]` (`Handoff` of `machine.py`); its `description` and the class's docstring say so. With `slots = 0` the hook holds no command at any load (O13a), and reads `start` no more. `lem settings show` (`src/lem/settings/show.py`, `LoadNow`) gives the load now, the cores and the places of each count, with no `gate`. The doctor's row `load gate` (`src/lem/cli/doctor/machine_rows.py`, named in `machine_parts.py`) becomes a row of the count of places, with `lem settings set load.slots N --machine` as its line and, for `slots = 0`, that no count holds the runs (O5a); a `machine.toml` that names `[load] start` gets a note row as `[handoff]` has in `src/lem/cli/doctor/old_settings.py`. The row `test commands` (`src/lem/cli/doctor/project_rows.py`, O14a) and the comment of `tests` in `src/lem/app/init/template.py` (O15a) say a test run waits for a place of the test runs, and nothing of the load. Files: those. Tests: a home with no `[load] slots`, one with `slots = 3`, and one with `[load] start = 40` against `lem settings show`, `lem doctor` and the hook; the files the change makes false, `tests/unit/settings/test_load.py`, `test_set.py`, `test_init.py`, `doctor/test_command.py` and `tests/hooks/test_fence_team_file.py`, whose guards of other rules stay.
4. **The documents** (criterion 7). The bullet "Landings run in parallel" of `docs/rulings/rulings.md` (lines 240 to 244) keeps its first words and says that a counted place decides when checks and a task's test runs start and that the load does not; its sentence on the minute between landings goes (O7a); it keeps `[checks] tests` and the day 2026-11-30, which `tests/unit/guides/test_rulings.py::test_the_load_gate_holds_a_tasks_test_runs_by_the_ruling_of_2026_11_30` needs, and adds 2026-12-12 (O17a). `docs/settings.md` (the rows `load.start` and `load.slots`, lines 343 and 344), `docs/flow.md` ("Many tasks at once", lines 236 to 262: 1 place each by default, no load and no 60 seconds), `skills/lem/SKILL.md` (lines 96 to 98, "for the load or for the gap between landing starts"), `skills/lem/stages/land.md` (lines 145 to 149), `skills/lem/stages/init.md` (line 184), `skills/lem/harness/claude-code/task-session.md` (line 127), and the docstring of `src/lem/board/duties/queue.py` where it says "load line" as a reason: each says a run waits for a place or its turn, with 1 place each by default, and names no load and no spacing. Build the site and look at each changed page at the widths `AGENTS.md` names.

## Decisions of the plan

- "At once" in criteria 2 and 3 is at the run's next look, within 15 seconds (`LOOK`), with no new wake path (O6a, O11a, taken by the owner's Approve).
- The load part is the count in `places.log`, at most 1 held of each kind, with no CPU share and no run of the probe (O8a, O9a, taken by the owner's Approve).
- A wait this release writes keeps `reason` "load" for a place and the serial lock, with `start_below` 0: the form 0.4.30 writes with `load.start = 0`, which its `shown` and its board read as a wait for a free place (O1a, O16a; the two-release rule of `AGENTS.md`).
- `lem criteria red` takes one place of the agents' test runs for its whole run, not one for each test command: its two sides run one after the other in one process (O10a).
- `load.last` is no longer written or read, and no step removes a file of it from a home: the release before reads it only for its own spacing.

## Not verified

- The share of the CPU at a load of 40 or more: the bar is the count of `places.log` (O8a).
- A Mac other than the owner's: the default of 1 rests on his Mac's 10 cores and his pick.

## Items to file

The builder of task 3 files both, in `docs/backlog/`, by rule 6 of its standing rules.

- The queue duty (`src/lem/board/duties/queue.py`) starts a queued task only when no run waits, and with places held 114 and 105 minutes of about 125 a queued task may wait for hours (O2a).
- Test runs outside the count (`src/lem/app/landing/checks_outside.py`): a test behind `bash -c`, a script or `make test` takes no place (O3a).
