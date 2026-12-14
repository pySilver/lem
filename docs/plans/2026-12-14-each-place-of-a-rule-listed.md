# Each place of a rule is listed: in the plan, in a repair, and for the removed tests

careful: yes. The owner called the task careful (2026-12-14 18:53 UTC), and two topics are in
reach: "a pull request says green when it should not" (the review's inputs and the list of removed
tests decide what the first round judges, `prompts/review.md` step 7, `model/landing/bar.py`), and
"the landing lets through a change that should not land" (what a repair covers and what the next
round checks, `prompts/landing-findings.md`, `prompts/review.md` step 5).

## Acceptance criteria

Size: full, because the change reaches the plan, the plan talk, the builders' briefs, the repair of a must-fix on every path and the review's inputs.

1. A plan that adds or changes a rule lists, under that rule, every place that must keep it, with the search that found them; when the plan has a talk, its reviewer checks that list, and each builder's brief names the places of its own task. The keep-days plan with the rule "the first start mark of a session counts as its first start" lists the Codex reader, the Claude reader, and the queued, `/goal` and image first prompts.
   - no test: a change of the stage files `stages/plan.md`, `stages/talk.md`, `stages/build.md`, `prompts/reviewer.md` and `prompts/defender.md` alone, whose test is a real task (AGENTS.md, "Checks"): the plan and the brief of the next task that changes a rule; a part `## Rules and their places` changes no reader of a plan, which ends each part at the next heading
2. The repair of a must-fix names the rule that the must-fix breaks, searches every place of that rule in the branch, fixes each place that breaks it, and reports the rule, the search and the list of places. This holds on the standard track, the fast track and the owner's repair at the merge. Must-fix m1.1 "the Codex reader takes a queued prompt for the first start" gives the rule "the first start mark counts", and the repair fixes the Codex reader and the Claude reader and lists both.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_repair_lists.py::test_a_message_gives_each_block_of_rule_c_in_its_order tests/unit/landing/test_repair_lists.py::test_a_block_out_of_the_form_keeps_its_text_and_is_never_left_out tests/unit/landing/test_repair_lists.py::test_a_message_with_no_block_gives_none tests/unit/landing/test_repair_lists.py::test_the_pull_request_has_one_line_for_each_repair_in_its_fold_and_its_details` in `tests/unit/landing/test_repair_lists.py`, `tests/unit/landing/briefs.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_commit_bodies.py` in `tests/contract/test_commit_bodies.py`, `tests/contract/ranges.py`
3. The next review round gets the list of each repair before it and checks every place on it; a place of that rule that the list missed is a finding of the round, as any other. Round 2 after the repair of criterion 2 reads the list of two readers and checks both.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_repair_lists.py::test_the_next_round_and_the_early_read_get_each_block_of_the_branch_oldest_first` in `tests/unit/landing/test_repair_lists.py`, `tests/unit/landing/briefs.py`
4. Before the first review round, the review gets a list of every test that the change removes: a deleted test file, and a case or a row removed inside a kept file. The first round judges each listed test. The lens task's 466 removed rows are all on the list of round 1, and no row is left for a later round to find.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_removed_lines.py::test_each_removed_line_is_listed_by_file_and_a_binary_file_by_its_path` in `tests/contract/test_removed_lines.py`, `tests/contract/ranges.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_removed_tests.py::test_the_review_and_the_early_read_name_a_file_of_each_removed_line tests/unit/landing/test_removed_tests.py::test_the_body_has_one_line_for_each_file_that_lost_a_test tests/unit/landing/test_bar.py::test_a_file_line_counts_its_removed_tests_and_shows_the_reason_not_held` in `tests/unit/landing/test_removed_tests.py`, `tests/unit/landing/briefs.py`, `tests/unit/landing/test_bar.py`
5. When a change adds or changes no rule that the code must follow and deletes no test, its plan and its review show no list of places that must follow a rule and no list of deleted tests, so a typo fix in `README.md` gets a plan and a review that are no longer than they would be without these lists.
   - no test: an empty list or fold on a change with no rule and no removed test costs a small task time, and reaches no topic of `flow.topics` and no compatibility rule (decision 16)

## How it works

```mermaid
flowchart TD
  A["The plan lists the places of each rule"] --> B["The builders fix each listed place"]
  B --> C["Round 1 reads the diff and the list of removed lines"]
  C --> D{"A must-fix?"}
  D -->|"no"| E["The review passes"]
  D -->|"yes"| F["The repair names the rule, fixes every place of it, writes its list"]
  F --> G["The next round checks each place on the list"]
  G --> D
```

The keep-days task, after this change:

1. The plan's `## Rules and their places` names the rule "the first start mark of a session counts
   as its first start", the search that found its places, and five places: the Codex reader, the
   Claude reader, the queued, the `/goal` and the image first prompt. Task 2 of that plan owns
   them.
2. The plan talk's reviewer runs its own search for the rule and finds the same five; a sixth would
   be a question of its first turn.
3. The builder of task 2 gets the five places in its brief, and fixes each.
4. Round 1 finds one more place: must-fix m1.1. The repair names the rule, searches again, fixes
   the place and one more of the same rule, and writes the list of both in the message of its
   commit, as one block of rule C.
5. Round 2 gets that block in its inputs (`repairs`) and checks both places on it.
6. The pull request has one line for the repair: its rule, its search, and its two places.

## How it holds the load

The list of removed lines goes to the review as a file beside the brief (`reviews/removed-DIGEST.json`),
never inside the brief, as the backlog's lists do today (`app/landing/review_brief.py`, `LISTS`):
the lens change's 466 removed rows are some thousands of removed lines (unmeasured estimate), and
the brief stays the size it is. The review reads the file by file, and judges each removed test in
one round, as one entry of `bar` for each test, which the record takes today with no limit of
count (`prompts/review.md`, step 7). A repair's list holds some tens of places (unmeasured
estimate), one block of a commit's message for each rule, and a task has a few repairs, so the
blocks go inside the brief.

## Rules and their places

This plan adds four rules. The search of each ran on the base at bb28670bf.

**Rule A: a plan that adds or changes a rule lists, in a part `## Rules and their places`, each
rule in one sentence, the search that found its places, and each place by `path` and symbol with the
task that owns it; a plan that adds or changes no rule has no such part.**
Search: `rg -n "Leave local|rule two tasks|shared rule|## Tasks|places of" skills/lem agents src/lem`, then one layer up (who writes a builder's brief, who reads a plan's parts).

- `skills/lem/stages/plan.md`, step 1, the bullet of `## Tasks` ("Name any rule two tasks must
  share. Leave local steps to the builder."): task 1.
- `skills/lem/prompts/reviewer.md`, the paragraph "Challenge a false premise ... Leave local methods
  and style to the builder.": task 1.
- `skills/lem/stages/talk.md`, what the reviewer's first read covers: task 1.
- `skills/lem/prompts/defender.md`, where the defender repairs the plan: task 1, when it names
  the parts of a plan it keeps.
- `skills/lem/stages/plan.md`, step 5, where the defender writes a decision the ladder reversed
  into the plan: task 1 (question 10 of the talk). A pick that changes a rule or a task changes
  that rule's part too, with its search run again, before the build reads it.
- `skills/lem/stages/build.md`, step 2, the list of what each builder's brief names: task 1.
- The code that reads a plan's parts (the count of `## Tasks`, `lem criteria record`, the polish
  pass's plan): task 1 checks that a part `## Rules and their places` changes no count and no
  refusal there.

**Rule B: the repair of a must-fix names the rule it breaks, searches every place of that rule in
the branch, fixes each place that breaks it, and writes its list in the message of its commit, in
the form of rule C.**
Search: `rg -n "landing-findings|fix of a review's findings|review-fix|owner's repair at the merge|landing-gap" skills/lem agents src/lem`.

- `skills/lem/prompts/landing-findings.md`, step 1 (each must-fix), step 4 ("Change nothing
  else") and the reply: task 2.
- `skills/lem/prompts/landing-gap.md`, "The owner's repair at the merge", step 1 ("and nothing
  else"): task 2, by the owner's pick O1b.
- `skills/lem/stages/land-repair.md`, step 5, *a must-fix*, where the session writes the brief and
  takes the reply: task 2.
- `skills/lem/stages/land-owner.md`, the owner's Repair at the merge call, where the session takes
  his builder's reply: task 2.
- `skills/lem/stages/land.md`, step 5, the review's stop and Repair, which leads to the same
  *a must-fix* path: task 2 checks that it needs no word of its own.
- The fast track takes the same job file (`land.md`, the builder's brief, `job: the fix of a
  review's findings`): no other place.

**Rule C: a repair's list is one block for each rule it repaired, in the body of the message of
each repair commit that fixes a place of that rule, with the places that commit fixed or found
to keep it, in this form; the repair's builder writes it as a part of each commit, and nobody
writes it after (questions 4 and 5 of the talk; the gate's pick on question 4, option C).**

```
repair of: review M | the owner's repair at the merge
rule: THE RULE IN ONE SENTENCE
search: THE COMMAND OR THE WORDS SEARCHED
- PATH:SYMBOL: fixed | keeps it
```

A job that repairs two must-fixes of two rules writes two blocks, one for each rule; two
must-fixes of one rule share one block. A repair of two commits writes a block in each, so a
stop after the first commit keeps the block of what it fixed. The list is in git with the fix it
lists, so a session that stops after a commit, a start over and a rebase keep it, and the builder
writes nothing outside the worktree (`prompts/landing.md`). A commit that a rebase drops because
the base holds its patch takes its block with it; its places are then in the base, outside the
range the review reads (`propose_seen.span`).
Search: the same as rule B, and `rg -n "reviews/review-|Inputs|pr_notes|Fixed on the way|def commits|def patch" src/lem/app/landing src/lem/ports src/lem/adapters tests/fakes`.

- The writers: the places of rule B (task 2).
- `src/lem/ports/git_changes.py`, `src/lem/adapters/git_cli_changes.py` and `tests/fakes/git.py`,
  `ModelGit` (the body of each commit of a range): task 3.
- A pure function in `src/lem/model/landing/` that reads the blocks of one message: task 3.
- `src/lem/app/landing/review_brief.py`, `Inputs` and `inputs`: task 3.
- `src/lem/app/landing/early_brief.py`, `inputs_of`, which takes `review_brief.inputs`: task 3
  checks that the early read gets the blocks by it.
- The pull request's details (`src/lem/app/landing/pr_notes.py` and its callers): task 3.
- The pull request's body, which GitHub gets (`src/lem/app/landing/pr_text.py`, `framed` and
  `parts`, under the limit of `pr_size.py`): task 3, a closed fold of the repair lines (the
  gate's pick on question 2, option B).
- `skills/lem/prompts/review.md`, step 4, the round's context, and step 5, a check of each block
  of `repairs` in every round that gets one, outside "A later round" (question 3 of the talk): task 5.

**Rule D: the review's inputs name a file of each line the change removes, by file, from git
alone, with no pattern of paths or language (`removed`, null when the change removes no line); the
first round judges each removed test in it as one entry of `bar`.**
Search: `rg -n "gone|Gone|lowered bar|No code finds" src/lem skills/lem/prompts agents`.

- `src/lem/ports/git_changes.py`, `src/lem/adapters/git_cli_changes.py` and `tests/fakes/git.py`,
  `ModelGit`, which `tests/fakes/ports.py` gives the unit cases of the read (a removed line of a
  range, by file; a file whose diff git gives as binary, by its path with no lines): task 4
  (questions 9 and 11 of the talk).
- `src/lem/app/landing/review_facts.py`, `Gathered` and `gathered`: task 4.
- `src/lem/app/landing/review_brief.py`, `Inputs`, its docstring ("No list of the lowered bar"),
  `listed` and `published`: task 4.
- `src/lem/app/landing/early_brief.py`, `published`, which writes the backlog's lists by itself
  today: task 4. One function of `review_brief` writes every file beside a brief (the backlog's
  lists and `removed`), and both `published` call it, so the early read's path names a file that
  is there (question 8 of the talk).
- `src/lem/model/landing/bar.py`, its docstring ("No code finds a lowered bar") and `counted`;
  `Group.shown` stays as it is: task 4 (question 7 of the talk).
- `skills/lem/prompts/review.md`, steps 4 and 7: task 5.
- `skills/lem/prompts/feature-review.md`, which judges every removed row of the feature, the
  parts' rows too: task 5 (question 6, option B).
- The pull request's lines of the lowered bars by file (`bar.grouped`, `counted`, `Group.shown`,
  `pr_checks.located` and `reasoned`): task 4. A file's line names how many of its entries are
  removed tests beside its count of lowered bars; the reason it shows stays that of `Group.shown`
  (its first entry not held, else its first), so a rejected skip's reason is never hidden (the
  owner's pick 4a; the gate's pick on question 7, option C).
- The pull request's body, which GitHub gets (`pr_text.framed` and `parts`, under the limit of
  `pr_size.py`): task 4, a closed fold with one line for each file that lost a test, its count of
  removed tests and its reason (the gate's pick on question 2, option B), up to 20 files and then
  the count of the rest, which the details name (must-fix 2 of review 1).
- `skills/lem/prompts/review.md`, step 8, its example of a deleted test ("`test_c` deleted"),
  which takes the opening `removed test`: task 5 (question 7, option C).

## Tasks

1. **The plan lists the places of each rule, the talk checks the list, and each builder gets its
   places** (criteria 1 and 5). Edit `skills/lem/stages/plan.md` (step 1: the part `## Rules and
   their places` of rule A, its search by three spellings and one layer up or down, none when no
   rule changes; the sentence "Leave local steps to the builder" keeps local steps with the
   builder and says that the places of a rule are not local), `skills/lem/stages/talk.md` and
   `skills/lem/prompts/reviewer.md` (the reviewer runs its own search of each listed rule, and a
   place the list misses, or a rule the plan changes and does not list, is a question of its first
   turn), `skills/lem/prompts/defender.md` where it names what the defender repairs,
   `skills/lem/stages/plan.md` step 5 (a pick of the ladder that changes a rule or a task changes
   its part of `## Rules and their places` too, with its search run again), and
   `skills/lem/stages/build.md` step 2 (the brief names the places its task owns, from the plan's
   part). Read the code that reads a plan's parts, and keep it as it is when the new part changes
   no count; else the change goes there too. Keep each sentence that
   `tests/unit/criteria/test_texts.py` reads, or change that test with it. Words: the texts stay
   under their ceilings of `tests/unit/texts/word_limits.toml`; no limit goes up.
   The case: this plan, whose part `## Rules and their places` has the form.
   Tests after: a stage file has no test (AGENTS.md, "Checks"), and the tester confirms that a
   part `## Rules and their places` breaks no reader of the plan.
2. **The repair of a must-fix covers every place of its rule, on every path** (criterion 2).
   Edit `skills/lem/prompts/landing-findings.md` (for each must-fix: the rule it breaks in one
   sentence, the search, each place fixed or found to keep it, the blocks written in the message
   of each commit that fixes a place of the rule, as rule C says, one for each rule; step 4 lets it change the places of those
   rules and nothing else; the reply names each rule), the owner's repair of
   `skills/lem/prompts/landing-gap.md` (the rule from his words, its places inside the approved
   criteria, its block in the message of its commit, the stop of its step 2 kept when a place
   needs more than they allow), and the session's side in `skills/lem/stages/land-repair.md`
   step 5 and `skills/lem/stages/land-owner.md`, where the brief it writes asks for the blocks
   and the session writes no list itself. The close of a gap that the merge agent names stays as
   it is (decision 3). Words as task 1.
   The case: criterion 2's m1.1, the Codex reader and the Claude reader in one block; and a job
   of m1.1 and m1.2 of two rules, two blocks.
   Tests after: stage files only.
3. **The repair lists reach the next round and the pull request** (criteria 2, 3 and 5). A
   method of the git port gives the body of each commit of a range, oldest first, in the CLI
   adapter and in `tests/fakes/git.py`, `ModelGit`. A pure function in `src/lem/model/landing/`
   reads the blocks of rule C in one message. In `src/lem/app/landing/review_brief.py`, `Inputs`
   gets `repairs`: each block of the commits of the review's range, with its commit, oldest
   first, `()` when there is none; a block that does not read in the form keeps its text and says
   so, never left out. The early read gets it by `review_brief.inputs`. The pull request's body,
   which GitHub gets, and its details get one line for each block: its rule, its search and its
   places; in the body a closed fold "Repairs" that joins `pr_text.parts` under the limit of
   `pr_size.py`, in the details a heading of their own; neither when there is no block (the gate's
   pick on question 2, option B). The case: a branch whose repair commit holds one block of two
   places gives `Inputs.repairs` with that block and a line in the body and in the details that
   names both places; a branch with no block gives neither.
   Tests first: the reading of a message, the inputs and the line take facts and return a result
   (unit cases); the bodies of a range are a fact only git shows (a contract case in a throwaway
   repository).
4. **The review gets the list of every removed line, by file** (criteria 4 and 5). A method of
   the git port gives each line of the older commit that a range removes, by file, a deleted file
   whole, as `git diff -U0` gives them, with no pattern of paths; a file whose diff git gives as
   binary is listed by its path with no lines, so the reviewer reads it in the diff (question 9).
   The method goes into the CLI adapter and into `tests/fakes/git.py`, `ModelGit` (question 11).
   `review_facts.gathered` keeps them; one function of `review_brief` writes every file beside a
   brief, the backlog's lists and `reviews/removed-DIGEST.json`, and both `review_brief.published`
   and `early_brief.published` call it (question 8); `Inputs.removed` names its path, null when
   the change removes no line. The docstrings of `Inputs` and of `model/landing/bar.py` say what
   the code now lists and that the reviewer still judges each one. The line of a file of the
   lowered bars (`bar.counted`, `Group.shown`, and `pr_checks.located` and `reasoned` that show
   them) names how many of its entries are removed tests (an entry whose `what` opens with
   `removed test`, task 5) beside its count, and keeps the reason `Group.shown` gives today (its
   first entry not held, else its first), so a rejected skip's reason is never hidden (the
   owner's pick 4a; the gate's pick on question 7, option C). The body, which GitHub gets, has a
   closed fold with one line for each file that lost a test, its count of removed tests and its
   reason, up to 20 files and then the count of the rest, which joins `pr_text.parts` under the
   limit of `pr_size.py`; no fold when no file lost a test (the gate's pick on question 2, option
   B). The case: a throwaway repository whose branch deletes `tests/test_a.py`, removes the case
   `test_b` from a kept file and one row of a parametrized list, removes a line of a kept UTF-16
   file, and fixes a typo in `README.md`: the file lists each of the four text removals by file
   and the UTF-16 file by its path; a branch that only adds lines gives `removed` null. And a file
   with one removed row that the review holds and one skip it rejects gives a line with 2 lowered
   bars, 1 of them a removed test, and the skip's reason.
   Tests first: what only git can show is a contract case in a throwaway repository; the line of
   a file and the body's fold take facts and return a result (unit cases).
5. **The review checks each repair's list and judges each removed test in its first round**
   (criteria 3, 4 and 5). Edit `skills/lem/prompts/review.md`: step 4's round context names
   `repairs` and `removed`; step 5 checks every place on each block of `repairs` in every round
   whose inputs hold one, as a rule of its own outside "A later round", so that the first round
   after a start over, whose `reads` is empty (`model/task/ending.py`, `started_over`), checks
   them too (question 3), and a place of that rule the list missed is a finding by the bar above,
   as any other; step 7 judges each test whose lines `removed` holds as one entry of `bar` in the
   round that first gets the file, with a `what` that opens with `removed test`, and names no
   line of `removed` that lowers no bar, so that a change with no removed test writes no line of
   it; step 8's example of a deleted test becomes "removed test `test_c`" (question 7, option C).
   Edit `skills/lem/prompts/feature-review.md`: the feature's first round judges every test whose
   lines `removed` holds, the parts' rows too, though `review_feature.by_parts` leaves the parts'
   commits out of its read; it may take a part's own `reviews/review-N.json` entry for a row as
   evidence, as its step 4 does for a `- no test: REASON` line (the experts' pick on question 6,
   option B: criterion 4's "The first round judges each listed test").
   `review.md` has 9
   words left under its ceiling (6,423 of 6,432): cut words of steps 5 and 7 to make room, and
   raise no limit.
   The case: round 2 of criterion 3, and the lens change's first round of criterion 4.
   Tests after: a stage file has no test.
6. **The documents say what the change does** (documentation task, the writer). `docs/pull-request.md`
   names the new line of each repair (its rule, its search, its places) and the removed tests by
   file; `docs/flow.md` and `docs/when-lem-needs-you.md`, where they tell the plan, the review
   round and the repair, say that the plan lists the places of each rule and that a repair covers
   every place of its rule. The writer reads each page of `docs/` that names the review or the
   plan, and corrects what the change made false, in ASD-STE100.

Two builders never share a file: tasks 3 and 4 both edit `review_brief.py`, the git port, its CLI
adapter and `tests/fakes/git.py`, and run one after the other, 3 first.

## Decisions

1. **The list of removed tests lists every removed line of every file, and the reviewer tells
   which lines are tests.** The owner's pick O2a says "each removed line of the test files ... it
   misses nothing in the diff, in any language". Lem cannot tell a test file with no language: a
   pattern of paths was removed in 45538f0c2 for that reason ("A project of another language got
   nothing checked"), and a test inside a source file (a Rust `#[cfg(test)]` module) matches no
   pattern. So the machine lists each removed line of each file, and the review names only the
   files that lost a test. Criterion 5 holds where the person reads: a typo fix in `README.md`
   gives the review a list of one line in its inputs, and its review file and its pull request
   show no list of deleted tests. A file whose diff git gives as binary (a UTF-16 test file) has
   no lines to list: the list names it by its path, so the reviewer reads it in the diff.
   Undo: a key of the settings that names the project's test files, which the owner would have
   to fill in for each project.
2. **A repair's list is a block in the message of each repair commit that fixes a place of its
   rule, not a file of the task directory and not a key of a record** (repaired in the talk,
   questions 4 and 5; each commit carries its own block by the gate's pick on question 4). The list is
   written in the one act that commits its fix: a session that stops after the commit and before
   the reply still has it (`model/landing/owner_repair.py`, `unmoved`: the commit alone moves the
   tip and lets the round go), and the builder writes nothing outside the worktree
   (`prompts/landing.md`), so no write of it can be refused. A job of two rules writes two
   blocks, and the reader takes blocks, not jobs. No record changes its form, so the two-release
   rule is not reached. The commits stay through a start over, which moves `reviews/` aside
   (`app/landing/review_archive.py`), and through a rebase, which keeps each message. Each round
   gets every block of the branch: lists are short, and a place an older repair fixed that a
   later commit broke is the class this task is about. Undo: a file of the task directory
   (`repairs/N.md`) that the builder or the session writes.
3. **The close of a gap that the merge agent names keeps its "nothing else".** Criterion 2 names
   three paths: the standard track's repair, the fast track's, and the owner's repair at the
   merge. A gap is one sentence of the merge agent, no must-fix, and a task gets one; a place of
   its rule that it misses goes to the owner as a second gap does today. Undo: one sentence in
   `landing-gap.md`, "The close of a gap".
4. **A place of a rule that a repair's list missed is a finding by the bar of a later round, as
   any other** (criterion 3's words). The owner's ruling on what blocks after a repair
   (`docs/rulings/rulings.md`, "A review finding blocks the pull request only as a must-fix")
   stays as it is: such a place is a must-fix when it keeps the repair from working, breaks a
   criterion or reaches a topic.
5. **No machine check compares the list of removed lines with the verdicts of the round.** Lem
   cannot name a test inside a line, so it cannot count the tests a round left out. The review's
   prompt asks for one entry of `bar` for each removed test, as it does today, and the round gets
   the whole list at once.

## What it does not verify

- That the rounds of a task go down after the change: no build shows it before the merge. The
  maintaining session counts the rounds of the next landed tasks with
  `model/landing/review_run.py:numbered` (decision 7 of the shape).
- That a plan's search finds every place: a search is a judgment of the lead, which the plan talk
  checks by a search of its own.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.3 Astra, effort high, as its pane's status line showed them (seat
  `codex/gpt-6.3-astra:high`, from `.lem/settings.toml`). Another family than the defender.
- The defender: Claude Code, Opus 5.5, effort high, as its pane's status line showed them.

The reviewer's say-back agreed with the criteria and with the code: no question 1. The talk had
7 turns and 10 questions (2 to 11), against the bound of 42.

The list, as the reviewer gave it:

2. **Where picks 2a and 4a reach the pull request.** Open, what a person sees. The plan puts the
   repair lines and the removed tests by file in the details (`pr_text.details`), which reach
   the board only; GitHub's body (`pr_text.framed`, sent by `propose.act` as `texts[0]`) shows a
   total of lowered bars (`pr_results.bar_line`). Taken up by `stages/plan.md` step 5 after the
   talk: see "Decisions after the talk".
3. **The check of a repair's list after a start over.** Settled: task 5 checks each block of
   `repairs` in every round that gets one, outside "A later round", since `started_over` clears
   `reads` (`model/task/ending.py`). Settled by the two, not checked by the review.
4. **What supplies the list when the session stops after the repair's commit.** A design choice.
   The repair changed decision 2 (root): the list is a block in the message of the repair's
   commit (04ccb7383). The reviewer held it twice: with two commits, rule C puts the blocks on the
   last, and a stop after the first lets the round go with no block (`owner_repair.unmoved`); a
   rebase with `reapply=False` (`base_rebuild.rebased`) can drop a commit whose patch the base
   holds, with its block. The defender's position: a stop between two commits leaves the round
   as it is today, since its file opens with each must-fix of review M, resolved or not
   (`prompts/review.md` step 5); a dropped commit's places are in the base, outside the range
   (`propose_seen.span`). See "Decisions after the talk".
5. **One job with two rules.** Settled by the repair of question 4: one block for each rule.
   Settled by the two, not checked by the review.
6. **A part's removed rows that its answered review never saw.** A design choice. The repair
   said in task 5 that rows of a part with no answered review are judged by the feature's
   review. The reviewer held it twice: a part past two rounds (`review_cover.gone_on`) whose later
   fix removed a row keeps a nonempty `feature_said.verdict`, so the feature credits the older
   answer. The defender's position: that part reached the owner not green, and a row past
   `review_due.ROUNDS` is today's rule, which this task does not change. See "Decisions after
   the talk".
7. **Removed tests beside other lowered bars in one file.** A design choice. The repair added the
   opening `removed test` of an entry's `what` and a count of them on a file's line, over the
   owner's pick 4a. The reviewer held it twice, and the defender agreed: `prompts/review.md` step
   8 still gives "`test_c` deleted", and `Group.shown` as repaired shows a held removal's reason
   over a rejected skip's (`pr_checks.reasoned`). See "Decisions after the talk".
8. **Who writes the removed list before the early read.** Settled: one function of
   `review_brief` writes every file beside a brief, and both `published` call it. Settled by the
   two, not checked by the review.
9. **A removed case in a file git diffs as binary.** A design choice. The repair lists such a
   file by its path with no lines, over decision 1. The reviewer held it twice: neither the diff
   nor the list shows the removed case, and no instruction asks the reviewer to compare the two
   sides of a path with no lines. The defender's position: the reviewer has the worktree and git
   (`Inputs.worktree`) and step 7 asks for a lowered bar "in any file and language". See
   "Decisions after the talk".
10. **Rule A after a ladder's pick.** Settled: task 1 edits `stages/plan.md` step 5, so a pick
    that changes a rule changes its part, with its search again. Settled by the two, not checked
    by the review.
11. **The fake of the git port.** Settled: tasks 3 and 4 add their port methods to
    `tests/fakes/git.py`, `ModelGit`. Settled by the two, not checked by the review.

The mechanisms the repairs added:

- The block of rule C in the repair commit's message (question 4): it changed decision 2, which
  rested on the planner's choice alone. The reviewer: holds, at the cause.
- The opening `removed test` and the count of removed tests on a file's line (question 7): a
  layer over the owner's pick 4a (`directions.md`). The reviewer: holds, layer over 4a.
- The entry of a binary file by its path (question 9): a layer over decision 1, which rests on
  the owner's pick O2a (`directions.md`). The reviewer: holds, layer over decision 1.

No question was raised after the first turn. No addition was refused.

What changed in the plan (commit 04ccb7383): rule A gets the place `stages/plan.md` step 5
(question 10, task 1); rules B and C put the list in the repair commit's message, one block for
each rule, with a port method for commit bodies in the adapter and `ModelGit` (questions 4, 5 and
11, tasks 2 and 3); rule D gets `early_brief.published`, `ModelGit`, binary files and the line
of removed tests (questions 7, 8, 9 and 11, task 4); task 5 checks the blocks in every round,
the feature's rows of an unanswered part, and the opening `removed test` (questions 3, 6 and 7);
decisions 1 and 2 are written again.

### Decisions after the talk

Each open question climbed the ladder (`stages/plan.md` step 5), and its pick is in the tasks
above:

- **Question 2**, decision 14, by the gate (checkable): B. The repair lines and the removed tests
  by file go into GitHub's body too, as closed folds under the limit of `pr_size.py` (tasks 3 and
  4), since the owner's approved picks 2a and 4a say "the pull request".
- **Question 4**, decision 12, by the gate (checkable): C. Each repair commit that fixes a place
  of a rule carries that rule's block (rule C, task 2), so a stop after the first of two commits
  keeps the first block.
- **Question 6**, decision 15, by the experts (Fable and GPT 6.3 Astra, both B, after the
  personas' C met two confirmed breaks in the dialectic): B. The feature's first round judges
  every removed row, the parts' rows too (task 5). Experts of two families keep the pull request
  green; the decision carries its story.
- **Question 7**, decision 13, by the gate (checkable): C. Step 8's example takes the opening
  `removed test`, and `Group.shown` stays as today (tasks 4 and 5).
- **Question 9**, decision 11, by the gate (cheap): A, the plan as the talk left it. A wrong pick
  costs one sentence of `review.md` step 7 later.
