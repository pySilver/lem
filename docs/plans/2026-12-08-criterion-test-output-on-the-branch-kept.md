# The review reads what a criterion's test printed on the branch

careful: yes, because the change decides what the review takes as a criterion's proof, which is the topic "A criterion's test is taken as its proof when it is not", and it changes the red record that the review and the pull request read ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the change adds a key to the red record, a field to the review's brief, a rule to the landing's reuse of a run, and a paragraph to the review's prompt.

1. After the criteria's tests run, Lem keeps the last lines each test printed on the branch beside the last lines it printed on the base, even when the branch run passed, in files that stay out of the repository's history.
   1. Criterion 2's test prints `1 skipped` on the branch, with exit 0.
   2. The same test prints `1 failed` on the base, with exit 1.
   3. The run's record names `red/criterion-2.1-branch.log` (criterion 2, its first test), which holds `1 skipped`, and `red/criterion-2.1-base.log`, which holds `1 failed`, both in the task's folder, which git ignores.
2. The review reads each test's branch output beside its base output, and it takes no proof from a test whose branch output shows it was skipped or ran no case.
   1. The brief's `proof` entry of criterion 2 names the base file and the branch file.
   2. The review reads `1 skipped` in the branch file.
   3. Its verdict on that entry says no, with "the test was skipped on the branch" as its why.
   4. The pull request is not green, and its reason for criterion 2 gives the review's why.
3. When the review takes no proof from a test, the pull request's reason gives the criterion, the review's sentence and the test's command (for example "criterion 2: no proof, the test was skipped on the branch (`sh tests/check.sh`)"), and it does not say that the test failed.
4. A run on record from the release before, which keeps no branch output, is not reused by the landing's checks: they run the criteria's tests again, so that the review always reads a branch output.
   1. Task gift-note ran its criteria's tests under Lem 0.4.26 at tip `abc123`; its record has no branch file.
   2. Lem is updated, and the landing's checks start on the same tip, with the same criteria and inputs.
   3. The checks run the criteria's tests again, and the new record names a branch file for each test.
5. After Lem is updated while a task is open, the task's earlier test runs still read with no error, and the older Lem can still read what the new Lem writes.

## How it works

```mermaid
flowchart TD
  A["The check of the criteria runs a test on the branch and on the base"] --> B["The end of each side's output is kept in the task's folder"]
  B --> C["The review reads both ends beside the exits"]
  C --> D{"Did the test run on the branch and fail on the base for its criterion?"}
  D -->|"yes"| E["The verdict says yes: the proof holds"]
  D -->|"no: skipped, nothing collected, another failure"| F["The verdict says no: the pull request is not green, with the review's sentence"]
```

## Tasks

1. **The branch output is kept, and an old run is not reused.** Serves criteria 1, 4 and 5. `src/lem/records/red.py` (`RedTest` takes `branch_output: TaskPath | None = None` beside `base_output`, docstring says a run of the release before has none); `src/lem/app/landing/checks_red_run.py` (`tried` keeps the end of the branch output always, under `red/criterion-N.I-branch.log`, and still keeps the whole output in the kept file when the test fails there; `Side.heard` fills the key of its own side; the module docstring); `src/lem/app/landing/checks_red_words.py` (`tail` takes the side, and the base's name stays `criterion-N.I-base.log`; in the names of `tail` and of `kept_files`, `I` is the test's place among the tests of its own criterion, not among all the tests of the run, so that the first test of criterion 2 is `criterion-2.1` whatever criterion 1 holds, as criterion 1's case names it; `Run.tried` and `kept_files` take that place from one function of `checks_red_words.py`, and the docstrings say so: question 5 of the plan talk); `src/lem/app/landing/checks_judge.py` (`taken` returns None for a run on record that has a test with no `branch_output`); `src/lem/model/landing/checks.py` (`holds` gives `Due` with "the run of the criteria's tests on record keeps no branch output: a run of the release before" when the record's run of the criteria has a test with no `branch_output`, so that checks that passed before an update run again before any review reads that run: `phases.PREPARING` asks `checks.holds` before `review.holds`, and without it `taken` is never reached on that path). Tests: a unit case for `taken` with a run of the old form, a unit case for `checks.holds` that gives `Due` for a passed `Checked` beside a run of the old form and `Held` beside one of the new form, a unit case that reads an old-form `Red` and finds each old key in one the new code writes (`tests/unit/landing/test_green_proof.py` has the pattern at its old-test case), and the journey `tests/journeys/landing/test_checks_red.py` extended to a test that passes on the branch and whose branch file holds what it printed.
2. **The review reads the branch output, and the reason says what the review said.** Serves criteria 2 and 3. `src/lem/app/landing/review_proof.py` (`Proven` takes `branch_printed: str | None = None`, the absolute path of the branch file, beside `printed`); `src/lem/model/landing/green_proof.py` (`OTHER` reads `criterion {0}: no proof, {2} (`{1}`)`, the criterion, the review's sentence and the command, with no word that the test failed; `evidence` digests `test.branch_output is not None` beside the four it digests today; the module docstring says that the branch output is read too, that its words are no part of the digest and whether it was kept is, so that a verdict of the release before binds no new run, and that a clean rebase carries a verdict past a branch output no review read); `skills/lem/prompts/review.md` (the inputs paragraph names `branch_printed`; step 7 tells the review to read the branch output beside the base output, to say no when it shows that the test was skipped or ran no case (a skip, no test collected, deselected, a runner that says it ran nothing), and that an empty branch output shows neither a run nor its absence, so that test is judged from its exits and its base output, as today; and that a `branch_printed` of null says the branch output was not kept, which is no proof: the verdict says no, with that as its why). Tests: `tests/unit/landing/test_review_proof.py` for the new field, `tests/unit/landing/test_green_proof.py` for the new reason text, and for a verdict given on a run with no branch output that is no verdict on the same test with one (its reason is `UNJUDGED`).

## Decisions

- **The branch output is kept as its end, `TAIL` bytes, like the base's**, in one file for each test that each run writes again, so that the files of the runs do not gather. It rests on `checks_red_words.py`: an end of 64 KiB is its guess for the base (2026-12-03), and a runner's summary line (`1 skipped`, `no tests ran`) is at the end.
- **The words stay out of the verdict's digest, and whether the branch output was kept goes in** (`green_proof.evidence`): a verdict is bound to the criterion, the command, the files, the exit on the base and `branch_output is not None`. So a verdict a review gave on a run with no branch file, which is each verdict of the release before, binds no run the new code writes: after an update, a task whose review said yes before it gets that test's `UNJUDGED` reason and is not green until a new review, the safe side that the docstring of `green_proof.py` already takes for an exit on the base that changed (question 1 of the plan talk). The words stay out, since they change from run to run (times, paths) and would drop every verdict at each run. The option it was priced against, a review made due by `review.unmet` when a verdict is missing, adds a review round for each such case and for each changed exit on the base too, and is not taken. Its cost: a task that crosses the update after its review is proposed not green once.
- **A clean rebase carries the review and its verdicts to the new run** (`review_cover.covers`, `carry.source`): the branch output of the run on the rebased tip is read by no review. A test that the branch's own code ran before the rebase is skipped after it only when the base brought the cause (a runner's setting, a skip of the base's own), and the docstring of `green_proof.py` gives the same limit for the base's words. This plan does not change it.
- **A run on record of the old form is run again, not judged without a branch output.** The other way, a review that says no for a missing branch file, would leave the request not green with a repair that the landing undoes by reusing the same run. This holds for checks that passed before the update too: `checks.holds` makes them due again, since a passed `Checked` record alone would send the old run to the review (question 2 of the plan talk). It rests on criterion 4, whose aim is that the review always reads a branch output. Its cost: the landing's checks (all their commands, not only the criteria's tests) run once more for each task that crosses the update in `preparing`.
- **No rule of Lem's code reads a runner's words.** Whether a test ran on the branch is the review's judgment, as whether its failure on the base shows the change's absence is today; `checks_red.py` keeps no rule that knows a language or a test runner, as the ask says.
- **An empty branch output takes no proof away.** A test that ran and passed may print nothing (`grep -q` in `tests/journeys/landing/test_checks_red.py` and `tests/journeys/test_task_proofs.py`), so step 7 of `review.md` says that an empty branch output shows neither a run nor its absence, and the review judges that test from its exits and its base output, as today. The developer persona asked for the other way; the dialectic found that it refuses a valid proof (decision 9 of the task's log).
- **No text comes from sadensmol/skills**, so `NOTICE` does not change.
- **No document of `docs/` describes the proof's files**, so there is no documentation task: `docs/pull-request.md` names the checks and the base commit only.

## What it will not verify

- Whether a real review, given a skipped test's branch file, says no: that is the prompt's text, and its test is a real task. The unit tests hold only that the brief gives the file.
- The branch output of a run after a clean rebase, which the carried review did not read (Decisions).
