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

- **The case of a defect says whether it ran and what happened, and a fix for the owner names the work of its repair.**
  Search: `Defect:`, `Failure:`, `input and result` and `shortest case` in `skills/`, `agents/` and the pages of `docs/`; one layer down, the code that reads the reply (`src/lem/model/landing/merge_findings.py:report`, `src/lem/model/landing/merge_offer.py:offer_of`, `src/lem/addons/inbox/body.py:offered`), which takes the text after each label as it is and needs no change. One place writes the rule: `skills/lem/prompts/merge.md`, its "Reply" part (the line forms and the owner-question labels), owned by task 1.

## Tasks

1. **The merge prompt** (criteria 1, 2, 4). Edit `skills/lem/prompts/merge.md`, the text as PR 455 left it on `main`: the sentence "Give the input and result in a sentence." and the `Defect:` example become the form of criterion 1, with one example that ran and one that did not; the `Failure:` and `Fix:` lines of the owner question open with their criterion and carry the case with whether it ran, and the correction with the places it changes and the check to run again (criterion 2). Lem joins every sentence of one label on one line with "; " (`merge_offer.joined`) and drops the `Defect:` rows once a `Failure:` line is there (`merge_findings.decision`), so the criterion in each sentence is what pairs a case with its fix; ask for no full stop at the end of those sentences, or the owner reads ".; ". The `Fix:` text is also the repair builder's instruction and the pull request's quote after a Repair (`repair_offer.fix_of`, `pr_his_repairs.py:56`): name places and checks, never who does the work. Keep every label, the `Recommended: Repair` rule and its "approved scope", "Only for a question for the owner", and the `Verified:` path word for word, with the `Base:` line after the criteria when the base moved; an all-verified read may still carry a question for the owner (criterion 4). Add no label: `merge_findings.decision` turns any unlabeled line after the criteria into an unread reply, and any `Failure:` line into a call, so a single in-scope `Defect:` still carries its case in its own line and gets no `Failure:` line. Ask for no new run on a read that finds no defect. The text stays short: a few lines more at most. Tests after: no criterion here takes a test, since the change is a prompt; the tester confirms each line.
2. **The check of the real prompt with an owner-facing example** (criteria 1 to 4). A fresh builder, who did not write task 1, reads the edited prompt as the merge agent would, on two small briefs of a made-up task whose criterion 2 has a defect: in one it can run the case, in the other it can only read the code. It writes the two replies, a third for two defects that ask the owner, and a fourth with every criterion verified. Each reply goes through the real code (`merge_findings.report`, `merge_offer.offer_of`, and the Inbox's `body.offered` and the call's reason line), in a scratch script in the task directory, never in the repository; the builder saves each reply and what the owner would read into `reports/02-owner-view.md`, and compares the offer and the Repair choice with the same defects written in today's form, and checks the moved-base form of the all-verified reply. It commits nothing; a failure goes back to task 1 by the lead. No code: a check.
3. **The guide** (documentation). `docs/merge.md`, "A call can show what failed, the risk, a fix and a recommendation." (line 76): the call also shows the shortest case, whether the merge agent ran it, and the work of the fix. Check `docs/when-lem-needs-you.md` near "If the question shows a fix and no **Check:** line" for a sentence the change makes false. The writer takes it.

## Decisions

- No new label and no change of the parser: the ask says to keep both, and the case, the run and the work fit inside the text of `Defect:`, `Failure:` and `Fix:`, which the parser takes as it is.
- The case and the run go in the `Defect:` line too, not only in `Failure:`: a single in-scope defect, and a call with only `Defect:` lines, reach the owner through the verdict's reason, which quotes those lines, and carry no `Failure:` line.
- Each `Failure:` and `Fix:` sentence opens with its criterion (decision 2, the experts): the owner sees each label's sentences joined on one line.
- Criterion 4 opens on a read with no issue for the owner (decision 4, the lead's pick after the experts split): an all-verified read may still ask him a question.
- The landing review's stop (`prompts/review.md`) is out of scope: the ask names the merge reviewer.

## Not verified

- A live merge agent on a real pull request: task 2 uses a fresh builder on made-up briefs, which reads the same prompt but knows that it is a check.
