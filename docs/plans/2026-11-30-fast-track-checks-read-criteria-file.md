# The landing's checks take the test lines of the criteria file

careful: yes, because it changes which test line the landing takes as a criterion's proof ("A criterion's test is taken as its proof when it is not") and lets the landing write the criteria into the task's record ("A pull request says green when it should not: … an acceptance criterion changed", "A task's record is lost or wrong: … its approved criteria"): task 1 makes `lem land checks` record the criteria file's lines before its commands.

## Acceptance criteria

Size: full, because the change reaches the landing's proof of the criteria on both tracks and a careful topic.

1. When only a test line of a fast-track task's `criteria.md` differs from the record, `lem land checks` takes the new test line into the record before its long commands, and its whole run uses the new line, with no `lem criteria record` by anyone.
   1. Task server-start-wait-holds-under-load has criterion 1 with the test file `src/lem/board/start.py` in the record.
   2. A repair builder changes that test line in `criteria.md` to `tests/unit/board/service/test_repairs.py`, and leaves the words of criterion 1 as they are.
   3. `lem land checks` starts, and the record holds `tests/unit/board/service/test_repairs.py` before the first long command runs.
   4. The red check of criterion 1 lays `tests/unit/board/service/test_repairs.py` over the base, not `src/lem/board/start.py`.
2. When only a test line of the plan at the branch's tip differs from the record, `lem land checks` takes it the same way: a lead changes the test line of criterion 2 in `docs/plans/2026-11-30-export-notes.md`, commits it, and the next checks run with that line and no refusal that asks for `lem criteria record`.
3. When the words of a criterion in `criteria.md` or in the plan differ from the approved text and no record holds the change, `lem land checks` refuses with `criteria-differ` before its long commands, on both tracks, and the record keeps the text it had: criterion 1 "the export keeps the notes" changed to "the export keeps the notes in their order" stops the checks within seconds, not after 30 minutes.

## How it works

`lem land checks` reads the task's criteria file before anything else runs: the plan in the worktree for a task that has one, else `criteria.md` in the task directory. It takes that file through the same read and the same refusals as `lem criteria record`, and writes the record only when what it read differs from it. The rest of the step goes on with the record it wrote. The start of the polish pass, which comes before the checks on the standard track, takes the file the same way.

```mermaid
flowchart TD
  A["lem land checks starts"] --> B{"A run is due and has a command?"}
  B -->|"no"| X0["Refused as today"]
  B -->|"yes"| C["Read the criteria file as lem criteria record reads it"]
  C --> D{"Its words are the approved ones with each recorded change?"}
  D -->|"no"| X1["Refused: criteria-differ, the record stays as it was"]
  D -->|"yes"| E{"The file differs from the record?"}
  E -->|"no"| G["No write, no Activity line"]
  E -->|"yes"| F["The record takes the file's criteria and their test lines"]
  F --> H["The tree, the polish pass, the load gate, then the long commands, all on the new record"]
  G --> H
```

## Tasks

1. **`lem land checks` takes the criteria file before its long commands** (criteria 1, 2 and 3). In `checks_ready.ready`, after `checks.decide` and before `checks_criteria.inputs` and `checked` (whose precondition reads the criteria's test lines), Lem reads the task's criteria as `lem criteria record` does (`show.shown_of`: the plan at `task.plan.path` when the record names one, which is the file `checks_criteria.inputs` names and `checks_plan.verified` reads, else the plan by `where.plan_of`, else `criteria.md`; `show.source` takes that order, so that `lem criteria record`, this read and the compare at the tip read one file even when the plans folder holds an older and a newer plan of the task; `plan.standing` refuses a change of words with `criteria-differ`, a wrong track, a missing source), and writes the record through `decisions.writing.committed` only when the kept criteria (`size`, `why`, `criteria`, `how`, `digest`) differ from the record's. A write adds the same `CriteriaNoted` "recorded" line as `lem criteria record`. `ready` gives back the record it ends with, and `checks_step.act` goes on with a context that holds it, so that the mark of the contract, the `criteria_digest` of the run and `Judgment.reread` (`checks.moved`) all start from the new record and no run is thrown away as `contract-moved` for the step's own write. The read and the write are one function of the landing, which the start of the polish pass calls too: on the standard track the pass comes before the checks (`phases.PREPARING`), and its `--done` compares the plan at the tip with the record (`polish_done.run_of`, through `checks_plan.verified`, with commits or without), so a test line a lead committed after the build's last `lem criteria record` would meet a refusal that asks for that command before the checks could take it. `polish.started` takes the file before it keeps the pass's start, and writes that start over the record the take gave back, not over the one the step read. The journey helpers that put test lines straight into the record (`criteria_tests` in `tests/journeys/landing/test_checks.py`, and any other the run shows) write them into the criteria file, which is now the source the checks read. A case for criterion 2 commits a new test line in the plan after the last record, and runs the polish pass and then the checks with no `lem criteria record`. Files: `src/lem/app/criteria/show.py`, `src/lem/app/landing/checks_ready.py`, `src/lem/app/landing/checks_step.py`, `src/lem/app/landing/polish.py`, `tests/journeys/landing/test_checks.py`, a case file under `tests/unit/landing/` or `tests/journeys/landing/` for criteria 2 and 3.
2. **The landing's texts say what the checks now do.** `skills/lem/stages/land.md`: the checks step (the bullet "Each criterion's tests pass on the branch and fail on the base commit", near line 189) says that the step first takes the criteria file's test lines into the record and refuses a change of words with `criteria-differ` before any command; the list of refusals that go to the repair builder (near line 221) names `criteria-differ`, on both tracks, whose builder puts the words back to the approved ones with each recorded change (`lem decisions changes SLUG`) and changes none; a criterion that must change stays the owner's, as the text says. `skills/lem/prompts/landing.md`, "The repair of a failed check", "A criterion's test": the builder names the test under the criterion in the plan, or in `criteria.md` on the fast track, and the next checks take the new line themselves. A sweep of `docs/*.md`, `skills/lem/stages/`, `skills/lem/prompts/` and `agents/lem-builder.md` for another sentence the change makes false (one that says a repair's new test line needs `lem criteria record`, or that the landing compares the plan only after its commands). Files: `skills/lem/stages/land.md`, `skills/lem/prompts/landing.md`, and what the sweep finds.

## Decisions

- **The step reads the criteria once, in `ready`, before the load gate.** It rests on criterion 3, "within seconds": the gate can hold a run for many minutes on a loaded machine (the gate was closed at a load of 49.5 against 40 when this plan was written, `lem settings show`, 2026-11-30), and a read after it would refuse a change of words only after that wait. An edit of `criteria.md` after the read is not taken by that run, and it makes no run due by itself: `checks.holds` compares the run's digest with the record's, and the edit changes neither (a plan's edit is a commit, which moves the tip and does). The record and the pull request keep the lines the run proved, so no green comes from a line nobody proved, and a change of words there reaches no text the landing shows. In the flow nobody edits the criteria while the checks run: a repair builder starts after a run that failed, and the next run is due then anyway, and takes the edit.
- **No write when the file matches the record.** A run of the checks on unchanged criteria writes nothing and adds no Activity line, so a plain rerun leaves the record and the board as they were.
- **The read of a plan is the worktree's file at the path the record names (`task.plan.path`), as `lem criteria record` then reads it too**, and not the tip's (`git show TIP:PLAN`, which `checks_plan.verified` reads). A plan edited and not committed is recorded and then refused by the dirty tree of `checked`, the same step; the next run, on the committed plan, reads it again. So the record never stays on a line that no commit holds past a run that passes.
- **`lem criteria red` run alone keeps the read it has; the polish pass takes the file at its start.** The build runs `lem criteria record` right before `lem criteria red` (`stages/build.md`, "the criteria"), so that run meets no file that differs from the record. A lead's commit after that record reaches the polish pass first on the standard track, so the pass's start takes the file as the checks do. The pass itself may not touch the contract (`polish.frozen`, refused at `--done` by `polish.kept_back`), so its `--done` meets the record its start wrote.
- **No new record form.** The write is the one `lem criteria record` makes (`show.kept` and `CriteriaNoted`), so the two-release rule of `AGENTS.md` is not reached.

## What this plan does not verify

- The 30 minutes of the real run of server-start-wait-holds-under-load: the cases run the step with short commands, and a case shows that the record changed before the first command, which is what the 30 minutes depended on.
