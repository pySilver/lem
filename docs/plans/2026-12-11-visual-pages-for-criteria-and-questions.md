# The criteria's page opens with its explainer, and a choice question holds what he needs to pick

careful: yes, because the criteria's page is where the owner's yes is recorded and a second document in the review can change how his answer is read (the topics "A task's record is lost or wrong: ... its approved criteria" and "A decision that is the owner's is taken without him"), the one-place ruling of the pages is in reach (the topic "A change bends a ruling of the owner"), and the owner called the task careful (decision 2).

## Acceptance criteria

Size: full, because the criteria's page, the answer it records, the form of every page a task's session asks, and the stage texts that write them all change.

1. The criteria's page shows the explainer first and the criteria after it in one review, and his one Approve is his yes to the criteria.
2. His answer on that review is recorded as on today's page of one document, bound to the bytes of `criteria.md` it showed:
   1. He opens the review of `gift-note-in-export` and presses Approve with no note: the record holds his yes to those bytes.
   2. He writes "also cover empty rows" on criterion 2 and presses No: the record holds his No with that note, and no approval.
   3. He writes "why 60?" on the explainer and presses Approve: Lem reads it as a note on the criteria, by the rule of today's page.
3. When the explainer of the criteria is missing as the page opens, no page opens, and the session says which file is missing: he never sees a criteria page with the text alone.
4. A choice question on a page of a task's session (the interview, the criteria's doubts and obstacles, a question after his yes) holds in the message itself its context in a few lines, a story of one run in numbered steps with real names and values, each option with its pros and cons, and Lem's pick with why: "Where does the export put the gift note?" shows order 1042 in four steps and the pros and cons of "after the notes" and "last column".
5. A choice that changes the steps of a run carries a flowchart above all folds, and a choice whose result he sees carries a sketch marked 'Sketch, not the product': the gift note question shows the CSV header of each option with made-up data, and no flowchart.
6. A question he answers with a bare yes or no, or by typing a value, stays one line in the terminal with none of these parts: "Fast track? (y/n)" shows no context, no story and no chart.
7. A page with a choice question that has no context, no numbered story, or no pros and cons for an option never reaches him: the session gets 'question 2: no pros and cons', adds the missing part and sends the page again.
8. A page holds at most 100 words for its head and 120 for each question outside closed folds (unmeasured estimates): a page of three questions holds up to 460 words, and a question of 150 words goes back to the session with its number, and the session shortens it before he sees the page.
9. The board's messages (a stop of a task, the stop of a review, a merge call) read the same after this change as before it.
10. When Lem updates during a task, a criteria page or an interview page from the old version still opens, Lem records the owner's answer, and Lem does not ask a question again.

## How it works

```mermaid
flowchart TD
  Q["A question to the owner"] --> K{"How does he answer?"}
  K -->|"a bare yes, or a typed value"| L["One line in the terminal"]
  K -->|"a pick of options"| P["In the message: context, a story in steps, pros and cons, Lem's pick"]
  P --> F{"Does the choice change the steps of a run?"}
  F -->|"yes"| C["Add a flowchart above all folds"]
  P --> S{"Does he see the result?"}
  S -->|"yes"| K2["Add a sketch, marked as a sketch"]
```

The criteria's page at the Mac, after this change:

```mermaid
flowchart TD
  A["The session puts the criteria's ask, with its explainer"] --> B{"Is the explainer's file there as the page opens?"}
  B -->|"no"| R["No page opens: the session is told which file is missing, makes the explainer again and puts the ask again"]
  B -->|"yes"| V["One review: the explainer, then the criteria with Yes and No"]
  V --> E{"His answer"}
  E -->|"Approve, no note"| Y["His yes to the bytes of criteria.md the page showed"]
  E -->|"No with a note"| N["His No with that note, no approval"]
  E -->|"a note on the explainer"| S2["A note for the session's read, as on today's page"]
```

## Tasks

1. **One real review of two documents, and Lem's reader of its answer.** Serves criteria 2 and 10. Tests after: the export of a real review decides the form the tests read.
   - Run `plannotator annotate EXPLAINER.html page.md --gate --json` (0.29.29, the version on this Mac) on a copy of a real criteria page (`.lem/state/tasks/visual-pages-for-criteria-and-questions/ask/q3-20261211T182217Z/` holds this task's own criteria ask and `explainer/criteria-1.html`), in a folder of the task directory (`probe/`), and answer it the way a person does, in a browser on the page: (a) Approve with no pick and no note, which criterion 2.1 names; (a2) Yes and Approve with no note; (b) No with a note on criterion 2; (c) a note on the explainer and Approve; (d) for criterion 10, the same answers on a page of one document. Keep each `answer.json` and a screenshot of the review in `probe/`. Also record what Plannotator does with an HTML file over 2 MiB in such a review (obstacle O12), and stop every process the probe started.
   - Repair `src/lem/model/asks/feedback.py` and `src/lem/model/asks/page_read.py` (and only where the export needs it `answer_lines.py`) so that the export of the two-document review reads as the one-document page reads today: the same answers part, the same question numbers bound by the page's keys, his notes on either document as notes (obstacles O4 and O6). The export of a one-document page still reads (criterion 10).
   - Criterion 2.1 (question 1 of the plan talk): an Approve with no pick and no note is his yes whatever the export of case (a) holds: no feedback field, or only the lines Plannotator writes for itself (`No changes detected.`, `feedback.plannotators`). Today `app/asks/criteria_read.py`, `of_page`, passes a feedback with a fault whole as a note, so such an export would read as a note and record no yes; the reader takes those lines out before the rule (`model/asks/criteria_rule.py`, `reading`) reads it. The test of case (a) checks the mark that `app/asks/criteria_took.py`, `yes_taken`, records: it is the digest of the `criteria.md` the page showed. This sits on criterion 2.1 and on today's rule, Approve with no pick is a yes (`criteria_rule.reading`); it adds no mechanism.
   - Obstacle O7 (Lem's read O7a, which the owner approved: "a No checks the mark of the text shown, as a yes does"; question 2 of the plan talk): a No carries the mark of the page it came from, as a yes does, never the mark of the question as it stands at the record. `lem criteria change --typed --question ID --source WHERE` takes `--shown MARK`, the `shown` of the ask's `criteria` wait (`CriteriaWait.shown`), which the line `READ` of `app/asks/criteria_took.py` prints for the No as it prints it for the yes, and which `no_taken` passes too. `app/criteria/answer_no.py`, `taken`, checks it with the check the yes runs (`app/criteria/approve.py`: `stopped.unchanged_since` against the file's bytes), so a No to a text that changed under his page is refused as a yes is. A persona's rewrite before his first yes moves the mark of the wait (`model/criteria/rewrite_taken.py`, `moved`) for his yes and his No alike, by that file's design; this task keeps it (criterion 2: "as on today's page"). A command of the release before, with no `--shown`, still records his No as today (criterion 10). It sits on the read O7a and on the yes's check; it reaches the two callers of the No with a question (`READ` and `no_taken`).
   - If no export of a two-document review gives an answer that Lem can bind to the criteria's question, stop and say so in the report: the lead trips the breaker, since criterion 1 and 2 cannot both hold.
   - Files: `src/lem/model/asks/feedback.py`, `src/lem/model/asks/page_read.py`, `src/lem/app/asks/criteria_read.py`, `src/lem/app/asks/criteria_took.py`, `src/lem/app/criteria/answer_no.py`, `src/lem/cli/criteria/change.py`, maybe `src/lem/model/asks/answer_lines.py`.
2. **The criteria's page opens as one review of its explainer, then the criteria.** Serves criteria 1, 3 and 10. Tests first: the arguments of a page and the refusal of a missing file are facts a red test can name before the code.
   - The annotate page of the criteria's ask (an ask with its `criteria` wait set) that names an explainer opens two documents, the explainer's HTML first and the page's Markdown second. Every other annotate page opens one document as today: an ask of the criteria that names none (Lem 0.4.26 or before), and an ask that is no criteria's ask, also one that names an explainer, such as an interview ask that Lem 0.4.28 put with a named explainer and that `app/asks/page.py`, `page`, still opens in annotate (decision 2, criterion 10; question 4 of the plan talk). The page's folder, its `page.md`, its keys and the `Page` record stay as they are, so no record changes form; the explainer is opened from its place in the task's folder (`explainers.relative`), never copied.
   - Places: `src/lem/adapters/plannotator_page.py` (`arguments`, `command`), `src/lem/adapters/plannotator_pages.py` (`annotate`), the port `src/lem/ports/plannotator.py` (`Pages.annotate` takes the documents that come before the page's text), `src/lem/app/asks/page_made.py` (`annotated`).
   - Criterion 3: the open already refuses an ask whose explainer is gone (`app/asks/explainer_checks.py`, `opens`); check that each path that opens a criteria page runs it (`lem ask page`, an open again, a page opened on a presented Mac), and that its `why` names the missing file's path.
   - Obstacle O12 (Lem's read O12a, which the owner approved; question 5 of the plan talk), only when task 1 measured that Plannotator refuses or breaks a review with a large HTML file, and at the limit it measured: `lem task explainer` refuses an explainer of the kind `criteria` whose final bytes (the page with its Markdown in its fold, as `app/tasks/explainers.py`, `placed`, writes them) pass the limit, with its size and the limit, before any write. The check sits in `placed`, never in `app/tasks/explainer_draft.py`, `folded`, which the pull request's explainer shares (`app/landing/explainer_made.py`, `made`), out of this change. The open of the criteria's page refuses an explainer on record past the limit (one that Lem 0.4.29 placed) as it refuses a missing one (`app/asks/explainer_checks.py`, `opens`), with its size and the limit in its `why` and the same fix: the session makes the explainer again and puts the ask again (card 3, read 3a). It sits on the read O12a and on the open's refusal of criterion 3; with no measured limit nothing is added.
3. **The form of a choice question, and its word budget, checked before a page goes out.** Serves criteria 4, 6, 7 and 8. Tests after: its criteria say no test, so the tester has nothing to write for it.
   - A choice block of a page (`:::question` or `:::question-multi` whose options are not a bare Yes and No) holds, inside the block: a line of context after its question; a story of two numbered steps or more; under each option, indented, a line `Pros: ...` and a line `Cons: ...`; its `Recommended:` line and a `Why:` line. A block that lacks one is refused with its number and what it lacks ("question 2: no pros and cons"), and nothing goes out (criterion 7). A line (a bare Yes and No, or a `:::question-text`) needs none of them (criterion 6), and neither does a bare Yes and No on a page (obstacle O2, Lem's read O2a).
   - The count: 100 words for the page's head (the text before its first block, past its title) and 120 for each question (its block and the text between it and the block before it, so a chart placed above its question counts to that question), each outside closed folds, counted on the text as it is stored, after a chart moves out of a fold (obstacle O11, read O11a). A part over its budget is refused with its name ("question 2 has 150 words, 120 at most"). The plan's summary keeps its own 300 (obstacle O5, read O5a), and the criteria's page keeps its own limits (obstacle O8, read O8a).
   - Read each option's indented lines as its own text (`src/lem/model/asks/choices.py` keeps only whether a choice is described today), and render one sample page of this form with `plannotator annotate` to see that the card draws the numbered story and the indented lines under each option; keep the screenshot in the task directory. If the card does not draw them, report it, and the lead decides the form.
   - Places: `src/lem/model/asks/checks.py`, `src/lem/model/asks/blocks.py`, `src/lem/model/asks/choices.py`, `src/lem/model/asks/words_read.py`, `src/lem/app/asks/checked.py`, `src/lem/app/tasks/plan_summary.py`, and the `FIX` and `WORDS_FIX` texts of `checked.py`.
4. **The stage texts write the new form.** Serves criteria 3, 4, 5, 6, 7 and 8. No test: a stage text has no test.
   - `skills/lem/harness/claude-code/ask-owner.md`: "The explainer" says the criteria's page opens the explainer first and the criteria after it, in one review with one Approve; a refused open of a missing explainer is made again and put again, and its file is named to the owner only when it cannot be made (card 3, read 3a); "A line or a page" and the word paragraph give the new form and the new budget; the form of a choice block of a page, with a sample block of the gift note question.
   - `skills/lem/stages/interview.md`, step 2 ("The questions on the thing") and step 6 (the cards and "The sketch"): a choice question takes the form; a flowchart when the choice changes the steps of a run, at the message's top level above its question; a sketch when he sees the result, marked "Sketch, not the product"; the cards keep their form and their 80 words (obstacles O1 and O9), and write their case as numbered steps, a pro and a cost for each way, and Lem's read with its why (decision 1).
   - `skills/lem/prompts/writing.md`: "A sketch" allows a sketch in a choice question of a page too, still never as evidence; "The numbered story" names the story of a choice question.
   - `skills/lem-interview-me/SKILL.md`, only where it says how a question is written for the owner and that contradicts the new form.
5. **The documentation of the pages.** The writer. `docs/when-lem-needs-you.md` says the criteria's page is one review of the explainer and the criteria, with one Approve, and that a page of questions holds, for each choice, its context, a story in steps, each option's pros and cons and Lem's pick; `docs/phone.md` and `docs/board.md` only where they say what the criteria's page shows. No page says what the change was.

## Decisions

1. **Criterion 4 names the criteria's doubts and obstacles, and the cards keep their form (Lem's reads O1a and O9a, which the owner approved).** The cards keep today's code check and their 80 words; the stage text asks each card for its case as numbered steps, a pro and a cost for each way, and Lem's read with its why. So both the criterion and the reads hold. Rests on: the approved criteria and cards (`cards.md`), and `src/lem/model/asks/criteria_cards.py`.
2. **Only the criteria's page opens the explainer as a document.** A talk's page is the Inbox thread, which keeps the link and the attachment; a question past his yes is an Inbox message; the moved criteria in the Inbox keep the link (obstacle O3, read O3a). Rests on: the owner's direction "In the message" (`directions.md`) and the one-place ruling.
3. **The "Explainer:" line stays in the criteria's Markdown.** The same stored text goes to the Inbox when the ask moves, where the line is the link. Rests on: `src/lem/app/asks/explained.py`.
4. **A chart above a question counts to that question.** The Inbox draws a chart only at a message's top level (`model/asks/fold_charts.py`), so the chart of a question stands just above its block, and its labels count in that question's 120. Rests on: the scout's read of `fold_charts.py`.
5. **The forms are `Pros:` and `Cons:` lines indented under each option, and a `Why:` line.** Plannotator reads a line indented under a choice as that choice's text (`plannotator inbox --help`, "Decision lines and picture choices", 0.29.29), so the card shows them with their option. Untested on the Inbox card: task 3 renders one.
6. **No record changes its form.** The `Page` record keeps `document` as the page's Markdown, and the explainer's path is read from the ask's `explainer` at each open, so the release before reads every record this one writes.

## What it will not verify

- The Inbox's own card render of the new block form: the Inbox is the owner's, and a probe message would reach him. Task 3 renders the same blocks with `plannotator annotate`, and the first interview after the release is the proof.
- How many words a person reads before he stops: the budgets are unmeasured estimates, as the criterion says.
