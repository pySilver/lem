# Fewer tests and shorter docstrings

careful: yes. The owner chose Careful, and task 1 reaches "A criterion's test is taken as its proof when it is not" and "A change bends a ruling of the owner": it narrows when a criterion gets a test and changes the words of his ruling "A test only for a break worth catching"; task 3 reaches "A pull request says green when it should not", since a wrong trim lets a branch delete a test of the base and stay green.

## Acceptance criteria

Size: full, because the rules for tests and docstrings change in the tester's, the builder's, the investigator's and the review's texts, and Lem's suite gets a gate for both.

1. A criterion gets a test only when its change could silently break something the project's own list says is important, or a compatibility promise in its `AGENTS.md`, or when it is the single end-to-end run of a main path; every other criterion gets a line `- no test: REASON` in the pull request, and similar cases share one table-driven test whose rows can be removed one at a time.
   ```mermaid
   flowchart TD
     A["A criterion of a change"] --> B{"Could it break silently something the project lists, or a compatibility promise?"}
     B -->|"yes"| C["One test, or a row of the test of that rule"]
     B -->|"no"| D{"Is it the one end-to-end run of a main path?"}
     D -->|"yes"| E["One journey for that path"]
     D -->|"no"| F["no test: REASON"]
   ```
2. A bug fix adds a test only when the bug was silent and broke something the project lists as important or a compatibility promise, and its pull request says in one line which of the two it was or why no test was added.
3. A docstring that Lem writes or edits says what the code does and why, in at most 15 lines for a module and 5 for a function or a class, and names no plan, no decision number and no date of a decision; Lem leaves alone the docstrings it does not otherwise change. In Lem, the 55-line module docstring of `src/lem/addons/proposals/review_sent.py` would fit in 15 lines, with the plan of 2026-12-13 left to git and `docs/plans/`.
4. In Lem's own repository only (adopting repositories get no such limit), the tests fail a branch that has more test functions than the recorded budget and print the count and the budget; the budget starts at 1,176 on 2026-12-18, anyone may lower it, only the owner may raise it, and a branch over it either removes low-value tests, listed in its pull request, or waits for the owner.
   1. The budget is 1,176 test functions.
   2. A branch adds 12 tests and removes none: 1,188.
   3. The gates level fails with "1,188 test functions, budget 1,176".
   4. The landing's repair removes 12 tests of low value by the tester's rules, or the owner raises the budget, and the level is green.
5. In Lem's own repository, the tests fail a branch that adds a docstring over the limit of criterion 3 or makes one longer, and the failure names the file and the function; docstrings that were already too long when this check arrived do not fail until someone cuts them. A new function with a 9-line docstring in `src/lem/cli/ask/put.py` fails; the 55 lines of `review_sent.py` do not.
6. When a branch removes tests that the test rules would not have asked for, the review does not treat that as lowering quality, and the pull request lists them in one line per file with the count and the reason, for example `- tests/unit/sessions/test_seat_run.py: 6 tests removed, they only checked the wording of a message`.

## How it works

A new test of a branch, after this change:

1. A builder changes how `lem land` reads a review record. A wrong read would let a pull request say green with a must-fix open, and nothing would show an error.
2. That is a silent break of a topic, so the criterion gets one test, or one row of the table test that holds that rule already.
3. Another criterion changes the words of a refusal. A wrong word shows to the owner at once: no test, and its line is `- no test: a message a person sees; a wrong one shows at once`.
4. The tester adds one row and one function. The gates level counts 1,177 test functions against a budget of 1,176 and fails.
5. The landing's repair folds two tests of the same rule into one table test, or removes one that only checks words, with a line under `## The bar`. The count is 1,176, and the level is green.

A docstring after this change:

1. A builder adds a function with a docstring of 9 lines in `src/lem/cli/ask/put.py`.
2. The gates level reads each Python file the branch changes, at the fork and at the tip.
3. The docstring is new and over 5 lines: the level fails with `src/lem/cli/ask/put.py:FUNCTION: 9 lines, cap 5`.
4. The 55-line module docstring of `review_sent.py`, which the branch did not make longer, passes.

## How it holds the load

The test budget parses each `.py` file under `tests/` (about 440 files) with `ast` and counts the functions; a parse of that size takes about one to two seconds (an unmeasured estimate). The docstring gate reads only the Python files the branch changes, each at two commits, so a branch of 20 files reads 40 texts, not the 2,100 files of the load line. The builders of tasks 2 and 4 measure the time of their gates on the branch with `time` and put it in their reports; over 10 seconds is a finding of the build.

## Rules and their places

**A criterion gets a test only for a silent break of a topic or of a compatibility rule, or as the one journey of a main path; a bug fix the same, and its pull request says which, or why none.** Searched with `reaches a topic`, `reaches one of the project's topics`, `reaches no topic`, `reaches neither`, `out of reach`, `break worth catching` and `a fix's test`, in `skills/`, `agents/`, `AGENTS.md`, `docs/` and `src/lem`, and one layer up in the readers of the `- no test:` line (`src/lem/model/landing/checks_red.py`, `src/lem/cli/criteria/show.py`). Places:
- `agents/lem-tester.md`: rule 2 (`A test only for a break worth catching`), the run's line on a refused test (line 41), rule 10 (`An investigator's test`): task 1.
- `agents/lem-builder.md`: rule 3: task 1.
- `skills/lem/stages/build.md`: the tester's brief line (lines 26 to 35) and the test lines at the end of the build (lines 222 to 228): task 1.
- `skills/lem/stages/build-repair.md`: line 47: task 1.
- `skills/lem/prompts/small.md`: step 3: task 1.
- `skills/lem/prompts/investigator.md`: step 1 of "A bug": task 1.
- `skills/lem/prompts/review.md`: step 7, the `- no test:` reasons and "a test out of reach": task 1.
- `src/lem/model/landing/checks_red.py`: the refusal's words for a criterion with no line (lines 144 to 152), and `src/lem/cli/criteria/show.py`: its help (line 59): task 1.
- `AGENTS.md`: "Checks", the paragraph "A change gets a test only for a break worth catching": task 5.
- `docs/rulings/rulings.md`: the bullet "A test only for a break worth catching": task 5.

**A row of a table test can be removed alone: each row carries its own id, and the review names a row by it.** Searched with `parametrize`, `out_of_reach`, `parts_of` and `OutOfReach`. Places:
- `agents/lem-tester.md`: rule 4 (`An existing case first`): task 1.
- `skills/lem/prompts/review.md`: step 7, "a test out of reach", and step 8's `out_of_reach`: task 1.
- `src/lem/model/landing/trim_tests.py` (`parts_of`, `entry_block`) and `src/lem/model/landing/trim_lines.py`: task 3.

**A removed test that the rules of a test give no place holds as a lowered bar, with one line per file under `## The bar`: its path, its count of removed tests and its reason.** Searched with `## The bar`, `removed test`, `lowered bar` and `It holds only when`. Places:
- `agents/lem-tester.md`: rule 7: task 1.
- `skills/lem/prompts/review.md`: step 7, "The bar and the proof": task 1.
- `skills/lem/stages/plan.md`: step 1, `## The bar`, and `agents/lem-builder.md` rule 13: task 1.
- `src/lem/app/landing/pr_removed_tests.py` already gives one line per file with the count and the reason: no change.

**A docstring that Lem writes or edits has at most 15 lines for a module and 5 for a function or a class, and names no plan, no decision number and no date of a decision.** Searched with `docstring`, `docstrings` and `module's docstring` in `agents/`, `skills/`, `AGENTS.md`. Places:
- `agents/lem-builder.md`: a rule beside rule 14: task 1.
- `agents/lem-tester.md`: a line that its tests' docstrings take the builder's rule: task 1.
- `skills/lem/prompts/landing-polish.md`: item 1: task 1.
- `AGENTS.md`: "Rules for a change here" (internals go to "the docstrings"), "Layout" ("Each module's docstring says what it does and why"): task 5.
- `tests/gates.py` and the gate's module: task 4.

**The test budget of Lem's suite goes down by anyone's commit and up only on the owner's word.** Places: the budget's comment in task 2's module, `AGENTS.md` "Checks" and a bullet of `docs/rulings/rulings.md`: tasks 2 and 5.

## Tasks

1. **The rules of a test and of a docstring in Lem's texts** (criteria 1, 2, 3 and 6). Tests after: these are texts for agents and two messages, whose test is a real task; the tester gives each its `- no test:` line. Files: `agents/lem-tester.md`, `agents/lem-builder.md`, `skills/lem/stages/build.md`, `skills/lem/stages/build-repair.md`, `skills/lem/stages/plan.md`, `skills/lem/prompts/small.md`, `skills/lem/prompts/investigator.md`, `skills/lem/prompts/review.md`, `skills/lem/prompts/landing-polish.md`, `src/lem/model/landing/checks_red.py`, `src/lem/cli/criteria/show.py`, and the lines of `tests/unit/texts/word_limits.toml` only where a text passes its ceiling. What each place says after it:
   - A criterion gets a test only when its change could break silently something a topic names, or a compatibility rule the project's `AGENTS.md` names, or when it is the one journey of a main path. A silent break is one that shows no error, no refusal and no red check where it happens, so the work goes on with a wrong result. A main path is a path a developer takes every day through the product, from its start to its end. In doubt, a change reaches.
   - A bug fix takes the same rule: a loud bug (a crash, a refusal, a red check, a page that does not load) gets no test. The investigator commits its test of the bug only when the bug is silent and reaches a topic or a compatibility rule; otherwise it writes the command and the output that show the bug in `investigation.md` and commits nothing. The criterion's line is the one line the pull request reads: `- no test: REASON` when it gets none, and for a test the lead, or on the fast track the session, logs `lem decisions log SLUG --by lead --what "the fix's test" --chose "a silent break of TOPIC"` (or of the compatibility rule), which the pull request lists.
   - Rule 4: similar cases share one table-driven test, each row with its own id (`pytest.param(..., id="...")` in Python), so that one row can go alone.
   - Rule 7: one line per file under `## The bar`, `- PATH: N tests removed, REASON`; a removed test that the rules of a test give no place (it checks words, a layout, a version, inner structure, or a rule that cannot break silently) is a reason that holds.
   - The review: a removed test holds also when the rules of a test give it no place, by the reason it names; a new journey of a main path is in reach; a row the branch adds to a table test is named out of reach as `test_x[ID]`.
   - A docstring has at most 15 lines for a module and 5 for a function or a class, says what the code does and why, and names no plan, no decision number and no date of a decision. A builder keeps every docstring it writes or edits to that rule, and leaves alone the docstrings it does not otherwise change. The polish pass checks the docstrings the change wrote against it.
2. **The budget of test functions** (criterion 4). Tests after: the shape of the count decides where its case goes. A module beside `tests/words.py` (`tests/budget.py`, the builder may name it otherwise) counts each function, `def` or `async def` at any depth, whose name starts with `test_`, in each `.py` file under `tests/`, by `ast`; it gives 1,176 on the base 7d0907abe, as `grep -rE "^\s*(async )?def test_" tests --include='*.py'` counts. Its constant `BUDGET = 1176` has a comment: anyone lowers it, it goes up only on the owner's word, in the commit that raises it. A case in `tests/gates.py` fails with `1,188 test functions, budget 1,176` past it, and names the two ways out: remove tests the rules of a test give no place, each file under `## The bar`, or the owner raises the budget. Files: the new module, `tests/gates.py`.
3. **A trim removes one row of a table test** (criterion 1). Tests first: the trim's facts are a file's text before and after and the review's entry, which a unit case can give now, and a red case tells the builder what to make. Today a review entry `test_x[ID]` makes `trim_tests.found` take the whole `test_x`, so a commit that deletes a whole table test, rows of the base too, passes as a trim, and a commit that deletes only that row does not. After it, an entry whose name holds `[ID]` names the one element of a `pytest.mark.parametrize` list that is `pytest.param(..., id="ID")`: the trim allows only that element's lines, and an entry whose id names no such element names no test (the trim refuses, as for a name it cannot find). Files: `src/lem/model/landing/trim_tests.py`, `src/lem/model/landing/trim_lines.py`; the case extends the cases of the trim that exist (`tests/unit/landing/`).
4. **The docstring gate** (criterion 5). Tests after: where the reading of the fork goes decides the case's place. A module beside the budget's reads each `.py` file the branch changes (`levels.diff_of`), at the fork (`git show FORK:PATH`; a file that is not there has no docstrings) and at the tip, and gives each docstring of the module, a class or a function, at any depth, by its qualified name, with its count of lines (`inspect.cleandoc` of its text). A docstring past its cap fails when the fork has none of that name, or a shorter one. A diff it cannot read fails with its why. A case in `tests/gates.py` fails with `PATH:NAME: N lines, cap C`, one line for each, and passes on `main`, where the diff is empty. Files: the new module, `tests/gates.py`.
5. **The documents** (the writer). `AGENTS.md`: the paragraph "A change gets a test only for a break worth catching" in "Checks" takes the rule of task 1, and the gates of tasks 2 and 4 join the list of what `--level gates` holds, with the budget's rule; "Rules for a change here" and "Layout" name the docstring's cap. `docs/rulings/rulings.md`: the bullet "A test only for a break worth catching" takes the words of criteria 1 and 2 (the owner approved them on 2026-12-18), and two bullets under "The plan, the build and the tests": the docstring's cap ("Module 15, other 5", 2026-12-18) and the test budget ("Only your word", 2026-12-18). `docs/flow.md`, `docs/settings.md` and `docs/codex.md`: each sentence about when a criterion gets a test that task 1 makes false. Serves no criterion.

## Decisions

- The count: each function whose name starts with `test_`, at any depth, in each `.py` file under `tests/`. It gives 1,176 on the base, the owner's number, and counts the gates and two helper files as `grep` does; a count of collected cases would differ with each parametrized row, and the owner picked "Test functions".
- The budget is a constant in a module of the tests, not a file of settings: one number, read by one case, and Lem's own.
- The docstring gate compares with the fork from `origin/BASE`, as the landing's own diff does (`levels.diff_of`), and keeps no list of the old docstrings: a list of about 530 lines would meet each branch that touches one of them. A file the branch moves has its docstrings counted as new, a rare case whose cost is one cut.
- The docstring gate reads every Python file the branch changes, the tests and the scripts too: criterion 3 holds for every docstring Lem writes.
- A docstring's lines are the lines of `inspect.cleandoc` of its text, the blank ones inside it too.
- The fix's one line for a test is a logged decision, which the pull request lists from the record, and not a new form of the `- test:` line: a new field of a criterion is a change of a record's form, which takes two releases.
- This branch ends at or under 1,176 test functions. Its new cases are rows of tests that exist where they can be; where it still goes over, the tester folds two or more tests of one rule into one table test, a move that keeps each check (the installed review holds "the rule moved to a test you name"), and lists each file under `## The bar`. No test is removed for its low value here: the installed review reads the old rule of the bar until a release holds task 1 (`skills/lem/stages/land.md`, lines 241 to 246), and the prune is the later task `prune-the-tests`.
- A row removable alone is a `pytest.param` with an `id`: an id that pytest makes from the values cannot be read back from the file with certainty, so the trim takes only explicit ids.

## What it will not verify

- That the suite stops growing, and the cost of each new rule: the pull request names a comparison of ten tasks after it against the 51 red runs before it (`evidence/failures/report.md` of the task directory), by the owner's rule on a change of Lem.
- The texts of task 1 by a test: their test is a real task, as `AGENTS.md` says for a stage file.
- The prune of the tests and the cut of the docstrings: the two later tasks `prune-the-tests` and `cut-the-docstrings`, after a release holds this task's rules.
