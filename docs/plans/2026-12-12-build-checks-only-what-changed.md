# The build checks only what changed

careful: yes, because the task changes which checks run before the landing and the polish pass's run of the criteria's tests, so a defect could reach the topic "A pull request says green when it should not: a check failed"; the landing's own check (`checks.commands`) and the check of the criteria stay as they are, and the plan holds that.

## Acceptance criteria

Size: full, because the change touches the standing rules of three agents, Lem's `AGENTS.md`, one module of the landing and a docs page, and a slip in the gate around the criteria's tests reaches a careful topic.

1. A builder that writes the code of a plan's task checks only what it changed: the tests of the code it changed and of that code's direct callers, and the formatter, linter and type checker the project's AGENTS.md names; it runs no whole test folder unless the project's AGENTS.md asks for one, and what that leaves out, the landing's checks and the project's later runs catch. In Lem, a builder that changes the polish pass's module runs the tests of that module and of its callers, and not the whole unit or journey suite.
2. The agent that writes the tests runs the tests its steps name, its own test files and, on a break of the change, the tests of the changed code and of its direct callers, and the formatter, linter and type checker the project's AGENTS.md names on its own files alone, and leaves the full checks to the landing. In Lem, a tester that adds tests/unit/landing/test_polish_run.py runs that file, and ruff and pyrefly on that file, and not --level gates.
3. The polish pass runs the criteria's tests before its changes and after them, as today, and otherwise checks only the files it changed: the tests of that code and of its direct callers, and the formatter, linter and type checker on those files; it never runs a whole test folder or the full checks, which the landing runs after it. In Lem, a pass that corrects one docstring in the polish pass's module runs ruff and pyrefly on that file and the tests of that module, and not `--level gates`.
4. When none of a task's criteria has a test to run, the end of the polish pass waits for no place on the machine, and still checks the criteria against the plan and records that they held with no test run; when a criterion has a test, the end of the pass waits its turn for a place, runs that test, and frees the place.
   1. Task export-notes: the polish pass made 2 commits, and no criterion has a test.
   2. Another task's landing holds the one place of the Mac.
   3. The pass ends at once, with no wait, and the task goes on to its checks.
   4. With one criterion that has a test, the pass waits for the place, runs that test, and frees the place.
5. The landing's check does not change: the commands of `checks.commands` and the check of the criteria run on the final base as today, whatever the builders, the tester and the polish pass ran before them.

## How it works

```mermaid
flowchart TD
  A["The polish pass ends: lem land polish --done"] --> B{"Did the pass commit?"}
  B -->|"no"| C["The criteria are checked against the plan, no run"]
  B -->|"yes"| D{"Do the criteria name a test?"}
  D -->|"no"| E["The run holds with no test and takes no place"]
  D -->|"yes"| F["Wait for a place, run the tests, free the place"]
  E --> G["The landing's checks run whole"]
  F --> G
  C --> G
```

## Tasks

1. **The polish pass takes a place only for tests** (criteria 4, 5). In `src/lem/app/landing/polish_run.py`, `run_of` passes the gate (`checks_gate.Gate.passed`, freed by `gate.freed`) only when the criteria the run will check name a test; the call of `checks_criteria.red` and of `checks_again.at_done` stay for every pass with a commit, so the run is still checked and recorded with no test. The test list is `checks_red.tests_of(context.record.task.criteria.criteria)`, of the record `polish_done.finished` passes (the one `taken` gives): it is the list `checks_criteria.red` runs, since `checks_plan.verified` gives that record's criteria or refuses, and `red` verifies once, after `checked`, as today. No second call of `verified` or of the plan's read before the gate: it would read the plan twice on each pass with commits and put the plan's refusal before `checked`'s. Correct the docstrings that name the polish pass's place (`polish_run.py`, the first lines of `checks_gate.py`). Files: `src/lem/app/landing/polish_run.py`, `src/lem/app/landing/checks_gate.py`. Tests after: the run's shape decides where its test belongs, and the tester judges by rule 2 whether criterion 4 reaches a topic.
2. **The agents check only what they changed** (criteria 1, 2, 3, 5). Rule 4 of `agents/lem-builder.md` says what criterion 1 says, in the words of step 4 of `skills/lem/prompts/small.md` where they fit (no whole test folder or level unless the project's `AGENTS.md` asks for one). `agents/lem-tester.md` gives the tester its own rule 4 in place of the builder's: the tests its steps name (its own test files, and on a break the tests of the changed code and its direct callers, as "The break first" says), and the formatter, linter and type checker on its own files alone, and no full gates (criterion 2); its list of standing rules names it. That rule keeps rule 4's command lines word for word, for every test the tester runs, in run 1, the break first and the repair run: each test as `lem fence -- COMMAND`, and a `checks.serial` test through the brief's `lem serial` line (the load fence's hook, `src/lem/hooks/load_fence.py`, denies a bare test command at a count, and a count of none lets it by uncounted). `skills/lem/prompts/landing-polish.md`, its paragraph on the runs, says what criterion 3 says, in place of rule 4 of the builder's file and with no exception for the project's `AGENTS.md`: the pass never runs a whole test folder, a level or the full checks, also where `AGENTS.md` asks a builder for one; it keeps rule 4's `lem fence` and `lem serial` lines for each test it runs. The landing jobs' line of `agents/lem-builder.md` says that the polish pass's file gives its checks in place of rule 4, as the fast track's line says of `prompts/small.md`. The loop of Lem's `AGENTS.md`, "Checks", says the same for this repository: a builder of a lead's plan, like the fast track's, runs the test files of what it changed and of its direct callers and the gates, never a whole folder; the tester and the polish pass run no `--level gates`, but the tools of `tests/gates.py` that check a file of each kind on their own files alone: `.venv/bin/ruff format --check`, `.venv/bin/ruff check` and `.venv/bin/pyrefly check` on a Python file, `.venv/bin/flake8` (wemake) too on a file under `src/lem`, and `node_modules/.bin/eslint` on a JavaScript file; the lock check and import-linter, which read the whole project, run at the landing (decision 3); the landing runs the fast levels whole and the journey and browser files the diff touches, and the night's full run the rest. `skills/lem/stages/build.md` and `skills/lem/stages/plan.md` already say "the files it changes and their direct callers": change them only where they now say otherwise. Files: `agents/lem-builder.md`, `agents/lem-tester.md`, `skills/lem/prompts/landing-polish.md`, `AGENTS.md`. Tests after: a text for agents, whose test is a real task; the tester writes its `- no test:` lines.
3. **The documents** (writer). `docs/settings.md`, the row of `load.slots`, says that the landings are the checks of a landing or a sync and the polish pass's check of the criteria: after task 1 the pass's check takes a place only when it has tests. `docs/flow.md`, "Many tasks at once", when a sentence there names the polish pass's place. Each other page of `docs/` that says what a builder, the tester or the polish pass runs before the landing.

## Decisions of the plan

- The builders keep the formatter, linter and type checker (the gates in Lem) as the fast track's builder kept them in 086ad2904; only the tester and the polish pass leave the full gates to the landing, as the ask says. It rests on the ask's items 1 and 4, which name the gates only for the tester.
- The polish pass's place follows the tests of the record's criteria, which are the tests `checks_criteria.red` runs (`checks_plan.verified` gives those criteria or refuses before any test runs), so the gate and the run can never disagree: a run with tests always holds a place (the rulings, "Landings run in parallel, and a counted place decides when checks and a task's test runs start").
- A fault that only a full gate shows (an import cycle, a lock out of date: `tests/gates.py`) in a test file or a polish commit is found at the landing's checks, whose repair builder takes it. The ask takes that cost.

## Not verified

- The time this saves: the evidence (`.claude/reviews/2026-12-12/astra-deep-review/limit/evidence/cheap.md`) gives ceilings from past transcripts, which its own text calls untested; the next standard tasks show it.
