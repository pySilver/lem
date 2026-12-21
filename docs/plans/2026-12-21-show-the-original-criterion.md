# Show the original criterion of a rewrite in an autonomous plan

careful: yes, because "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads": the task changes how a lead logs the rewrite of a criterion it took for him, and a wrong text leaves the sentence he never saw out of the pull request again.

## Acceptance criteria

Size: full, because the change corrects two instructions that two kinds of task read, one with the owner's wait and one without it.

1. In a task that runs without the owner, when a persona rewrites a criterion of the plan and keeps its rule, the plan takes the rewrite with no step that refuses, and a decision records it: criterion 2 "The update result names `codex resume`." becomes "If an open Codex conversation shows Hook failed, the update result names `codex resume`."
   - no test: a stage file's text, whose test is a real task; the builder's report shows the logged decision and the plan's changed criterion

2. In a task that runs without the owner, the pull request lists each criterion a persona flagged once, under "Decided without a person", with its number, its old sentence, its new sentence, who decided it and the rule that allowed it: `- criterion 2, which read "The update result names codex resume.", now reads: "If an open Codex conversation shows Hook failed, the update result names codex resume.", by the lead. docs/rulings/rulings.md, The interview, the criteria and the personas: When the personas flag a criterion and give a rewrite that keeps its rule, the rewrite is taken.`
   - no test: a stage file's text, whose test is a real task; the builder runs a decision logged as the text says through the code that writes the pull request's decisions and quotes the line in its report

3. In a task that runs without the owner, a flagged criterion with no rewrite that keeps its rule still goes to the second opinions of the ladder (the dialectic, then the experts when the dialectic finds a break), and the pull request gives its number and its original sentence and says plainly whether it was kept as written or changed, and by which level: `- criterion 4, which read "The advice names codex resume --last.": "kept as written", by the dialectic.`
   - no test: a stage file's text, whose test is a real task; the builder's report quotes the changed paragraph beside the ladder's paths

4. Before the owner approves the criteria for the first time, the agent still takes a persona's rewrite that keeps a criterion's rule with `lem criteria rewrite`, and the owner's criteria page marks that criterion as changed and shows its original sentence under the new one.
   - no test: loud: the page of a disposable task's criteria shows the mark, and the builder's report gives its screenshot or the lines that draw it

5. The backlog no longer holds the item of the refused `lem criteria rewrite` (`docs/backlog/lem-criteria-rewrite-refuses-a-lead-s-plan-that-has-no-criteria-md.md`), which this change fixes, nor the item of the refusals in a worker's seat (`docs/backlog/in-a-worker-s-seat-lem-fence-lem-rules-and-lem-path-rulings-refuse-with-workspaces-write.md`), which main fixed in commit a84ea6d7d, and the pull request says so in one line for each.
   - no test: loud: `git ls-files docs/backlog` lists neither file

## How it works

A flagged criterion takes one of these paths:

```mermaid
flowchart TD
  A["A persona flags criterion N"] --> B{"Do the criteria wait for the owner's first yes?"}
  B -->|"yes"| C{"Does a persona's rewrite keep the rule?"}
  C -->|"yes"| D["lem criteria rewrite, and his page marks it as changed"]
  C -->|"no"| E["A card on his page, and he decides"]
  B -->|"no, an autonomous plan"| F{"Does a persona's rewrite keep the rule?"}
  F -->|"yes"| G["The lead takes it in the plan, by the ruling"]
  F -->|"no"| H["The dialectic, then the experts on a break"]
  G --> I["One decision for criterion N: its number, the old sentence, the new sentence"]
  H --> I
  I --> J["The personas read the changed text, then the freeze with --alone"]
```

## Tasks

1. **Correct the two instructions, prove the line, and clear the two items** (criteria 1 to 5).
   Tests after: no criterion takes a test, so the tester has nothing to write. Files:
   `skills/lem/stages/plan-criteria.md`, `skills/lem-panel/SKILL.md`, and the two backlog files,
   which the task removes with `git rm`.
   - In `plan-criteria.md`, the paragraph of an autonomous task: a persona's rewrite that keeps the
     rule of a flagged criterion is taken in the plan by the lead, under the ruling, with no ladder and no `lem
     criteria rewrite`, which reads only the `criteria.md` that waits for his yes. The lead writes
     the new sentence wherever the paragraph before it put the criteria: the plan's section, and,
     for criteria in groups, `criteria.md` in the task directory too, so that "The split" of
     `stages/feature.md`, which `stages/plan.md`, step 1, runs with that file after the freeze,
     reads the sentence the freeze approved (`model/task/part_criteria.py`, `unlike`, refuses
     `split-differs` otherwise; question 4 of the plan talk). Each other
     flagged criterion climbs from the dialectic as the paragraph says today. Each flagged criterion
     gets one decision, and one only: the paragraph's sentence on the read of the changed text
     says that a criterion this read flags again keeps the decision it has, whether the lead took a
     rewrite or a level of the ladder settled it, and that a criterion it flags for the first time
     takes the same two paths, a rewrite that keeps its rule first (question 3 of the plan talk).
     The `--why` of the lead's take gives the rule in its own words, "When the personas flag a
     criterion and give a rewrite that keeps its rule, the rewrite is taken.", after the path and
     the heading of the project's rulings file (`places.rulings` of `lem settings show`) when that
     file holds the rule, and after `stages/interview.md, step 6` when it does not: the stage names
     no project's file (question 5 of the plan talk). In this repository the first form gives the
     line of criterion 2 word for word. A changed one: `--what 'criterion N, which read "ORIGINAL SENTENCE", now
     reads'` and `--chose` the new sentence, which the pull request prints as `- criterion N,
     which read "ORIGINAL", now reads: "NEW", by ...`. A kept one: `--what 'criterion N, which read
     "ORIGINAL SENTENCE"'` and `--chose "kept as written"`. The two `--option` lines stay as today.
     The sentences go in whole, word for word. Lem's command hook refused a `lem decisions log`
     whose double-quoted text held an escaped backtick ("a quote that does not close"), seen in
     this task's own read on 2026-12-21. Find a form of the command line that keeps the code
     marks and that the hook passes (a single-quoted argument, for one), and write that form into
     the instruction; only when no form passes, the instruction says to leave the marks out, and
     the report says what was tried.
     On the experts' path, whose log takes its `what` from the experts' question and its `chose`
     from the option they picked, the question opens with `criterion N, which read "ORIGINAL
     SENTENCE"` and its options are `kept as written` and the new sentence; the builder checks
     that form against `lem experts brief --help` and the experts' log, and says in its report
     what it found. Then the read of the changed text and the freeze with `--alone`, as today. The
     sentence of the doubt path ("Leave a flagged criterion as you wrote it, but for a persona's
     rewrite ... step 6 of `stages/interview.md`") stays the path of a wait for his yes.
   - In `lem-panel`'s "Reading acceptance criteria", the sentence that names `lem criteria rewrite`:
     it holds while the criteria wait for the user's first approval; a caller with no such wait
     takes the rewrite as its own stage says.
   - The proof of criterion 1: in the throwaway repository below, a plan whose criterion 2 reads
     "If an open Codex conversation shows Hook failed, the update result names `codex resume`." in
     its outcome and "The update result names `codex resume`." as the criterion, so that the
     outcome makes the condition part of the rule and the persona's rewrite says it in the
     criterion: a rewrite that keeps the rule. The lead's take, as the new text says, edits the
     plan's criterion with no `lem criteria rewrite` and logs the decision; the report quotes the
     plan's changed criterion and the decision. A rewrite whose condition drops a case the
     sentence held (the reviewer's reading of the bare pair) is no such take: it climbs from the
     dialectic, which the proof of criterion 3 shows (question 2 of the plan talk).
   - The proof of criterion 2: in a disposable `.lem` state (a throwaway repository with a task
     open, never this checkout's state), log a decision as the new text says, and print its line
     with `lem.app.landing.pr_decisions.taken_lines`, the code that writes "Decided without a
     person" of the pull request. Quote the line in the report.
   - The proof of criterion 4, whose code this task does not change: the diff shows that the wait
     path's sentences (the doubt paragraph of `plan-criteria.md`, step 6 of `stages/interview.md`
     and the `lem-panel` sentence while the criteria wait for the first approval) still name `lem
     criteria rewrite` and its mark. Then the lines that draw the mark, in memory and with no
     `.lem` state: a `Task` whose criteria hold the `Rewrite` record that
     `model/criteria/rewrite_taken.py`, `taken`, writes, given to
     `model/asks/rewrite_marks.py`, `marks_of`, with the rewritten criteria; quote the mark it
     returns, `changed` with `Original: OLD SENTENCE` under it. A real `lem criteria rewrite` needs
     the hold of the wait and a finished read of the text (`rewrite_taken.unread`), which only an
     interview's path makes, so the proof does not run the command (question 7 of the plan talk).
   - Remove the two backlog files. `in-a-worker-s-seat-...-workspaces-write.md` is fixed on main
     by a84ea6d7d, which the ask's author checked; confirm that the commit is an ancestor of the
     branch. The commit that removes each file says in its message why it goes (this change, or
     a84ea6d7d). A commit message reaches no pull request's text (`app/landing/pr_text.py` takes
     the record's decisions and the notes), so after the builder's report the lead logs one
     decision for each removed item, which the pull request prints under "Decided without a
     person": `lem decisions log SLUG --what "the backlog item PATH" --chose "removed" --why
     "WHY" --by lead`, the why "this change fixes it" for the first and "main fixed it in
     a84ea6d7d" for the second (question 6 of the plan talk).

## Decisions

- The pull request's line of a decision prints its `what` and its `chose` and no `--option`
  (`src/lem/app/landing/pr_decisions.py:93`, `line_of`), so the original sentence goes into
  `what` and the new one into `chose`, with "now reads" at the end of `what` so that nobody
  guesses which sentence is the new one (the developer persona's flag of criterion 2), and
  "kept as written" in `chose` when the sentence stays (both personas' flag of criterion 3). It rests on that line of code; a change of `line_of` that
  prints the options later would make the `what` form longer than needed, and nothing worse.
- One decision for each flagged criterion, not one for "criteria 1 to 5" as resume-codex-after-update
  logged it: the ask asks for the decision of each flagged criterion, and one line for each keeps
  each pair of sentences readable.
- The lead takes a rewrite that keeps the rule with `--by lead`, its `--why` the ruling "When the
  personas flag a criterion and give a rewrite that keeps its rule, the rewrite is taken."
  (in this repository `docs/rulings/rulings.md`, The interview, the criteria and the personas; the
  stage names the project's rulings file only through `places.rulings`, else
  `stages/interview.md, step 6`, as task 1 says). The ruling answers it,
  so no level of the ladder runs, and the gate's judge, one more agent for each criterion, is not
  started: the ask allows no new step. The lead of resume-codex-after-update logged the same take
  `--by gate`.
- `skills/lem/stages/ladder.md`, "A flagged criterion without him", keeps its `--what "criterion
  N"`: the ask keeps the change in the two files, and `plan-criteria.md` names the full form for a
  lead. A night's shape, which also reads that paragraph, is out of this task.

## What it will not verify

- A real autonomous task with a flagged rewrite: the first one after the merge shows it.
- The night's shape path of `ladder.md`, which this task leaves as it is.
