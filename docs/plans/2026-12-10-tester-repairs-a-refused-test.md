# The tester repairs a test that the check of the criteria refuses

careful: yes, because it changes what follows when a criterion's test passes on the base commit too, which the owner's topic "A criterion's test is taken as its proof when it is not" names, and it changes the words of his tester ruling in `docs/rulings/rulings.md`.

The owner's answer of 2026-12-10, in the Inbox thread "Check of the 10 PRs Codex merged", to "What
should happen when a tester's test also passes on the old code?": "The tester gets one more run to
repair it, then the stop".

## Acceptance criteria

Size: full, because the build gets a new run of the tester between the check of the criteria and the breaker, the tester's own text gets that run, and a ruling of the owner changes its words.

1. When `lem criteria red` refuses a test of the tester's, because it passes on the base commit too or does not start there, the lead starts the tester one more time to repair that test, and the build goes on without the owner.
   1. Criterion 2 of a task has the tester's test `test_report_keeps_whole_dates`.
   2. `lem criteria red` refuses it: the test passes on the base commit too.
   3. The lead starts the tester's repair run, with the test, its criterion and the last line of the check.
   4. The tester changes the test, so that it fails on the base commit and passes on the branch.
   5. `lem criteria red` takes the test, and the task goes on to `ready` with no stop.
2. When `lem criteria red` refuses a test of the tester's again after the repair run, the lead trips the breaker with the cause `criteria`, and its document holds the test, its criterion and the last line of each of the two refusals.
   1. The repair run of criterion 1's case ends, and `test_report_keeps_whole_dates` still passes on the base commit.
   2. `lem criteria red` refuses it a second time.
   3. The lead starts no other agent for the test, and trips the breaker with the cause `criteria`.
   4. The owner reads the document with both refusals, and his help says who edits the test.
3. The owner's ruling in `docs/rulings/rulings.md` and every instruction Lem gives its agents say one rule: the tester runs at most twice for a task, plus one repair run for all the tests the check of the criteria refused, and when the check refuses a test after that repair run, the task stops.

## How it works

```mermaid
flowchart TD
  A["The lead runs the check of the criteria"] --> B{"A test of the tester's refused: it passes on the base commit too or does not start there?"}
  B -->|"no"| R["The task goes on to ready"]
  B -->|"yes"| C{"The tester had its repair run already?"}
  C -->|"no"| D["The tester's repair run changes the test"]
  D --> A
  C -->|"yes"| E["The breaker trips with the cause criteria"]
```

## Tasks

1. **The build, the plan and the tester say the repair run.** `skills/lem/stages/build.md`:
   - "You coordinate": the tester starts in at most two runs for a task, and one repair run more
     when the check of the criteria refuses a test of its own (`stages/build-repair.md`).
   - Step 5, its sentence "no agent of the build edits a test after the tester's run 2": it says
     the tester's last run, and that the repair run takes only a test that the check of the
     criteria refuses, so a pick that the test is wrong still trips the breaker (question 5).
   - "The report", the paragraph that today trips the breaker at the first refusal of a tester's
     test (the sentences from "A test of the tester's that the check refuses" to "The owner's help
     says who edits the test"): one line, that a test of the tester's that the check refuses
     because it passes on the base commit too or does not start there takes
     `stages/build-repair.md`, read only then (question 8). A test line that names a file of the
     change, or lacks a file of `run_without`, stays the lead's to correct here, before any repair
     run, as today.
   - Step 7 ("Go on to The report") and the part "the tests" of the report: the repair run's
     report is one of the tester's reports, and "the tests" names each test it repaired and why.
   `skills/lem/stages/build-repair.md`, new: the one path of a refused test of the tester's, which
   only a refusal reads (`AGENTS.md`, "Rules for a change here": a part that only one path reads
   is a file of its own; question 8). It says:
   - **Which tests.** The refusal of `lem criteria red` names its first test only (`failed` in
     `src/lem/model/landing/checks_red.py`). The lead reads every test of the run, each with its
     `problem`, from `task.criteria.red.tests` in the task's `task.json`, and takes each test of
     the tester's whose problem is that it passes on the base commit too or does not start there
     (question 1). A test that fails on the branch is no test of the repair run: it goes the way of
     step 5 of `stages/build.md`, or to `checks.setup` when it passes in the task's worktree only,
     as "The report" says (question 3).
   - **One repair run**, at the first check that refuses such a test, for all of them. Its brief
     has the lines of the tester's briefs (the worktree, the plan, the report file
     `reports/tests-repair.md`), the line `the repair run`, each refused test with its criterion,
     its line in the plan and the check's `problem` word for word, and the run's `run_without`
     when it names a file. It also says the job in one sentence, so that a project's own
     `lem-tester` that knows only runs 1 and 2 can do it: make each refused test fail on the base
     commit for its criterion's reason (rule 1 of "The rules of a test"), change no file of the
     application, and report each test's old line and new line (question 7). Its span is the
     tester's (`--job "the tests"`).
   - **When it replies**, the lead replaces each refused test's line under its criterion with the
     new line the repair report gives for it, keeps every other line (question 4), commits, and
     runs `lem criteria record` and `lem criteria red` again.
   - **After the repair run**, a test of the tester's that the check refuses because it passes on
     the base commit too or does not start there trips the breaker with the cause `criteria`
     (`stages/breaker.md`). The second run replaces the record and the output files of the first
     (`with_red` in `src/lem/app/landing/checks_criteria.py`, `End.write` in
     `src/lem/app/landing/checks_red_words.py`), so the document takes the first check's line of
     each test from `reports/tests-repair.md` and the second check's line from the record; for a
     test that the first check took, it says so in place of the first line (question 2). The
     owner's help says who edits the test. A test that fails on the branch after the repair run
     goes the way of step 5 of `stages/build.md` (question 3).
   `skills/lem/stages/plan.md`, the sentence of `## Tasks` on the marks ("The tester starts by
   these marks, at most twice whatever the count of tasks"): one time more for the repair run of
   `stages/build-repair.md`.
   `agents/lem-tester.md`: the opening paragraph's "You start at most twice for a task" names the
   repair run as a third, and a numbered item 3, **the repair run**, says what it does: for each
   refused test, read the refusal; a test that passes on the base commit too is rewritten by rule 1
   of "The rules of a test" so that it fails on the base for the criterion's reason, and a test
   that does not start on the base is moved or rewritten so that it starts there and fails on an
   assertion; run each repaired test on the branch and read that it passes; change no file of the
   application, commit the repaired tests, and run no check of the criteria. "Your report" names,
   for the repair run, each refused test with the check's `problem` word for word, its old line,
   its new line, and what changed (questions 2 and 4). Serves criteria 1, 2 and 3. Tests after:
   stage texts have no test (`AGENTS.md`, "Checks"). Files: `skills/lem/stages/build.md`,
   `skills/lem/stages/build-repair.md`, `skills/lem/stages/plan.md`, `agents/lem-tester.md`.
2. **The owner's ruling says the repair run.** `docs/rulings/rulings.md`, the bullet "On the
   standard track a tester, `lem-tester`, writes the tests", under "The plan, the build and the
   tests": its words "the tester starts at most twice for a task" change to say the repair run and
   the stop after it, with his words "The tester gets one more run to repair it, then the stop"
   and his day 2026-12-10 beside 2026-12-08. A ruling that changes a part of another changes that
   bullet's words (`AGENTS.md`, "Rules for a change here"). Serves criterion 3. Files:
   `docs/rulings/rulings.md`.
3. **The check's refusal sends its reader to the stage.** `src/lem/model/landing/checks_red.py`,
   `failed`: its `fix` says "a builder repairs the test or the plan, and runs the check again",
   and its docstring says the same, which the build stage contradicts once a tester's test goes to
   the repair run (question 6). The `fix` says to repair the test or its line as the stage that
   runs the check says, and to run the check again; the check is never edited to pass. The fast
   track's builder reads the same `fix` and repairs its own test, as today. Serves criterion 3.
   Tests after: the change is the words of a message, which rule 5 of "The rules of a test" keeps
   from a test; the tester's run 2 writes its line. Files: `src/lem/model/landing/checks_red.py`.

## Decisions

- **Both reasons of the refusal take the repair run.** His question named a test that passes on
  the old code; the refusal of `lem criteria red` has a second reason, a test that does not start
  on the base commit, which the same paragraph of `stages/build.md` sends to the breaker today.
  Both are a test that does not prove its criterion, and the tester can repair both by rule 1 of
  "The rules of a test". Rests on the ask's words and on that paragraph.
- **One repair run for the task, not one per criterion.** "one more run" is one run; it repairs
  every test that one check refused. A test that the check refuses after it stops the task, also a
  test of another criterion. Rests on his words.
- **A test that fails on the branch keeps step 5.** A test of the tester's that fails on the branch
  shows a fault of the code, which a builder repairs (`stages/build.md`, step 5); his answer is
  about a test that passes on the old code. Step 5's pick "the test is wrong" still trips the
  breaker: that is a dispute between a builder and the tester that the ladder settled, not a
  refusal of the check, and his question did not name it. Step 5's one sentence on the tester's
  run 2 says its last run, so that it agrees with the repair run (question 5).
- **The tester runs once, for task 3.** Tasks 1 and 2 change sentences of stage files, an agent
  file and the rulings, and `AGENTS.md` ("Checks") says that a change to a stage file has no test:
  its test is a real task. Task 3 changes the words of a message of the app, a code task "tests
  after", so the tester's run 2 starts for it by the marks; rule 5 of "The rules of a test" keeps
  a message's words from a test, so its line is likely `- no test:` (question 6).

## Not verified

- The repair run in a real task: a stage text has no test, so the first task whose tester's test
  is refused shows it.
