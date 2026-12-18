# build-repair

Read this part when `lem criteria red` refuses a test of the tester's because it passes on the base
commit too or does not start there ("The report" of `stages/build.md`), and at no other time. The
tester gets one run more to repair such tests, for the whole task: "The tester gets one more run to
repair it, then the stop" (the owner, 2026-12-10). After it, go back to "The report".

## Which tests

The refusal names its first test with a problem only. Read every test of the run, each with its
`problem`, from `task.criteria.red.tests` in the task's `task.json`
(`.lem/state/tasks/SLUG/task.json`), and take each test of the tester's whose problem is that it
passes on the base commit too or does not start there. When it passes on the base too, its problem
names each file of its line that the branch changed, and a test file of the tester's is always
among them: that alone is no fault of the line. The line is at fault only when a file it names
carries the change and not the test, or when it lacks a file of the run's `run_without` that the
test needs. You correct such a line first, as "The report" says, and take the test only when the
check refuses it again with its line corrected. A test whose line has no such fault takes the
repair run at once.

A test that fails on the branch is no test of the repair run: its `problem` names the branch
failure only, though the record keeps its exit on the base (`on_base`). It goes the way of step 5
of `stages/build.md`, or, when it passes in the task's worktree only, it needs `checks.setup`, as
"The report" says. When such a test of the tester's has an `on_base` of 0, or of 126 or 127, its
repair brings it to the same refusal: repair it first, and start the repair run at the check after
that repair, so that the repair run takes each test only once it passes on the branch.

## The repair run

One run, at the first check whose record has such a test and no repair that "Which tests" puts
first, for every such test of that check's record. Read `reports/tests-repair.md` when it is
there. The run is done only with the tester's final result and replacement line for each
refused test, a deletion too. With a draft marked `Unfinished` or a missing result, keep its
facts as `stages/build.md` says. Let a live tester finish, else take the missing report as
`prompts/session.md` says. With the final report take "When it replies", or "After the repair
run" if you applied those lines and ran the check.

Start the tester (`lem-tester`) through `spawn-builder`. Its brief has the lines of the tester's
briefs of `stages/build.md`, with the report file `reports/tests-repair.md`, and adds:

- the line `the repair run`;
- each refused test with its criterion, its line in the plan and the check's `problem` word for
  word;
- the refusal's line as the check printed it;
- the run's `run_without`, when it names a file;
- the job in one sentence, so that a project's own tester that knows only runs 1 and 2 can do it:
  delete each refused test whose criterion rule 2 of "The rules of a test" gives no test (no
  silent break of a topic or a compatibility rule, and, for a criterion that is no bug's fix,
  no one journey of a main path) and give it the line `- no test: REASON`, make each other one
  fail on the base commit for its criterion's reason (rule 1), change no file of the application, and report
  each test's old line and new line.

As it starts, run `lem --repo WORKTREE task span SLUG builder start --job "the tests"`, and when it
replies, the same with `end`.

## When it replies

Read `reports/tests-repair.md`. Replace each refused test's line under its criterion in the plan
with the new line the report gives for it, and keep every other line. Commit that, and run
`lem criteria record SLUG` and then `lem criteria red SLUG` again.

## After the repair run

A test of the tester's that the check refuses because it passes on the base commit too or does
not start there, a repaired one or any other, gets no other agent once its line holds no fault of
"Which tests" (a fault of its line you correct first, as there): trip the breaker with the cause
`criteria` (`stages/breaker.md`). The second check replaced the record and the output files of the
first, so its document holds each refused test with its criterion, the first check's `problem`
and refusal's line from `reports/tests-repair.md`, and the second check's `problem` from the
record and refusal's line as the check printed it. For a test that was not in the repair run, it
says so in place of the first check's lines. The owner's help says who edits the test.

A test that fails on the branch after the repair run goes the way of step 5 of `stages/build.md`.
