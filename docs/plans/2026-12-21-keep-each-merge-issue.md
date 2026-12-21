# Keep each merge issue in the merge question

careful: yes, because the merge question is where the owner decides a merge: a dropped issue is "a decision that is the owner's taken without him", and a bare Repair that sends a fix while a proof is missing is "the landing lets through a change that should not land".

## Acceptance criteria

Size: full, because the change decides what the owner reads before a merge and when his bare Repair starts a builder.

1. Each issue that the merge agent did not verify stays in the owner's merge question with its own number, file and line, and words, also when any line under the criteria follows it (a suggested fix, a check for the owner, a risk, a failure or a recommendation), and also when the main branch moved after the checks and the merge agent judged the move safe and said why.
   1. Export-notes has two criteria. The merge agent answers `Owner: 1. notes.py:12 The note format needs a decision.` and `Unknown: 2. export.py:40 No run shows the CSV.`
   2. It adds a check for the owner: `Check: The owner picks the note format.`
   3. The merge question names issue 1 with `notes.py:12` and its words, issue 2 with `export.py:40` and its words, and the check.
   4. When the main branch moved after the checks, and the merge agent judges the move safe and says why, the question names the same two issues and the check.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_authority.py::test_merge_authority_with_no_reason_the_merge_agent_merges[owner-unknown-check] tests/unit/landing/test_merge_authority.py::test_merge_authority_with_no_reason_the_merge_agent_merges[owner-unknown-check-moved]` in `tests/unit/landing/test_merge_authority.py`
2. When the merge agent suggests a fix and names no check for the owner while any issue waits for the owner's decision or for a proof, the merge question names each waiting issue as the check for the owner, so that a plain Repair from him starts no builder until he says what to repair.
   1. The merge agent answers `Defect: 1. notes.py:12 The note is cut at 40 characters.` and `Unknown: 2. export.py:40 No run shows the CSV.`
   2. It adds `Fix: Keep the whole note in notes.py.` and no check.
   3. The merge question names both issues, and its check names issue 2 with `export.py:40` and its words.
   4. The question offers no Repair choice that sends the suggested fix: a plain Repair asks him what to repair, and no builder starts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_authority.py::test_merge_authority_with_no_reason_the_merge_agent_merges[defect-unknown-fix] tests/unit/landing/test_merge_authority.py::test_merge_authority_with_no_reason_the_merge_agent_merges[defect-unknown-fix-moved]` in `tests/unit/landing/test_merge_authority.py`
3. A check for the owner that the merge agent wrote stays word for word, and no check is added where no issue waits for the owner's decision or for a proof: with only `Defect: 1. notes.py:12 The note is cut.` and `Fix: Keep the whole note.`, the question offers the suggested fix, and a plain Repair sends it.
   - no test: loud and toward the owner, no topic: a check where no issue waits shows on his merge question, and his bare Repair asks him what to repair; no fix starts and nothing lands without him
4. The answers that work today give the same result: every criterion verified is a read that says merge, one defect with no other line under the criteria goes to one builder as today, a moved main branch keeps the merge agent's judgment of the move, and a question with no suggested fix and no check shows no suggestion.
   - no test: the change keeps behavior: the merge, lone-gap and moved-base branches of `decision` are as on the base, and a break of the no-offer case adds a check toward the owner, whose bare Repair then asks him what to repair; no fix or merge goes through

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

- **Each issue that the merge agent did not verify reaches the owner's merge question with its own number, place and words.** Search: `merge_findings`, `merge-brief-evidence-` (`PREFIX`), `verdict_why`, `why=`, and one layer up and down (the callers of `report`, the readers of the read's `why`). Places: `src/lem/model/landing/merge_findings.py:decision`, the one writer of the reply that the read records (task 1). Its readers, unchanged: `src/lem/model/landing/mergeread.py:decide` and `made`; `src/lem/model/landing/merge_said.py:answered` (the verdict line's rest as `why`, or as `verdict_why` on a moved base); `src/lem/model/landing/merge_why.py:verdict_why`; `src/lem/model/landing/carry.py:moved` (carries the verdict reason and the offer to a new tip); `src/lem/addons/inbox/merge_reasons.py:reason` and `src/lem/addons/inbox/body.py:merge_said` (the owner's text). `src/lem/model/landing/fast_review.py:proof` reads `report` too and takes only a merge, which this change leaves as it is.
- **A bare Repair sends the merge agent's fix only when no `Check:` stands beside it, and a Fix with an Owner or Unknown issue gets one.** Search: `offer.check`, `check is not None`, `fix_of`, `Check:`, and one layer up and down. Places: `src/lem/model/landing/merge_findings.py:decision` writes the added `Check:` (task 1). Its readers, unchanged: `src/lem/model/landing/merge_offer.py:offer_of` and `labeled` (the `Check:` into `MergeOffer.check`, a Repair recommended only with no check); `src/lem/model/landing/repair_offer.py:fix_of` (no fix beside a check); `src/lem/addons/inbox/body.py:offered` (the owner's offer lines, the check among them) and `choices_of` (no Repair that sends the fix); `src/lem/model/landing/carry.py:moved` (carries the offer to a new tip); `src/lem/app/landing/owner_offer.py:offered`, which `src/lem/app/landing/owner_repair.py:begun` follows to set what the repair does; and `src/lem/model/landing/owner_repair.py:begun`, which starts the builder's span only when the repair holds what to repair.

## Tasks

1. **The parser keeps each issue and names the open ones in a Check** (criteria 1, 2, 3, 4; tests first for criteria 1 and 2: their answers are plain inputs that fail on the base, and a red row tells the builder what to make; tests after for criteria 3 and 4, which hold on the base already and guard what the change must not do, each by the break first of rule 2 of "The rules of a test"). In `src/lem/model/landing/merge_findings.py`, `decision`: when any line of `EXTRA` follows the rows (`Fix:`, `Check:`, `Risk:`, `Failure:`, `Recommended:`, or a further issue label), the verdict line keeps the reason "The review has an open question." and adds, as written, each non-Verified row of the criteria (number, place, words) and then each line of the details whose label is `Owner`, `Unknown` or `Defect` (`EXTRA`'s issue labels, in any case) with words after its label (a bare `Owner:` names no issue, as `merge_offer.labeled` drops a label with no sentence), so that a second issue the merge agent wrote on one criterion is not lost. The details' `Fix:` and `Check:` are read as `merge_offer.labeled` reads them: the label in any case, with bold marks, and a label with no sentence counts as none. When the details hold a Fix and no Check, and any of the issues above is `Owner` or `Unknown` (one `Unknown` alone with a Fix too), add one `Check:` line of those issues, as written, after the details. The `Base:` line stays second on a moved base. Every other path of `decision` stays as it is. The tester's rows go in an existing table where one fits (`tests/unit/landing/test_merge_authority.py`, or the owner-text cases of `tests/unit/landing/test_owner_repair_word.py`), on a record with one criterion for each criterion row of the case (two for criteria 1 and 2, one for criterion 3), and read the owner's own text: the question's reason line (`merge_reasons.reason`), the offer lines (`body.offered`) and the choices (`body.choices_of`), on both bases.

## Plan talk

Who argued the plan: the reviewer, Codex on the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice; its status line: GPT 6.3 Astra, high), the one reviewer that sat; the defender, Claude Code, Opus 5.5 at high (its status line). Two families. Seven turns, within the bound of 22; the turns are in `talk-turns.md` of the task directory.

The say-back agreed with the criteria and the code: no question 1. The list:

2. **A further issue line in the details is lost** (`merge_findings.report` gives `decision` only the criteria rows; an `Unknown:` on criterion 1 below them is dropped, and a bare Repair sends the fix). Repaired in 8cccacfb6: each details line labeled `Owner`, `Unknown` or `Defect` counts as an issue of the question. It then held: an empty `Owner:` line counts too and gives `Check: Owner:`, which blocks criterion 3's fix (`repair_offer.fix_of`). Refuted: `merge_brief.FOLLOW` asks for a label with evidence on each line, and the failure goes toward the owner. It held a second time. **A design choice**: the plan's position (every issue-labeled line counts, cite `merge_findings.EXTRA` and the ask's "keep each non-Verified issue visible") against the reviewer's (an issue line with no words names no waiting issue, cite criterion 3); `stages/plan.md`, step 5, takes it.
3. **What counts as a supplied Check** (an empty `**Check:**` or a lower-case `fix:`). Repaired in 8cccacfb6: Fix and Check count as `merge_offer.labeled` counts them. Closed, at the cause. Settled, cite `src/lem/model/landing/merge_offer.py:labeled`; settled by the two, not checked by the review.
4. **Criterion 4's "caught by" line** (the cited test runs on an unmoved base only, and task 1 changes its file, so `prompts/review.md`, step 7, cannot replay it). Repaired in 8cccacfb6 to "tests after, by the break first". It then held: `criteria.lines.under` refuses that line with `criteria-form`, and rule 2 of `agents/lem-tester.md` gives a change that keeps behavior a `- no test:` line. No refutation; it held a second time. **A design choice**, shared with question 5: the plan's 8cccacfb6 line (a test after for the moved base and the no-offer results) against a line of the form `- no test: REASON` (rule 2, "the change keeps behavior"); `stages/plan.md`, step 5, takes it.
5. **Criterion 3 as tests first** (it holds on the base, and its one-row case fails coverage on a record of two criteria). Repaired in 8cccacfb6: tests first only for criteria 1 and 2, and one criterion per criterion row. Closed as a design choice, the decision of question 4 (a test after cannot fail on the base for a result the base has).
6. **No `## Rules and their places`**. Repaired in 8cccacfb6 with two rules and their places. It then held: the list misses `src/lem/addons/inbox/body.py:offered`, `src/lem/model/landing/carry.py:moved`, and the two `begun` by path (`src/lem/app/landing/owner_repair.py`, `src/lem/model/landing/owner_repair.py`). No refutation; it held a second time. **A design choice**: the list of 8cccacfb6 against the list with those four places; `stages/plan.md`, step 5, takes it.

Mechanisms the repairs added: none; each repair changed the plan's text of `decision` or a decision line (questions 2, 3, 4, 5) or added the rules part (question 6). The reviewer's word on each: at the cause.

Raised, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task: task 1 counts issue lines in the details (2), reads Fix and Check as `merge_offer.labeled` does (3), takes tests first for criteria 1 and 2 only and a record with one criterion per row (5); criterion 4's test line changed (4); `## Rules and their places` is new (6); two decision lines are new (2, 3).

The ladder's picks on the design choices, each at its gate (`stages/ladder.md`, level 0), written into this plan in the commit after this record:

- Question 2: checkable, **the reversed decision**. `src/lem/model/landing/merge_offer.py:labeled` drops a label with no sentence, and criteria 2 and 3 need an issue that waits: an issue line in the details counts only with words after its label (task 1 and the decision line say so).
- Questions 4 and 5: checkable, **the kept decision in its valid form**. `skills/lem/stages/plan.md`, step 1 ("add only the test lines under each, at the end of the build"; "A break of the new code needs that code first, so mark that check 'tests after'"), and "The break first" of rule 2 in `agents/lem-tester.md` (a catch, "Same behavior" or a new test, decided after the code exists): criteria 3 and 4 stay "tests after", and criterion 4 has no line under it until the tester writes it; the refused line is gone.
- Question 6: checkable, **the reversed decision**. `skills/lem/stages/plan.md`, "Rules and their places" ("each place by `path` and symbol"): the rules part names each place by path, with `src/lem/addons/inbox/body.py:offered`, `src/lem/model/landing/carry.py:moved` and both `begun` of `owner_repair.py`, each confirmed a reader in the code.

Agreement carries no authority: the review before the pull request reads each settled position as a claim.

## Decisions

- The open issues go on the verdict line, after "The review has an open question.": `merge_said.answered` keeps the verdict line's rest as `why` (as `verdict_why` on a moved base), and `merge_reasons.reason` shows it, so the owner reads them with no new field of the record.
- The added Check is the rows as the merge agent wrote them, joined on one line: Lem writes no question of its own words.
- A Fix and a Check count as `merge_offer.labeled` counts them, so the parser and the offer agree on what the owner is offered: an empty `Check:` is no check, and it cannot stop the added one.
- An issue line in the details counts as an issue of the question when it has words after its label: the merge agent may write a second issue on one criterion below the rows, and a bare label names none (the ladder's pick on question 2 of the plan talk).
- A `Defect` row alone with a Fix gets no Check: one isolated defect may go back to its builder, as the module's rule says.

## What it will not verify

- The merge agent's prompt and the guide: the stopped task `merge-question-evidence` holds that wording, and this task leaves its prompt, guide and proposal alone.

## Origin

The bug came with a84ea6d7d (PR 455): the branch of `decision` for offer lines replaced the issue rows with one sentence.
