# A new test only for a break that no test on the base catches

careful: yes, because the owner called it careful (2026-12-12T02:27:45Z), and the change reaches
the topic "A criterion's test is taken as its proof when it is not": a `caught by` line stands in
for a new test as a criterion's proof.

## Acceptance criteria

Size: full, because the tester's rules, the fast track's rules, the review and a ruling change, and a no-test line becomes a criterion's proof.

1. Before it writes a test for a criterion that reaches a topic, the tester breaks the code of that criterion in a throwaway copy of the branch and runs the tests there; the task's worktree stays as the builders left it.
   1. Criterion 2 of a task changes the rule "a criterion the build changed makes the request not green".
   2. The tester deletes the changed lines in a throwaway copy of the branch and runs the tests in the copy.
   3. `git status` in the task's worktree shows no change of the tester's.
   - no test: a text for agents (rule 2 of "The rules of a test" in `agents/lem-tester.md`, "The break first", the copy and its removal; the tester's brief in `skills/lem/stages/build.md`) that reaches the topic "A criterion's test is taken as its proof when it is not"; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
2. When a test that is on the base fails on the break, the criterion gets no new test: it says `- no test: caught by NAME`, and the tester keeps the break as a patch file in the task directory.
   1. The test `test_a_criterion_the_build_changed_is_not_green_with_its_reason` in `tests/unit/landing/test_green.py`, on `main` before the task, fails on the break of criterion 2.
   2. Criterion 2 says `- no test: caught by test_a_criterion_the_build_changed_is_not_green_with_its_reason`, and the patch of the break is kept.
   3. The task adds no test for criterion 2.
   - no test: a text for agents (`agents/lem-tester.md`, rule 2, "A catch", "With a catch" and the patch `TASK_DIR/breaks/criterion-N.patch`) that reaches the topic "A criterion's test is taken as its proof when it is not", since a `caught by` line stands in for a criterion's proof; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
3. When no test fails on the break, the tester writes a new test for the criterion, as today.
   - no test: a text for agents (`agents/lem-tester.md`, rule 2, "With no catch") that reaches the topic "A criterion's test is taken as its proof when it is not"; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
4. The review applies each kept patch to a throwaway copy of the branch and runs NAME. The line stands as the criterion's proof only when NAME is on the base and fails on the break; else it is a must-fix.
   1. The review applies the patch of criterion 2 and runs that test.
   2. The test passes on the break.
   3. The review writes a must-fix: criterion 2 has no proof, and the tester writes a new test for it.
   - no test: a text for agents (`skills/lem/prompts/review.md`, step 7's replay and step 5's must-fix; `skills/lem/prompts/feature-review.md`, step 4; `skills/lem/prompts/landing-findings.md`, step 1) that reaches the topics "A criterion's test is taken as its proof when it is not" and "A pull request says green when it should not"; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
5. A plan task marked tests first keeps a new test for each criterion that reaches a topic, as today: the tester writes it before any code of the task exists, so it breaks nothing.
   - no test: a text for agents (`agents/lem-tester.md`, rule 2, "No break" for a plan task "tests first") that reaches the topic "A criterion's test is taken as its proof when it is not"; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
6. The fast track's builder takes the same break first, through its own rules (`prompts/small.md`): a small fix that reaches a topic and whose break a test on the base catches says `- no test: caught by NAME` and adds no test.
   - no test: a text for agents (`skills/lem/prompts/small.md`, step 3, the break's one line) that reaches the topic "A criterion's test is taken as its proof when it is not"; no test can hold a text for agents, its test is a real task (`AGENTS.md`, "Checks")
7. The owner's ruling "A test only for a break worth catching" in `docs/rulings/rulings.md` says the narrower rule: a new test only for a break that no test on the base catches.
   - no test: the words of the owner's ruling "A test only for a break worth catching" in `docs/rulings/rulings.md`, which reach the topic "A change bends a ruling of the owner"; no test may check a ruling's words (rule 5 of "The rules of a test"), `tests/unit/guides/test_rulings.py` already holds the bullet's form, and the owner's pick of 2026-12-12 (`directions.md`) is what he reads at the pull request

## How it works

The tester takes one more step before each test that rule 2 of "The rules of a test" gives. The
review replays the step.

```mermaid
flowchart TD
  A["A criterion reaches a topic"] --> T{"Marked tests first?"}
  T -->|"yes"| N["A new test, as today"]
  T -->|"no"| B["The tester breaks its code in a throwaway copy"]
  B --> C{"Does a test on the base fail?"}
  C -->|"yes"| D["The criterion says no test: caught by NAME, and the patch is kept"]
  C -->|"no"| N
  D --> R{"The review replays the patch: is NAME on the base, and does it fail?"}
  R -->|"yes"| P["The line stands as the proof"]
  R -->|"no"| M["A must-fix: the criterion gets a new test"]
```

**Today**

1. A task's criterion 2 changes the rule "a criterion the build changed makes the request not green".
2. The change reaches the topic "A pull request says green when it should not".
3. The tester writes a new test for criterion 2, though
   `test_a_criterion_the_build_changed_is_not_green_with_its_reason` on `main` already guards that code.

**After**

1. The tester makes a throwaway copy of the branch in the task directory:
   `git clone --quiet WORKTREE TASK_DIR/break-copy`, then each command of `checks.setup`.
2. In the copy it deletes the lines that criterion 2's change adds or changes, so that the code
   still loads, and runs the tests of the changed files and of their direct callers there,
   through `lem fence` (or `lem serial` for a test of `checks.serial`, decision 5).
3. It keeps the break as a patch, puts the copy back to the tip, and runs once more each test
   that failed on the break: `test_a_criterion_the_build_changed_is_not_green_with_its_reason`
   passes there (decision 10).
4. `test_a_criterion_the_build_changed_is_not_green_with_its_reason` fails on the green verdict:
   `[reason] = green.reasons(...)` gets no reason and raises `ValueError`, a check of the count of
   what the function under test returned. The branch changes no line of that test's file.
5. Criterion 2's line is `- no test: caught by test_a_criterion_the_build_changed_is_not_green_with_its_reason in `tests/unit/landing/test_green.py`, run with `COMMAND``.
6. The break is kept as `TASK_DIR/breaks/criterion-2.patch`, and the copy is removed.
7. The review makes its own copy at the tip and runs COMMAND there: it passes. It applies the
   patch, runs COMMAND again and reads what it printed. The test fails on that unpack of the
   verdict: the line stands.

**One failure.** The test passes on the replayed break, or fails only on an import error. The
review writes a must-fix that names criterion 2 and the test. The landing's builder that fixes
must-fixes writes the new test with no second break, and its `- test:` line takes the place of the
`caught by` line (decision 8).

## Tasks

1. **The test writers' rule.** Rule 2 of "The rules of a test" in `agents/lem-tester.md` gains the
   break first, in one place that every writer of a test reads (the tester, the landing's builder
   after a must-fix, the investigator; direction O5a): the copy, the break, the tests it runs, the
   `caught by` line, the patch, what counts as a catch, and the exceptions (a task "tests first",
   a fix's test of its bug, a criterion whose proof is a real task, a criterion whose `caught by`
   line a review did not hold, decision 8). The tester's runs and its
   report take the break's lines. The rule names the two writes outside the worktree, the copy
   (`TASK_DIR/break-copy`) and the patch (`TASK_DIR/breaks/criterion-N.patch`), as the one
   exception to "Work only in the worktree" (rule 1 of `agents/lem-builder.md`, and the line of
   `skills/lem/prompts/landing.md`) for every writer that takes the break, since each reads the
   rule there; the copy goes after the runs (plan talk, question 8).
   `skills/lem/prompts/small.md`, step 3, gets its one-line copy for the change that stays on the
   fast track (one that reaches the compatibility rule, direction O1a). `skills/lem/stages/build.md`
   gets the narrower rule in the tester brief's one line, and the copy's path in that brief
   (direction O3a). Serves criteria 1, 2, 3, 5 and 6. Files: `agents/lem-tester.md`,
   `skills/lem/prompts/small.md`, `skills/lem/stages/build.md`.
   Tests after: the change is text for agents, whose test is a real task (`AGENTS.md`, "Checks"),
   and the tester's run gives each criterion its line.
2. **The review's replay.** Step 7 of `skills/lem/prompts/review.md` replays each `caught by` line:
   its own throwaway copy at the tip, the patch applied, NAME run, and the line judged as `printed`
   is judged (directions O4a and O6a). The first line of `review.md`, "You change nothing", names
   its one exception: the replay's copy, `TASK_DIR/review-copy`, made and removed in the same step
   (plan talk, question 8). The must-fix names the criterion and NAME, and no writer.
   The record keeps its form: the verdict is the review's line for that criterion in `review-N.md`,
   as for any `- no test` line. At a feature's end there is no replay: a part's `caught by` line
   was replayed by that part's review, against the part's base `feature/NAME` and with the part's
   own numbers and patch (`src/lem/model/task/part_carry.py`, `numbered`), and step 4 of
   `skills/lem/prompts/feature-review.md` already takes that review as the evidence of a part's
   `- no test` line. A NAME of an earlier part is on `feature/NAME` and reaches the base in the
   same merge; a later part that changes or deletes it lowers the bar, which that part's review
   judges (rule 7). `feature-review.md`, step 4, gets one sentence that says so (plan talk,
   question 6). `skills/lem/prompts/landing-findings.md`, step 1: the
   fix of a must-fix on a `caught by` line is a new test whose `- test:` line takes that line's
   place, and the patch file goes (decision 8). Step 1 also gets the break's one line, as the
   tester's brief in `build.md` and step 3 of `small.md` carry it: the landing's builder reads
   "The rules of a test" in a project's own `lem-tester.md` first (`skills/lem/harness/README.md`,
   `spawn-builder`), and a copy of that file made before this change has no break, so the one
   line in Lem's own text holds the rule for it, as it does for the tester (plan talk, question
   7). The investigator needs no such line: its test of a bug takes no break (decision 7).
   Serves criterion 4. Files:
   `skills/lem/prompts/review.md`, `skills/lem/prompts/feature-review.md`,
   `skills/lem/prompts/landing-findings.md`.
   Tests after: the same reason as task 1.
3. **The documents** (the writer). `docs/rulings/rulings.md`: the bullet "A test only for a break
   worth catching" says the narrower rule, in its own place, by "A ruling that changes a part of
   another changes that bullet's words" (`AGENTS.md`). `AGENTS.md`, "Checks": the paragraph that
   starts "A change gets a test only for a break worth catching" says it too. `docs/flow.md`, the
   lines on `- no test:` (about lines 75 to 80, and the review's list at about lines 175 to 215):
   the tester's break and the review's replay. `src/lem/cli/criteria/show.py`: the help text of
   `lem criteria show`, its sentence "A criterion gets a test only when ...".
   `src/lem/model/landing/checks_red.py`, `precondition`: the why and the fix of its refusal of a
   criterion with no line say the narrower rule, that a criterion that reaches a topic or that
   rule takes `- no test: caught by NAME ...` when a test on the base catches its break, else
   `- test: ...`; its code `CODE` and the refusal's form stay (plan talk, question 13). No test:
   a message's words (rule 5). Serves criterion 7.

## Decisions of the plan

1. **The line's form**: `- no test: caught by NAME in `FILE`, run with `COMMAND``. It keeps the
   words "caught by NAME" of criterion 2, names the file and the test (direction O4a), and gives
   the review the command it runs. The claim is the reason of a `- no test:` line, so no record,
   no parser and no board view changes: `lem criteria record` takes any reason. Rests on
   `src/lem/records/red.py:35` (a criterion with no test keeps its reason as text) and
   `src/lem/app/landing/pr_criteria.py:150`, which prints the reason as it is.
   The run of NAME is the owner's pick ("the review applies it and runs NAME", `directions.md`),
   so the line is no instruction the review takes from the plan: COMMAND only says how. It is
   written relative to the repository's root, as the command of a `- test:` line, which the check
   of the criteria runs through a shell from the root of each of its worktrees
   (`src/lem/app/landing/checks_red_run.py`, `Run.test`), and it names no absolute path. The
   review runs it from its copy's root; a COMMAND with an absolute path, or one that reaches out
   of the copy (another worktree's interpreter), shows no catch, so the line does not stand and
   is the must-fix of criterion 4 (plan talk, question 10).
2. **The patch**: `TASK_DIR/breaks/criterion-N.patch`, the `git diff` of the break in the copy
   against the tip the tester saw. The review reads it by its criterion's number.
3. **The copy**: a clone of the worktree's tip into the task directory, set up by the
   commands of `checks.setup` from `lem --repo WORKTREE settings show`, and removed with
   `rm -rf` after the runs. A clone, and no linked worktree: the reach hook refuses each
   `worktree` command but `list` in a task's session (`src/lem/hooks/reach_refs.py`, `WHOLE`), and
   a clone is a repository of its own, outside the task's repository for its git rule
   (`src/lem/hooks/reach_place.py`, `kind_of`; review 1, must-fix 1). The setup matters: a project whose package is
   installed from the worktree (Lem's own editable `.venv`) would run the worktree's code, not the
   copy's, with no setup in the copy. The landing's check of the criteria makes its worktrees the
   same way (`src/lem/app/landing/checks_red_run.py:235`, `checks.setup` in each).
   The copy holds the committed tip only. So on the fast track the break comes after the change's
   commit (`prompts/small.md`, step 6) and before the criterion's line (step 8), and a new test,
   when no test catches the break, is a commit of its own after the change's, after the builder
   runs its whole check of step 4 again on it (the tests of its files and their callers, the
   formatter, the linter, the type checker; decision 11). Step 5, the check
   that the fast track still fits, comes before the commit, so a change that leaves the fast
   track has no break, and its uncommitted diff stays as step 5 says. The one-line copy of task 1
   goes into step 3 of `small.md`, which names when the break runs (plan talk, question 3).
4. **The break** deletes the lines the criterion's change adds or changes, and keeps the code
   loadable: where the deletion would leave a block with no statement (a sole `return`), the
   break puts the language's empty statement there (`pass`). A change that only deletes lines
   (a filter taken off) has no line to delete: its break puts the deleted lines back, and since
   each unchanged test on the base passed with those lines, none can catch it. So such a
   criterion gets a new test, as today, with no run on the break (plan talk, question 4).
   A catch is a failure on what the criterion's code returned or did: an assertion on it, or an
   unpack or a comparison of that result that fails (`[reason] = ...` with no reason), as rule 1
   says a test of what the base has "fails on a wrong result". A failure of anything else (an
   import, a name or a syntax error, a fixture, a setup step) is no catch: rule 1's bar (plan
   talk, question 12). NAME is a test on the base
   whose file the branch does not change at all (`git diff --quiet BASE TIP -- FILE`; Astra's
   obstacle at `agents/lem-tester.md:93-96`). A row added to a table of cases in that file is a
   new case of the branch's, not a test on the base, though the function's body stays the same;
   a test whose file the branch changes is never NAME, and its criterion gets a new test, as
   today (plan talk, question 9).
   A catch is a test that passes in the copy at the tip and fails on the break. The writer runs the
   tests of decision 5 on each break, and once more on the copy at the tip only each test that
   failed on a break; the review runs NAME in its copy once before it applies the patch and once
   on the patch. A test that fails at the tip already (a journey the landing does not run,
   `tests/levels.py`) shows no catch (plan talk, question 2; decision 10).
5. **Which tests run on the break**: the tests of the changed files and of their direct callers,
   as every builder runs them (`agents/lem-builder.md`, rule 4), named in the report (direction
   O2a). A break that those tests miss gets a new test, as today; the whole suite is not run.
   The writer and the review run each test from the copy's root as `lem fence -- COMMAND`, and a
   test that `checks.serial` lists as `lem --repo WORKTREE serial -- COMMAND`, which takes the
   repository's one serial lock and its place itself, as the check of the criteria does
   (`src/lem/app/landing/checks_red_run.py`, `Run.test`) and step 4 of `small.md` says. The
   review's step names it too, since the builder's rule 4 is not one of its rules (plan talk,
   question 11).
6. **A patch that no longer applies** (a repair, a rebase): the review
   breaks the criterion's lines again at the tip in its own copy and runs NAME on that break,
   never a pass and never a must-fix for the patch alone (direction O6a).
7. **A fix's test of its bug needs no break**: the base has the bug and its tests pass with it, so
   no test on the base catches the break of the fix. Rule 10 of "The rules of a test" stays as it is.
8. **The must-fix names no writer** (direction O5a): the landing's builder that fixes must-fixes
   writes the test (`skills/lem/prompts/landing-findings.md`, step 1). Criterion 4's case names the
   tester as today's writer of a criterion's test; the rule reaches the agent that runs then.
   The fix of a must-fix on a `caught by` line is a new test, with no second break: the approved
   criteria's chart says "A must-fix: the criterion gets a new test". Its `- test:` line takes the
   place of the `caught by` line, never stands beside it (`src/lem/model/criteria/read.py`,
   `refused`: "names a test and says that it has none"), and the patch file goes. Rule 2's break
   names this case as an exception, and `landing-findings.md`, step 1, says the line is replaced
   (task 2) (plan talk, question 5).
9. **Left out, unpriced: a guard for a base that deletes NAME after the review.** The failure: a
   criterion lands with no test of its own on the base. The input: a clean rebase over a merge that
   deleted NAME, which carries the review over (`src/lem/model/landing/review_cover.py:33`). Is it
   realistic: rare, since it needs two tasks in flight and the other one deleting exactly NAME.
   What breaks with no guard: the criterion's behavior has no test on the base, the state of every
   test a cut deletes on purpose, whose own review judges that deletion as a lowered bar.

The ladder's picks on the design choices the plan talk left (`stages/plan.md`, step 5), each
logged in `lem decisions list new-test-only-for-a-missed-break`:

10. **The clean run** (design choice 2, log 12, the dialectic): the writer runs its tests on each
    break, and once more on the copy at the tip only each test that failed on a break; the review
    runs NAME on its clean copy and on the patch. Over the plan's A, it drops the writer's clean
    run of every chosen test; over B, it keeps a test red at the tip from standing as a proof.
    The personas were sure against B; the dialectic found no break. Not green by the ladder's
    end rule: a pick of the dialectic.
11. **The fast track's second check** (design choice 3, log 11, the dialectic): after the change's
    commit and the break, a new test gets the builder's whole check of step 4 again before the
    line. The personas split between B (the break before the commit) and C; the dialectic on C
    found no break. Not green by the ladder's end rule.
12. **A change that only deletes lines** (design choice 4, log 7, the gate: cheap): decision 4 as
    it stands, no run on the put-back lines.
13. **No replay at a feature's end** (design choice 6, log 13, unsettled): task 2 as it stands.
    No level settled it: the personas chose B on a condition that breaks criterion 4 and
    direction O4a, and the experts split (Astra B, Fable C), so the level-1 pick, the kept
    decision, stands by the ladder. Every level after it rejected A, and both experts read it as
    against direction O6a ("a later part ... never to a pass"). Not green: the owner reads it at
    the pull request. Fable's C has a gap of its own: the end's own commits and a sync's remerge
    are no part's review, and can move a part's code too.
14. **Which texts carry the break's one line** (design choice 7, log 10, the gate: cheap): the
    tester's brief, `small.md` step 3 and `landing-findings.md` step 1, as task 2 stands.
15. **NAME's file unchanged** (design choice 9, log 8, the gate: cheap): decision 4 as it stands.
16. **An unpack of the result is a catch** (design choice 12, log 9, the gate: checkable by rule 1
    of "The rules of a test"): decision 4 as it stands.

## Not verified

- The rule on a real task: Lem's task sessions run the released plugin, so the first task built
  under it comes after a release. The measurement of `task.md` ("Done when", its last bullet)
  waits for that task.
- The time a copy's setup takes on another project than Lem.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.3-astra` at `high` (its pane's status line: "GPT 6.3 Astra high"),
  the seat `codex/gpt-6.3-astra:high` from `origin/main@1d26d3571:.lem/settings.toml`; another
  family than the defender's. It sat alone.
- the defender: Claude Code, Opus 5.5 at high (its pane's status line: "Opus 5.5 high").

Seven turns; the bound is 4 × 12 + 2 = 50. The say-back agreed with the criteria and the code,
so there is no question 1.

The list, as the reviewer gave it, and how each ended:

2. **How a catch differs from a test that fails at the tip already** (decision 4). Repaired
   (2d95b08bb): a catch passes at the tip before the break and fails after it. Design choice:
   the reviewer held that the clean run makes two runs of NAME per line against "once per
   `caught by NAME` line" (`directions.md`) and the load line of the criteria; the defender's
   refutation (a `- test:` line runs twice too, `checks_red_run.py`, `Run.side`) did not close
   it. The ladder takes it (decision 10).
3. **Which code the fast track's builder breaks** (decision 3). Repaired (0b778d1b7): the break
   comes after the change's commit. Design choice: the reviewer held that a new test written then
   misses step 4's check of `small.md`, and that a first refusal of the check of the criteria on
   the fast track has no repair builder (`stages/land-repair.md`, step 4); the defender's
   refutation (`checks_red.failed`, small.md step 8) did not close it. The ladder takes it
   (decision 11).
4. **The break of a change that only deletes lines** (decision 4). Repaired (7561fa50d): the
   deleted lines go back, with no run; an emptied block gets `pass`. Design choice, the same
   decision as 2: restoring one deletion need not restore the base when another criterion
   changed a caller, so the skipped run can miss a catch. The ladder takes it (decision 12).
5. **How the fix of a rejected line gives a proof** (decision 8). Repaired (ff1e1c5c8,
   d464c3038): a new test with no second break, whose `- test:` line takes the place of the
   `caught by` line (`src/lem/model/criteria/read.py`, `refused`). Settled, at the cause; settled
   by the two, not checked by the review.
6. **Which patch and base a feature's end replays** (task 2). Repaired (e7e4af6a7): no replay at
   the end; the part's review is the evidence. Design choice: O6a names "a later part", and a
   later part can move the code so the earlier review proves nothing; the defender had no
   refutation. The ladder takes it (decision 13).
7. **How every writer of a test reaches the rule** (task 2). Repaired (95b9a0666): one line of
   the break in `landing-findings.md`, step 1. Design choice, a layer over the project's own
   tester (`skills/lem/harness/README.md`, `spawn-builder`): `landing-gap.md`, step 1, and
   `landing-check.md`, "A criterion's test", write tests too and get no line; the defender had
   no refutation. The ladder takes it (decision 14).
8. **Which writes task 1 allows** (tasks 1 and 2). Repaired (317e586ae): the rule names the copy
   and the patch as the one exception to "Work only in the worktree", and `review.md` names its
   copy. Settled, at the cause; settled by the two, not checked by the review.
9. **A new row in an old test** (decision 4). Repaired (3d67084da): NAME's file is unchanged by
   the branch. Design choice, the same decision as 2: the file rule also rejects an unchanged
   test when another criterion adds a case to its file, and can force a duplicate. The ladder
   takes it (decision 15).
10. **What authorizes COMMAND** (decision 1). Repaired (69be74dc4): the owner's pick authorizes
    the run; COMMAND is relative to the root and runs from the copy. Settled, at the cause;
    settled by the two, not checked by the review.
11. **A test of `checks.serial` in the replay** (decision 5). Repaired (13e731193): `lem serial`
    for such a test. Settled, at the cause; settled by the two, not checked by the review.
12. **Which failure the example shows** (decision 4). Repaired (8cfa18ce7): the unpack of the
    result counts as a catch. Design choice, the same decision as 2: O4a says "fails on an
    assertion", and the unpack raises before the assertion. The ladder takes it (decision 16).
13. **The refusal of a criterion with no line** (task 3). Repaired (9e656c582): the refusal names
    the `caught by` path and keeps "or why no test can hold it". Settled, at the cause; settled
    by the two, not checked by the review.

Mechanisms the repairs added: the clean run before the break (2, on decision 4, at the cause);
the file check of NAME (9, on decision 4, at the cause); the one line of the break in
`landing-findings.md` (7, a layer over the project's own tester file, `skills/lem/harness/README.md`,
`spawn-builder`). Raised after the first turn: none. Additions refused as unpriced: none.

What changed in the plan: "After" steps 2, 3, 4 and 7, and "One failure" (2, 5, 11, 12); task 1
(5, 8); task 2 (5, 6, 7, 8); task 3 (13); decisions 1 (10), 3 (3), 4 (2, 4, 9, 12), 5 (11), 6
(6) and 8 (5).
