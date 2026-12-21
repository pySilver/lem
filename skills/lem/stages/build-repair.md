# build-repair

Read this part for a test of the tester's that passes on the base too, does not start there
or fails for the wrong reason (`proof: no` in `stages/build.md`). "The tester gets one more
run to repair it, then the stop" (the owner, 2026-12-10). That is one run for the whole
task. A change to a protected test or its command takes the breaker with the cause
`criteria` instead. Give the test, the failure and the correction it needs.

## Which tests

Before the code, take the wrong failures from the tester's report and go to "The repair run".
After the code, take each `proof: no` from your read, even when the check passed. The
check names only its first refusal. Read every test of the run, each with its `problem`,
from `task.criteria.red.tests` in the task's `task.json`
(`.lem/state/tasks/SLUG/task.json`), and take each test of the tester's whose problem is that it
passes on the base commit too or does not start there. When it passes on the base too, its problem
names each file of its line that the branch changed, and a test file of the tester's is always
among them: that alone is no fault of the line. The line is at fault only when a file it names
carries the change and not the test, or when it lacks a file of the run's `run_without` that the
test needs. You correct such a line first, as "The report" says, and take the test only when the
check still refuses it or you still read `proof: no`.

A test that fails on the branch is no test of the repair run: its `problem` names the branch
failure only, though the record keeps its exit on the base (`on_base`). It goes the way of step 5
of `stages/build.md`, or, when it passes in the task's worktree only, it needs `checks.setup`, as
"The report" says. When such a test of the tester's has an `on_base` of 0, or of 126 or 127, its
repair brings it to the same refusal: repair it first, and start the repair run at the check after
that repair, so that the repair run takes each test only once it passes on the branch.

## The repair run

Take all the tests that need repair together. Read `reports/tests-repair.md` when it is
there. The run is done only with the tester's final result and replacement line for each
test, a deletion too. With a draft marked `Unfinished` or a missing result, keep its
facts as `stages/build.md` says. Let a live tester finish, else take the missing report as
`prompts/session.md` says. With the final report take "When it replies", or "After the repair
run" if you applied those lines and read their failures again.

Start the tester (`lem-tester`) through `spawn-builder`. Its brief has the lines of the tester's
briefs of `stages/build.md`, with the report file `reports/tests-repair.md`, and adds:

- the line `the repair run`;
- each test with its criterion and its test line. Give the check's `problem` and refusal
  word for word, or your `proof: no` with the lines of the failure. Before the code,
  say that the repaired test must still fail and show why;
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

Read `reports/tests-repair.md`. Before the code, read each new baseline failure and go back
to step 1 with the repaired lines. After the code, replace just those lines in the plan
and commit it. Run `lem criteria record SLUG`, then `lem criteria red SLUG` again. Read the
new output as in "The report".

## After the repair run

After the one repair, a test with any of those failures, even one the tester did not
repair, gets no other agent. Correct a fault of the line first as in "Which tests".
If the test still needs repair, trip the breaker with the cause `criteria`
(`stages/breaker.md`). Give the criterion and test, the first refusal or failure from
`reports/tests-repair.md` (or that it was outside that run), and what failed now.
The owner's help says who edits the test.

A test that fails on the branch after the repair run goes the way of step 5 of `stages/build.md`.
