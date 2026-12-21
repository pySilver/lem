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
   - no test: loud: the page of a disposable task's criteria shows the mark, and the builder's report gives its screenshot or the lines that draw it. No picture: the change touches no code of the criteria page (no file under `src/` or `skills/lem/assets/`), so a picture before and one after show the same page; the builder's run of the wait path printed the mark through `model/asks/criteria_pairs.py`, `marks_of` (`changed`, with ``Original: The update result names `codex resume`.`` under it)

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
     "ORIGINAL SENTENCE"'` and `--chose 'kept as written: the plan keeps the original sentence'`.
     The two `--option` lines are that kept option, which names its visible result (the agreed
     rule of the conflict with PR 487), and the persona's sentence, so that the board's story of
     the decision finds the pick among them (should 2 of review 1); for a criterion that climbs the
     ladder, that sentence is the persona's rewrite, or, when the persona gave none, one the lead
     writes of the criterion as the persona expected it (should 1 of review 2, the owner's repair
     at the merge).
     The sentences go in whole, word for word. Lem's command hook refused a `lem decisions log`
     whose double-quoted text held an escaped backtick ("a quote that does not close"), seen in
     this task's own read on 2026-12-21. Find a form of the command line that keeps the code
     marks and that the hook passes (a single-quoted argument, for one), and write that form into
     the instruction; only when no form passes, the instruction says to leave the marks out, and
     the report says what was tried.
     On the experts' path, whose log takes its `what` from the experts' question and its `chose`
     from the option they picked, the question opens with `criterion N, which read "ORIGINAL
     SENTENCE"`, its `--context` holds the original and the new sentence whole, and its options
     are one short line each with its visible result, `kept as written: the plan keeps the
     original sentence` and `changed: the plan reads the new sentence instead`. The log takes the
     option they picked as `--chose`, word for word, and the new sentence in `--why`, so that a
     change the experts pick prints as `- criterion N, which read "ORIGINAL": "changed: the plan
     reads the new sentence instead", by the experts ... Criterion N now reads "NEW". ...` (the
     agreed rule of the conflict with PR 487, which replaces `changed to: NEW` of the owner's
     repair at the merge: the experts' log refuses a `--chose` that is not their option word for
     word); the builder checks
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
     criteria rewrite` and its mark. Then, in the throwaway repository, the task reaches the wait
     as "A doubt" of `plan-criteria.md` makes it: the criteria in `criteria.md`, a finished read
     of that text by the personas, and the hold of the wait for his yes. Then `lem criteria rewrite
     SLUG --number N --was TEXT --now TEXT --by PERSONA`, which `app/criteria/rewrite.py`,
     `making`, takes, and the page's marks, through `model/asks/criteria_pairs.py`, `marks_of`, or
     the page itself; quote the mark, `changed` with `Original: OLD SENTENCE` under it. A task
     with the `Rewrite` record alone shows no mark: `model/criteria/rewrites.py`, `binding`, needs
     a read that ended before the rewrite (question 7 of the plan talk; decision 10, the gate).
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
  "kept as written", with its visible result, in `chose` when the sentence stays (both personas'
  flag of criterion 3). It rests on that line of code; a change of `line_of` that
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

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.3 Astra at high, as its pane's status line showed them (seat
  `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`). The seat opened twice in the same
  pane: the first Codex ended after its brief, before it read the plan, with no error of a known
  kind on its screen, and the same seat opened again; the second one argued the whole talk.
- The defender: Claude Code, Opus 5.5 at high, as its pane's status line showed them.
- Different families.

The list, numbered as the reviewer gave it (no question 1: both paragraphs of the say-back
agreed with the criteria and the code):

2. The example of criteria 1 and 2 narrows its rule, so it may be no rewrite that keeps the rule:
   which case shows the lead's direct take? Settled: refuted first (the plan rests on the lead's
   judgment of each flag, not on the example), held for the evidence of criterion 1, then
   repaired: the proof of criterion 1 gets a throwaway plan whose outcome holds the condition
   (c8dc28b2e). Settled by the two, not checked by the review.
3. A criterion that the read of the changed text flags again would get a second decision, and one
   flagged for the first time had no path. Settled: the re-read sentence keeps the decision a
   criterion has and sends a new flag down the same two paths (660b45d53). Settled by the two, not
   checked by the review.
4. Criteria in groups keep the old sentence in `criteria.md`, which the split reads after the
   freeze (`part_criteria.unlike`, `split-differs`). Settled: the lead writes the new sentence into
   `criteria.md` too for criteria in groups (660b45d53). Settled by the two, not checked by the
   review.
5. The lead's `--why` cited Lem's own rulings file, which another project does not have. Settled:
   the project's rulings file through `places.rulings` when it holds the rule, else
   `stages/interview.md, step 6`, with the path from the repository's root, which the proof of
   criterion 2 pins word for word (660b45d53; the absolute path held once, refuted by that
   proof). Settled by the two, not checked by the review.
6. Criterion 5's line for each removed item cannot come from a commit message. Settled: the lead
   logs one decision for each removed item, which the pull request prints under "Decided without a
   person" (660b45d53). Settled by the two, not checked by the review.
7. The proof of criterion 4 could not reach the mark: a disposable task with only a `criteria.md`
   refuses the rewrite (`rewrite_taken.unread`). Repaired once (660b45d53: the unchanged wait path
   and `marks_of` in memory on a task with the `Rewrite` record alone); it held, since
   `rewrites.binding` needs a finished read before the rewrite and gives no mark otherwise, and the
   defender had no refutation. It held a second time and closed as a design choice: the plan's
   in-memory case against the reviewer's case (the hold and the finished read of "A doubt" of
   `plan-criteria.md`, then `lem criteria rewrite`, through `app/criteria/rewrite.py`, `making`,
   then `model/asks/criteria_pairs.py`, `marks_of`). After the talk the gate settled it as
   checkable (`rewrites.binding`) and took the reviewer's case, decision 10, which task 1 now holds.

Mechanisms the repairs added, each with the decision it sits on and the reviewer's word:

- the decision of each removed backlog item (question 6), on criterion 5: at the cause;
- the sentence in `criteria.md` for criteria in groups (question 4), on the approval of the plan
  with a separate file for the split (`stages/plan.md`, step 1; `stages/feature.md`, "The split";
  `part_criteria.approval_of`): a layer over that cited decision, which stays.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, all in task 1: the `plan-criteria.md` bullet (questions 3, 4 and 5), the
Decisions bullet of the `--why` (question 5), the proof of criterion 1 (question 2), the proof of
criterion 4 (question 7, then decision 10), and the removal of the two items with a decision for each (question 6).
