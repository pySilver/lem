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

One instruction, "A flagged criterion without him" of `skills/lem/stages/ladder.md`, settles each flagged criterion of a task without the owner, in its shape (step 4 of "Without him" in `skills/lem/stages/interview.md`, and step 1 of `skills/lem/stages/fast.md`) and in a lead's plan (`skills/lem/stages/plan-criteria.md`). Each caller names only its own file of criteria and its freeze. A read is settled whole before the next one: each criterion it flags gets its decision first, and only then does the read run again, when one of those decisions changed a sentence. A flag is a repeat when the task's record already holds a decision on that criterion's sentence (its original sentence in `--what`, or the new sentence the decision took), not on its number, since a fast-track task that grows to the standard track numbers its criteria again. The reads end: a read runs again only after a sentence changed, a sentence changes only at a criterion's one decision, and so a set of N criteria takes N + 1 answered reads at most (this plan took 3 for 10). A read that nobody answered runs once more, as the callers say, and two in a row end the reads with the criteria not read; those reads are not in the count.

```mermaid
flowchart TD
  A["A read ends"] --> B{"Does it flag a criterion whose sentence has no decision yet?"}
  B -->|"no: no flag, or each flag a repeat"| J["Freeze the criteria the newest read covers"]
  B -->|"yes, for each such criterion"| D{"A persona's rewrite keeps its rule?"}
  D -->|"yes"| E["The rewrite is taken, by the ruling: one decision, old and new sentence"]
  D -->|"no"| F["The dialectic on the option most personas took, then the experts on a confirmed break"]
  F --> G["One decision: old sentence, then the new sentence or kept as written, and who decided"]
  F -->|"no level settles it"| H["Kept as written; one decision that says nothing settled it"]
  E --> I{"Each new flag of this read has its decision. Did one change a sentence?"}
  G --> I
  H --> I
  I -->|"yes"| K["The read runs again on the changed text"]
  K --> A
  I -->|"no"| J
```

## Rules and their places

- **Each criterion a persona flagged in a task without the owner gets one decision, and one only, which gives its number and its original sentence whole, then its new sentence or the statement that it stayed; a flag on a sentence that already has a decision keeps that decision, each new flag of a read is settled before the read runs again, and a changed sentence takes a new read until the newest read covers the text that is frozen.**
  Search: `grep -rn -i "flagged criterion\|criterion N\|kept as written\|flagged again\|Without him\|read the whole set\|most votes\|the split"` over `skills/`, `agents/`, `src/lem/` and `tests/`, and the callers one layer up (the steps that name "A flagged criterion without him", and the steps that send a task to them: step 3 of `fast.md`). No code in `src/lem` reads a `--what` that starts with "criterion" (`grep -rn "which read\|\"criterion \|'criterion " src/lem`): the readers of a decision's `what` match only their own fixed words (`CAREFUL` and `REVIEW` of `src/lem/model/decisions/marks.py`, "the split" of `src/lem/model/task/split_word.py:on_split`), which this change does not write.
  - `skills/lem/stages/ladder.md`, "A flagged criterion without him": the one instruction (task 1).
  - `skills/lem/stages/ladder.md`, the first paragraph, which names "a task of the night" only (task 1).
  - `skills/lem/stages/plan-criteria.md`, the autonomous paragraph: keeps the plan's files, `--repo WORKTREE`, the `--by lead` take's place and its freeze, and points to the instruction (task 1).
  - `skills/lem/stages/interview.md`, "Without him", step 4: points to the instruction, with `criteria.md` as its file and `--by lem` as its take (task 1).
  - `skills/lem/stages/fast.md`, step 1, "Any other autonomous task": points to the instruction, with `--by lem` as its take, and loses the "criterion N, flagged again" decision (decision 11; task 1).
  - `skills/lem/stages/fast.md`, step 3, a fast-track task that grows to the standard track: its criteria are numbered again, so the instruction finds a repeat by the sentence, not by the number (no change of `fast.md` step 3; task 1 writes it into the instruction).
  - `skills/lem/stages/feature.md`, "The criteria in groups", "The personas read the whole set once": each read, a read again after a changed criterion too, reads the whole set, never one group (task 1).
  - `skills/lem/stages/feature.md`, "The split", and `skills/lem/prompts/session.md`, its autonomous decisions: `--by lead` as a lead and `--by lem` otherwise, which the instruction follows (no change).
  - `skills/lem-dialectic/SKILL.md`, "In the ladder", and `skills/lem-panel/references/messages.md`, "Criteria read": the dialectic tests the option with the most votes, and a persona answers each criterion that names it with no vote on options; the instruction says how the read's answers count as votes, one vote for the option each persona wants, as `skills/lem-panel/SKILL.md`, "In the ladder", counts (decision 16; no change of either file).
  - `skills/lem-panel/SKILL.md`, "Reading acceptance criteria", last sentence: "a caller with no such wait takes it as its own stage says" stays true (no change).

## Tasks

1. **The shared instruction and its callers, verified.** Serves criteria 1 to 10. Files: `skills/lem/stages/ladder.md`, `skills/lem/stages/plan-criteria.md`, `skills/lem/stages/interview.md`, `skills/lem/stages/fast.md`, `skills/lem/stages/feature.md`, and the removal of `docs/backlog/the-shape-s-flagged-criterion-without-him-logs-no-original-sentence.md`.
   - Move the rule of the autonomous paragraph of `plan-criteria.md` (on main since 348146d8c) into "A flagged criterion without him" of `ladder.md`, written for any FILE of criteria and any taker: the take of a rewrite that keeps the rule (the ruling's cite, `--by lead` in a lead's plan and `--by lem` in the shape and the fast track, as "The split" of `feature.md` gives the two roles), the one decision with its `--what` forms and its options in the wording of decision 10, the dialectic's log with the same `--what` and options, the experts' question, context and options with their exact `--chose`, the unsettled pick (`--by lead --unsettled` for every taker, the one role the log takes for it, `src/lem/model/decisions/log.py`, line 80, as on the base), a repeat flag (decision 3), and the read again until the newest read covers the frozen text. Keep the experts' one-line options, the full sentences in `--context`, and the story of "The end".
   - Write in the instruction which option the dialectic tests, since a persona of the read answers a criterion and casts no vote on options (`skills/lem-panel/references/messages.md`, "Criteria read"): the option with the most votes, where the options are "kept as written" and each distinct sentence a flagging persona wants (its own rewrite, or, when it gave none, one sentence the session writes of what that persona expected), and each persona's one vote goes to the option it wants: a persona that answered criterion N with no flag votes for "kept as written", and one that flagged it for its own sentence, never for another persona's; on a tie, the session's own pick of level 1 (decision 16, by the gate, from `skills/lem-panel/SKILL.md`, "In the ladder"). Criterion 2's case is a read where one persona of three flagged the criterion, so the dialectic tests "kept as written", finds no break, and the criterion stays.
   - Write in the instruction what makes a flag a repeat: a decision of the task's record names that criterion's sentence, as the original in its `--what` or as the new sentence it took (`--chose`, or `--why` for the experts), whatever number the criterion has now. Write that each new flag of a read gets its decision before the read runs again, and that a read with no new flag ends the reads (the chart of "How it works").
   - Write the instruction so that no quoted sentence in a field that the pull request's line prints is followed by a period the line adds (criterion 8): `pr_decisions.after` puts `. ` after the chosen option's line part and `.` after the last `--level` answer, so the experts' `--why` and every `--level` answer, the dialectic's `personas=...` among them, end with words, never with a quote. The current experts' form `'Criterion N now reads "NEW". REASON'` prints `"... resume.". REASON` when NEW ends with a period, and a level `personas=Use "... resume."` prints `"... resume.".` at the line's end.
   - Make the three callers name the instruction in one line each, with only what is theirs: the plan names the plan's section and, for criteria in groups, `criteria.md`; the shape names `criteria.md`; the fast track names its one criterion and loses its own "flagged again" log. In `feature.md`, "The criteria in groups", say that each read, a read again after a changed criterion too, reads the whole set.
   - Verify through the normal CLI, on a disposable task in a throwaway repository (`lem init`, `lem task open --auto`, never this repository's state): log one decision for each of a rewrite taken in the shape (`--by lem`) and in a plan (`--by lead`), a dialectic pick that changes a sentence (with its `--level personas=...` as the instruction writes it), a dialectic pick that keeps it, an experts' pick (brief, `record` of two hand-written answers, log with `--experts`), and an unsettled pick; then print the pull request's text of "Decided without a person" the way the landing builds it (`pr_decisions.taken_lines`, or the command that prints the proposal's body) and copy those lines into the report. Each line must show the number, the original sentence, the new sentence or the plain kept statement, who took it ("by Lem" in the shape, "by the lead" in a plan), the experts' exact option, and nowhere the three characters `.".` (a period, a quote, a period). Open the experts' brief file in the question's folder and check that its question names criterion N and that the brief, question and context together, holds both sentences whole (criterion 3), since the pull request's line alone does not show what the experts read. Check that a missing story for the dialectic, the experts and the unsettled pick is still refused. Check with `git diff` that the paths with the owner (`lem criteria rewrite` while the first yes waits, step 6 of `interview.md`) and a task with no flag read as on the base. Remove each probe and the throwaway repository before the reply.
   - Tests after: no test. Each criterion changes a stage file's text, which no test runs; its proof is the disposable run above.

## Decisions

- Decisions 4 to 9, 13 and 14: the personas' rewrites of criteria 1, 2, 4, 6, 7 and 9 (read 1) and of criteria 3 and 10 (read 2) were taken by the ruling, each with one decision that gives its old sentence; criterion 5 climbed to the experts after the dialectic confirmed two breaks of the persona's sentence, and both experts, of two families, kept it as written (decision 12).
- Decision 10: one wording of the options for the plan and the shape: `kept as written: the plan keeps the original sentence` and one option for each distinct sentence a flagging persona wants (decision 16; one such option in the common case of one flag). It assumes that the board finds a pick among a decision's own options (`says.py`), which the change of show-the-original-criterion relied on.
- Decision 11: the fast track logs no second decision for a criterion flagged again. It assumes that the read's flags stay in the read's own record, as `lem criteria read ... done --flagged-on` writes them.
- The take of a rewrite is `--by lead` in a lead's plan and `--by lem` in the shape and the fast track, which have no lead (`skills/lem/SKILL.md`, "A task's lead"; the same two roles as "The split" of `skills/lem/stages/feature.md`), so that the pull request says "by Lem" there. The unsettled pick stays `--by lead --unsettled` for every taker: the log takes `--unsettled` only with `--by lead` (`src/lem/model/decisions/log.py`, line 80), and `ladder.md` writes it so on the base; its line says "the lead's pick, which no level of the ladder settled", as on the base.

## What it will not verify

- A real autonomous task with an interview whose personas flag a criterion: the disposable run logs the decisions by hand, so the session's reading of the new text is proved only by the next such task.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.3 Astra at high effort, as its pane's status line showed (seat `codex/gpt-6.3-astra:high`, from `.lem/settings.local.toml`). Another family than the defender's.
- The defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed.

Four turns. The reviewer's say-back agreed with the criteria and the worktree's code, so there is no question 1. The list, as the reviewer gave it:

2. **How the chart ends a read with several flags.** Settled: each new flag of a read gets its decision before the read runs again, and a read with no new flag goes to the freeze ("How it works", its chart), at the cause. Settled by the two, not checked by the review.
3. **Who accepts a rewrite on the fast track, which has no lead.** Settled: the take is `--by lem` in the shape and the fast track and `--by lead` in a plan, as "The split" of `skills/lem/stages/feature.md` gives the two roles; `--unsettled` stays `--by lead` (`src/lem/model/decisions/log.py`, line 80). It changed the plan's decision on the role, at the cause. Settled by the two, not checked by the review.
4. **Which option the dialectic tests when the personas cast no vote on options.** A design choice. The repair (326bf10ac) counts each persona that answered the criterion with no flag for "kept as written" and each that flagged it for the persona's sentence, over the cite of `skills/lem/stages/ladder.md`, level 3, and `skills/lem-dialectic/SKILL.md`, "In the ladder" ("the option the personas voted for most"). The reviewer held it as a layer over that rule: two personas can flag one criterion for different rewrites (`criteria-read.md` of this task, read 1, criterion 5), so a flag is no vote for one sentence, and "no break" can take as a majority a sentence that one flagging persona rejects; `skills/lem-panel/SKILL.md`, "In the ladder", counts the option each persona wants. The defender had no refutation. `stages/plan.md`, step 5, takes it up the ladder.
5. **What makes a flag a repeat when a fast-track task grows and its criteria are numbered again.** A design choice. The repair (326bf10ac) changed the plan's identity of a criterion from its number to its sentence, at the cause of the renumbering of `skills/lem/stages/fast.md`, step 3. The reviewer held it on the repair's own text: `src/lem/model/criteria/read.py:sheet_of` accepts two criteria of one sentence under two group headings (`skills/lem/stages/feature.md`, "The criteria in groups"), and a match by sentence then skips the second one's fresh flag. The defender had no refutation. `stages/plan.md`, step 5, takes it up the ladder: identity by sentence with that flaw, against identity by number (f82893742) with the renumbering flaw.
6. **How the rule reaches a feature, whose personas "read the whole set once".** Settled: `feature.md`, "The criteria in groups", joins task 1 and says that each read, a read again too, reads the whole set. Settled by the two, not checked by the review.
7. **Criterion 8 at the last level of a line.** Settled: no `--why` and no `--level` answer ends with a quote, since `pr_decisions.after` adds a period after the last level; the check names the sequence period, quote, period. Settled by the two, not checked by the review.
8. **Where the experts' brief holds both sentences.** Settled: criterion 3 reads the question and the brief together, as `src/lem/addons/experts/brief.py:render` puts both in one file; task 1's check opens that file. Settled by the two, not checked by the review.
9. **The N + 1 bound and a read nobody answered.** Settled: the bound counts answered reads, and a read nobody answered is outside it. Settled by the two, not checked by the review.
10. **The claim that no code reads a decision's `--what`.** Settled: narrowed to a `--what` that starts with "criterion", with the fixed-word readers of `marks.py` and `split_word.py` named. Settled by the two, not checked by the review.

Mechanisms the repairs added: none. The repair of question 4 adds a rule of counting, over the cited rule of level 3; it closed as a design choice, not as a layer that stays.

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan, by question and by task (all in 326bf10ac): "How it works" and its chart (2, 5, 9); "Rules and their places", its bullet, search and places (3, 4, 5, 6, 10); task 1's files gain `feature.md` (6), its bullets gain the role of the take (3), the dialectic's option (4), the repeat by sentence (5), the period rule for `--why` and `--level` (7), and its check gains both roles, the level, the brief file and the right sequence (3, 7, 8); "Decisions", the line on the role (3).
