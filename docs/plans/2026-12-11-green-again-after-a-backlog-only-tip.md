# Green again after a backlog-only tip

careful: yes, because criteria 1 and 2 change when a review covers a tip and so when a pull request says green (the topic "A pull request says green when it should not"), and criterion 3 decides whether the tests of a criterion fail on the base at their assertion (the topic "A criterion's test is taken as its proof when it is not").

## Acceptance criteria

Size: full, because the request holds two changes: the rule of when a review covers a tip that only adds backlog items after a new run of the checks, and the move of a test helper so that the tests of an earlier criterion prove it.

1. When the only commit after the reviewed tip adds backlog notes that Lem itself filed, and the failed test run on that commit later passes, one agent reads what each test printed, and if each test really ran, the pull request is green again with no new review.
   1. Round 1 reviews the tip `abc123` and leaves no must-fix, and Lem commits its backlog notes as the tip `def456`.
   2. A run of `lem criteria red` fails on `def456`, so the pull request is not green, and the checks must run again.
   3. The checks run again on `def456` and pass.
   4. A later run of `lem criteria red` passes on `def456`.
   5. Round 1 still covers `def456`, because its only new files are Lem's own backlog notes, so one agent reads what each test printed in that later run.
   6. That agent says each test ran, and the pull request is green again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_later_run_read.py` in `tests/unit/landing/test_later_run_read.py` `tests/unit/landing/test_failed_proof_run.py`
2. When the tip after the reviewed tip `abc123` also changes a file that is no backlog item Lem filed, such as `src/lem/model/landing/checks.py`, round 1 does not cover it after the checks ran again there: a review of the change is due, not the short read, and the pull request is not green until that review.
   1. Round 1 reviews the tip `abc123` and leaves no must-fix.
   2. A builder commits the tip `ghi789`, which changes `src/lem/model/landing/checks.py`.
   3. A run of `lem criteria red` fails on `ghi789`, the checks run again there and pass, and a later run of `lem criteria red` passes.
   4. Lem says that nobody reviewed what changed after round 1, and a review of the change is due.
   - no test: the change keeps this behavior of the base (a code commit after the review leaves it stale); the row of criterion 1's case holds it in the suite
3. When the two tests in `tests/unit/landing/test_failed_proof_run.py` run against the commit before the earlier fix (`d783eb4e9`), each fails at its own check and not at a missing import, so the tests show that the earlier fix was needed.
   1. The file `tests/unit/landing/test_failed_proof_run.py` of this branch is put into a worktree of `d783eb4e9`.
   2. Its tests `test_a_failed_run_on_the_checked_tip_makes_the_checks_due_and_names_criterion_2` and `test_an_open_pull_request_gets_a_new_round_when_a_run_fails_on_its_tip` run.
   3. Each fails at its own `assert`, and none fails at an import.
   - no test: its two tests pass on this task's base, which has the earlier fix; their failure at an assert on d783eb4e9 is kept in criterion-3-on-d783eb4e9.txt in the task's directory

## How it works

Which read comes due after a later run of `lem criteria red` passes on a tip where an earlier run failed:

```mermaid
flowchart TD
  A["A later run of the criteria's tests passes on the tip"] --> B{"Is the tip the reviewed tip, or only backlog items Lem filed after it?"}
  B -->|"yes"| C["The short read of what the later run printed is due"]
  B -->|"no"| D["A review of the change is due"]
  C --> E{"Does the short read say each test ran?"}
  E -->|"yes"| F["The pull request is green again"]
  E -->|"no"| G["Not green, and the reason names the criterion and its test"]
```

## Tasks

1. **A review covers the items Lem filed after it, also after the checks run again on them** (criteria 1 and 2). Tests first: the two cases are calls of the model (`review.holds`, `review.later_run` and `green.reasons` on a record and a `World`), and a red case tells the builder what to make. Today `review_cover.covers` (`src/lem/model/landing/review_cover.py`) proves the item-only commits from `landing.checked.tip` through `World.item_chain`, which `item_carry.gathered` (`src/lem/app/landing/item_carry.py`) builds only from `checked.items_after`; a new run of the checks on the items tip writes a `checked` whose tip is that tip and whose `items_after` is empty, so the chain is empty, `covers` gives False, `review.unmet` gives `STALE`, `review.later_run` gives None, and the request goes on to the owner through `review_cover.gone_on` once two rounds are used. The fix keeps the proof in git: the review covers the tip only when git proves that each commit from the start of the proof to the tip adds only paths of the items Lem filed in this landing (`landing.filed`, which a new run of the checks does not clear, the same paths `item_carry.proposed` reads), never by a record's word alone. The start of the proof is one of the two tips `review_cover.covers` already takes as covered before the items: the newest answered review's tip, or the tip a clean rebase carried that review to (`landing.based.tip`, when `carry.source` of the landing at that tip is the review's tip), since a rebase after the review rewrites the review's tip and it is then no ancestor of the items tip (question 2 of the plan talk). Files: `src/lem/model/landing/review_cover.py`, `src/lem/app/landing/item_carry.py` and the place that gathers the world (`World` in `src/lem/model/landing/world.py` when a new fact is needed beside `item_chain` and `proposal_items_from`), tests in `tests/unit/landing/test_later_run_read.py` for criterion 1 and beside it for criterion 2. A new fact of `World` is no record and no state, so the two-release rule does not reach it; a key added to a record does, and takes the rule of AGENTS.md.

   The tests build the world through git, not by hand (question 3 of the plan talk): a case gives the in-memory git of `tests/fakes/git.py` (`ModelGit`) the reviewed tip and the items commit, a record whose `checked` is the items tip with no `items_after` (the new run of the checks) and whose `filed` names the item, gathers the world with `app/landing/world.py::gather` (with `fetch=False`) over `fake_ports(ModelGit, LocalForge)` of `tests/fakes/ports.py` and a workspace whose task worktree is the `ModelGit` folder, and passes that world to `review.later_run`, `review.holds` and `green.reasons`, never an omitted world. The case imports no function this task adds: `gather` exists on the base, so the case starts there and fails at the cover assertion, and it fails on the branch when the new call is left out of `gather` (decision 7 of `lem decisions list`, the gate's pick on question 3 of the plan talk: rule 1 of `agents/lem-tester.md` and `checks_red.problem_of`). Criterion 1's case has a row for a rebase between the review and the items (round 1 reads A, a clean rebase makes R, the items commit N is a child of R). Criterion 2's row is the same case with a commit that changes `src/lem/model/landing/checks.py`.

   The fix closes the whole run of the item `docs/backlog/a-run-of-the-checks-on-the-tip-file-made-drops-the-items-after-the-review-so-the-review-no-longer-covers-it.md`, the same path with no failed run of the criteria's tests, so the builder of task 1 removes that item in its commit (decision 9 of `lem decisions list`).

   The test lines (question 4 of the plan talk): criterion 1 names its case. Criterion 2 holds a rule the base already has (on `94cb3225a`, a later passing run on a tip that changes code gives `STALE` in `review.unmet`, and `review.later_run` gives None), so no test of it can fail on the base, and `lem criteria red` refuses a test that passes there (`checks_red.problem_of`); its line is `- no test: the change keeps this behavior of the base (a code commit after the review leaves it stale); the row of criterion 1's case holds it in the suite`. Criterion 3's line is in task 2.
2. **The tests of the earlier criterion 3 fail at their assertion on its base** (criterion 3). Tests after: the task is itself a move of tests, with no code under it. Move `with_failure`, its import of `Failed` and the test that uses it, `test_an_open_pull_request_gets_a_new_round_for_the_short_read_of_a_later_run` (criterion 3 step 4, which needs `review.LATER_RUN` of the same task), from `tests/unit/landing/test_failed_proof_run.py` to `tests/unit/landing/test_later_run_read.py`, with the names they need (`FAILED`, `AFTER`, `OPENED`, `PREPARED`, `PROPOSED`, `with_run`). Then run the two tests of criterion 3 from this branch's `test_failed_proof_run.py` in a throwaway worktree of `d783eb4e9` (a `git worktree add --detach` under the task's directory, removed after), and keep what each printed in the task's directory as `criterion-3-on-d783eb4e9.txt`. Criterion 3's line is `- no test: its two tests pass on this task's base, which has the earlier fix; their failure at an assert on d783eb4e9 is kept in criterion-3-on-d783eb4e9.txt in the task's directory`, since `checks_red.precondition` refuses a run while a criterion has neither a test line nor a reason (question 4 of the plan talk). Files: `tests/unit/landing/test_failed_proof_run.py`, `tests/unit/landing/test_later_run_read.py`.

Task 2 shares `tests/unit/landing/test_later_run_read.py` with task 1, so task 2 runs after task 1.

## Plan talk

Who argued the plan: the reviewer, Codex, model GPT 6.2 Sol, effort high (its pane's status line; seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`, another family than the defender); the defender, Claude Code, Opus 5.5, effort high (its pane's status line). Seven turns, within the bound of 18.

The list, as the reviewer gave it:

1. **How does the proof identify the commit Lem made?** (task 1, decision 1). A builder amends Lem's item commit with other text; the path in `Landing.filed` still matches, and `item_carry.added` checks only the path and that it is new. A design choice. The plan's position: the proof is the base's own proof (path and newness, `item_carry.added`), and the base already covers an amended note at a path of `items_after` with no retry (`item_carry.gathered`, `model/landing/checks.py:89`), so the plan gives back the cover the same tip had before the failed run. The reviewer's position: after a change of the check commands, `checks_record.checked` replaces the record with empty `items_after`, and an amend after that has no item proof on the base, while task 1 accepts it through the path in `Landing.filed`; the proof should identify the filing Lem made. `stages/plan.md`, step 5, took it: the gate judged it cheap and kept the plan's position, the path proof (decision 8, by the gate: the note is text that does not run, the base accepts the same amend before a new run of the checks, and one later task can add a version key on `Filed`).
2. **Which tip starts the proof after an earlier clean rebase?** (task 1). Settled: the proof starts at the review's tip or at the tip a clean rebase carried it to (`carry.source`, `review_cover.covers`), repaired in e3f0f426b; the reviewer: closed, at the cause. Settled by the two, not checked by the review.
3. **What test checks that the landing builds the proof after the retry?** (task 1, tests first). A design choice. The plan's position after its repair (e3f0f426b): the case gathers the world through `item_carry` over `ModelGit` and passes it to `review.later_run`, `review.holds` and `green.reasons`, as `tests/unit/landing/test_review.py::test_only_new_items_recorded_by_filing_keep_review_coverage` does. The reviewer's position, which the defender did not refute: such a case still passes when the new call is left out of `app/landing/world.py::gather`, and a case that calls a new helper fails on `94cb3225a` at its import, which `checks_red.problem_of` names "does not start on the base commit"; the case should go through `gather`. `stages/plan.md`, step 5, took it: the gate judged it checkable and picked the reviewer's position (decision 7, by the gate: rule 1 of `agents/lem-tester.md` and `checks_red.problem_of`), written into task 1.
4. **How does criterion 2 pass this task's own proof check?** (task 1, decision 2). Settled: criteria 2 and 3 get `- no test:` lines with their reasons, since criterion 2 holds on the base and criterion 3's proof is the run on `d783eb4e9` (`checks_red.precondition`, `checks_red.problem_of`), repaired in e3f0f426b; the reviewer: closed. Settled by the two, not checked by the review.

Mechanisms a repair added: none. The repair of question 2 changes where the proof of decision 1 starts; the reviewer called it at the cause.

Raised, not argued: none. Refused as unpriced: a tie of the cover to the version of the item Lem filed (a new key on `Filed`, a commit or a digest), offered in the defender's first answer to question 1 and named by the reviewer's last turn; it went to the ladder with question 1.

What changed in the plan: task 1 (question 2) names the two starts of the proof; task 1 (question 3) says how the tests gather the world and that criterion 1's case has a row for a rebase between the review and the items; task 1 (question 4) gives criterion 2's line; task 2 (question 4) gives criterion 3's line.

## Decisions of the plan

- The cover of the items after a review rests on git's proof, never on a record alone. It rests on the code: `item_carry.chain` already proves item-only commits by git (`added`: each changed path is a new item, its parent has no such file), and a review that covers code it never read would make a request green that should not be (the first topic).
- Criterion 3 has no test line that `lem criteria red` runs. Its tests pass on this task's base, `main` at 94cb3225a, which has the code of the earlier task, so a red run of this task cannot show them fail; the run on `d783eb4e9` is the proof, kept in the task's directory for the review. It rests on `lem criteria red`, which runs each test on the branch and on this task's base.
- The other findings of the review of small-landing-defects-from-the-suite-designs stay out of this task, the item `docs/backlog/a-clean-rebase-after-a-failed-run-drops-the-fence-so-the-request-goes-green.md` among them: the owner picked m2.1 and m2.2 only (decision 2 of `lem decisions list`).

## Not verified

- A real pull request on GitHub that goes from not green to green on this path: the rule takes the facts (the record, the world that git's proof gives) and returns the verdict, so a unit case shows it; a journey would add the forge and nothing of the rule.
