# build

The lead's second stage. Each task of the plan gets a fresh builder with a context of its own: the
owner's ruling, with no threshold ("I usually start fresh executor for every task.. since
forever", 2026-11-14). One run shows why: with one agent for each of 14 coarse tasks, an agent's
context peaked at 715k tokens at the median, 252k to 967k (mybaze, 2026-09-29/30, from that
project's run notes).

## You coordinate

You write no code, also for a plan of one task. A careful or large plan comes here once its plan
talk is done (`stages/plan.md`, step 3), and its tasks are built like any others. The harness file
says whether a builder can start builders in your agent. When it refuses the start of one, write
the refusal in `report.md`, mark this session as waiting (`mark-waiting`), and say what the owner
must do in one line. Wait for his word.

A builder writes the code of one code task and nothing else. The tests of the code tasks are the
tester's (`lem-tester`), in at most two runs for a task whatever the count of its tasks, plus one
repair run for its own tests that fail on the base for the wrong reason, do not start there
or pass there too (`stages/build-repair.md`).
The documentation task is the writer's (`lem-writer`), in one run. `spawn-builder` starts each with
the agent named, holding its own standing rules, as the harness file says. The plan marks each
code task "tests first" or "tests after" (`stages/plan.md`, step 1); a code task with no mark, as
in a plan the release before committed, is "tests after". The tester's and the writer's briefs
have the lines of a builder's brief of step 2 for their tasks, but the line of code only, the
lines of red by design and the report file, and add what their step says. The tester's brief
also has the rule's one line: a criterion gets a test
only when its change could break silently something a topic of `flow.topics` in `lem --repo
WORKTREE settings show` names, or a compatibility rule that the project's `AGENTS.md` names, or
when it is the one journey of a main path; a bug's fix, only when its bug was silent and reaches
a topic or that rule; and each other one's line is `- no test: REASON` (rule 2 of "The rules of a
test"); and such a criterion gets a new test only
for a break that no test on the base catches: in run 2 (run 1 has no code to break), the tester
breaks the code first in a probe of the branch's commit. A test on the base that fails on
the break makes its line
`- no test: caught by NAME in `FILE`, run with `COMMAND``, with the break kept in
`TASK_DIR/breaks/`. Write out `TASK_DIR` in the brief.

Give every builder, tester and writer these instructions in its brief, the repair run too, even
when the project supplies the agent's rules:

> Only the final write waits until your last act. Start your report at the first choice
> the repository cannot explain or failure another agent could reasonably repeat. Write
> the choice and reason or the attempt and cause at once, before the next try.
> Mark the draft `Unfinished`. Keep each line in the final report even after success,
> and remove the mark. Keep local choices apart from decisions for the owner. If refused
> the write, say the fact at once and return the whole report in your reply.

Read each worker's report on return and, on recovery, before another start. Take a draft's
facts too. When another worker could repeat a failed attempt, put it and its cause in Failed
at once and in that worker's brief, even when a later try worked. Log a decision for the owner
at once ("A choice in the build"). A local choice of how to run a tool goes with its reason
into Settled alone. A draft marked `Unfinished` is no result: take the missing report as
`prompts/session.md` says once the worker has ended.

1. **The tester's run 1, tests first**, before any builder, and only when a code task is "tests
   first": one run for all such tasks. Its brief adds `run 1, tests first` and its report file,
   `reports/tests-first.md`. As it starts, run `lem --repo WORKTREE task span SLUG builder start
   --job "the tests"`, and when it replies, the same with `end`. Its commits come before any code
   commit, and its report names each file red by design with the task whose code makes it pass.
   Before you protect the tests, read each baseline failure in the report against its
   criterion as in "The report" below. A wrong failure goes back to the tester and uses
   the task's one repair run (`stages/build-repair.md`). Copy the test lines to the plan
   and commit them.
   On the first owner-led setup task, show the owner the cases, the baseline output and
   the failure each detects. Take the owner's review through `ask-owner` before the build.
   Keep the answer separate from the
   approval of the criteria. On a task that runs without the owner, name the source of the
   cases in the report and go on. When there are test files, before any product edit run
   `lem --repo WORKTREE criteria record SLUG --protect` for the agreed files.
2. **One builder per code task of the plan**, through `spawn-builder`, in the task's worktree, one
   after the other unless two tasks touch no common file. Two that run at one moment share the
   worktree and its index, so each brief says so: the line `another builder runs: task N, its
   files PATH ...`. Once both ended, `git -C WORKTREE status --short` is empty; a file left over
   goes back to the builder whose task names it. Its brief names, by path:
   - the worktree;
   - the plan file and the task's section, with the acceptance criteria the task serves;
   - when the plan has `## Rules and their places`, each rule whose places its task owns, with
     those places, its search, and that a place of the rule the search missed is its own too,
     named in its report;
   - that it writes code only: the tests are the tester's and the documents the writer's (rules 3
     and 14 of its standing rules), and its code makes pass each test the tester wrote first for
     its task;
   - for each file of run 1 whose task is not built yet, the line `red by design until task N:
     PATH`: the builder leaves that file out of its runs, and its report names it `not run: red by
     design until task N`; the checks before the pull request run it whole;
   - the load, when `load` in `lem criteria approved SLUG` gives numbers: that text in one line,
     which the task's code must hold;
   - what the change is for, in the forms it was settled in: the `## Outcome` of `task.md` (its
     story of Today and After, and its chart), each criterion's case, and the plan's `## How it
     works` chart. They are the builder's contract beside the prose: where its reading of the
     task's section and a story or a chart differ, the story and the chart are right, and it says
     so in its report;
   - the approved mockup, when the line `The approved mockup:` of `directions.md` names one: the
     line `mockup: PATH`, with its absolute path in the task directory. Give the builder each
     choice and withdrawal that reaches its task from `directions.md` at his yes to the criteria.
     The builder follows the screens, words and steps with the product's own data. His choices
     override the mockup. A choice he withdrew binds nobody. Leave out the preview controls and
     **Copy choices**. The version is never evidence of the change, and no picture of it goes
     into the report;
   - the rule files that cover the files it will touch, as `lem rules FILE ...` prints them for
     the files the plan names for the task, and the project's lessons;
   - the other open tasks of Lem whose branches change its files, as `lem --repo WORKTREE task
     overlaps SLUG PATH ...` lists them for the files the plan names for the task (a folder as
     `PATH/`): one line for each task listed, `another open task changes your files: OTHER
     (STATUS): PATH lines FIRST-LAST in FUNCTION, ...`, each file with its `lines` as the command
     gives them (a range with no `function` has no `in`), or `another open task changes your
     files: OTHER (STATUS): not read, WHY` for a task listed with `files: []` and its `why`. With
     none listed, the brief has no such line. The command reads each branch as this machine has
     it, fetches nothing, and names only Lem's tasks, never another branch. The line is a fact for
     the builder, not a part of its work, and it starts, stops or queues nothing: a task waits for
     another only when it needs that task's result, never because both name the same code (the
     owner's ruling);
   - the report file, `reports/NN-<task>.md` in the task directory, and, for a task that changes
     what a person sees or builds a flow, `SKILL_DIR/prompts/writing.md` for the picture and the
     chart its report carries;
   - the tests it runs: those of the files it changes and of their direct callers, and never the
     whole suite, also not for a change that keeps behavior. The owner: "what worked for us
     is to run only subset of tests during plan execution,
     not the whole suite that takes ages. whole test suite run at the very late stage"
     (2026-11-17);
   - a second copy you make only through `lem probe add SLUG`, `SLUG` written out, and
     removed by its name with `lem probe remove SLUG --probe NAME` before the report, with each
     process, container and scratch file of it;
   - when the settings' `checks.serial` names commands (`lem settings show`), those commands, and
     the line that runs a test of such a suite: `lem --repo WORKTREE serial -- COMMAND`, with
     `WORKTREE` written out. Two tasks cannot run such a test at the same time
     (fixed ports, one database, a browser), and several builders may run at one moment, so it
     runs under that one lock and never bare: "e2e is a bit of different beast as it may have
     troubles to execute when multiple worktrees wants them" (the owner, the same day).
   The rest a builder has with it: what it checks before it reports, how it commits, what it
   never does, and the report's form. Read the report file, never a summary of it. When a
   builder's reply is the report itself, because its agent refused it the write, put that text
   into the report file word for word.
   As each builder starts, run `lem --repo WORKTREE task span SLUG task start --of N/M`, with
   its number and the count of the plan's tasks. When it replies, run
   `lem --repo WORKTREE task span SLUG task end --of N/M` with the same numbers.
3. **A false sentence and no documentation task.** When a builder's report lists a sentence of a
   document its change made false and the plan has no documentation task, add one to the plan,
   last, as `stages/plan.md` writes it, and commit it. The plan's record keeps its count: run no
   `lem task planned` again.
4. **After the last builder, the tester's run 2 and the writer, at one moment.** They share the
   worktree, so each brief has the line `another builder runs:` of step 2, with the tester's tests
   or the writer's documents.
   - The tester's run 2, when a code task is "tests after" or a builder's report names a `disputed
     test`. Its brief adds `run 2, tests after`, those tasks and their criteria, each builder's
     report by path, and its report file, `reports/tests-after.md`. Its span is run 1's.
     For a break under rule 2, take the committed tip of the task's worktree and run
     `lem probe add SLUG --at TIP` before the tester starts. Lem runs the project's setup
     there. Give the tester the returned `name`, `path` and `commit` as its probe. Use one
     probe for the run. Remove it with `lem probe remove SLUG --probe NAME` when the tester
     returns, fails or stops. On a setup refusal remove the probe the refusal names.
     Follow the session's probe rule on a refusal of removal.
     For each `compared` line, read the comparison script and its inputs. Copy that script
     into a probe at the merge base. Run it with the same inputs and test gate. Remove the
     probe by name too. Report the full results.
     The base and tip must agree on every input. A difference goes back to the builder.
   - The writer, when the plan has a documentation task. Its brief adds each builder's report by
     path, and its report file, that task's `reports/NN-<task>.md`. Its span is run 1's, with
     `--job "the docs"`. When the documentation task is the plan's only task, the writer starts at
     once, and no builder and no tester starts.
   When a task came from a bug and `investigation.md` names its test, the brief of the tester's
   run of the criteria of its fix names it too, which the tester keeps or deletes by rule 10 of
   "The rules of a test".
5. **A test of the tester's that fails on the branch** after its run 2 (a disputed test it kept or
   corrected, or a test of a task "tests after" that shows a fault of the code): start one fresh
   builder of the plan task that test names, as in step 2, with the test, the tester's report and
   the line that it makes that test pass with code only and edits no test. When it disputes the
   same test again, that is a decision in doubt: `stages/ladder.md`, with the builder's and the
   tester's positions as its facts. A pick that keeps the test goes to one more fresh builder,
   with the pick and its why in its brief. A pick that the test is wrong is no pick to build:
   the repair run is for a failure of the proof on the base, never a failure on the branch.
   Trip the breaker with the cause `criteria`
   (`stages/breaker.md`), its document holding the test, the criterion, both positions and each
   level's answer. The owner's help says who edits the test.
6. **A builder that stops**, or the tester or the writer, reports why in its file. Where it goes
   depends on what stopped it:
   - *a failure nobody can explain after two tries*: the `lem-root-cause` skill, before a third
     try. A task that came from a bug had that method once already, before its criteria
     (`prompts/investigator.md`): read its `investigation.md` first, since the failure may be
     what else the same cause reaches;
   - *an approach that failed twice*: it is not tried a third time with a patch. State the problem
     again in plain terms, name what the two tries assumed, and brief the next builder with a
     different approach and why it avoids that assumption;
   - *a choice the plan did not see*: "A choice in the build" below. It is not a question for
     the reviewer, and not for the owner.
7. **Go on to "The report"** when every task and each run of the tester has its final report.
   The repair run of `stages/build-repair.md` needs the tester's result and the replacement
   line for each refused test, a deleted test too.

## A choice in the build

Each decision taken for the owner in the build or the plan (`stages/plan.md`, step 5) goes
into the task's record through one script, which also puts it on the board:

```bash
lem --repo WORKTREE decisions log SLUG --what TEXT --chose TEXT --why TEXT --by lead [--undo TEXT]
```

A criterion the owner approved, or that the lead's read froze on the standard track from a complete
request (`lem criteria approved SLUG`), changes in the plan only with its own record, written
before the commit that changes it, with its text before and after:

```bash
lem --repo WORKTREE decisions criterion SLUG (--changed N --was TEXT --now TEXT | --added N --now TEXT | --removed N --was TEXT) --why TEXT (--decision ID | --by lead|personas [--said TEXT])
```

N is the criterion's number as the criteria stand after every earlier change;
`lem decisions changes SLUG` gives them, and the command refuses a `--was` that is not the text
of criterion N then. `--decision ID` names the decision of the record that led to it: a pick of the
ladder, or the owner's help on a breaker; a decision the personas settled is `--by personas --said
"who picked what"`, and the lead's own change that is nobody's decision, such as a typo in an
example, is `--by lead`. `lem criteria record` refuses the plan until its criteria are the expected
ones, word for word, and the pull request is not green for each change but one his help led to. A
plan's `Size:` line always says `full`, and `lem criteria record` refuses a plan that says
`Size: small`: a build never moves a task from the standard track to the fast track, which has no
plan, and the track is no choice of this section. A plan that departs from a direction
(`directions.md`) is a decision of this section too, with the direction in `--what`.

1. **The criteria and the directions stay true**: decide it yourself, from the code, the settings
   and the rulings, and log it with `--by lead` and `--undo`, what it would take to undo it.
2. **Otherwise it is in doubt**: `stages/ladder.md`, read at the first such decision. The ladder
   always ends in a pick: log it as that file says, read the pick against each criterion, record a
   criterion it changes with `--decision ID`, change the plan in the commit that builds it, and go
   on. A pick that changes the rule of an approved criterion, or the next step that a later "no"
   cannot reverse, is no pick to take: the breaker trips (`stages/breaker.md`).

A builder that is not the lead and meets such a choice asks nobody: it stops its task with the
question in its report, with the options and what it would choose, and the lead takes it from
there by these steps.

## The report

The lead's last act, and also what it does before any other stop. The landing reads this file
beside the record and the handoff. Write `report.md` in the task directory, whole,
each time, each part below under a heading of its name (`## What the owner gets`). A path in it is
relative to the repository's root, never a path inside the worktree.

- **what the owner gets**, in one or two sentences, and how to see it. When behavior changed, the
  run that shows it follows them, told as `prompts/writing.md` tells a story, with the chart of a
  new flow and the builders' pictures of `media/`, or, for a change to what a person sees that has
  none, a builder's one line of why it took none (`No picture: REASON`). A builder's or the
  writer's `No picture:` or `Not looked at:` line because its seat could not start a browser is
  yours to take (`prompts/session.md`, "When a worker cannot read its brief or run a check"): your
  pictures and your line `Pictures taken by the session` or `Looked at by the session: PAGE at
  WIDTHS` take its place. The worker's line stays, with your reason beside its own, only when you
  could not take the look either;
- **the criteria**: each criterion of the plan with the tests that hold it. Before the report, write
  under each criterion in the plan its tests, as the tester's reports give each line (`- test:
  ...`, or `- no test: REASON` for a criterion that rule 2 of "The rules of a test" gives no
  test). A criterion that no tester's report names (a plan whose only task is the
  documentation task starts no tester) gets its line from you by the same rule, and that line is
  always `- no test: REASON`. The `- no test:` line of a criterion about what a person sees that has no
  pictures carries the `No picture: REASON` of the report too, where the review looks for it. For a fix's
  test, log `lem decisions log SLUG --by lead --what "the
  fix's test" --chose "a silent break of TOPIC" --why "WHAT SHOWED NO ERROR"` (or of the
  compatibility rule), from the tester's report, which the pull request lists. Commit that, and
  run `lem criteria record SLUG`, then `lem criteria red SLUG`. It may first wait for a place
  of the test runs, as `lem fence` does, so run it with `run-in-background`. It runs each
  criterion's tests in a worktree of its own, on the branch and on the base commit with
  the files of every test line laid over it; the
  task's worktree has to be clean and is not touched. A test that fails there on the branch, that
  passes on the base commit too, or that does not start on the base commit does not hold its
  criterion. A test line names the files of the test only, one by one, never a file that carries
  the change: laid over the base commit, it carries the change there, and the test can pass on
  the base too; the refusal names each file of the lines that the branch changed. The
  `run_without` of `lem criteria red` lists the files of the branch that the base run lacked: a
  file of the test in that list belongs on its line, or the test fails on the base without it.
  For each test that passed on the branch and failed on the base, read the file named by
  `base_output` of that test in `task.criteria.red.tests`, relative to the task directory.
  Quote the line that shows what failed beside the criterion and command. Judge each criterion
  separately, even for one command. Use the review's rule (`prompts/review.md`, step 7):
  - `proof: yes` for the criterion's own assertion, or an import or compile error for a
    unit the change adds. Take it as it stands.
  - `proof: no` for a missing helper, a fixture or setup failure unrelated to the
    criterion, or only a different row that failed. The exit code alone proves nothing.
  - `proof: unsure` when the output is missing or does not tell. Say why and leave it to the
    review. Start no extra run for it.

  Repair what the check names before the task is `ready`, and give its last line here. A refusal
  whose why says that a git of the run failed is no builder's and not yours: only the owner puts
  the repository right, and the check put the hold of his step on the task, with its status kept.
  Mark this session as waiting for him (`mark-waiting`), say the refusal's why and fix in one
  line, and on his "go on" run the `lem task move SLUG STATUS --line "go on"` that its fix
  names, with the status the task has, which clears the hold; then run `lem criteria red SLUG`
  again. Keep the tests agreed before the code. A dispute that needs a change to their files
  or commands takes the breaker with the cause `criteria` and the failure. Only a new
  approval by the owner can replace them. For the other tests, correct a line that carries
  the change or lacks a test helper and repeat the check. For `proof: no`, a pass on the
  base too or a test that does not start there, take `stages/build-repair.md`. Read the new
  output after each correction. When the check holds, protect any test files still outside
  the agreed set before the landing: `lem criteria record SLUG --protect`. A project whose
  tests need more than a fresh worktree has says what in the settings' `checks.setup`, which
  `lem task worktree` runs in each worktree it makes and Lem runs again after each rebase, merge
  or sync that brings commits of the base in; when that is missing, it is an outside defect for
  your report, not yours to set;
- **the tests**, from the tester's reports: each task "tests first" with the plan's reason; each
  disputed test with the builder's reason and what the tester did, or that it is still open; each
  file of removed cases by the tester's line under `## The bar`, `- PATH: N tests removed,
  REASON`; an investigator's test the
  tester moved, replaced or deleted, and why; and each test the repair run repaired or deleted,
  and why. Leave the heading out when there is none;
- **not verified**: what you could not or did not check;
- **decisions**: each one taken for the owner, with why and what it would take to undo, by
  its number in `lem decisions list SLUG`. Each is in that record before the report;
- **held**: what the task waits on when its state is `held`: the criteria with the answers that
  flagged them, or the breaker by its number, with its cause in one line. Leave the heading out
  when there is none;
- **outside defects**: each defect seen in code outside the task, with its file and one line on
  what is wrong. Do not fix it and do not file it: the polish pass of the landing takes each one
  (`stages/land.md`, step 3);
- **worth a look**: up to three places of the change a person's eye is worth, each with why;
  beside them, each other open task a builder's brief named, with the files in common and where
  the changes meet, the file, the lines and the function, as that builder's report says; and, for
  a careful task, whether the change holds a migration and how to revert it;
- **the commit subject**: one semantic line for the whole task (`type(scope): subject`);
- **the branch and its tip**: the branch's name and the commit `git -C WORKTREE rev-parse HEAD` prints.

When the build finishes, run `lem task span SLUG lead end` and move the task to `ready`.
Then the landing comes, a phase of its own (`prompts/session.md`, "A change of phase"). If a
breaker stops the work, its command records the hold and you wait as `stages/breaker.md` says.

Most real defects are found by the next builder on the same ground, not by a review
(convertiser-server's log of defects outside its tasks held 105 items after about 28 hours). So
the "outside defects" list is a main input, never an appendix.
