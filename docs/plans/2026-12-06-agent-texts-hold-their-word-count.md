# Agent texts hold their word count

careful: yes, because "A change bends a ruling of the owner": rule 10 of `agents/lem-builder.md` is, with rule 5, the one place of the history ruling "Two builders of one plan that run at one moment commit only their own paths" (`docs/rulings/history.md`), and task 1 rewrites rule 10.

## Acceptance criteria

Size: full, because two parts change: three rules of the builder's text and a new guard test with a table of limits for 57 files.

1. A text for agents that grows past its limit fails the unit level, and the failure names the file, its count and its limit, and says what to do: remove words from the file, since only the owner raises a limit in the table `tests/unit/texts/word_limits.toml`.
   1. `skills/lem/stages/land.md` has 12,954 words, and its limit is 12,954.
   2. A change adds the sentence "Run it twice." to it.
   3. The unit level fails, and its message names `skills/lem/stages/land.md`, 12,957 words and the limit 12,954, and says to remove words from the file.
2. A new text for agents with no limit fails the unit level, and the failure names the file.
   1. A change adds `skills/lem/stages/nap-notes.md` with 40 words.
   2. The table of limits has no line for it.
   3. The unit level fails, and its message names `skills/lem/stages/nap-notes.md` as a text with no limit.
3. A limit whose file is gone fails the unit level, so that the table names only files that exist: a change removes `skills/lem/stages/nap.md` and keeps its limit of 416, and the unit level fails with a message that names that file.
4. On the branch, each of the 57 texts for agents is at its limit, and each limit is the file's count on the branch: for the 56 files this task does not change, the count of the base commit (112,368 words in all at `fe2f457f7` minus `agents/lem-builder.md`'s 2,684).
5. Rules 3, 4 and 10 of `agents/lem-builder.md` are one paragraph each, of 80 words or fewer (today 148, 181 and 158), and each still asks what it asks today, which a check of the landing holds:
   1. Rule 3 says that a criterion is held by a test that fails on the base and passes with the change, or by a reason in the report when no test can hold it (a sentence of a document, or a change that keeps behavior, which the whole suite holds), with no test written for the sake of having one, and that the report names the test's command and test files, never a changed file of the product as if it were the test; the landing's check of the criteria refuses a test that passes on the base.
   2. Rule 4 says to run the tests of the files changed and of their direct callers, and the formatter, linter and type checker the project's `AGENTS.md` names, never the whole suite, which the landing's checks run before the pull request says green; each test runs as `lem fence -- COMMAND`, which Lem's hook asks for, and a test of `checks.serial` through the `lem serial` line of the brief.
   3. Rule 10 says that `git status --short` in the worktree is empty before the report, by a commit of what was meant and a removal of what the builder's own runs left, never of a file the builder did not make; when another builder runs, the check covers only the builder's own paths, and the builder never commits or removes a file of the other builder's task; the landing refuses a worktree with a file nobody committed.

## Tasks

1. **Rules 3, 4 and 10 as one paragraph each.** Rewrite the three rules of `agents/lem-builder.md` from the audit's one-line forms (`/Users/Silver/Projects/GitHub/lem/.claude/reviews/2026-12-06/builder-rules-audit.md`, "One-line forms for the `shrink` verdicts"), so that each keeps every limit criterion 5 lists. Read each against its machine check before it is final: rule 3 against `checks_red.precondition` (`src/lem/model/landing/checks_red.py`) and the red run, rule 4 against the hook `load-fence` (`src/lem/hooks/load_fence.py`), rule 10 against the refusal `dirty` (`src/lem/model/landing/start_said.py`). Keep the words that `tests/unit/criteria/test_texts.py` and the history line of rules 5 and 10 need. No other rule changes, and rule 6 keeps its number. Serves criterion 5. Files: `agents/lem-builder.md`.
2. **The guard of the word counts.** A unit test in `tests/unit/texts/` and a table of limits beside it: one line for each `.md` file under `skills/lem/` and `agents/`, its path and its limit, which is the file's count on the branch after task 1. It fails for a file over its limit, a file with no limit and a limit with no file, and its message names each such file with its count and its limit, and says to remove words from the file; a raised limit is the owner's word. Serves criteria 1 to 4. Files: `tests/unit/texts/test_word_counts.py` (new), `tests/unit/texts/word_limits.toml` (new).

## Decisions

- **A limit is a ceiling, not a ratchet.** A text under its limit passes, and the table changes only when a limit goes up or a file comes or goes. It rests on the owner's words of 2026-12-06, "a repair that adds a sentence removes one": that asks for no growth, and a ratchet would make each edit that shortens a text edit the table too.
- **A word is what a whitespace split gives** (`len(text.split())`, the count of `wc -w`). The ask's 112,368 words in 57 files is that count, at `1535c5d9c` and at the base `fe2f457f7` alike (`wc -w` over the 57 tracked files, 2026-12-06).
- **The files are every `.md` under `skills/lem/` and `agents/`, found by a glob of the checkout, not by git.** The ask names those two folders. The other shipped skills (`skills/lem-*`) and the non-markdown files (the board's scripts, the JSON of the harness) are out. A glob also counts a scratch file a builder leaves there, which fails as a text with no limit: that is the guard's job.
- **The table is a TOML file beside the test, read with `tomllib`.** A diff that raises a limit is then one line a reviewer sees, and the test module stays code.
- **The failure message says to remove words, and that a raised limit is the owner's word.** That is the rule the owner asked for. The test cannot refuse an edit of the table; the review and the merge agent see such a line in the diff.
- **How each criterion is proved.** The landing's check of the criteria lays the named test files over the base and asks that the test fail there for the change's absence (`src/lem/app/landing/checks_red_run.py`; the review judges that failure, `src/lem/model/landing/green_proof.py`, `reason`). The guard's check is the test file's own code, with nothing of the product under it, so a case of criteria 1 to 3 on a tree the test makes in a temporary folder passes on the base as well, and a case on the real tree fails there only for `agents/lem-builder.md`, which proves nothing of criteria 1 to 3. So:
  - criteria 1, 2 and 3 each get a case of the check on a tree in a temporary folder (a file over its limit, a file with no line, a line with no file), and a line `- no test: the guard is new test code with no product code under it, so its case passes on the base too; CASE holds it on the branch`, naming the case;
  - criterion 4 gets `- test:` with the guard's case on the real tree, naming the test file and the table: on the base it fails since `agents/lem-builder.md` there has more words than its limit, which is the change's absence;
  - criterion 5 gets `- no test:`: the rules are sentences of a text an agent reads, which the review reads against criterion 5's list; the count of each rule is in the builder's report.
- **Tasks that run now meet the guard at their landing.** Five other tasks were running when this plan was written (`lem task may-start`, 2026-12-06 14:16 UTC). Each that lands after this task and adds words to a counted text fails the unit level on its rebase, and its repair removes words. That is the guard at work, and no limit is raised for them.

## What this plan does not verify

- That a builder follows the shorter rules as well as the longer ones. Only real tasks show that; the machine checks of each rule stay as they are.
- The split of `skills/lem/stages/land.md` and the audit's other `move` verdicts: not in this task.
