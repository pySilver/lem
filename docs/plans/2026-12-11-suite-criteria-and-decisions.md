# The new suite, area 6: the tests of the criteria's approval, the breaker and the decisions

careful: yes, because the change writes the tests that guard three of the owner's topics ("A task's record is lost or wrong: ... its decisions and its approved criteria", "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads", and "A pull request says green when it should not: ... an acceptance criterion changed"), and a new test that cannot fail lowers the bar of every later landing.

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each rule of the criteria approval and the decisions has a test: when the criteria text changed after my page showed it, my Yes approves nothing, and the test goes red when the approval does not compare the text.
   - no test: every new test passes on the base, which holds the rules already, so `lem criteria red` cannot show it; the tester broke the rule of each case in the code (77 breaks), ran that one case by its node id, saw it red on its own assertion and put the code back, each listed in its reports (tests-first.md and tests-after.md of the task)

## How it works

Each row of the list is one rule. A row becomes a case of a table test, or a test of its own, at
the level the list names. A row that a test on the branch holds already is checked, not written
again.

```mermaid
flowchart TD
  A["A row of the list"] --> B{"Does a test on the branch hold it?"}
  B -->|"yes"| C["The tester breaks the rule for a moment"]
  B -->|"no"| D{"Its One test key"}
  D -->|"criteria-approve, criteria-change, breaker or ladder"| E["One case of that table test"]
  D -->|"a dash, or a single"| F["A test of its own"]
  E --> C
  F --> C
  C --> G{"Does the test go red?"}
  G -->|"no"| H["The test cannot fail: it is rewritten"]
  G -->|"yes"| I["The code is put back"]
```

## How it holds the load

The approval's load: about 159 new test functions for the whole feature, and the six fast
levels of a landing may take 1 to 2 minutes more than on main today (the list's unmeasured
estimates). This part writes about 11 of the 159 functions by the list's part 6 method (one
table test per key: `criteria-approve`, `criteria-change`, `breaker`, `ladder`; one test for each
row with a dash: C099, C109, C110; one for each kept single: X004, X063, X064, X065), fewer where a
test on the branch holds a row already. All are unit tests: each calls a function of
`src/lem/app/criteria/`, `src/lem/app/decisions/`, `src/lem/model/criteria/` or
`src/lem/model/decisions/` on a task in a `tmp_path` state, with the fakes of `tests/fakes/`, and
none starts git or a process (an unmeasured estimate of a fraction of a second each). C109 starts
two threads in one process. The tester gives the time of the unit level of its files, as the test
entry prints it; the full run of the feature's last criterion measures the whole.

## Tasks

The rows are those of the merged list, part 2 ("6 Criteria and decisions", C092 to C110) and part
3 (X004, X063, X064, X065). C106 leaves out its input "two votes of one persona": the open task
small-landing-defects-from-the-suite-designs repairs that rule (its item k), and a test of it here
would test the code before that repair. The tester reads a row's rule in the code, and an old test
at 2b0b24b0c (`git show 2b0b24b0c:PATH`) where the rule is not plain from the code.

A start: commit 986b9d635 (a local tag `archive/portable-lem` keeps it; Codex wrote it outside
Lem, and no check or review ran on it) holds tests for most rows, which ran green on this branch's
base of 2026-12-10. The tester may take a file of it with `git -C WORKTREE checkout 986b9d635 --
PATH`, and then makes it meet every rule below; its plan file and its
`tests/unit/asks/test_criteria_answer.py` are not taken. A read of it
(`.claude/reviews/2026-12-10/codex-extraction/verdicts-suite-five.md` of the main checkout) found
two weak tests: `test_rewrite.py` checks a part of a sentence, and
`test_one_persona_or_a_split_leaves_the_choice_open` asserts only `is not None`.

The rules of every task:

- A test asserts the result's keys (a refusal's code, a record's field, a number, a state), never
  the words of a sentence: no test of a sentence, a layout detail or a version number. A test that
  must find a text of the record in an output takes that text from the record or from the
  module's own function or constant, never from a literal it writes.
- A rule is tested where it acts, not only in its helper: when a caller decides with a helper
  (a refusal it raises, an approval it writes, a hold it clears), the case goes through that
  caller, so that a caller that drops the helper's call goes red too.
- Each new case is shown to fail: the tester breaks the case's rule in the code with the smallest
  edit (a condition turned, a comparison skipped, a refusal left out), runs that one case by its
  node id (`.venv/bin/python -I -B tests --level unit FILE::TEST[CASE]`), sees it red, and puts the
  code back with `git -C WORKTREE checkout -- FILE`. The break is a probe: no break is committed.
  The report lists each case with its node id, the file and edit that broke it, the exact last
  line of the red run, and the line of pytest's output that names the failed assertion of that
  case. A failure in setup, in collection or in another case is no red: the tester finds the
  break that reaches the case's own assertion. A case that stays green under the break is
  rewritten, never kept. Each case of a table test has an id, so that its node id names it.
- A row that a test on the branch holds already (named in the task below) gets no new case: the
  tester breaks the row's rule as above, runs that test, and names it for the row when it goes
  red. When it stays green, or holds only a part of the row, the missing part becomes a case of
  the row's table.
- The guards of `docs/rulings/history.md` stay by name, and no line of that file changes in this
  part.
- An old test of this area on the branch goes only when the new tests hold each of its
  assertions but sentences; the report names it and the row that holds each assertion, and a line
  under `## The bar` says why. An old test with an assertion of another area stays whole. The
  model and histories levels stay whole.
- The two runs never overlap, and nothing else runs in the worktree while a run breaks files of
  `src/`.
- No fixed wait, no clock: a test that waits for a thread polls for the value or joins it with a
  time limit.
- The tester runs the unit level of the files it changes, never the whole suite.

No task changes the application: each is tests only, and the tester writes them. Its run 1 takes
tasks 1 and 2, its run 2 takes task 3, one after the other. No builder starts.

How the lead starts the two runs, since `stages/build.md` starts the tester for code tasks and
this plan has none. Run 1 is started as build step 1 starts it, for tasks 1 and 2, with the
brief's line that the branch holds the code of these rows already (the end of a feature, rule 1
of `agents/lem-tester.md`). Run 2 is started after run 1's report, as build step 4 starts it, for
task 3, with no builder's report to name. Each brief adds two lines, which this plan sets and the
tester's file does not: the break of each case stands in for "a test fails on the base" (the
first decision below), and the break is the one edit of an application file a run makes. Its
standing rule "You change no file of the application" holds for every commit of the run and for
the tree at its end: each break is put back before the next case runs, and the report's proofs
end with `git -C WORKTREE status --short -- src` and its empty output.

1. **The approval.** Tests only (the tester, run 1). One table test `criteria-approve` over
   `src/lem/app/criteria/approve.py::approved`, with one case for each input of the rows:
   C093 (the bytes of the file changed after the page's mark: refused `shown-changed`, and no
   approval on record; two cases. The page's Yes goes through
   `src/lem/app/criteria/answer_yes.py::taken`, the call `lem criteria approve --shown --question`
   makes (`src/lem/cli/criteria/approve.py::run`), with the question of the wait that stands and
   the mark of the bytes the page showed; the wait's question has no mark of its own, so only the
   `--shown` mark reaches `src/lem/app/criteria/stopped.py::unchanged_since`, and the case also
   finds no answer on that question. The typed Yes with `--shown` goes through `approved`), C095 (a grilling with a seat that has not answered: refused, and no
   approval), C096 (his No on record: his later Yes and an approval by `alone` are both refused),
   C097 (Lem's approval of the fast track's criterion is the task's first contract only, a second
   one is refused; it is refused for a request somebody else wrote, by `lem` and by `alone`, and
   the owner's Yes to it is taken), C098 (an approval by the read: refused with no read, with a
   read of an older digest, with a read that a persona flagged or that split; refused when a
   clear read of the current text is followed by a split read of that same text, so that a rule
   that takes the first read goes red (`src/lem/model/criteria/clear.py::clear`); taken when the
   newest read names the current criteria and nobody flagged them) and C100 (a second approval
   gets number 2, names number 1 as the one it replaces, and ends the wait). C094 goes through
   `src/lem/app/criteria/answer_yes.py::taken`, as two cases of the table, both after a real
   change: the wait of question A, then his change through
   `src/lem/app/criteria/change.py::changed`, which asks question B
   (`src/lem/model/criteria/waits.py::asked`). A Yes to A is refused `older-text` and records no
   approval. A Yes to B approves (approval 1), and the same Yes to B again gives the receipt with
   `recorded` false and `approval` 1 (the change's wait is a `Waited` record that
   `src/lem/model/criteria/answered.py::ended_by` names), and writes no second approval. A test of its own for C110,
   with a Plannotator fake whose withdrawal fails, and two inputs: his Yes through
   `src/lem/app/criteria/answer_yes.py::taken` (the failure the row names, "an Inbox fault loses
   his Yes": his Yes on its question and the approval are on record) and the approval without him
   through `src/lem/app/criteria/approve_alone.py::approved` (the approval is on record). In both
   the withdrawal stays due, and the command is refused `ask-effect-due`. Held on the branch already, to check by a break: C092 in
   `tests/unit/task/test_queue.py::test_the_first_read_of_a_resumed_request_keeps_who_wrote_it`,
   and X065 in `tests/unit/criteria/test_show.py::test_a_lead_that_starts_before_the_skip_and_its_approval_needs_a_read`
   and `::test_a_task_of_the_night_takes_no_skip`.
   Serves criterion 1. Files: `tests/unit/criteria/test_approve.py` (new); `tests/unit/criteria/world.py`
   and `tests/unit/criteria/asking.py` when a case needs a fixture.
2. **The contract and its changes.** Tests only (the tester, run 1). A test of its own for C099
   over `src/lem/model/criteria/contract.py::mark`: added spaces and a test line keep the mark; a
   changed criterion, a changed case step, a changed size and a changed load each move it. One
   table test `criteria-change` for C101 and C105: C101 through
   `src/lem/app/decisions/criterion.py::recorded` (a change before any approval is refused; a
   change whose old words are not the criterion's words now is refused; an added criterion that
   names no decision of the record is refused; a change after a second approval attaches to the
   second one, and the second approval leaves the first one's changes out of the expected
   criteria, as `src/lem/app/decisions/listing.py::changes_of` gives them; and his direct change
   after the approval, through `src/lem/app/criteria/change.py::changed`, on a task with a full
   approval and a criteria hold that stands, so that only the approval check of
   `src/lem/model/criteria/change.py::changeable` refuses it: refused `approved`, and the
   criteria and the questions on record unchanged); C105 through the
   path of his No to a breaker's change of a criterion (`src/lem/app/asks/change_put.py`,
   `src/lem/app/asks/took_typed.py`): his No puts back the criterion it names and keeps his other
   approved changes. C102: one more input of the existing
   `tests/unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones` (a plan
   whose criterion has a changed case step is refused); its track input is the guard
   `test_a_plan_never_puts_a_task_on_the_fast_track`, which stays. Tests of their own for X004
   (through `src/lem/app/asks/change_ask.py::written`, which writes with
   `src/lem/model/asks/change_ask.py::made_with`: a breaker's change of a criterion and one ask of
   Yes or No with no default, the ask naming the change's number, in one write, which the test
   reads as the record's revision moving by exactly one from the record before the call; the
   ask's stored file holds the criterion before and after, as the ruling of 2026-12-06 says,
   found by the change's own `was` and `now` from the record, never by a literal), X063 (`src/lem/model/criteria/read.py::sheet_of` reads the
   size line, the numbers, the case steps and the test lines, leaves a fence's lines out, reads
   the documented form back equal, and refuses numbers out of order) and X064
   (`src/lem/app/criteria/rewrite.py::taken`: a persona's rewrite replaces only its criterion's
   sentence, keeps its case, is on record, and is refused after an approval; the test compares
   the criterion's fields with the rewrite's own text, never a sentence it writes).
   Serves criterion 1. Files: `tests/unit/criteria/test_contract.py` (new),
   `tests/unit/criteria/test_change.py` (new), `tests/unit/criteria/test_rewrite.py` (new),
   `tests/unit/asks/test_change_ask.py` (new), `tests/unit/criteria/test_show.py`.
3. **The breaker and the decisions.** Tests only (the tester, run 2). One table test `breaker`
   for C103 and C104, through `src/lem/app/decisions/breaker.py::tripped` and
   `src/lem/app/decisions/log.py::logged`: a breaker keeps its document under its number and
   puts one hold on the task; a second breaker while one waits is refused; a breaker, a decision
   and a help on a dropped or landed task are refused; while the breaker holds, the proposal is
   refused `breaker`, through `src/lem/model/landing/propose.py::decide` (which calls
   `propose_gates.gates`, which calls `propose_gates.waiting`) with a record, a world and facts
   that pass every other gate (the fixtures of `tests/unit/landing/worlds.py`), and the same
   inputs after his help give no `breaker` refusal; a decision of
   the lead that names the breaker is refused; the owner's help ends the hold and the wait, once,
   and a second help on the same breaker is refused. One table test `ladder` for C106, C107 and
   C108: C106 through `src/lem/app/decisions/log.py::logged` with `--by personas`, the caller
   whose `model/decisions/log.py::checked` calls `src/lem/model/decisions/ladder.py::by_personas`
   (one vote and a split each give a refusal, asserted by its code, and no decision on record; a
   vote of two personas that agree is logged); C107 through `log.logged` with `--by experts`
   (a fake harness that has the experts' seats), whose `checked` calls
   `src/lem/model/decisions/experts.py::refused`: answers that split, or a `--chose` that is not
   the one option every expert picked, are refused, asserted by the code, with no decision on
   record; the answers that agree are logged. `experts.settled` gets no direct case: the green
   test named below holds both `one_lab` settings, a split and an unknown family through the
   proposal; C108 through
   `log.logged`, one input only: a brief used a second time is refused
   (`model/decisions/log.py::logged` calls `experts.unused`). Held on the branch already, to check
   by a break: the green side of C107 in
   `tests/unit/landing/test_green.py::test_each_decision_keeps_it_green_by_the_one_lab_setting_or_not`,
   and the first three inputs of C108 (a second answer of one expert, an unknown expert, a pick
   that is no option of the brief), which `src/lem/addons/experts/record.py::record` refuses in
   `add` and `parsed` before `log.logged` gets the answers, in the guard
   `tests/unit/addons/outside/test_experts.py::test_brief_and_shared_pick`, which stays; each of
   the three is broken in `record.py` on its own. Tests of
   their own for C109 (two decision writes at one moment, in two threads, through
   `log.logged`, get numbers 1 and 2, and both stay on record). The conflict is made, not hoped
   for: the test wraps `lem.store.tasks.update` with a two-party `threading.Barrier` (with a time
   limit) at each thread's first call, so both threads have read the record of one revision in
   `src/lem/app/decisions/writing.py::tried` before either writes, and one write is refused
   `stale` and made again. The two decisions have their own `what` and `chose`, and the test
   finds each one's values under its own number; it also counts three calls of the update (the
   stale one made again). A `committed` that stops after one try goes red.
   Serves criterion 1. Files: `tests/unit/criteria/test_decisions.py` (new).

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; another family than the defender);
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The talk had 5 turns and 12 questions, each repaired once and closed by the reviewer. The bound
is 50 turns. Each settled question below was settled by the two, not checked by the review.

1. The tester's runs: `stages/build.md` starts the tester only for code tasks, and
   `agents/lem-tester.md` forbids edits to application files, which the break needs. Settled
   by a repair (8181a513a): a paragraph after the rules of every task says how the lead starts
   run 1 (tasks 1 and 2) and run 2 (task 3), and the two lines each brief adds. A layer over
   decision 2, the tester writes the tests, which cites the feature's ask ("The tester writes it
   area by area"; "when that agent exists, it takes the later areas"). Settled by the two, not
   checked by the review.
2. C093 tested only the typed path. Settled by a repair (1affe7512): a case of the page's Yes
   through `answer_yes.py::taken` with the shown mark. Settled by the two, not checked by the
   review.
3. C101 left out his direct change after a full approval. Settled by a repair (90971c862): a
   case through `app/criteria/change.py::changed` with the hold in place. Settled by the two,
   not checked by the review.
4. C110 tested only the approval without him. Settled by a repair (864166a60): his Yes through
   `answer_yes.py::taken` too. Settled by the two, not checked by the review.
5. C104 called `propose_gates.waiting` alone. Settled by a repair (7f31bf345): the case goes
   through `propose.py::decide` with every other gate passed. Settled by the two, not checked by
   the review.
6. C109's threads could write one after the other. Settled by a repair (0c7224a18): a barrier
   at each thread's first `tasks.update`, two decisions with their own values, three update
   calls. A layer over C109's decision to test concurrent writes through the decision writer,
   which cites row C109 of the merged list. Settled by the two, not checked by the review.
7. C106 called `by_personas` alone. Settled by a repair (634be78cc): the case goes through
   `log.logged`. Settled by the two, not checked by the review.
8. C108's first three inputs are refused in the experts' record, before `log.logged`. Settled by
   a repair (801a111af): those three stay with the guard `test_brief_and_shared_pick`, checked
   by a break each; the ladder table keeps the brief used twice. Settled by the two, not checked
   by the review.
9. C094 used a made-up question id. Settled by a repair (29667c7d2): both cases start from a
   real change, and the retry names approval 1. Settled by the two, not checked by the review.
10. X004 did not show one write, nor the criterion before and after. Settled by a repair
    (c93e837ab): through `change_ask.py::written`, the revision moves by one, and the stored ask
    holds the change's `was` and `now`. Settled by the two, not checked by the review.
11. C107's direct cases repeated `test_green` and missed the writer. Settled by a repair
    (825f92861): `experts.refused` through `log.logged`; `settled` stays with `test_green`.
    Settled by the two, not checked by the review.
12. C098 did not show that the newest read decides. Settled by a repair (637f3962b): a clear
    read followed by a split read of the same text is refused. Settled by the two, not checked
    by the review.

Mechanisms a repair added: the brief lines of question 1, a layer over decision 2 with its cite;
the barrier of question 6, a test's mechanism, a layer over C109's decision with its cite. No
repair changed a decision of the plan. No question was raised after the first turn, no addition
was refused, and no question stays open.

What changed, by task: the paragraph after the rules of every task (question 1); task 1, the
cases of C093, C094, C098 and C110 (questions 2, 9, 12, 4); task 2, the cases of C101 and X004
(questions 3, 10); task 3, the cases of C104, C106, C107, C108 and C109 (questions 5, 7, 11, 8,
6).

## Decisions

- The criterion takes `- no test:` and a break of each rule in the tester's reports, not test
  lines. `lem criteria red` refuses a test that passes on the base commit
  (`src/lem/model/landing/checks_red.py`, `PASSED`), and every new test passes there, since the
  base already holds the rules: no test line can hold this criterion. The break shows the one
  thing the line would: that the test fails when the rule is not there. The part before took the
  same form (`docs/plans/2026-12-08-suite-green-and-proof.md`, its first decision).
- The tester writes the tests, in its two runs, and no builder starts. The feature's ask says so
  ("when that agent exists, it takes the later areas"), and `agents/lem-tester.md` exists now.
  Its rule 1 (a test fails on the base) cannot hold here, so the break of each case stands in for
  it, as the decision above says.
- No guard of `docs/rulings/history.md` moves. The list marks
  `unit/criteria/test_show.py::test_a_plan_never_puts_a_task_on_the_fast_track` covered by C102;
  it stays by name all the same, and C102 extends the test beside it. A guard that stays cannot
  hold less, which is the careful topic of this task.
- A row that a test on the branch holds gets no second test: AGENTS.md ("an edit of the unit case
  that holds it already") and the tester's rule 4 ("An existing case first").
- C106 without its input "two votes of one persona" (the ask's words); the open task
  small-landing-defects-from-the-suite-designs repairs that rule.
- C094 is written in this part's own file. The candidate's two C094 tests were in
  `tests/unit/asks/test_criteria_answer.py`, a file the branch does not have.
- The tests go into `tests/unit/criteria/`, the area's folder, which holds its fixtures
  (`world.py`, `asking.py`); X004 goes beside the asks' tests in `tests/unit/asks/`, and C105 is
  a case of the `criteria-change` table, as task 2 says (decision 4 of the task).

## What it will not verify

- That the words of a refusal or of a question read well: no test reads a sentence, by the
  feature's rule. The review reads the words.
- The input "two votes of one persona" of C106 (above).
- That an agent cannot claim the owner's word with `--by owner`: the list leaves topics 7 and 9
  without a test until the owner answers (part 2, "What the list leaves without a test"), and the
  open task owner-word-and-builder-reach-held-in-code builds that guard.
- The time of the fast levels on main before and after: the tester gives the time of its own
  files only; the feature's last criterion measures the whole run.
