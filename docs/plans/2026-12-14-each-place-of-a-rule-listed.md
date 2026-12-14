# Each place of a rule is listed: in the plan, in a repair, and for the removed tests

careful: yes. The owner called the task careful (2026-12-14 18:53 UTC), and two topics are in
reach: "a pull request says green when it should not" (the review's inputs and the list of removed
tests decide what the first round judges, `prompts/review.md` step 7, `model/landing/bar.py`), and
"the landing lets through a change that should not land" (what a repair covers and what the next
round checks, `prompts/landing-findings.md`, `prompts/review.md` step 5).

## Acceptance criteria

Size: full, because the change reaches the plan, the plan talk, the builders' briefs, the repair of a must-fix on every path and the review's inputs.

1. A plan that adds or changes a rule lists, under that rule, every place that must keep it, with the search that found them; when the plan has a talk, its reviewer checks that list, and each builder's brief names the places of its own task. The keep-days plan with the rule "the first start mark of a session counts as its first start" lists the Codex reader, the Claude reader, and the queued, `/goal` and image first prompts.
2. The repair of a must-fix names the rule that the must-fix breaks, searches every place of that rule in the branch, fixes each place that breaks it, and reports the rule, the search and the list of places. This holds on the standard track, the fast track and the owner's repair at the merge. Must-fix m1.1 "the Codex reader takes a queued prompt for the first start" gives the rule "the first start mark counts", and the repair fixes the Codex reader and the Claude reader and lists both.
3. The next review round gets the list of each repair before it and checks every place on it; a place of that rule that the list missed is a finding of the round, as any other. Round 2 after the repair of criterion 2 reads the list of two readers and checks both.
4. Before the first review round, the review gets a list of every test that the change removes: a deleted test file, and a case or a row removed inside a kept file. The first round judges each listed test. The lens task's 466 removed rows are all on the list of round 1, and no row is left for a later round to find.
5. When a change adds or changes no rule that the code must follow and deletes no test, its plan and its review show no list of places that must follow a rule and no list of deleted tests, so a typo fix in `README.md` gets a plan and a review that are no longer than they would be without these lists.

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
   the place and one more of the same rule, and writes `repairs/1.md` with both.
5. Round 2 gets `repairs/1.md` in its inputs and checks both places on it.
6. The pull request has one line for the repair: its rule, its search, and its two places.

## How it holds the load

The list of removed lines goes to the review as a file beside the brief (`reviews/removed-DIGEST.json`),
never inside the brief, as the backlog's lists do today (`app/landing/review_brief.py`, `LISTS`):
the lens change's 466 removed rows are some thousands of removed lines (unmeasured estimate), and
the brief stays the size it is. The review reads the file by file, and judges each removed test in
one round, as one entry of `bar` for each test, which the record takes today with no limit of
count (`prompts/review.md`, step 7). A repair's list holds some tens of places (unmeasured
estimate), one small file each in `repairs/`, and a task has a few repairs.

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
- `skills/lem/stages/build.md`, step 2, the list of what each builder's brief names: task 1.
- The code that reads a plan's parts (the count of `## Tasks`, `lem criteria record`, the polish
  pass's plan): task 1 checks that a part `## Rules and their places` changes no count and no
  refusal there.

**Rule B: the repair of a must-fix names the rule it breaks, searches every place of that rule in
the branch, fixes each place that breaks it, and writes its list as `repairs/N.md` in the task
directory, in the form of rule C.**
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

**Rule C: a repair's list is `repairs/N.md` in the task directory, N from 1 in the order the
repairs ended, in this form, and nothing writes it but the repair's builder or, when the builder
was refused the write, the session from its reply, word for word.**

```
repair: N
of: review M | the owner's repair at the merge
rule: THE RULE IN ONE SENTENCE
search: THE COMMAND OR THE WORDS SEARCHED
- PATH:SYMBOL: fixed | keeps it
```

Search: the same as rule B, and `rg -n "reviews/review-|Inputs|pr_notes|Fixed on the way" src/lem/app/landing`.

- The writers: the places of rule B (task 2).
- `src/lem/app/landing/review_brief.py`, `Inputs` and `inputs`: task 3.
- `src/lem/app/landing/early_brief.py`, `inputs_of`, which takes `review_brief.inputs`: task 3
  checks that the early read gets the lists by it.
- The pull request's details (`src/lem/app/landing/pr_notes.py` and its callers): task 3.
- `skills/lem/prompts/review.md`, step 5, "A later round", and step 4, the round's context: task 5.

**Rule D: the review's inputs name a file of each line the change removes, by file, from git
alone, with no pattern of paths or language (`removed`, null when the change removes no line); the
first round judges each removed test in it as one entry of `bar`.**
Search: `rg -n "gone|Gone|lowered bar|No code finds" src/lem skills/lem/prompts agents`.

- `src/lem/ports/git_changes.py` and `src/lem/adapters/git_cli_changes.py` (a removed line of a
  range, by file): task 4.
- `src/lem/app/landing/review_facts.py`, `Gathered` and `gathered`: task 4.
- `src/lem/app/landing/review_brief.py`, `Inputs`, its docstring ("No list of the lowered bar"),
  and `published`, which writes the file beside the brief: task 4.
- `src/lem/app/landing/early_brief.py`: task 4 checks that the early read gets it.
- `src/lem/model/landing/bar.py`, its docstring ("No code finds a lowered bar"): task 4.
- `skills/lem/prompts/review.md`, steps 4 and 7: task 5.
- `skills/lem/prompts/feature-review.md`, the rows a part's own review judged: task 5.
- The pull request's lines of the lowered bars by file (`bar.grouped`, `counted`, and the lines
  that show them): task 4 checks that each file with a removed test shows its count and a reason
  (the owner's pick 4a), and changes them only where one is missing.

## Tasks

1. **The plan lists the places of each rule, the talk checks the list, and each builder gets its
   places** (criteria 1 and 5). Edit `skills/lem/stages/plan.md` (step 1: the part `## Rules and
   their places` of rule A, its search by three spellings and one layer up or down, none when no
   rule changes; the sentence "Leave local steps to the builder" keeps local steps with the
   builder and says that the places of a rule are not local), `skills/lem/stages/talk.md` and
   `skills/lem/prompts/reviewer.md` (the reviewer runs its own search of each listed rule, and a
   place the list misses, or a rule the plan changes and does not list, is a question of its first
   turn), `skills/lem/prompts/defender.md` where it names what the defender repairs, and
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
   sentence, the search, each place fixed or found to keep it, the list written as rule C says;
   step 4 lets it change the places of those rules and nothing else), the owner's repair of
   `skills/lem/prompts/landing-gap.md` (the rule from his words, its places inside the approved
   criteria, the stop of its step 2 kept when a place needs more than they allow), and the
   session's side in `skills/lem/stages/land-repair.md` step 5 and `skills/lem/stages/land-owner.md`
   (write `repairs/N.md` from the reply when the builder was refused the write). The close of a
   gap that the merge agent names stays as it is (decision 3). Words as task 1.
   The case: criterion 2's m1.1, the Codex reader and the Claude reader on one list.
   Tests after: stage files only.
3. **The repair lists reach the next round and the pull request** (criteria 2, 3 and 5). In
   `src/lem/app/landing/review_brief.py`, `Inputs` gets `repairs`: the path of each file of
   `repairs/` in the task directory, in the order of N, `()` when there is none; the early read
   gets it by `review_brief.inputs`. A pure function in `src/lem/model/landing/` reads one list
   in the form of rule C. The pull request's details get one line for each repair: its rule, its
   search and its places, under a heading of their own, with no heading when there is none; a
   file that does not read in that form is named on its line as one that does not read, never
   left out. The case: a task folder with `repairs/1.md` of two places gives `Inputs.repairs`
   with its path and a details line that names both places; a folder with no `repairs/` gives
   neither.
   Tests first: the inputs and the line take facts and return a result (unit cases), and a red
   test tells the builder what to make.
4. **The review gets the list of every removed line, by file** (criteria 4 and 5). A method of
   the git port gives each line of the older commit that a range removes, by file, a deleted file
   whole, as `git diff -U0` gives them, with no pattern of paths. `review_facts.gathered` keeps
   them; `review_brief.published` writes them as `reviews/removed-DIGEST.json` beside the brief,
   as it writes the backlog's lists, and `Inputs.removed` names its path, null when the change
   removes no line. The docstrings of `Inputs` and of `model/landing/bar.py` say what the code
   now lists and that the reviewer still judges each one. Check the pull request's lines of the
   lowered bars against the owner's pick 4a. The case: a throwaway repository whose branch deletes
   `tests/test_a.py`, removes the case `test_b` from a kept file and one row of a parametrized
   list, and fixes a typo in `README.md`: the file lists each of the four removals by file; a
   branch that only adds lines gives `removed` null.
   Tests first: what only git can show is a contract case in a throwaway repository.
5. **The review checks each repair's list and judges each removed test in its first round**
   (criteria 3, 4 and 5). Edit `skills/lem/prompts/review.md`: step 4's round context names
   `repairs` and `removed`; step 5, "A later round", checks every place on each list in
   `repairs`, and a place of that rule the list missed is a finding by the bar above, as any
   other; step 7 judges each test whose lines `removed` holds as one entry of `bar` in the round
   that first gets the file, and names no file of `removed` that lost no test, so that a change
   with no removed test writes no line of it. Edit `skills/lem/prompts/feature-review.md`: the
   rows of `removed` in a part's own diff were judged by that part's review. `review.md` has 9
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

Two builders never share a file: tasks 3 and 4 both edit `review_brief.py` and run one after the
other, 3 first.

## Decisions

1. **The list of removed tests lists every removed line of every file, and the reviewer tells
   which lines are tests.** The owner's pick O2a says "each removed line of the test files ... it
   misses nothing in the diff, in any language". Lem cannot tell a test file with no language: a
   pattern of paths was removed in 45538f0c2 for that reason ("A project of another language got
   nothing checked"), and a test inside a source file (a Rust `#[cfg(test)]` module) matches no
   pattern. So the machine lists each removed line of each file, and the review names only the
   files that lost a test. Criterion 5 holds where the person reads: a typo fix in `README.md`
   gives the review a list of one line in its inputs, and its review file and its pull request
   show no list of deleted tests. Undo: a key of the settings that names the project's test files,
   which the owner would have to fill in for each project.
2. **A repair's list is a file of the task directory, not a key of a record.** No record changes
   its form, so the two-release rule is not reached; the lists are outside `reviews/`, so a start
   over, which moves `reviews/` aside (`app/landing/review_archive.py`), keeps them, and the next
   round after it still gets them (the grilling's obstacle at `model/task/ending.py`). Each round
   gets every list of the task: lists are short, and a place an older repair fixed that a later
   commit broke is the class this task is about. Undo: a key `repairs` on the review's record.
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
