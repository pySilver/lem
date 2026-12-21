# Keep the original sentence of a flagged criterion in an autonomous shape

careful: yes, because the change sets how a decision taken for the owner, a flagged criterion settled without him, reaches the pull request he reads ("A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads"), and a criterion that changed must not pass for one he approved ("A pull request says green when it should not").

## Acceptance criteria

Size: full, because the change sets how a decision taken for the owner, the settlement of a criterion a persona flagged, reaches the pull request he reads.

1. When a task runs without you and a reviewer rewrites a criterion without changing what it requires, the pull request shows one line for it with its number, its old sentence, its new sentence and who accepted the change, and then the rule that let that change go in without you.
2. When a reviewer finds a criterion unclear but offers no rewrite that keeps what it requires, Lem's own review steps decide whether to change it, and the pull request shows its number, its old sentence, then either the new sentence or "kept as written", and which step decided.
   1. Criterion 4 reads "The advice names codex resume --last."
   2. A persona finds it confusing and gives no rewrite that keeps its rule.
   3. The dialectic finds no break, and the criterion stays as written.
   4. The pull request shows `- criterion 4, which read "The advice names codex resume --last.": "kept as written: the criterion keeps its original sentence", by the dialectic.`
3. When the experts settle a flagged criterion, its line in the pull request gives its number, its old sentence, the experts' chosen option word for word and, if they changed it, the whole new sentence, and the question and brief they were given name that number and hold both sentences.
4. When no check settles a flagged criterion, it stays as written, and its line gives the number, the old sentence, "kept as written" and the fact that nothing settled it.
5. A decision that the dialectic, the experts or no level settled still carries its story, and the log refuses it without one, as on the base.
6. Each flagged criterion gets one decision only, so when a later review flags a criterion that already has a decision, even one that left it unsettled, no new decision is recorded and the sentence stays as that decision left it.
7. A check that a later review finds unclear for the first time is settled the same way, and each time a wording changes, the review runs again until the last review covers the final text.
   1. The first read flags criterion 2, and its rewrite is taken.
   2. The second read, on the changed text, flags criterion 5 for the first time, and the dialectic changes its sentence.
   3. A third read runs on that text and flags no criterion that no decision settled.
   4. The criteria are approved with the text of the third read.
8. No quoted sentence in these lines is followed by a second period: a new sentence that ends with a period shows as `"... names codex resume."` and never as `"... names codex resume.".`
9. When a task waits for your approval of its criteria, a rewritten criterion still shows on your criteria page as changed, with its original sentence under it, and when a task runs without you and no reviewer finds a problem with any criterion, its pull request lists no decision about a criterion.
10. The backlog item that reported a missing original sentence for an unclear criterion in a task that runs without the owner is removed, because this change fixes it.

## How it works

One instruction, "A flagged criterion without him" of `skills/lem/stages/ladder.md`, settles each flagged criterion of a task without the owner, in its shape (step 4 of "Without him" in `skills/lem/stages/interview.md`, and step 1 of `skills/lem/stages/fast.md`) and in a lead's plan (`skills/lem/stages/plan-criteria.md`). Each caller names only its own file of criteria and its freeze. The reads end: a read runs again only after a sentence changed, a sentence changes only at a criterion's one decision, and so a set of N criteria takes N + 1 reads at most (this plan took 3 for 10).

```mermaid
flowchart TD
  A["A read flags criterion N"] --> B{"Has a decision on criterion N already?"}
  B -->|"yes, settled or unsettled"| C["No new decision; its sentence stays as that decision left it"]
  B -->|"no"| D{"A persona's rewrite keeps its rule?"}
  D -->|"yes"| E["The rewrite is taken, by the ruling: one decision, old and new sentence"]
  D -->|"no"| F["The dialectic, then the experts on a confirmed break"]
  F --> G["One decision: old sentence, then the new sentence or kept as written, and who decided"]
  F -->|"no level settles it"| H["Kept as written; one decision that says nothing settled it"]
  E --> I{"Did a sentence change?"}
  G --> I
  H --> J["Freeze the criteria the newest read covers"]
  C --> J
  I -->|"yes"| K["The read runs again on the changed text"]
  K --> A
  I -->|"no"| J
```

## Rules and their places

- **Each criterion a persona flagged in a task without the owner gets one decision, and one only, which gives its number and its original sentence whole, then its new sentence or the statement that it stayed; a repeat flag keeps that decision, and a changed sentence takes a new read until the newest read covers the text that is frozen.**
  Search: `grep -rn -i "flagged criterion\|criterion N\|kept as written\|flagged again\|Without him"` over `skills/`, `agents/`, `src/lem/` and `tests/`, and the callers one layer up (the steps that name "A flagged criterion without him"). No code in `src/lem` reads the form of a decision's `--what` (`grep -rn "which read\|\"criterion " src/lem`).
  - `skills/lem/stages/ladder.md`, "A flagged criterion without him": the one instruction (task 1).
  - `skills/lem/stages/ladder.md`, the first paragraph, which names "a task of the night" only (task 1).
  - `skills/lem/stages/plan-criteria.md`, the autonomous paragraph: keeps the plan's files, `--repo WORKTREE`, the `--by lead` take's place and its freeze, and points to the instruction (task 1).
  - `skills/lem/stages/interview.md`, "Without him", step 4: points to the instruction, with `criteria.md` as its file (task 1).
  - `skills/lem/stages/fast.md`, step 1, "Any other autonomous task": points to the instruction and loses the "criterion N, flagged again" decision (decision 11; task 1).
  - `skills/lem-panel/SKILL.md`, "Reading acceptance criteria", last sentence: "a caller with no such wait takes it as its own stage says" stays true (no change).

## Tasks

1. **The shared instruction and its callers, verified.** Serves criteria 1 to 10. Files: `skills/lem/stages/ladder.md`, `skills/lem/stages/plan-criteria.md`, `skills/lem/stages/interview.md`, `skills/lem/stages/fast.md`, and the removal of `docs/backlog/the-shape-s-flagged-criterion-without-him-logs-no-original-sentence.md`.
   - Move the rule of the autonomous paragraph of `plan-criteria.md` (on main since 348146d8c) into "A flagged criterion without him" of `ladder.md`, written for any FILE of criteria: the take of a rewrite that keeps the rule (`--by lead`, the ruling's cite), the one decision with its `--what` forms and its two options in the wording of decision 10, the dialectic's log with the same `--what` and options, the experts' question, context and options with their exact `--chose`, the unsettled pick, a repeat flag (decision 3), and the read again until the newest read covers the frozen text. Keep the experts' one-line options, the full sentences in `--context`, and the story of "The end".
   - Write the experts' `--why` for a change so that no quoted sentence is followed by a second period (criterion 8): the current form `'Criterion N now reads "NEW". REASON'` prints `"... resume.". REASON` when NEW ends with a period.
   - Make the three callers name the instruction in one line each, with only what is theirs: the plan names the plan's section and, for criteria in groups, `criteria.md`; the shape names `criteria.md`; the fast track names its one criterion and loses its own "flagged again" log.
   - Verify through the normal CLI, on a disposable task in a throwaway repository (`lem init`, `lem task open --auto`, never this repository's state): log one decision for each of a rewrite taken, a dialectic pick that changes a sentence, a dialectic pick that keeps it, an experts' pick (brief, `record` of two hand-written answers, log with `--experts`), and an unsettled pick; then print the pull request's text of "Decided without a person" the way the landing builds it (`pr_decisions.taken_lines`, or the command that prints the proposal's body) and copy those lines into the report. Each line must show the number, the original sentence, the new sentence or the plain kept statement, the experts' exact option, and no `".` followed by `.`. Check that a missing story for the dialectic, the experts and the unsettled pick is still refused. Check with `git diff` that the paths with the owner (`lem criteria rewrite` while the first yes waits, step 6 of `interview.md`) and a task with no flag read as on the base. Remove each probe and the throwaway repository before the reply.
   - Tests after: no test. Each criterion changes a stage file's text, which no test runs; its proof is the disposable run above.

## Decisions

- Decisions 4 to 9, 13 and 14: the personas' rewrites of criteria 1, 2, 4, 6, 7 and 9 (read 1) and of criteria 3 and 10 (read 2) were taken by the ruling, each with one decision that gives its old sentence; criterion 5 climbed to the experts after the dialectic confirmed two breaks of the persona's sentence, and both experts, of two families, kept it as written (decision 12).
- Decision 10: one wording of the two options for the plan and the shape. It assumes that the board finds a pick among a decision's own options (`says.py`), which the change of show-the-original-criterion relied on.
- Decision 11: the fast track logs no second decision for a criterion flagged again. It assumes that the read's flags stay in the read's own record, as `lem criteria read ... done --flagged-on` writes them.
- The shape logs its decisions `--by lead`, as the plan does, since `--unsettled` takes only `--by lead` (`lem decisions log --help`).

## What it will not verify

- A real autonomous task with an interview whose personas flag a criterion: the disposable run logs the decisions by hand, so the session's reading of the new text is proved only by the next such task.
