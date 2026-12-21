# Keep each merge issue in the merge question

careful: yes, because the merge question is where the owner decides a merge: a dropped issue is "a decision that is the owner's taken without him", and a bare Repair that sends a fix while a proof is missing is "the landing lets through a change that should not land".

## Acceptance criteria

Size: full, because the change decides what the owner reads before a merge and when his bare Repair starts a builder.

1. Each issue that the merge agent did not verify stays in the owner's merge question with its own number, file and line, and words, also when any line under the criteria follows it (a suggested fix, a check for the owner, a risk, a failure or a recommendation), and also when the main branch moved after the checks and the merge agent judged the move safe and said why.
   1. Export-notes has two criteria. The merge agent answers `Owner: 1. notes.py:12 The note format needs a decision.` and `Unknown: 2. export.py:40 No run shows the CSV.`
   2. It adds a check for the owner: `Check: The owner picks the note format.`
   3. The merge question names issue 1 with `notes.py:12` and its words, issue 2 with `export.py:40` and its words, and the check.
   4. When the main branch moved after the checks, and the merge agent judges the move safe and says why, the question names the same two issues and the check.
2. When the merge agent suggests a fix and names no check for the owner while any issue waits for the owner's decision or for a proof, the merge question names each waiting issue as the check for the owner, so that a plain Repair from him starts no builder until he says what to repair.
   1. The merge agent answers `Defect: 1. notes.py:12 The note is cut at 40 characters.` and `Unknown: 2. export.py:40 No run shows the CSV.`
   2. It adds `Fix: Keep the whole note in notes.py.` and no check.
   3. The merge question names both issues, and its check names issue 2 with `export.py:40` and its words.
   4. The question offers no Repair choice that sends the suggested fix: a plain Repair asks him what to repair, and no builder starts.
3. A check for the owner that the merge agent wrote stays word for word, and no check is added where no issue waits for the owner's decision or for a proof: with only `Defect: 1. notes.py:12 The note is cut.` and `Fix: Keep the whole note.`, the question offers the suggested fix, and a plain Repair sends it.
4. The answers that work today give the same result: every criterion verified is a read that says merge, one defect with no other line under the criteria goes to one builder as today, a moved main branch keeps the merge agent's judgment of the move, and a question with no suggested fix and no check shows no suggestion.
   - tests after, by the break first of rule 2 of "The rules of a test": no test on the base can be the catch, since `test_merge_authority_with_no_reason_the_merge_agent_merges` runs on an unmoved base only, checks only `due.by` for a call, and task 1 changes its file (`prompts/review.md`, step 7, replays only a test whose file the branch does not change). The tester breaks task 1's code and adds a row only for a result of this criterion that no test on the base catches: the moved base keeps its `Base:` call and the verdict's reason (`verdict_why`), and a call with no fix and no check shows no offer line.

## How it works

What the merge question shows when the merge agent's answer has lines under the criteria:

```mermaid
flowchart TD
  A["Lines follow the criteria"] --> B["The question names each issue that is not verified"]
  B --> C{"A suggested fix and no check for the owner?"}
  C -->|"no"| D["The lines stay as the merge agent wrote them"]
  C -->|"yes"| E{"An issue waits for the owner or for a proof?"}
  E -->|"no"| F["A plain Repair sends the suggested fix"]
  E -->|"yes"| G["The check names those issues: a plain Repair asks what to repair"]
```

## Rules and their places

- **Each issue that the merge agent did not verify reaches the owner's merge question with its own number, place and words.** Search: `merge_findings`, `merge-brief-evidence-` (`PREFIX`), `verdict_why`, `why=`, and one layer up and down (the callers of `report`, the readers of the read's `why`). Places: `merge_findings.decision`, the one writer of the reply that the read records (task 1); its readers, unchanged: `mergeread.decide` and `made`, `merge_said.answered` (the verdict line's rest as `why`, or as `verdict_why` on a moved base), `merge_why.verdict_why`, `merge_reasons.reason` and `body.merge_said` (the owner's text). `fast_review.proof` reads `report` too and takes only a merge, which this change leaves as it is.
- **A bare Repair sends the merge agent's fix only when no `Check:` stands beside it, and a Fix with an Owner or Unknown issue gets one.** Search: `offer.check`, `check is not None`, `fix_of`, `Check:`, and one layer up and down. Places: `merge_findings.decision` writes the added `Check:` (task 1); its readers, unchanged: `merge_offer.offer_of` and `labeled` (the `Check:` into `MergeOffer.check`, a Repair recommended only with no check), `repair_offer.fix_of` (no fix beside a check), `body.choices_of` (no Repair that sends the fix) and `owner_offer.offered`, which `owner_repair.begun` follows to start or not start the builder.

## Tasks

1. **The parser keeps each issue and names the open ones in a Check** (criteria 1, 2, 3, 4; tests first for criteria 1 and 2: their answers are plain inputs that fail on the base, and a red row tells the builder what to make; tests after for criteria 3 and 4, which hold on the base already and guard what the change must not do, each by the break first of rule 2 of "The rules of a test"). In `src/lem/model/landing/merge_findings.py`, `decision`: when any line of `EXTRA` follows the rows (`Fix:`, `Check:`, `Risk:`, `Failure:`, `Recommended:`, or a further issue label), the verdict line keeps the reason "The review has an open question." and adds, as written, each non-Verified row of the criteria (number, place, words) and then each line of the details whose label is `Owner`, `Unknown` or `Defect` (`EXTRA`'s issue labels, in any case), so that a second issue the merge agent wrote on one criterion is not lost. The details' `Fix:` and `Check:` are read as `merge_offer.labeled` reads them: the label in any case, with bold marks, and a label with no sentence counts as none. When the details hold a Fix and no Check, and any of the issues above is `Owner` or `Unknown` (one `Unknown` alone with a Fix too), add one `Check:` line of those issues, as written, after the details. The `Base:` line stays second on a moved base. Every other path of `decision` stays as it is. The tester's rows go in an existing table where one fits (`tests/unit/landing/test_merge_authority.py`, or the owner-text cases of `tests/unit/landing/test_owner_repair_word.py`), on a record with one criterion for each criterion row of the case (two for criteria 1 and 2, one for criterion 3), and read the owner's own text: the question's reason line (`merge_reasons.reason`), the offer lines (`body.offered`) and the choices (`body.choices_of`), on both bases.

## Decisions

- The open issues go on the verdict line, after "The review has an open question.": `merge_said.answered` keeps the verdict line's rest as `why` (as `verdict_why` on a moved base), and `merge_reasons.reason` shows it, so the owner reads them with no new field of the record.
- The added Check is the rows as the merge agent wrote them, joined on one line: Lem writes no question of its own words.
- A Fix and a Check count as `merge_offer.labeled` counts them, so the parser and the offer agree on what the owner is offered: an empty `Check:` is no check, and it cannot stop the added one.
- An issue line in the details counts as an issue of the question: the merge agent may write a second issue on one criterion below the rows.
- A `Defect` row alone with a Fix gets no Check: one isolated defect may go back to its builder, as the module's rule says.

## What it will not verify

- The merge agent's prompt and the guide: the stopped task `merge-question-evidence` holds that wording, and this task leaves its prompt, guide and proposal alone.

## Origin

The bug came with a84ea6d7d (PR 455): the branch of `decision` for offer lines replaced the issue rows with one sentence.
