# Shorter skill texts from the blind test

careful: yes, because the topic "A change bends a ruling of the owner: a ruling in docs/rulings/rulings.md is reopened only by asking him" is in reach: each of the 18 texts holds rules that carry his rulings, and a cut that drops or changes one sentence bends that ruling without his word.

## Acceptance criteria

Size: full, because the change cuts 18 texts that agents read in every task, and each cut has to be read against the base's text, which moved since the test's snapshot.

1. Each of the 18 texts the test chose gets its shortened version's cuts, applied to the text as it is on `main` today; for example, `agents/lem-builder.md` says "Each but the first names a prompt: read that file and follow it." once before its list of jobs, instead of repeating "Read that file and follow it" in each job.
2. Wherever the blind test's reader found that a shorter version lost or changed a rule and wrote down the fix, the fix is in the new text; for example, rule 13 of `agents/lem-builder.md` still ends "the review finds each lowered bar, and one whose reason it does not hold makes the pull request not green."
3. Where main changed a sentence after the blind test ran, the new text keeps main's words, and the pull request lists each cut that hit such a sentence and what was done with it; for example, the command table that now lives in `skills/lem/commands.md` does not come back into `skills/lem/SKILL.md`, and `commands.md` is unchanged.
   1. Commit 0ad4b8840 moved the command table out of `skills/lem/SKILL.md` into `skills/lem/commands.md`.
   2. The Opus version of `skills/lem/SKILL.md` still holds that table, with cuts in it.
   3. After the change, `skills/lem/SKILL.md` holds no command table, and `skills/lem/commands.md` is as `main` has it.
4. A check script compares each old text with its new one and finds every rule, command, path, sourced number, quote and heading still there, except repeats listed as removed in that text's list of cuts; the pull request names the script and shows its last line for each file, and `lem ask show SLUG` is still in `skills/lem/prompts/session.md`.
5. `skills/lem-panel/references/messages.md` is the same as on `main`: the test kept its original, since its Opus version saved 63 words.
6. Each line of `tests/unit/texts/word_limits.toml` for a replaced text goes down to the text's new count where that count is under the line, and stays where the count is over it, and `total` is the sum of the lines: `skills/lem/harness/claude-code/review-tool.md` has 791 words and a line of 791 on `main`, and its line is its new count after the change.

## How it works

The test's result is in the task directory, folder `shorter-texts/`: for each text `NAME/original.md` (the text at 925079bba), `NAME/new.md` (the Opus version), `NAME/cuts.md` (its list of cuts) and `NAME/verdict.md` (the Fable reader's result, with its repairs). `README.md` there has the table of the 19 texts and the repair of each.

A version is no copy over its file: `main` moved 15 commits since 925079bba, and 18 of the 19 files changed. A three-way merge applies the cuts: `git merge-file -p BASE ORIGINAL NEW`, with BASE the file of the worktree when its builder starts, ORIGINAL the snapshot and NEW the Opus version. The base keeps moving: against the branch's base 2d18132a2 the merge gave 39 conflicting hunks in 12 files, and against `main` at dfb645fed 49 in 14, with only `merge.md`, `panel`'s `SKILL.md`, `start.md` and `writing.md` clean (the plan talk, question 3). So before task 1 starts, the lead rebases the task's branch onto the base branch, which only the plan's commits are on; each builder runs the merge on its own files at its start, and its report gives that merge's hunks, whatever their number. No task's files are chosen by a count of conflicts. A base that moves after that is the landing's rebase (`stages/land.md`, step 2). A conflict is a place where `main` and the cut both changed the same lines; there the builder reads the cut in `cuts.md` against the sentence of `main`, keeps the words of `main`, and applies the cut only where its reason still holds in them.

```mermaid
flowchart TD
  A["A hunk of the merge"] --> B{"Did main change these lines after 925079bba?"}
  B -->|"no"| C["The cut goes in as the Opus version has it"]
  B -->|"yes"| D{"Does the reason of the cut still hold in the words of main?"}
  D -->|"yes"| E["The cut goes in, on the words of main"]
  D -->|"no"| F["The words of main stay, and the report names the cut"]
```

The check of criterion 4 is a script in the task directory, `check.py`. The `check` of the test's `shorter-texts/judge.py` is not enough: it asks only whether an item is somewhere in the new text, so a sentence cut from a rule, a number changed beside a kept date, or one of two copies of a command passes it (the plan talk, question 2). `check.py` takes three files of one text, the base's (the worktree's file before the task), the Opus version and the new one, and prints three lists and a last line:

- **items, by count**: each backtick span, line of a fenced block, date, number (each run of digits, with the word before and after it), quote of 12 characters or more and heading, counted in the base and in the new text; each item with a lower count in the new text is listed with both counts;
- **sentences gone**: each sentence of the base (split at `.`, `:` or `;` before a space or a line end, whitespace made one space) that the new text does not hold word for word;
- **sentences new**: each sentence of the new text that neither the base nor the Opus version holds, which is the builder's own prose (a conflict's hunk, a repair);
- the last line: `check.py NAME: N items lower, N sentences gone, N sentences new, N not accounted`.

The builder accounts for each entry of the first two lists in its report, by one of: the number of a cut of that file's `cuts.md` whose "where the file still says it" holds in the new text, a repair of the README's table, or a hunk it read again (criterion 3). An entry with none of these goes back into the text, and the script runs again until `not accounted` is 0. This holds for a hunk that merged clean too: a cut's reason can move while its own lines did not. Item 3 of `skill/cuts.md` drops "I review this one" from the opening of `skills/lem/SKILL.md` because the command table repeats it, and the table is now in `skills/lem/commands.md`, which a session reads only for some requests; the copy it names is not in the new `SKILL.md`, so that cut does not account for its sentence, and the sentence stays (the plan talk, question 4). A cut's own words are the blind test's: its reader read each against the original rule by rule (`shorter-texts/README.md`, "What ran"), so a sentence that a cut accounts for stands on that read. The third list is what no reader read: the builder names it in its report, and the review reads it as a claim.

The results reach the pull request through the two places the landing reads, the task's record and the lead's `report.md` (`stages/build.md`, "The report"). For each of the 18 texts the lead logs one decision from its builder's report, `lem decisions log SLUG --by lead`, with `--what` the text's path, `--chose` each cut read again (criterion 3: a hunk of the merge, or a cut that does not account for its sentence) by its number in `cuts.md` and what was done with it, or "no cut read again", and `--why` ending with that text's last line of `check.py`. The pull request's body lists each decision of the record by its line in the fold "Decided without a person" (`src/lem/app/landing/pr_text.py`, `decided`), so the body shows each such cut, the script's name and each file's last line (the plan talk, question 5). Under criterion 4 in this plan, its `- no test:` line names `check.py` and gives the 18 last lines, which the details of the pull request show with the criteria's tests.

## Tasks

1. **The check script and six texts.** Before it, the lead rebases the branch onto the base ("How it works"). Its texts' merge has conflicts too (on `main` at dfb645fed, two in `review-tool.md` and one in `land-repair.md`), read as in every task. Serves criteria 1, 2, 4. Files: `check.py` in the task directory (no file of the repository), `skills/lem/stages/land-repair.md`, `skills/lem/prompts/merge.md`, `skills/lem-panel/SKILL.md` (with its two repairs), `skills/lem/harness/claude-code/review-tool.md`, `skills/lem/stages/start.md`, `skills/lem/prompts/writing.md`. Tests after: a change of a stage file has no test (`AGENTS.md`, "Checks"); the check script is its proof.
2. **The texts of a task session's system prompt.** Serves criteria 1 to 4. Files: `skills/lem/SKILL.md`, `skills/lem/prompts/session.md` (its repair), `skills/lem/harness/claude-code.md`. Starts after task 1. Tests after: as task 1.
3. **The shape's texts.** Serves criteria 1 to 4. Files: `skills/lem/stages/new.md` (two repairs), `skills/lem/stages/interview.md` (two repairs), `skills/lem/harness/claude-code/ask-owner.md`. Starts after task 1, beside tasks 2, 4 and 5. Tests after: as task 1.
4. **The landing's texts.** Serves criteria 1 to 4. Files: `skills/lem/stages/land.md` (its repair), `skills/lem/stages/land-owner.md` (its repair), `skills/lem/prompts/review.md`. Starts after task 1, beside tasks 2, 3 and 5. Tests after: as task 1.
5. **The build's texts.** Serves criteria 1 to 4. Files: `skills/lem/stages/plan.md`, `skills/lem/stages/build.md` (its repair), `agents/lem-builder.md` (its repair). Starts after task 1, beside tasks 2, 3 and 4. Tests after: as task 1.
6. **The word limits.** Serves criteria 5 and 6. Files: `tests/unit/texts/word_limits.toml`: each replaced text's line goes down to its new count where that is under the line, and `total` becomes the sum of all lines. Starts after tasks 1 to 5. It also checks that `skills/lem-panel/references/messages.md` has no change on the branch. Tests after: the existing `tests/unit/texts/test_word_counts.py` holds the table against the tree.

## Decisions

- The cuts go in by a three-way merge, with the Opus version as the other side, and not by hand edits from `cuts.md`: the merge applies every cut whose lines `main` did not touch exactly as the reader judged it, and stops at each place `main` moved. The conflicting hunks of each builder's merge are cuts that criterion 3 asks to read again.
- The optional repairs of the README's table (harness: "read once per session"; start: the fast track's quoted line; merge: one optional reason) are taken where the line they restore is still in the base, since each restores a sentence the reader found weakened, at a cost of a few words. land-repair's "reflow one paragraph" is taken.
- The repairs that the README's table names as "port 56ce8a5b8" are no repair here: the base holds that commit, and the merge keeps its words.
- A line of `word_limits.toml` goes down only, and task 6 sets each line from the counts of the branch it reads, not from a count in this plan: on `main` at dfb645fed all 17 texts with a line are over it, and the cuts may bring one under (`land-owner.md`, 2,006 words against 1,919, an unmeasured estimate of 1,890 to 1,900 after its cuts and its repair). `skills/lem/harness/claude-code/review-tool.md` is the example of criterion 6, which says it has "791 words and a line of 791 on `main`"; since 788fb5050 it has 1,208, and its whole cut of 57 words leaves it over 791, so by the criterion's rule its line stays at 791, while the example's last words ("its line is its new count") would raise it. The plan keeps the rule; this is a decision in doubt that step 5 of the plan stage takes after the talk (the plan talk, question 3). A line goes up only on the owner's word (`docs/rulings/rulings.md`, "The plan, the build and the tests"). `skills/lem-panel/SKILL.md` has no line, since the table covers `skills/lem/` and `agents/`.
- `total` becomes the sum of the lines after the change, as criterion 6 says. On `main` it is 115,260 and the lines add up to 125,144 (`bc`, 2026-12-12), so this raises it. The owner approved criterion 6 as written in the Inbox on 2026-12-12, after the criteria's explainer told him that its sentence raises `total` (options 6a and 6b, no pick): that approval is his word for the raise, and the commit of task 6 says so.
- No documentation task: no page of `docs/` quotes these texts, and criterion 4 keeps their headings, which other texts cite. The landing's polish pass checks for a document made false.

## The bar

- tests/unit/texts/word_limits.toml: `total` goes up from 115,260 to the sum of the lines, which raises the ceiling of the sum that `tests/words.py` checks. The owner approved criterion 6 as written in his Inbox on 2026-12-12, after its explainer said that this sentence raises `total`; no line of a text goes up (the plan talk, question 6). Task 6 writes the new `total` into this line before its commit.

## Not verified

- That an agent that reads a shorter text acts the same: the blind test's reader judged each rule by its words, and no task ran on the new texts before the merge. A change to a stage file has its test in a real task (`AGENTS.md`, "Checks").
- The saving in the plan limit: about 0.5% to 0.8% of a week, an unmeasured estimate (the test's README).
