# A merge call about a defect says its case, whether it ran, and the work of its repair

careful: yes, because the merge prompt decides whether a change merges or the owner is called ("The landing lets through a change that should not land: ... one a person should merge") and writes what he reads before he decides ("A decision that is the owner's is taken without him"); in doubt, yes.

## Acceptance criteria

Size: full, because the change edits the merge agent's standing text, which every proposed task of every project reads, and its owner-facing words need a check with a real read.

1. When the merge agent finds a defect against a criterion, its line names that criterion, the shortest case that breaks it, and either what happened when the agent tried the case or that it only read the code and did not try it.
   1. Criterion 2 says the date of a report stays on one line at every phone width.
   2. The agent opens the page at 375 px, and the date wraps onto two lines.
   3. Its line reads: `Defect: 2. report.css:24 Ran at 375 px: the date wraps onto two lines. Extend the 390 px rule to the compact view.`
   4. Had it only read the style sheet, the line reads: `Defect: 2. report.css:24 Not run, read in the code: at 375 px the date would wrap. Extend the 390 px rule to the compact view.`
2. When the merge agent asks the owner about defects, each `Failure:` sentence names its criterion, the shortest case that breaks it, and whether the agent ran it and what happened or that it only read the code, and each `Fix:` sentence names its criterion, the correction, and the work it needs: the places it changes and the check to run again; the owner's question shows the `Failure:` sentences together on one line and the `Fix:` sentences on another, each opening with its criterion; as today, `Recommended: Repair` shows only when every fix fits the approved scope and no check needs the owner.
   1. Criteria 2 and 4 of a task each have a defect, so the merge agent calls the owner.
   2. The owner's question shows `Failure: Criterion 2, ran at 375 px: the date of report 7 wraps onto two lines; criterion 4, not run, read in the code: a refund larger than the invoice would leave no credit note`.
   3. It shows `Fix: Criterion 2: extend the 390 px rule in report.css to the compact view, then check one screenshot at 375 px; criterion 4: add the credit note in invoice.py for such a refund, then run the refund test again`.
   4. It shows `Recommended: Repair`, because both fixes fit the approved scope and nothing waits for his eye.
3. The labels of the merge agent's reply and the code that reads them do not change: a defect written in the new form gives the owner the same choices as the same defect written in today's form, with Repair where today's form offers it, whether the agent ran the case or only read the code; in the pull request only the words of the merge agent's fix that a Repair quotes change.
4. When the merge agent verifies every criterion and finds no issue that needs the owner's decision or check, its read stays as today: one `Verified:` line for each criterion, then the `Base:` line when the base moved, and nothing else; the merge agent runs no case, test or agent for it that it would not run today, and Lem's rules of who merges decide as before.
   1. A task has three criteria in a project where the merge agent merges, and the agent finds evidence for each and no other issue.
   2. Its reply is three `Verified:` lines.
   3. Lem merges, and the owner gets no question.

## How it works

```mermaid
flowchart TD
  A["The merge agent reads a criterion"] --> B{"Evidence for it?"}
  B -->|"yes"| C["Verified line, as today"]
  B -->|"a defect"| D{"Did the agent run the case?"}
  D -->|"yes"| E["Defect line: Ran, the input, what happened"]
  D -->|"no"| F["Defect line: Not run, read in the code, what would happen"]
  E --> G{"A question for the owner?"}
  F --> G
  G -->|"no: one defect in scope"| H["Lem sends it to one builder, as today"]
  G -->|"yes"| I["Each Failure and Fix sentence opens with its criterion. Recommended: as today"]
  I --> J["The owner sees one Failure line and one Fix line, the parts joined by semicolons"]
```

## Rules and their places

- **The case of a defect says whether it ran, who ran it and what happened, and a fix names the work of its repair (the places it changes and the check to run again).**
  Search: `Defect:`, `Failure:`, `input and result` and `shortest case` in `skills/`, `agents/` and the pages of `docs/`; one layer down, the code that reads the reply and its fix (`src/lem/model/landing/merge_findings.py:report` and `decision`, `src/lem/model/landing/merge_offer.py:offer_of`, `src/lem/model/landing/repair_offer.py:fix_of`, `src/lem/addons/inbox/body.py:question` and `offered`, `src/lem/app/landing/pr_his_repairs.py:merge_line`, `src/lem/app/landing/pr_reviews.py:quoted` and `repaired_line`, which `pr_results.py:review_line` shows), which takes the text after each label as it is and needs no change. The rule is written in `skills/lem/prompts/merge.md`, its "Reply" part (the line forms and the owner-question labels), owned by task 1, and told to a developer in `docs/merge.md`, "Repair it", and `docs/when-lem-needs-you.md`, owned by task 3.
- **Each `Failure:` and `Fix:` sentence opens with its criterion, or with "Outside the criteria" for an issue no criterion covers**, since Lem joins each label's sentences on one line (`merge_offer.joined`).
  Search: `Failure:`, `Fix:`, `joined` and `Criterion` in `skills/lem/prompts/` and the pages of `docs/`; one layer down, `merge_offer.joined` and `body.offered`, which need no change. One place writes the rule: `skills/lem/prompts/merge.md`, "Reply", owned by task 1; `docs/merge.md`, "Repair it", says what the owner sees, owned by task 3.

## Tasks

1. **The merge prompt** (criteria 1, 2, 4). Edit `skills/lem/prompts/merge.md`, the text as PR 455 left it on `main`: the sentence "Give the input and result in a sentence." and the `Defect:` example become the form of criterion 1, with one example that ran and one that did not. The run part says who ran the case: "Ran" when the merge agent ran it; "Ran in" and the source (a review round's capture or log on this tip, which `merge_facts.facts_of` gives it) when it read the result of a run another check made; "Not run, read in the code" when nobody ran it. The correction in a `Defect:` line names the places it changes and the check to run again, as a `Fix:` does (the second persona read, `panel/criteria-read.md`): a single in-scope defect becomes the gap builder's instruction (`merge_findings.decision`, the `Gap:` line), and it reaches the owner as it is when the merge is his. The `Failure:` and `Fix:` lines of the owner question open with their criterion and carry the case with whether it ran, and the correction with the places it changes and the check to run again (criterion 2). Lem joins every sentence of one label on one line with "; " (`merge_offer.joined`) and drops the `Defect:` rows once a `Failure:` line is there (`merge_findings.decision`), so the criterion in each sentence is what pairs a case with its fix; an issue that no criterion covers (a risk to data, a change the owner did not ask for, on a read whose criteria are all verified too) opens its `Failure:` and `Fix:` sentences with "Outside the criteria" in place of a criterion, never with a criterion that passed; the check to run again stays inside the `Fix:` sentence, and a `Check:` line is only for what the owner alone can judge, since a `Check:` takes the fix out of his Repair (`repair_offer.fix_of`, `body.choices_of`); ask for no full stop at the end of those sentences, or the owner reads ".; ". The `Fix:` text is also the repair builder's instruction and the pull request's quote after a Repair (`repair_offer.fix_of`, `pr_his_repairs.py:56`): name places and checks, never who does the work. Keep every label, the `Recommended: Repair` rule and its "approved scope", "Only for a question for the owner", and the `Verified:` path word for word, with the `Base:` line after the criteria when the base moved; an all-verified read may still carry a question for the owner (criterion 4). Add no label: `merge_findings.decision` turns any unlabeled line after the criteria into an unread reply, and any `Failure:` line into a call, so a single in-scope `Defect:` still carries its case in its own line and gets no `Failure:` line. Ask for no new run on a read that finds no defect. The text stays short: a few lines more at most. Tests after: no criterion here takes a test, since the change is a prompt; the tester confirms each line.
2. **The check of the real prompt with an owner-facing example** (criteria 1 to 4). A fresh builder, who did not write task 1, reads the edited prompt as the merge agent would, on small briefs of a made-up task, and writes the reply of each:
   - **A, with a replay**: criteria 2 and 4 each have a defect, and the brief gives the agent a way to run both cases; two defects call the owner, so the reply has `Failure:` and `Fix:` lines.
   - **B, without a replay**: the same two defects, and the agent can only read the code.
   - **C, his merge**: one in-scope defect of criterion 2 in a project with `branch.land = "owner"`, so the one `Defect:` line reaches him with no `Failure:` line; once on a base that did not move and once on a moved base with `Base: safe.`.
   - **D, all verified**: every criterion verified, once alone (also on a moved base), and once with an unrelated deletion of data in the diff, which opens its lines with "Outside the criteria".

   Each reply goes through the real code in a scratch script in the task directory, never in the repository: `merge_findings.report`, `merge_offer.offer_of`, and the whole Inbox question, `body.question` (its choices from `choices_of` and its recommendation from `recommend.of`), with its facts built as `tests/unit/landing/test_owner_repair_word.py` builds them. For A and B, it also renders the two pull request quotes of a Repair of that fix, `pr_his_repairs.merge_line` and `pr_reviews.quoted` (criterion 3). The builder saves each reply and what the owner would read into `reports/02-owner-view.md`, and compares the choices, the Repair and its recommendation with the same defects written in today's form. A reply that names a passed criterion for an issue outside the criteria, or a `Check:` line for a check the repair can run, is a failure. It commits nothing; a failure goes back to task 1 by the lead. No code: a check.
3. **The guide** (documentation). `docs/merge.md`, "Repair it", "A call can show what failed, the risk, a fix and a recommendation." (line 76): the call also shows the shortest case, whether someone ran it, and the work of the fix, in the question when it shows **Failure:** and **Fix:**, else in the merge review that the question names. Check `docs/when-lem-needs-you.md` near "If the question shows a fix and no **Check:** line" for a sentence the change makes false. The writer takes it.

## Decisions

- No new label and no change of the parser: the ask says to keep both, and the case, the run and the work fit inside the text of `Defect:`, `Failure:` and `Fix:`, which the parser takes as it is.
- The case, the run and the work go in the `Defect:` line too, not only in `Failure:`: a single in-scope defect carries no `Failure:` line, and it reaches the owner when the merge is his (his reserved merge, an autonomous task, a gap round already used). On a base that did not move, the question's reason is the `Gap:` line, which quotes the `Defect:` text (`merge_said.answered` takes the next line). On a moved base, the reason is only the sentence that names `merge-review.md` (`merge_why.verdict_why` is None, `merge_reasons.reason` gives `IN_REVIEW`), where the line stands. That pointer is today's and stays: showing the line there is a change of the Inbox's code, which the ask keeps out. A bare `Defect:` offers no Repair with a fix, today and after (`offer_of`: no `Fix:` line), so criterion 3 holds.
- The run part names who ran the case ("Ran", "Ran in" a source, or "Not run, read in the code"): the ask says "whether anyone tried it", and criterion 1's either-or reads a run that the agent checks in another check's capture on this tip as a run, with its source named.
- An issue outside the criteria opens its sentences with "Outside the criteria": criterion 2 pairs a case with its fix by its criterion, and a passed criterion named for another issue would misstate the approved scope.
- Each `Failure:` and `Fix:` sentence opens with its criterion (decision 2, the experts): the owner sees each label's sentences joined on one line.
- Criterion 4 opens on a read with no issue for the owner (decision 4, the lead's pick after the experts split): an all-verified read may still ask him a question.
- The landing review's stop (`prompts/review.md`) is out of scope: the ask names the merge reviewer.

## Not verified

- A live merge agent on a real pull request: task 2 uses a fresh builder on made-up briefs, which reads the same prompt but knows that it is a check.
