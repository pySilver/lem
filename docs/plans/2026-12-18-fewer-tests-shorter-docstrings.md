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
4. The branch stands at 1,176 test functions, and the tester adds one row and one function. The gates level counts 1,177 test functions against a budget of 1,176 and fails.
5. The landing's repair folds two tests of the same rule into one table test, or removes one that only checks words, with a line under `## The bar`. The count is 1,176, and the level is green.

A docstring after this change:

1. A builder adds a function with a docstring of 9 lines in `src/lem/cli/ask/put.py`.
2. The gates level reads each Python file the branch changes, at the fork and at the tip.
3. The docstring is new and over 5 lines: no docstring of the fork's files has its text, and the fork has no docstring of that name in that file. The level fails with `src/lem/cli/ask/put.py:FUNCTION: 9 lines, cap 5`.
4. The 55-line module docstring of `review_sent.py`, which the branch did not make longer, passes. So does that file moved to another folder, or a function renamed with its docstring kept: the fork's files hold the same text.

## How it holds the load

The test budget parses each `.py` file under `tests/` (about 440 files) with `ast` and counts the functions; a parse of that size takes about one to two seconds (an unmeasured estimate). The docstring gate reads only the Python files the branch changes: the tip's from the worktree, and the fork's all in one `git cat-file --batch` process, one `FORK:PATH` line each, never one `git show` for each file (one `git show` for each of 2,100 files took 28.53 s, the reviewer's run on 7d0907abe in the plan talk). A branch of 20 files reads 40 texts; the load line's worst case is a branch that changes every Python file, which the later task `cut-the-docstrings` comes near with about 530. The builders of tasks 2 and 4 time their module's function with `time`, task 4's on a diff of every Python file under `src/lem` and `tests/`, and put both times in their reports: the two together over 10 seconds is a finding of the build.

## Rules and their places

**A criterion gets a test only for a silent break of a topic or of a compatibility rule, or as the one journey of a main path; a bug fix gets one only for a silent break of a topic or of a compatibility rule, never a journey, and its pull request says which, or why none.** Searched with `reaches a topic`, `reaches one of the project's topics`, `reaches no topic`, `reaches neither`, `reaches none`, `out of reach`, `break worth catching`, `a fix's test`, `failing test`, `investigator's test`, `test that fails because`, `reproduces it`, `the reproducing test` and `denies a reach`, in `skills/`, `agents/`, `AGENTS.md`, `docs/` and `src/lem`, and one layer up in the readers of the `- no test:` line (`src/lem/model/landing/checks_red.py`, `src/lem/cli/criteria/show.py`) and of an investigation's commit (`src/lem/model/task/investigation.py`). Places:
- `agents/lem-tester.md`: rule 2 (`A test only for a break worth catching`), rule 3 (the one journey of a main path is its level), rule 7 (that journey is never a test with no place), rule 10 (`An investigator's test`), the run's line on a refused test (line 41): task 1.
- `agents/lem-builder.md`: rule 3, and the investigator's job ("your one commit is a test that fails because of the bug"): task 1.
- `skills/lem/SKILL.md`: the opening ("each with a test where it reaches what must never go wrong or a compatibility rule") and the investigated bug ("reproduces it as a failing test"): task 1.
- `skills/lem-root-cause/SKILL.md`: its description ("a failing test holds it"): task 1.
- `skills/lem/stages/build.md`: the tester's brief line (lines 26 to 35) and the test lines at the end of the build (lines 222 to 228): task 1.
- `skills/lem/stages/build-repair.md`: line 47: task 1.
- `skills/lem/stages/new.md`: "The fast track", step 3 (the session logs a tested fix's decision from the builder's reply): task 1.
- `skills/lem/stages/plan.md`: step 1 ("After a bug, the investigator's test comes before it"): task 1.
- `skills/lem/stages/investigate.md`: the call *small* ("keeps the reproducing test"): task 1.
- `skills/lem/stages/feature.md`: step 4 of a part and the end ("the investigator's failing test", its cherry-pick), each only when the investigation names a commit: task 1.
- `skills/lem/prompts/lead.md`: step 2 ("the commit of the test that reproduces it"): task 1.
- `skills/lem/prompts/small.md`: step 1 ("its test on the branch reproduces the bug") and step 3: task 1.
- `skills/lem/prompts/investigator.md`: step 1 of "A bug" and the report's `## Reproduced`: task 1.
- `skills/lem/prompts/review.md`: the early read (its line on each `- no test: REASON`), step 7 (the `- no test:` reasons, a loud reason, a journey of a main path, "a test out of reach"): task 1.
- `skills/lem/prompts/merge.md`: step 3, a reason that denies the reach of a topic: task 1.
- `skills/lem/prompts/feature-review.md`: step 4 reads the reason "as step 7 says": keeps it, no change.
- `skills/lem/prompts/landing-findings.md`: step 1 writes a must-fix's test "when rule 2 ... gives it one": keeps it, no change.
- `src/lem/model/task/investigation.py` (`fix_refusal`): takes `--reproduced` with no commit already: keeps it, no change.
- `src/lem/model/landing/checks_red.py`: the refusal's words for a criterion with no line (lines 144 to 152), and `src/lem/cli/criteria/show.py`: its help (line 59): task 1.
- `AGENTS.md`: "Checks", the paragraph "A change gets a test only for a break worth catching": task 5.
- `docs/rulings/rulings.md`: the bullet "A test only for a break worth catching": task 5.
- `docs/flow.md`: "The checks and the review", and `docs/free-hour.md`: "A proposal keeps the rules": task 5.

**A row of a table test can be removed alone: each row is a `pytest.param` with an `id`, on lines of its own, in the list literal of its `pytest.mark.parametrize`, and the review names it as `test_x[ID]`.** Searched with `parametrize`, `out_of_reach`, `out of reach`, `parts_of`, `OutOfReach`, `Reach` and `deleting only the test`. Places:
- `agents/lem-tester.md`: rule 4 (`An existing case first`): task 1.
- `skills/lem/prompts/review.md`: step 7, "a test out of reach", and step 8's `out_of_reach`: task 1.
- `skills/lem/prompts/landing-findings.md`: step 2 (a should "a test out of reach:"): task 1.
- `skills/lem/stages/land.md`: step 5, the tests out of reach before `file`: task 1.
- `skills/lem/stages/land-repair.md`: step 5, each test out of reach beside a must-fix: task 1.
- `src/lem/model/landing/trim_tests.py` (`parts_of`, `found`, `entry_block`, `all_named`) and `src/lem/model/landing/trim_lines.py` (`beside_of`, `tests_trimmed`): task 3.
- The docstrings of `src/lem/model/landing/review_said.py` (`Reach`) and `src/lem/records/landing/review.py` (`OutOfReach`); no key changes: task 3.

**A removed test that the rules of a test give no place holds as a lowered bar, with one line per file under `## The bar`: its path, its count of removed tests and its reason; the review keeps one `bar` entry for each removed test.** Searched with `## The bar`, `removed test`, `lowered bar`, `each case you removed`, `It holds only when` and `- PATH: REASON`. Places:
- `agents/lem-tester.md`: rule 7, and "Your report" (each case you removed): task 1.
- `skills/lem/prompts/review.md`: step 7, "The bar and the proof" (one `bar` entry for each test stays, which `pr_removed_tests.tests_of` counts): task 1.
- `skills/lem/stages/plan.md`: step 1, `## The bar`, and `agents/lem-builder.md` rule 13: task 1.
- `skills/lem/stages/build.md`: "The report" (each removed case with its reason): task 1.
- `skills/lem/prompts/small.md`: step 5 (a lowered bar's reason in the commit's message) and step 9 (each case you removed): task 1.
- `skills/lem/prompts/landing-findings.md`: step 1 (the line of a lowered bar under `## The bar`): task 1.
- `skills/lem/stages/land.md` copies the report's tests into the proposal's notes: keeps it, no change.
- `src/lem/app/landing/pr_removed_tests.py` already gives one line per file with the count and the reason: no change.

**A docstring that Lem writes or edits has at most 15 lines for a module and 5 for a function or a class, and names no plan, no decision number and no date of a decision.** Searched with `docstring`, `docstrings` and `module's docstring` in `agents/`, `skills/`, `AGENTS.md`. Places:
- `agents/lem-builder.md`: a rule beside rule 14: task 1.
- `agents/lem-tester.md`: a line that its tests' docstrings take the builder's rule: task 1.
- `skills/lem/prompts/landing-polish.md`: item 1: task 1.
- `AGENTS.md`: "Rules for a change here" (internals go to "the docstrings"), "Layout" ("Each module's docstring says what it does and why"): task 5.
- `tests/gates.py` and the gate's module: task 4.

**The test budget of Lem's suite goes down by anyone's commit and up only on the owner's word: a commit that raises it quotes his sentence and names his decision, which `lem decisions log SLUG --by owner` logged with its proof.** Searched with `threshold`, `only on his word`, `goes up only`, `BUDGET` and `--repair-limit`. Places:
- the budget's comment in task 2's module: task 2.
- `skills/lem/prompts/landing-check.md`: "no threshold is changed to make one pass": keeps it, no change; a repair builder never raises the budget.
- `skills/lem/stages/land-repair.md`: step 4, two repair builders and then `lem land checks SLUG --repair-limit`, his block in "Waits for you" and his word: keeps it, no change.
- the review: it reads each diff against Lem's topic "A change bends a ruling of the owner", and the bullet of task 5 is that ruling: keeps it, no change.
- the pull request: its fold of the owner's decisions shows his decision with his words (`pr_folds.py`): keeps it, no change.
- `AGENTS.md` "Checks" and a bullet of `docs/rulings/rulings.md`: task 5.

## Tasks

1. **The rules of a test and of a docstring in Lem's texts** (criteria 1, 2, 3 and 6). Tests after: these are texts for agents and two messages, whose test is a real task; criterion 1's line is task 3's test, and the tester gives criteria 2, 3 and 6 each its `- no test:` line. Files: `agents/lem-tester.md`, `agents/lem-builder.md`, `skills/lem/SKILL.md`, `skills/lem-root-cause/SKILL.md`, `skills/lem/stages/build.md`, `skills/lem/stages/build-repair.md`, `skills/lem/stages/new.md`, `skills/lem/stages/plan.md`, `skills/lem/stages/investigate.md`, `skills/lem/stages/feature.md`, `skills/lem/stages/land.md`, `skills/lem/stages/land-repair.md`, `skills/lem/prompts/lead.md`, `skills/lem/prompts/small.md`, `skills/lem/prompts/investigator.md`, `skills/lem/prompts/review.md`, `skills/lem/prompts/merge.md`, `skills/lem/prompts/landing-findings.md`, `skills/lem/prompts/landing-polish.md`, `src/lem/model/landing/checks_red.py`, `src/lem/cli/criteria/show.py`. No line of `tests/unit/texts/word_limits.toml` changes: a line goes up only on the owner's word (`docs/rulings/rulings.md`, "The plan, the build and the tests"). Each text keeps under its ceiling by its new words taking the place of the old ones; `skills/lem/prompts/review.md` has 40 words of room (6,392 words, ceiling 6,432), and `agents/lem-tester.md` 245. A text that cannot hold its rule under its ceiling is the builder's stop, named in its report, never a raise. What each place says after it:
   - A criterion gets a test only when its change could break silently something a topic names, or a compatibility rule the project's `AGENTS.md` names, or when it is the one journey of a main path. A silent break is one that shows no error, no refusal and no red check where it happens, so the work goes on with a wrong result. A main path is a path a developer takes every day through the product, from its start to its end. In doubt, a change reaches.
   - The journey of a main path: tester rule 3 takes it as the level of that path, since no faster level shows the whole path; a path that has its journey on the base gets no second one, and its criterion extends that journey or takes another line. Rule 7 never counts that journey as a test with no place. The review's step 7 holds it as in reach.
   - A bug fix gets a test only when its bug was silent and reaches a topic or a compatibility rule; a loud bug (a crash, a refusal, a red check, a page that does not load) gets none, and the journey of a main path is never a fix's test. The investigator commits its test of the bug only when the bug is silent and reaches a topic or a compatibility rule; otherwise it writes the command and the output that show the bug under `## Reproduced`, as its `yes, by hand` line, and commits nothing. Each reader of the investigator's test (`SKILL.md`, `lem-root-cause`, the builder's investigator job, `lead.md` step 2, `small.md` step 1, `plan.md` step 1, `investigate.md`'s call *small*, `feature.md`'s split and end) reads it as "its test, when it committed one", the same path that a bug no test can show takes today (`investigator.md` step 1, "commit nothing").
   - The criterion's line is the one line the pull request reads: `- no test: REASON` when it gets none. A loud reason names what shows the break where it happens (`- no test: loud: lem land refuses with no-tip`), and the review's step 7, its early read and `merge.md` step 3 hold such a reason on a topic only when its run, or the code path it names, shows that error, refusal or red check. For a tested fix, the lead logs `lem decisions log SLUG --by lead --what "the fix's test" --chose "a silent break of TOPIC" --why "WHAT SHOWED NO ERROR"` (or of the compatibility rule), which the pull request lists; on the fast track, where a fix that reaches a topic leaves the track, the session logs it with `--by lem` at step 3 of "The fast track" (`stages/new.md`) when the builder's reply names a test for a compatibility rule.
   - Rule 4: similar cases share one table-driven test, each row a `pytest.param(..., id="...")` on lines of its own, in the list literal of its `pytest.mark.parametrize`, so that one row can go alone. A row of a list named elsewhere (`WRITERS` in `tests/unit/landing/test_early_read_starts.py`) or sharing a line with another row is no row the trim can take.
   - Rule 7: one line per file under `## The bar`, `- PATH: N tests removed, REASON`; a removed test that the rules of a test give no place (it checks words, a layout, a version, inner structure, or a rule that cannot break silently) is a reason that holds. The tester's report, the fast track's reply (`small.md` step 9) and the lead's report (`build.md`, "The report") name each such file by that same line; on the fast track the line goes in the commit's message (`small.md` step 5); `landing-findings.md` step 1 writes a lowered bar's line in that form. The review keeps one `bar` entry for each removed test.
   - The review: a removed test holds also when the rules of a test give it no place, by the reason it names; a new journey of a main path is in reach; a row the branch adds to a table test is named out of reach as `test_x[ID]`. The repair of a test out of reach (`landing-findings.md` step 2, `land.md` step 5, `land-repair.md` step 5) deletes only that row's lines when the entry names a row, with the same one commit and `- no test: REASON`.
   - A docstring has at most 15 lines for a module and 5 for a function or a class, says what the code does and why, and names no plan, no decision number and no date of a decision. A builder keeps every docstring it writes or edits to that rule, and leaves alone the docstrings it does not otherwise change. The polish pass checks the docstrings the change wrote against it.
2. **The budget of test functions** (criterion 4). Tests after. The builder writes a module beside `tests/words.py` (`tests/budget.py`, the builder may name it otherwise), which holds no `test_` function: it counts each function, `def` or `async def` at any depth, whose name starts with `test_`, in each `.py` file under `tests/`, by `ast`, and gives the finding past the budget, `1,188 test functions, budget 1,176`, with the two ways out: remove tests the rules of a test give no place, each file under `## The bar`, or the owner raises the budget. It gives 1,173 on the base 7d0907abe; `grep -rE "^\s*(async )?def test_" tests --include='*.py'` gives 1,176, three of them lines inside the strings `TEST_B` and `TEST_B_AFTER` of `tests/contract/test_removed_lines.py`. Its constant `BUDGET = 1176`, the approved start, has a comment: anyone lowers it; it goes up only on the owner's word, in a commit that quotes his sentence and names his decision that `lem decisions log SLUG --by owner` logged with its proof; no repair builder raises it (`landing-check.md`). The tester, in run 2, writes the case in `tests/gates.py` that fails with that finding, and the criterion's test: a unit case of the module's count and finding on a folder of its own facts, which fails on the base, where the module is not there. Files: the new module (the builder); `tests/gates.py` and the unit case (the tester).
3. **A trim removes one row of a table test** (criterion 1). Tests first: the trim's facts are a file's text before and after and the review's entry, which a unit case can give now, and a red case tells the builder what to make. Today a review entry `test_x[ID]` makes `trim_tests.found` take the whole `test_x` (`parts_of` drops `[ID]`), so a commit that deletes a whole table test, rows of the base too, its class, or its whole file passes as a trim, and a commit that deletes only that row does not. After it, an entry whose name holds `[ID]` is a row entry in every path of the trim: it names the one element of the list literal of a `pytest.mark.parametrize` of `test_x` that is `pytest.param(..., id="ID")` on lines no other element shares; `entry_block` allows only that element's lines; `all_named` never takes a row entry as its test named whole, so a file's deletion fails; `beside_of` names no test whole for it, so nothing only the test used, and no class it empties, may go. An entry whose id names no such element names no test, and the trim refuses, as for a name it cannot find. The case gives the result of each path, for `test_x[new]` beside a base row `base`: the row alone is a trim; the whole function, the function in a class `TestCart`, the class, and the file are not; `id="new"` and `id="base"` on one line, and a row of a list named outside the decorator, are not. The docstrings of `review_said.Reach` and `records.landing.review.OutOfReach` name the row form; no key changes. Files: `src/lem/model/landing/trim_tests.py`, `src/lem/model/landing/trim_lines.py`, `src/lem/model/landing/review_said.py`, `src/lem/records/landing/review.py`; the case extends the cases of the trim that exist (`tests/unit/landing/`).
4. **The docstring gate** (criterion 5). Tests after. The builder writes a module beside the budget's, which holds no `test_` function: it reads each `.py` file the branch changes (`levels.diff_of`, which lists a moved file at both its paths), at the tip from the worktree and at the fork all in one `git cat-file --batch` process (a path the fork does not have has no docstrings), and gives each docstring of the module, a class or a function, at any depth, by its qualified name, with its text and its count of lines (`inspect.cleandoc` of its text). A docstring past its cap fails only when no docstring of the fork's files has the same text, and the fork's same file has none of that name or a shorter one: a moved file and a renamed function with their docstrings kept pass, as criteria 3 and 5 ask. A diff it cannot read fails with its why. The tester, in run 2, writes the case in `tests/gates.py` that fails with `PATH:NAME: N lines, cap C`, one line for each, and passes on `main`, where the diff is empty; and the criterion's test: a unit case of the module's finding on a fork's texts and a tip's, a new 9-line docstring against a kept 55-line one, a moved file and a renamed function, which fails on the base, where the module is not there. Files: the new module (the builder); `tests/gates.py` and the unit case (the tester).
5. **The documents** (the writer). `AGENTS.md`: the paragraph "A change gets a test only for a break worth catching" in "Checks" takes the rule of task 1, and the gates of tasks 2 and 4 join the list of what `--level gates` holds, with the budget's rule; "Rules for a change here" and "Layout" name the docstring's cap. `docs/rulings/rulings.md`: the bullet "A test only for a break worth catching" takes the words of criteria 1 and 2 (the owner approved them on 2026-12-18), and two bullets under "The plan, the build and the tests": the docstring's cap ("Module 15, other 5", 2026-12-18) and the test budget ("Only your word", 2026-12-18). `docs/flow.md`, `docs/settings.md`, `docs/codex.md` and `docs/free-hour.md` ("A proposal keeps the rules"): each sentence about when a criterion gets a test that task 1 makes false. Serves no criterion.

## Decisions

- The count: each function whose name starts with `test_`, at any depth, in each `.py` file under `tests/`, by `ast`. It gives 1,173 on the base and counts the gates and two helper files; `grep` gives 1,176, three lines in strings among them. The budget starts at 1,176, the owner's approved number, so the base has room for three. A count of collected cases would differ with each parametrized row, and the owner picked "Test functions".
- The budget is a constant in a module of the tests, not a file of settings: one number, read by one case, and Lem's own.
- The gates' modules are the builders'; the cases of `tests/gates.py` and the criteria's unit cases are the tester's: a plan builder edits no test (`agents/lem-builder.md`, rule 3). The builders time their module's function, not a gate run: `--level gates` takes no paths (`levels.selection`).
- Each criterion's line: criterion 1, task 3's trim case; criterion 4, task 2's unit case; criterion 5, task 4's unit case; criteria 2, 3 and 6, `- no test:` lines, texts for agents whose test is a real task, each with the topic it reaches.
- The docstring gate compares with the fork from `origin/BASE`, as the landing's own diff does (`levels.diff_of`), and keeps no list of the old docstrings: a list of about 530 lines would meet each branch that touches one of them. A docstring is new only when no docstring of the fork's changed files has its text: a move or a rename keeps it old.
- The docstring gate reads every Python file the branch changes, the tests and the scripts too: criterion 3 holds for every docstring Lem writes.
- A docstring's lines are the lines of `inspect.cleandoc` of its text, the blank ones inside it too.
- The fix's one line for a test is a logged decision, which the pull request lists from the record, and not a new form of the `- test:` line: a new field of a criterion is a change of a record's form, which takes two releases.
- This branch ends at or under 1,176 test functions. Its new cases are rows of tests that exist where they can be; where it still goes over, the tester folds two or more tests of one rule into one table test, a move that keeps each check (the installed review holds "the rule moved to a test you name"), and lists each file under `## The bar`. No test is removed for its low value here: the installed review reads the old rule of the bar until a release holds task 1 (`skills/lem/stages/land.md`, lines 241 to 246), and the prune is the later task `prune-the-tests`.
- A row removable alone is a `pytest.param` with an `id`: an id that pytest makes from the values cannot be read back from the file with certainty, so the trim takes only explicit ids.

## What it will not verify

- That the suite stops growing, and the cost of each new rule: the pull request names a comparison of ten tasks after it against the 51 red runs before it (`evidence/failures/report.md` of the task directory), by the owner's rule on a change of Lem.
- The texts of task 1 by a test: their test is a real task, as `AGENTS.md` says for a stage file.
- The prune of the tests and the cut of the docstrings: the two later tasks `prune-the-tests` and `cut-the-docstrings`, after a release holds this task's rules.
