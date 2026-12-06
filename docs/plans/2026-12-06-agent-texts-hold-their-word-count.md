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

1. **Rules 3, 4 and 10 as one paragraph each.** Rewrite the three rules of `agents/lem-builder.md` from the audit's one-line forms (`/Users/Silver/Projects/GitHub/lem/.claude/reviews/2026-12-06/builder-rules-audit.md`, "One-line forms for the `shrink` verdicts"), so that each keeps every limit criterion 5 lists. Rule 10 also keeps its last duty, which no machine holds and the audit's form leaves out: a test that fails in the other builder's files fails on its work in progress, and the report says so (a draft with it has 82 words, under 80 with "in your worktree" cut). Rule 4 also keeps its run in the background: a fenced test that may wait for a place runs as a background command while other work of the task is left, since the hook's deny, which says so, never reaches a builder that fences from its first run (a draft with it has 72 words). Read each against its machine check before it is final: rule 3 against `checks_red.precondition` (`src/lem/model/landing/checks_red.py`) and the red run, rule 4 against the hook `load-fence` (`src/lem/hooks/load_fence.py`), rule 10 against the refusal `dirty` (`src/lem/model/landing/start_said.py`). Keep the words that `tests/unit/criteria/test_texts.py` and the history line of rules 5 and 10 need. No other rule changes, and rule 6 keeps its number. Serves criterion 5. Files: `agents/lem-builder.md`.
2. **The guard of the word counts.** A unit test in `tests/unit/texts/` and a table of limits beside it: one line for each `.md` file under `skills/lem/` and `agents/`, its path and its limit, which is the file's count on the branch after task 1, on the newest base (the decision "Until this task lands, its table follows its own base"; the builder's report names that base commit and says that a rebase before the landing takes the rebased tip's counts into the table). It fails for a file over its limit, a file with no limit and a limit with no file, with one message for each kind, each naming the file:
   - over its limit: the file, its count and its limit, and "remove words from the file: only the owner raises a limit in `tests/unit/texts/word_limits.toml`";
   - no limit: the file and its count as a text with no limit, and "put its words into a text that has room, or add its line to `tests/unit/texts/word_limits.toml` on the owner's word", since a new line lets the texts grow as a raised limit does;
   - a limit with no file: the file and its limit, and "remove its line from `tests/unit/texts/word_limits.toml`", which lowers no text and needs no word of his. The rule that only the owner raises a limit, which he approved with criterion 1, becomes one bullet of `docs/rulings/rulings.md` under "The plan, the build and the tests", in the form `AGENTS.md` gives ("A new ruling of the owner"): **A text for agents grows past its limit in `tests/unit/texts/word_limits.toml` only on the owner's word; a repair that adds a sentence removes one.** (2026-12-06). Serves criteria 1 to 4. Files: `tests/unit/texts/test_word_counts.py` (new), `tests/unit/texts/word_limits.toml` (new), `docs/rulings/rulings.md`.

## Decisions

- **A limit is a ceiling, not a ratchet.** A text under its limit passes, and the table changes only when a limit goes up or a file comes or goes. It rests on the owner's words of 2026-12-06, "a repair that adds a sentence removes one": that asks for no growth, and a ratchet would make each edit that shortens a text edit the table too.
- **A word is what a whitespace split gives** (`len(text.split())`, the count of `wc -w`). The ask's 112,368 words in 57 files is that count, at `1535c5d9c` and at the base `fe2f457f7` alike (`wc -w` over the 57 tracked files, 2026-12-06).
- **The files are every `.md` under `skills/lem/` and `agents/`, found by a glob of the checkout, not by git.** The ask names those two folders. The other shipped skills (`skills/lem-*`) and the non-markdown files (the board's scripts, the JSON of the harness) are out. A glob also counts a scratch file a builder leaves there, which fails as a text with no limit: that is the guard's job.
- **The table is a TOML file beside the test, read with `tomllib`.** A diff that raises a limit is then one line a reviewer sees, and the test module stays code.
- **The failure message says to remove words, and that a raised limit is the owner's word.** That is the rule the owner asked for. The test cannot refuse an edit of the table; the review and the merge agent see such a line in the diff, and the rule they read it against is the ruling bullet task 2 writes.
- **How each criterion is proved.** The landing's check of the criteria lays the named test files over the base and asks that the test fail there for the change's absence (`src/lem/app/landing/checks_red_run.py`; the review judges that failure, `src/lem/model/landing/green_proof.py`, `reason`). The guard's check is the test file's own code, with nothing of the product under it, so a case of criteria 1 to 3 on a tree the test makes in a temporary folder passes on the base as well, and a case on the real tree fails there only for `agents/lem-builder.md`, which proves nothing of criteria 1 to 3. So:
  - criteria 1, 2 and 3 each get a case of the check on a tree in a temporary folder (a file over its limit, a file with no line, a line with no file), and a line `- no test: the guard is new test code with no product code under it, so its case passes on the base too; CASE holds it on the branch`, naming the case;
  - criterion 4 gets `- test:` with the guard's case on the real tree, naming the test file and the table: on the base it fails since `agents/lem-builder.md` there has more words than its limit, which is the change's absence;
  - criterion 5 gets `- no test:`: the rules are sentences of a text an agent reads, which the review reads against criterion 5's list; the count of each rule is in the builder's report.
- **Tasks that run now meet the guard at their landing.** Five other tasks were running when this plan was written (`lem task may-start`, 2026-12-06 14:16 UTC). Each that lands after this task and adds words to a counted text fails the unit level on its rebase, and its repair removes words. That is the guard at work, and no limit is raised for them.
- **Until this task lands, its table follows its own base.** A task that lands before this one brings its words in with this task's rebase: `fix/one-question-one-place` at `4104c5cf2` has 13,122 words in `skills/lem/stages/land.md` and 2,081 in `skills/lem/stages/status.md`, against 12,954 and 2,084 at `fe2f457f7`. Those words are the base's, written before any guard. Criterion 4 asks that each limit be the file's count on the branch, so a rebase that changes a counted file leaves criterion 4 undone, and the guard's case on the real tree fails on the rebased tip. The repair of that failed check is this change's own work: it writes each counted file's count on the rebased tip into the table, for every file the rebase changed, up or down, and removes no word of the base. It is the table's first form, not a raised limit, since no limit of it is on the base. Task 2's builder takes its counts from the branch on the newest base it was given, and says the base commit in its report.

## What this plan does not verify

- That a builder follows the shorter rules as well as the longer ones. Only real tasks show that; the machine checks of each rule stay as they are.
- The split of `skills/lem/stages/land.md` and the audit's other `move` verdicts: not in this task.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its status line showed GPT 6.2 Sol, high. Another family than the defender's.
- the defender: Claude Code, Opus 5.5, high (its status line).

Five turns, six questions, the bound 26.

1. **Proof for the new guard (criteria 1 to 4).** The red run lays the test files over the base, where the guard's own cases pass too or fail only for `agents/lem-builder.md`. Repaired (e17e5eb72): the decision "How each criterion is proved". The reviewer: holds, a layer over "A limit is a ceiling, not a ratchet" (cited: the owner's words of 2026-12-06): the real-tree case cannot show criterion 4's equality; one word less in `skills/lem/stages/nap.md` with its limit at 416 passes. No refutation. A design choice, with question 2: the kept decision, a ceiling guard whose first table is written by count, against a check that the first table equals the counts. The ladder's decision: see "The ladder's picks" below.
2. **The first limits on a moved base.** `fix/one-question-one-place` at `4104c5cf2` has 13,122 words in `land.md` and 2,081 in `status.md`, against 12,954 and 2,084 at `fe2f457f7`. Repaired (4b17e9d71): the decision "Until this task lands, its table follows its own base". The reviewer: holds, at the cause: a rebase that only lowers a count fails no check and leaves a limit above its count. No refutation. It names the same decision as question 1: one design choice with it.
3. **Rule 10's report of a test that fails in the other builder's files.** Repaired (cc8dbfff0): task 1 keeps that duty. Closed: settled by the two, not checked by the review.
4. **Rule 4's background run of a fenced test.** Repaired (5c604009b): task 1 keeps it, since the hook's deny (`src/lem/hooks/load_fence.py`, lines 126 and 127) never reaches a builder that fences from its first run. Closed: settled by the two, not checked by the review.
5. **Where the owner-only rule for a raised limit lives.** Repaired (421263d81): task 2 writes it as a bullet of `docs/rulings/rulings.md`. Closed: settled by the two, not checked by the review.
6. **The messages for a file with no limit and a limit with no file.** Repaired (86a2ea147): task 2 gives three messages. The reviewer: holds, a layer over "a new line raises the total", a choice of the repair with no cite: a split that moves 40 words from `nap.md` into `nap-notes.md` keeps the total and raises no limit, yet the message asks for the owner's word. No refutation. A design choice, for the ladder.

Mechanisms the repairs added: none. The decision of question 2 sits on criterion 4 ("each limit is the file's count on the branch"), at the cause by the reviewer's word. The decision of question 1 is a layer over the ceiling decision, which cites the owner's words.

Questions raised after the first turn: none. Additions refused as unpriced: none.

What changed in the plan: task 1 (questions 3 and 4) keeps two duties of rules 10 and 4; task 2 (questions 2, 5 and 6) takes its counts on the newest base, writes the ruling bullet and gives three messages; the decisions gain "How each criterion is proved" (question 1) and "Until this task lands, its table follows its own base" (question 2).

Agreement carries no authority: the review before the pull request reads each settled position as a claim.

### The ladder's picks

- **Questions 1 and 2: the guard stays a ceiling** (decision 2 of the record, by the gate: cheap). No ruling answers it. A move to an exact table later costs a few lines of the test and one update of the table, and meanwhile no text grows past today's count, which is the owner's aim. What stays open, said so that the review reads it: a rebase that only lowers a count (`skills/lem/stages/status.md`, 2,084 to 2,081 at `4104c5cf2`) leaves that file's limit above its count at the landing, so criterion 4's equality holds for each file the guard or the builder's count reached, and the review reads the table against the counts of the landed tip.
