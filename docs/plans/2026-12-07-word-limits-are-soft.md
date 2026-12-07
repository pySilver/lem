# The word limits of the texts for agents are soft

careful: yes, because it reaches two topics of the owner: "A change bends a ruling of the owner" (task 3 replaces the bullet of 2026-12-06 in `docs/rulings/rulings.md`, on his word of 2026-12-07 relayed from another session) and "the bar went lower" (task 1 makes the word-count test pass for a text past its line).

## Acceptance criteria

Size: full, because the rule of the word-count test, the last line of the landing level and a ruling of the owner change together.

1. A text for agents passes the word-count test up to two times its line in `tests/unit/texts/word_limits.toml`, and fails past that ceiling: with a line of 416 words for `skills/lem/stages/nap.md`, the file passes at 832 words, and at 833 words the test fails with a message that names `skills/lem/stages/nap.md`, its 833 words and its ceiling of 832.
2. The texts for agents together pass the word-count test up to two times the table's `total`, and fail past that ceiling: with a total of 416, texts of 832 words in all pass, and texts of 833 words in all fail with a message that names the 833 words and the ceiling of 832.
3. A text that a task changes and that is over its soft word limit, at or under its ceiling of two times that limit, is named in a note on the last line of the landing level's output, the line that the pull request shows for that check; the note asks for no act, and the check stays green:
   1. `skills/lem/stages/nap.md` has a soft word limit of 416 words, so its ceiling is 832.
   2. A task adds 20 words to it, so it has 436 words.
   3. The landing level passes, and the last line of its output names "skills/lem/stages/nap.md 436 of 416, ceiling 832" as over its soft word limit.
   4. `skills/lem/stages/park.md`, over its soft word limit too but not changed by the task, is not named.
4. When a task changes a text for agents and all texts for agents together are over the table's `total`, at or under two times it, the same note names the sum, the total and the ceiling: texts of 115,300 words in all against a total of 115,260 show "all texts for agents 115,300 of 115,260, ceiling 230,520" as over the soft word limit.
5. The rulings list holds the owner's word of 2026-12-07 in place of the bullet of 2026-12-06: under "The plan, the build and the tests", one bullet says that each line of `tests/unit/texts/word_limits.toml` is a soft limit and that the test fails only past two times a line or two times the total, with his words "those limits should be treated as soft limits, not hard. If hard is still recommended, lets put it x2 soft word limits." and the day 2026-12-07; the words "only on the owner's word; a repair that adds a sentence removes one" are gone from the list.

## How it works

The test and the landing level read one table, and each text falls in one of three bands.

```mermaid
flowchart TD
  A["A text for agents has N words, its line is L"] --> B{"N at or under L?"}
  B -->|"yes"| C["The test passes, nothing is named"]
  B -->|"no"| D{"N at or under 2 times L?"}
  D -->|"yes"| E["The test passes"]
  E --> F{"Did the task change the text?"}
  F -->|"yes"| G["The landing level's last line names it with its ceiling, a note that asks for no act, and the pull request shows that line"]
  F -->|"no"| C
  D -->|"no"| H["The test fails and names the text, N and the ceiling"]
```

## Tasks

1. **The test's rule is soft lines and a ceiling of two times** (criteria 1 and 2). Move the pure parts of `tests/unit/texts/test_word_counts.py` (the count of the texts, the read of the table, the findings) into a module `tests/words.py` beside `tests/levels.py`, where the test entry can import it too (`tests/__main__.py` puts `tests/` first on `sys.path`, and `tests/unit/core/test_landing_level.py` already imports `levels` that way). The findings fail a text only past two times its line, and the sum only past two times `total`; each message names the file or the sum, the count, its line (or `total`) and the ceiling, and says to remove words. Add a function that gives each text over its line and at or under its ceiling, with its count and its line, and the sum when it is over `total` and at or under two times it; task 2 reads it. A text with no line and a line with no file stay failures (decision 3). The message of a line with no file stays as today. The message of a text with no line says to lower the line of each text its words came from to that text's count only where the count is under the line, and to keep the line where the count is over it: a split that leaves `nap.md` at 426 words against its line of 416 keeps 416, since a line goes up only on the owner's word (decision 2). A case holds that message. Change the cases of the file to the new rule: a text at its ceiling passes, a text one word past it fails with its message, the same two for the total, and a case for the function of the soft band. Rewrite the docstring of the test and the comment at the top of `tests/unit/texts/word_limits.toml`: each line is a soft limit, the ceiling is two times it, a line or the total goes up only on the owner's word (decision 2), a new text's line at its count and a removed text's line need no word of his. No number of the table changes. Files: `tests/words.py` (new), `tests/unit/texts/test_word_counts.py`, `tests/unit/texts/word_limits.toml`. Run `.venv/bin/python -I -B tests --level unit tests/unit/texts` and `.venv/bin/python -I -B tests --level gates`. Under criteria 1 and 2 the builder writes `- no test: the rule is test code with no product code under it: its case, laid over the base with tests/words.py, carries the rule there and passes, and without it does not start; CASE holds it on the branch`, naming each case (decision 6).
2. **The landing level's last line names a changed text over its soft limit** (criteria 3 and 4). In `tests/levels.py`, a pure function takes the soft band of task 1 and the task's `Diff` and gives what the note names, by the rules of this paragraph. In `tests/__main__.py`, `run_landing` keeps the `Diff` it reads (today it passes `levels.diff_of(ROOT)` straight into `levels.chosen`), reads the counts and the table through `tests/words.py`, and passes that function's result to `levels.landing_line`, which adds one part, after the parts it has, in the form `over the soft word limit: skills/lem/stages/nap.md 436 of 416, ceiling 832; all texts for agents 115,300 of 115,260, ceiling 230,520` (the texts and the sum may be joined by commas or semicolons, as fits the line's other parts; numbers with thousands separators, as the test's messages write them). Only a text whose path is in the task's diff (`Diff.paths`) is named, and the sum only when the diff holds a text for agents. When the diff could not be read (`Diff.paths` is None), name every text over its line, and the sum when it is over `total` (decision 4). With nothing to name, the line is as today. A failure to read the table or the texts never fails the landing level: the unit level's test already fails for it, so the part says nothing then (decision 5). Add cases to `tests/unit/core/test_landing_level.py`, each a call of the new function with a soft band in which `nap.md` and `park.md` are both over their lines and the sum over `total`, and a given `Diff`: a diff of `nap.md` names `nap.md` and the sum, not `park.md` (criteria 3 and 4); a diff of `src/lem/cli.py` alone names nothing; a `Diff` with paths None names both texts and the sum. Then one case of `landing_line` with that result, which holds the part's text, and one with nothing to name, which holds the line as today. Update the docstring of `tests/__main__.py` ("Its last line says which levels ran ...") and of `landing_line`. Files: `tests/__main__.py`, `tests/levels.py`, `tests/unit/core/test_landing_level.py`. Run `.venv/bin/python -I -B tests --level unit tests/unit/core tests/unit/texts` and `.venv/bin/python -I -B tests --level gates`. Under criteria 3 and 4 the builder writes the same `- no test:` line as task 1, naming each case: `landing_line` is test code in `tests/levels.py`, which a case laid over the base needs (decision 6).
3. **The rulings list holds the new ruling** (criterion 5). In `docs/rulings/rulings.md`, under "The plan, the build and the tests", replace the bullet that begins "A text for agents grows past its limit" with this bullet, word for word, wrapped as the list's test asks (100 characters to a line at most, and three lines at most after the bold sentence):

   ```
   - **Each line of `tests/unit/texts/word_limits.toml` is a soft limit: the test fails a text for its
     length only past two times its line, and the texts together only past two times `total`.**
     "those limits should be treated as soft limits, not hard. If hard is still recommended, lets put
     it x2 soft word limits." The landing level's last line names a changed text past its line, and a
     line goes up only on his word (the form is the session's). (2026-12-07)
   ```

   Run `.venv/bin/python -I -B tests --level unit tests/unit/guides`, which holds the form of each bullet (`tests/unit/guides/test_rulings.py`). No other document names the rule: `git grep` finds the old words only in the plans of earlier tasks, which keep their history. File: `docs/rulings/rulings.md`. Under criterion 5 the builder writes `- no test: a sentence of a document; tests/unit/guides/test_rulings.py holds the bullet's form, and the review reads its words against criterion 5` (decision 6).

## Decisions of the plan

1. **The line for a person goes on the landing level's last line.** Lem's app puts the last line of each check's output into the pull request (`src/lem/app/landing/checks_run.py`, `outcome_of`, `last=lines[-1]`; `src/lem/app/landing/pr_checks.py`, `command_line`), and the check of this repository is `.venv/bin/python -I -B tests --level landing` (`.lem/settings.toml`). So the line reaches the pull request of the task that grew the text with no change to Lem's app, which knows no project. A note in a builder's report would rest on each builder's memory.
2. **A line of the table and its total go up only on the owner's word.** His word of 2026-12-07 makes each line soft and gives the ceiling; it says nothing about who raises a line. The ceiling is two times the line, so a builder who could raise a line could lift the ceiling too, and the ceiling stops a runaway text only while the lines stay. With twice the room, no landing needs a raise to pass. The form is the session's, and the bullet says so.
3. **A text with no line and a line with no file stay failures.** They keep the table true to the tree, and they cost a builder one line of the table; the owner's word is about how long a text may grow.
4. **When the diff cannot be read, every text over its line is named, and the sum when it is over the total.** The line then says more, never less; the landing line already says that it could not read the base in that case.
7. **A part of a feature: the note reads the diff the landing level already reads.** That diff is against `origin/BASE` of the main checkout's settings (`levels.diff_of`, `levels.base_of`), the one the slow levels are chosen by, not the feature's branch that the part lands on (`src/lem/app/tasks/bases.py`, `chosen`). The check command gets no base from the landing (`src/lem/app/landing/checks_output.py`, `ended`, takes `os.environ` as it is). So when one part merged into the feature's branch and grew `park.md`, the note of the next part, which changed only `nap.md`, names `park.md` too; the line's own "against origin/main" says which diff it read. Lem supports parts (`tests/journeys/test_feature_parts.py`), but none of the 138 task records of this repository is a part (`.lem/state/tasks/*/task.json`, 2026-12-07). A base for the check command would change Lem's app for every project, for a note that asks for no act and fails nothing; this task does not add one.
5. **The landing line's part never fails the level.** The unit level's word-count test is the check; the part is a note.
6. **No criterion has a test that the check of the criteria runs on the base.** Each rule this task changes is test code: the word-count rule and the landing line are in `tests/`, with no product code under them, and criterion 5 is a sentence of a document. A case laid over the base takes `tests/words.py` or `tests/levels.py` with it and passes there, or does not start without them, so `lem criteria red` refuses either line (`skills/lem/stages/build.md`, "The report"). Each criterion gets a `- no test:` line that names the case holding it on the branch, as the plan of 2026-12-06 did for the same test (`docs/plans/2026-12-06-agent-texts-hold-their-word-count.md`, criteria 1 to 3).

## What it will not verify

The note on a part of a feature that lands after another part: it reads the diff against `origin/BASE`, which holds the earlier part's texts too (decision 7).

The line in a real pull request: this task changes no text for agents, so its own landing names nothing. The cases of task 2 hold the line's text, and `pr_checks.command_line` already prints a check's last line as it is.

## The bar

- `tests/unit/texts/test_word_counts.py`: the owner's word of 2026-12-07 makes each line of the table a soft limit; the test now fails only past two times a line or two times the total, where it failed past the line.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.2 Sol at high (its pane's status line), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; it sat alone, with no stand-in. The defender and the reviewer are of two families.
- the defender: Claude Code, Opus 5.5 at high (its pane's status line).

The talk had 7 turns, inside the bound of 4 × 5 + 2 = 22. Its turns are in `talk-turns.md` of the task's directory.

The list, as the reviewer gave it:

1. **The note of a feature's part names a text that an earlier part grew** (task 2, decision 1; `tests/levels.py::diff_of` diffs against `origin/BASE` of the main checkout's settings, while a part lands on its feature's branch, `src/lem/app/tasks/bases.py::chosen`). A design choice. The defender's position, after its refutation and its one repair (decision 7, a102ce7a3): the note reads the diff that the landing level already reads; the check command gets no base from the landing (`src/lem/app/landing/checks_output.py::ended`), none of the 138 task records of this repository is a part, and the note asks for no act. The reviewer's position: Lem supports parts today (`tests/journeys/test_feature_parts.py::test_two_parts_land_into_the_features_branch_and_the_second_is_checked_again`), so the note can name `park.md` in the case that criterion 3 excludes; the note should use the pull request's base. `stages/plan.md`, step 5, takes it.
2. **No test of the plan can pass the check of the criteria** (tasks 1 and 3; `src/lem/app/landing/checks_red_run.py`, `skills/lem/stages/build.md`, "The report"). Repaired in 286816659 (decision 6: a `- no test:` line under each criterion, as the plan of 2026-12-06 did). A design choice for criteria 3 and 4. The defender's position: a scratch case of `tests/unit/core/test_runner.py` needs `tests/words.py` in `ENTRY_FILES` (line 37), and on the base its copy (lines 154 and 155) fails before the landing runs, which is no failure for the missing note. The reviewer's position: `landing_scratch` passes its `files` to `full_scratch`, which writes them beside the entry, so a case can give the revision's `tests/words.py` when it exists; on the base the landing command runs, and its last line lacks the note, the change's absence. `stages/plan.md`, step 5, takes it.
3. **The cases of task 2 do not hold which paths the landing names** (`tests/levels.py::chosen` drops the paths from `Choice`; `tests/__main__.py::run_landing`). Settled: the choice of what the note names is one pure function in `tests/levels.py` that takes the soft band and the `Diff`, with cases for a diff of `nap.md`, a diff with no text for agents and a diff that could not be read (f3b90ba3c); the reviewer said "closed, at the cause". Settled by the two, not checked by the review.
4. **The message of a text with no line raises a line after a split** (task 1, decision 2; `tests/unit/texts/test_word_counts.py::findings`). Settled: the message says to lower the line of each source text to its count only where the count is under the line, and a case holds it (886c200f0). This changed decision 3's "with their messages as today". Settled by the two, not checked by the review.
5. **The new ruling's bold sentence says the test fails "only" past two times, but a text with no line and a line with no file still fail** (task 3, decision 3). Settled: the sentence now says the test fails a text "for its length" only past two times its line (a01becb1f); the reviewer ran `description_lines` of `tests/unit/guides/test_rulings.py` on it: three lines after the bold sentence, 99 characters at most. Settled by the two, not checked by the review.

Mechanisms a repair added: none. Questions 3 and 4 changed where the plan does a thing or what it says, and add no guard, job, flag or retry. Decision 7 is a line of scope.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task:

- question 1: decision 7 and a line in "What it will not verify" (no task changes);
- question 2: decision 6, and a `- no test:` line for each criterion in tasks 1, 2 and 3;
- question 3: task 2, a pure function in `tests/levels.py` and its cases, and `run_landing` keeps its `Diff`;
- question 4: task 1, the message of a text with no line, and its case;
- question 5: task 3, the bullet's bold sentence.
