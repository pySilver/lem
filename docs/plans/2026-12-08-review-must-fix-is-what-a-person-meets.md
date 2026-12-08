# A must-fix is what a person meets

careful: yes, because it changes which findings of the review keep a pull request from green (topic 1: "a review found a must-fix") and which stop a landing (topic 7: "one the checks or the review did not pass").

## Acceptance criteria

Size: full, because two rules of the review change: the bar of a must-fix, and what a later round of the review may block.

1. In the first review round, a finding blocks the pull request only when it breaks one of the task's listed criteria, touches a topic on the project's never-go-wrong list in `.lem/settings.toml`, or is a defect that a person meets in normal use of the change; in every project, a test made weaker with no reason that holds and a criterion's test that does not prove its criterion block too. Such a finding is a must-fix, and the review says which case it is.
   1. A branch adds a command that writes a note, and the review finds that a note of 50,000 characters is cut at 10,000: no criterion names it, no topic reaches it, nobody writes such a note in normal use, so it is a should.
   2. A branch changes the board, and the review finds that its cards are cut at a phone's width: a person meets it, so it is a must-fix.
   3. A branch adds a test for a criterion, and the review finds that the test failed on the old code only because a helper file was missing there: the test does not prove its criterion, so it is a must-fix.
   - no test: a change of a stage text has no test (AGENTS.md); the review of a real task shows it.
2. Every other confirmed finding is a should, or a nit when it is a small point; the pull request lists each should after its summary, with either a link to the backlog item filed for it or one line that says why it can wait, and counts the nits.
   - no test: a change of a stage text has no test (AGENTS.md); the review of a real task shows it.
3. When an earlier round left a must-fix, the review file of the next round opens with each one marked resolved, still open, or declined (no longer a must-fix), with one line of why; a declined one names the case of criterion 1 that it no longer meets.
   1. Round 1 of a task left one must-fix: "the note is lost when the task moves".
   2. A builder repaired it.
   3. The review file of round 2 opens with "must-fix 1 of round 1, the note is lost when the task moves: resolved", and the line of code that shows it.
   - no test: a change of a stage text has no test (AGENTS.md); the review of a real task shows it.
4. In a later round, a new finding in the lines the repair changed is a must-fix by the rule of criterion 1; a new finding in other lines blocks only when it stops the repair from working, breaks a criterion, reaches a must-never-go-wrong topic, or is a test made weaker with no reason that holds or a test that does not prove its criterion, which every round checks; a defect a person meets there, such as a typo in a message, goes into the pull request as a should.
   1. Round 1 read the branch at commit A and left one must-fix.
   2. A builder repaired it in commit B, which changed ten lines of one file.
   3. Round 2 finds that a message of another file, which commit B did not touch, has a typo a person would read.
   4. Round 2 labels it a should: round 1 read that line already, and the typo breaks no criterion and reaches no topic.
   5. The pull request lists the typo as a should, and it is green for the review.
   - no test: a change of a stage text has no test (AGENTS.md); the review of a real task shows it.
5. A later review does not reopen what an earlier round accepted (a finding it labeled should or nit, a builder's explanation it held, such as why a test was made weaker, or a decision of the plan it read and did not call a must-fix) unless the lines it rests on changed or new evidence shows it wrong, and then the review names that evidence.
   - no test: a change of a stage text has no test (AGENTS.md); the review of a real task shows it.
6. The rulings list holds, under "The review, the pull request and the merge", one sentence that says when a review finding blocks the pull request, with the owner's words "Only what a person meets", his answer "yes, thats must-fix", and his day, 2026-12-08.
   - no test: one bullet of a document.
7. The docs page on the flow says that each pull request says green or not green; that a review finding makes it not green only when it breaks a criterion you approved at the start of the task, touches an item on your list of what must never go wrong (linked to where you set that list), is a defect a person meets in normal use, or is a test made weaker with no good reason or one that does not prove its criterion; that each other finding is a should, a line to read in the pull request green or not, or a nit, which it counts; and that after a builder's fix, the next round blocks only on such a finding in the lines the fix changed, or on a finding elsewhere that stops the fix from working, breaks a criterion, touches that list, or is such a weaker test or a test that proves nothing.
   - no test: a few sentences of a document.

## How it works

```mermaid
flowchart TD
  A["The review confirms a finding"] --> B{"An earlier review of this task left a must-fix?"}
  B -->|"no"| D{"It breaks a criterion, reaches a topic, a person meets it, or a test is weaker or proves nothing?"}
  B -->|"yes"| C{"It is in the lines the repair changed, or it stops the repair, breaks a criterion, reaches a topic, or is a weaker test or proves nothing?"}
  C -->|"no"| S["A should in the pull request"]
  C -->|"yes"| D
  D -->|"yes"| M["A must-fix: a builder repairs it"]
  D -->|"no"| S
```

## Tasks

1. **The review's bar and its later round**, criteria 1 to 5: `skills/lem/prompts/review.md`, step 5 and the steps a later round needs.
   - Step 5: the must-fix bar of criterion 1 in place of "A must-fix names the input that fails or the criterion it breaks". A must-fix says which of the three cases it meets (the criterion, the topic, or the normal use), and still names its input or its criterion; a finding that nobody can make fail is still no must-fix. Every other confirmed finding is a `should` or a `nit`, and the text says that the pull request names each should with its bar call (`stages/land.md`, step 6, "Left open", which already does this) by the bar of `worth: later` (rule 6 of the builder's standing rules).
   - The must-fixes the file already names stay, each under one of the three cases: a test, snapshot or test configuration changed with no criterion that asks for it (topics 1 and 8), a lowered bar whose reason does not hold and a proof judged "no" (step 7; topics 1 and 8), and a criterion broken whatever the base holds. A secret written into a file stays a must-fix in the first round and in the lines a repair changed, under the normal use (see "Decisions").
   - The later round: when the newest answered review of the change in `reads` (`of: change`, a silent attempt never) left a must-fix, `review-N.md` opens with each must-fix of that review, as resolved, open or declined. When that newest review left none (a builder closed a gap the merge agent named after a clean round, `stages/land-again.md`, step 7, or a commit came after a clean review), the round has no repair to limit to: it reads the whole change by the bar of criterion 1, and criterion 5 and the carry of the shoulds and nits below still hold. A must-fix that an older round left and a later round already resolved is not listed again. Its must-fix items are in its `review-M.md` in `reviews/` of the task directory, M being that read's `attempt`: the read's `review` names only its JSON record, whose `findings` hold only the defects outside the change (`review.decide`), so the counts are all the record gives of a must-fix. Each one is listed as resolved, open or declined, with one line of why each; an open one counts in `must_fix`, and a declined one says that this review declined it (see "Decisions"). The lines that changed since that review are `git diff OLD_TIP TIP` when that review's `tip` is an ancestor of the tip, else `git range-diff` of the base to each tip. The rule of criterion 4 and the rule of criterion 5. A defect that the repaired lines cause counts as a finding in those lines wherever it shows (a repair of ten lines in one file that breaks a caller in another file is a must-fix by criterion 1), from the personas' fifth read. A declined must-fix of an earlier round stays visible as a should of this round, with its line of why, so that the pull request lists it under "Left open". The same holds for each should and each nit of the newest answered review of the change that the code at the tip still holds: `review-N.md` lists it again under its earlier id, word for word, as carried and not judged again (criterion 5), and it counts in this record's `should` or `nit`. So the last review's file, which `stages/land.md`, step 6, writes the notes from, holds every should still left, and the record's counts say what the change leaves open now. A should a builder fixed (`stages/land-repair.md`, step 5, fixes the cheap ones) is not carried. A silent earlier attempt and a read of a resolution (step 1) change nothing of this: the first reads the whole change, the second already reads only the resolution.
   - The record keeps its keys: no new key, so no change of a record's form.
   - Files: `skills/lem/prompts/review.md`. Read `skills/lem/stages/land.md` steps 5 and 6, `skills/lem/stages/land-repair.md` step 5 and `skills/lem/prompts/landing.md` ("The fix of a review's findings") for a sentence the change makes false, and change only such a sentence.
2. **The documents**, criteria 6 and 7: one bullet in `docs/rulings/rulings.md` under "The review, the pull request and the merge", in the form of `AGENTS.md` ("A new ruling of the owner"), and a few sentences of `docs/flow.md` ("The checks and the review") in ASD-STE100, with a link to the page that says where `flow.topics` is set, and one sentence that green means that nothing blocks, not that the review found nothing. The form, from the personas' fourth read: two short lists, what blocks in the first round and what blocks after a builder's fix, then one line for each label (a should is a line to read in the pull request, a nit is counted), and an example at the limit of normal use (a race that needs two clicks in the same second is a should). From the fifth read: say in plain words that a should is worth a fix but never blocks and a nit is a small point the pull request only counts; that the reviewer judges what normal use and a good reason are, and its review file names the case of each must-fix; and that the fix and the next review run without the reader, and a must-fix still open after two rounds leaves the pull request not green. `docs/pull-request.md` stays as it is unless a sentence of it is made false.

## Decisions

- **"Where it blocks" reads as: it keeps the repair from working, it breaks an approved criterion, or it reaches a topic.** The ask gives the words with no case. A finding outside the repaired lines that breaks an approved criterion and became a note would let a pull request say green with a criterion broken, which topic 1 names. Undo: drop the last two parts of the sentence in step 5.
- **"Declined" is the review's own call, not the builder's.** The review reads no builder's reply (`prompts/review.md`, "You do not get the builder's reasoning"), so an earlier must-fix that is still in the code is open, or declined when this round finds, with its line of why, that it was no must-fix by the bar of criterion 1.
- **A secret written into a file is a must-fix in the first round and in the lines a repair changed.** `SKILL.md` ("No secret goes into a file") gives the review that read, and a key in a pushed branch reaches each person who can read the repository: a person meets it in the normal use of a push. A later round that first finds a secret in a line the repair did not change labels it a `should`, since criterion 4, as approved, blocks there only on the repair, a criterion, a topic or a test, and a project may list no topic; its line in the pull request names the file, the line and the commit, never the value (`docs/settings.md`, "Lem has no secret scan"). The guard of that case is the project's own secret scan in its pre-push hook, which `docs/settings.md` tells a developer to put there and which Lem never skips; the review is no secret scan. A criterion that blocked on a secret in every round would be a change of criterion 4, which the owner's approval holds.
- **The note of a later round is a `should`.** The pull request already names each should under "Left open" with its bar call (`stages/land.md`, step 6), so no new part of the pull request and no new key of the record are needed.
- **A test made weaker with no reason that holds, and a test that does not prove its criterion, block in every project and every round.** The app holds both: a record with fewer `must_fix` than reasons not held is refused (`src/lem/model/landing/review_form.py`), and a proof judged "no" keeps the request not green (`src/lem/model/landing/green_proof.py`). The ask's example keeps the second as a must-fix, and the ask asks for a change of a stage text, not of the app.
- **The limit of a later round is in the prompt alone.** Nothing in `lem land` counts the lines of a repair or checks the label; the review agent judges it, as it judges every label today.

## What it will not verify

- That a real review takes the new bar: a stage text has no test (AGENTS.md). The first tasks that land after this one show it, and the retro reads their reviews.
- `skills/lem/prompts/review.md` is past its soft word line before this change (3,340 words by `wc -w` against 3,239 in `tests/unit/texts/word_limits.toml`). The test fails only past two times the line; the landing names it, and the line goes up only on the owner's word.
