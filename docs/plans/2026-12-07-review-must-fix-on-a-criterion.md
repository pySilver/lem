# A finding that breaks an approved criterion is a must-fix

careful: yes, because the change sets what the review calls a must-fix, and the topic "A pull request says green when it should not: ... a review found a must-fix" is in reach: a wrong word in `skills/lem/prompts/review.md` step 5 lets a broken criterion pass as green.

## Acceptance criteria

Size: full, because the change is careful, and a plan never takes the fast track.

1. A finding that breaks an approved acceptance criterion is a must-fix, also when the base commit has the same defect.
   1. The owner approves criterion 10 of a task: "the board shows each element once".
   2. The branch leaves one element twice on the board, and the base commit shows it twice too.
   3. The review labels the finding must-fix, quotes the words of criterion 10, and says that the base commit has the same defect.
   4. The review does not list the finding under "Outside this change", and the pull request is not green.

## Tasks

1. **Step 5 of the review's brief gives one rule for a finding against a criterion** (criterion 1). In `skills/lem/prompts/review.md`, step 5 ("Confirm and label") says two things today: "A must-fix names the input that fails or the criterion it breaks", and then "A defect that the base commit already has is no finding of this change, whatever a source calls it", which sends a broken criterion whose defect the base holds too under "Outside this change". Make it one rule: a finding that breaks an approved criterion is a must-fix, whatever the base commit holds and whatever item names it, and it quotes the criterion's words and says when the base commit has the same defect (decision 2 of the task's record: the personas' rewrite); only a defect of the base that breaks no approved criterion is no finding of this change and goes under "Outside this change". The `filed` rule of the same step ("A defect that an item this branch adds to the backlog already names ... is filed already: it is no finding and no line under \"Outside this change\"") gets the same limit: it holds only for a defect that breaks no approved criterion. The polish pass files the defects a builder judged outside the task (`prompts/landing.md`, its step 5), and a defect the base holds too is such a one, so without that limit an item of the branch would cancel the must-fix (plan talk, question 1). Keep every other rule of the file as it is: the run on the base to tell a defect of the base, the numbering, the `where`, the call by rule 6, the items of `backlog` and `elsewhere`, and the `filed` rule for every defect that breaks no approved criterion. The file stands at its limit of 3239 words in `tests/unit/texts/word_limits.toml` (`wc -w` gives 3239 on the base), and only the owner raises a limit (`docs/rulings/rulings.md`, "A text for agents grows past its limit ... only on the owner's word; a repair that adds a sentence removes one"): take the words the rule adds out of the same file, from words that repeat what a sentence beside them already says, and change no rule with a cut. Name each cut in your report, with the words before and after, so that the review can check that no rule went. Add a case to `tests/unit/texts/test_landing_texts.py`, beside the other cases that read `prompts/review.md`, which asserts the new rule's sentence (with its words that no item cancels it), the sentence that limits "Outside this change" to a defect that breaks no approved criterion, and the `filed` sentence with the same limit, and asserts that the words "is no finding of this change, whatever a source calls it" are gone. Run `.venv/bin/python -I -B tests --level unit tests/unit/texts`.
   - files: `skills/lem/prompts/review.md`, `tests/unit/texts/test_landing_texts.py`

## Decisions

1. **The test is a text case of the review's brief.** A review is an agent's read, and no unit can run one: the cases of `tests/unit/texts/test_landing_texts.py` already hold the sentences of `prompts/review.md` (its routing, its hint, its `filed` rule), so this rule gets the same kind of case. It fails on the base, where the rule's sentence is missing.
2. **The owner's recorded words stay out.** The backlog item asks for a second rule too, a finding against his recorded answers (`interview-notes.md`, `directions.md`); the ask leaves that part in the item, and the task runs `lem task keep-item` with it as what stays undone.
3. **The line about pictures stays.** Step 1 asks for the pictures of a criterion about what a person sees "as a should that names the criterion when they are missing". A missing picture is missing evidence, not a broken criterion, so it is no finding against a criterion and the new rule does not reach it.

## What it will not verify

- A real review that meets a broken criterion whose defect the base holds too: the text case holds the words the reviewer reads, and the next task with such a finding is the real test.
