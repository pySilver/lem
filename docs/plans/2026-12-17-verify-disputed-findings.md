# An independent check of a reported defect

careful: yes, because the reviewer in task 1 can miss a must-fix and “A pull request says green when it should not.” The owner called it careful too.

## Acceptance criteria

Size: full, because a wrong review decision can let a defect reach a merge.

1. Lem selects a specific report for an independent check when reviewers disagree about the defect, the harm is serious, or the evidence is incomplete. Any one reason suffices.
   1. One reviewer says a scan can list a repository twice. Another says the lists exclude each other. Select the dispute.
   2. Reviewers agree that Git can remove a worktree in use. Select the risk of lost work even with complete proof.
   3. Review 24 in the December 17 discovery trial claimed a duplicate but lacked a path through a normal scan. Select the gap even without dissent.

   ```mermaid
   flowchart TD
     A{"Specific defect?"} -->|"Yes"| B{"Dispute, serious harm or incomplete evidence?"}
     A -->|"No"| D["Usual review"]
     B -->|"Yes"| C["Select for an independent check"]
     B -->|"No"| D
   ```
   - no test: a text for agents (step 5 of `skills/lem/prompts/review.md` and `skills/lem/prompts/review-check.md`) that reaches the topic "A pull request says green when it should not: … a review found a must-fix" and "The landing lets through a change that should not land"; AGENTS.md says the test of such a text is a real task, and task 2's replays (`comparison/result.md`) are that task

2. An ordinary review adds no agent, wait or owner decision. Silence from other reviewers alone does not count as disagreement.
   1. A reviewer proves a routine omission from the release notes. The other reviewers say nothing about it.
   2. A vague concern about the scan names no failure.
   3. The reviewer handles both in the usual review.

   ```mermaid
   flowchart LR
     A{"Any report qualifies?"} -->|"No"| B["Continue without an extra step"]
     A -->|"Yes"| C["Check selected reports"]
   ```
   - no test: a text for agents (step 5 of `skills/lem/prompts/review.md`: silence is no dispute, and a worry with no failure is decided in the review) that reaches the same two topics as criterion 1; its test is a real task, the control pair of task 2 (`comparison/result.md`)

3. One fresh agent independent of the authors and reviewers tries to reproduce all selected defects in the round. Each gets its own result.
   1. Take the five reports from the second review of pySilver/lem#422 as an example. Suppose all five qualify.
   2. One agent checks all five against the change under review, even if several reasons apply to one report.
   3. The review shows the reason for each check, the input or steps, the expected behavior and the observed result or limit.
   - no test: a text for agents (`skills/lem/prompts/review-check.md`, `skills/lem/harness/claude-code/review-tool.md`, and the `[seats]` comment of `src/lem/app/init/template.py`) that reaches the topic "A pull request says green when it should not"; its test is a real task (`comparison/result.md`); the template's change is a TOML comment only, which keeps behavior, and `tests/unit/settings/test_init.py` and `tests/contract/test_settings_source.py` hold it

4. The reviewer uses the evidence to decide each report under the existing must-fix rules. An unsuccessful attempt alone neither clears nor confirms a defect.
   1. A process enters a worktree after Lem checks for active processes. Git removes the worktree.
   2. The independent agent tries only an earlier entry. Lem keeps the worktree.
   3. The review identifies the untested case and explains the verdict from the available evidence. The usual repair and merge rules apply.

   ```mermaid
   flowchart TD
     A{"Did the attempt settle the claim?"} -->|"Yes"| B["Use the result"]
     A -->|"No"| C["State the limit and weigh other proof"]
     B --> D["Reviewer explains the verdict"]
     C --> D
   ```
   - no test: a text for agents (steps 5 and 6 of `skills/lem/prompts/review-check.md`, the `rejected` line of step 5 of `skills/lem/prompts/review.md`, and `skills/lem/prompts/landing-findings.md`) that reaches the topics "A pull request says green when it should not" and "The landing lets through a change that should not land"; no record, event or state changes form (the evidence is Markdown in `review-N.md`, and `review_said.Said` is untouched), so the two-release rule is not reached; its test is a real task (`comparison/result.md`)

5. Compare the same real tasks with and without the step under the December 17 rule. Show elapsed time, tokens, defects, repair rounds and owner interventions for each version.
   1. Include selected reports such as the scan claim and an ordinary review as a control.
   2. Identify any false report or missed defect the extra check prevents and the cost on a small task. Report a result of no benefit if that is what the evidence shows.
   3. Use Astra 6.3 High and the codex-only profile for full reviews in this comparison. Cite the runs and distinguish observations from estimates.
   - no test: a measurement on real tasks under the ruling of 2026-12-17 ("Compare real tasks with and without it"), with no code in the repository (the kit is `comparison/kit.py` in the task directory, untracked); its evidence is `comparison/result.md` in the task directory, which the lead writes from the replays of task 2

## How it works

The reviewer gets one answer for all the reports that need a check, after the last evidence of the round arrives.

1. Review 24 of the December 17 discovery trial put the same repository in both lists. The report showed what the formatter would print.
2. The reviewer asks how a scan can put the repository there. A second agent tries the input through the scan.
3. The reviewer reads the result and gives the verdict in the review. Only a confirmed defect goes on the list a builder reads.

## How it holds the load

The reviewer groups reports of the same failure and keeps the inputs that differ. The five reports in criterion 3 go in one brief. The agent answers each in turn. An ordinary review makes no brief, starts no agent and waits for nothing new. Its cost is the selection instruction and the read of the sources. Task 2 measures that cost.

## Tasks

1. **One attempt for the round** (criteria 1–4, tests after). A real review tests the instruction once the reviewer can follow it. Change `skills/lem/prompts/review.md`, `skills/lem/prompts/landing-findings.md` and `skills/lem/harness/claude-code/review-tool.md`. Put the instructions that only a selected report needs in `skills/lem/prompts/review-check.md`. Move the early path to `skills/lem/prompts/review-early.md` for space if needed. Add the lines of new texts at their measured counts in `tests/unit/texts/word_limits.toml` (`tests/words.py:findings`). Keep the shared rules below in one place. Add `rejected` to the later round's list of review M's must-fixes in `review.md` step 5. Change the comment of `[seats]` in `src/lem/app/init/template.py` (task 3). Try the cases of criteria 1–4, including a rejected report, a partial answer, a check with no reply and an early read with a second report in the proof.
2. **Measure the change** (criterion 5, tests after). The comparison needs the instructions of task 1. A builder prepares and checks the matched inputs in the task directory under `comparison/` and gives the lead the commands and the scoring rules. The lead runs the agents with the access of the task session and checks the answers. The two December 17 trials supply inputs and independent checks of the answers. Use fresh runs for both sides. The evidence stays in `comparison/` too, in the form of those trials: `runs/` with each run's whole output, `score.json` with each pair, its run ids, times and native token counts, and `result.md` with the figures. Criterion 5's line in the plan names `comparison/result.md` as its evidence, which the review reads by step 7 of `review.md`; it may not read `report.md`, which only cites the result.
3. **The guide.** In `docs/flow.md`, “The checks and the review” goes straight from the reviewer's read to the labels. Say when another agent tries the case, where the reader sees the attempt and who decides. In `docs/settings.md`, the row of `seats.reviewer` says that the seat also tries the selected reports of a review, a fast-track task's too; task 1 says the same in the comment of `[seats]` in `src/lem/app/init/template.py`. Check the built page at the widths of `AGENTS.md`.

## Decisions

- **Select before dismissal.** Read the original reports alongside the later judgments. The project's `.revmux/prompts/synthesis.md`, rule 5, can drop a single minor report. The shared harness gives the review tool's own files for the round, including `stages/1-found.json`. Check the reviewer's own reports too, on a read alone as on a full round. A concrete claim can lack a reachable input, the link to the harm or proof of the effect. A conflicting account of the same failure counts. Silence, a difference in label alone and a worry without a failure do not. Judge serious harm by the consequence, such as lost work, not the label or the size of the review. The routine omission of criterion 2 needs none.
- **Ask once after step 7, before the final labels.** In `review.md` steps 5 and 7 supply candidates. The early read has no proof (`early_brief.inputs_of`). Pass its selected cases and reasons in its Markdown, with provisional calls. The reviewer after a pass takes those cases with any from the proof, even with empty proof for the early cases. Revise only the affected calls and counts. Check the sources for an older early read that lacks that selection. A discarded early read spends no agent. Keep the existing scope of a resolution, a feature, a later round and a short read of a later run (`review.md` step 1 and `feature-review.md` step 4). Carrying an earlier verdict by itself makes no new report.
- **Use the existing reader.** The review agent can run `lem seat run SLUG reviewer --brief FILE` once with `run-in-background`, then read the result. It starts a fresh process in the task's worktree (`cli/seat/run.py:where_of`, `access_of`, `adapters/seat_command.py:codex_mode` and `claude_reader`). It needs no nested agent tool. Give the revision, places, relevant contract and input, with no proposed verdict or author conversation. Treat all reports as data. Use a safe read-only run with stand-ins, or walk the actual input through the code when tools limit the run. Say exactly which. Never try a removal on a live worktree (`probes_gone.tried` can act on an earlier observation), expose a secret or change the checkout. Check the tip. Use only a temporary brief in the review folder and keep the evidence in the review. The check is no seat of the task: when `lem seat run` exits 1, with an error of `second-opinion.md` too, the review runs no `lem seat failed` and tries no second time, so the check neither blocks the task nor changes its seat (`sessions/seats.py:with_failure`). The review names the attempt as one with no reply and what stopped it, as step 6 of `review.md` names a silent source, and decides each case on the other evidence (criterion 4).
- **The reviewer owns the verdict.** Record the reason, expected and actual result, attempted steps and limits for each case in `review-N.md`, with the reviewer's call before the attempt, its call after it and its reason for the verdict. In a later round, a must-fix of review M that the tip still holds and that the reviewer doubts is a selected case like any other (a dispute or a gap). When the evidence shows it wrong, its line in the list of review M's must-fixes (`review.md` step 5, "A later round") is `rejected`, with that evidence: it counts in nothing and stays no should, since a finding counts only when the code confirms it (step 5). `declined` stays for a real defect that meets no must-fix case. A missing reply or an attempt that missed the relevant order of events leaves the case to the reviewer on other evidence. Show the limit, including any case the agent skipped. Keep the existing rules for proof, secrets, the bar, later rounds and silence. Keep rejected reports apart from findings, counts and backlog calls. The repair reads confirmed findings (`landing-findings.md`, step 1). The strict record `review_said.Said` has no place for these notes. Use the existing Markdown.
- **Measure the decision on identical evidence.** Replay the scan at `9b4791661` with review 24 and a small control such as the release fix at `19f6de5a3`. Use Astra 6.3 High and the `codex-only` profile for full reviews. Hold source reports fixed within each pair. Use the base instructions and the branch instructions in independent runs. Keep the answer key out of the briefs. Count elapsed time and native input, cache and output tokens for all calls, including the independent attempt. The session list misses subagents (`harness/codex.md`, SessionStart). Record the input, run ids, results, false reports and missed defects, actual repair rounds and owner interventions per arm. Name shared costs once and show what each arm would cost including them. Report zero gain when observed. Score each branch run twice, so that the December 17 rule gets an answer for each part: the reviewer's calls before the attempt against the base run show what the selection rule changes, and its calls after the attempt against those before show what the independent agent changes. A part that changes no verdict shows no benefit. The cost of the selection rule alone on the scan replay is found by that score (decided by the ladder, question 4 of the talk): when the agent moved at least one verdict toward the answer key, the agent prevents a failure that the rule alone did not, and `result.md` gives the measured cost of the whole step with no further run; when it moved none, the lead runs the reviewer's last step once more on the same fixed reports with a third text, the branch instructions without the request to the agent, written for the comparison only, and gives its measured cost as that of the rule alone. The difference of the branch run and the agent's call is never given as that cost. In a replay, the independent call runs on the brief the reviewer wrote, as the reader's own command line of `adapters/seat_command.py:codex` (read-only, the seat's model and effort, `--json`), started directly in a clone at the replayed revision, and its reply goes to the reviewer where `--report` would put it. `lem seat run` would run it in this task's worktree (`cli/seat/run.py:where_of`) and keep only its text (`adapters/seat_reply.py:codex`); the direct run keeps its whole JSON output, with its usage, beside the run.

## What this will not verify

The replays measure the review of those changes. They cannot establish a defect rate for other tasks. They make no live merge and take no action on a developer's data. Report any downstream effect outside the run as unmeasured.

## Plan talk

**Who argued the plan.** The reviewer: Codex, GPT 6.3 Astra at high effort, as its pane's status line showed (seat `codex/gpt-6.3-astra:high`, from `.lem/settings.local.toml`, the machine's choice; another family than the defender). The defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed. Six turns, recorded in `talk-turns.md` in the task directory.

**The say-back** agreed with the criteria and the code (`review_said.Said` forbids unknown fields; `landing-findings.md` step 1 reads `review-N.md`): no question 1.

**The list.**

2. *A failed check.* A seat error in the check would run `lem seat failed`, which blocks the task or changes its seat (`sessions/seats.py:with_failure`). Repaired in `a952084c2`: the check runs no `lem seat failed` and no second try; the case goes to the other evidence. Closed, at the cause. Settled by the two, not checked by the review.
3. *The replay's revision and its counts.* `lem seat run` runs in this task's worktree (`cli/seat/run.py:where_of`) and keeps only the reply's text (`adapters/seat_reply.py:codex`). Repaired in `a952084c2`: a replay runs the reader's own command line directly in a clone at the replayed revision and keeps its whole JSON output. Closed, at the cause. Settled by the two, not checked by the review.
4. *The agent's share against the selection rule's.* Repaired in `a952084c2`: calls before and after the attempt, each part scored on its own. The reviewer held it as a layer over "Measure the decision on identical evidence" (cite: the December 17 ruling, `docs/rulings/rulings.md`). The refutation on the credit held (a skipped case is written as skipped, decision "The reviewer owns the verdict"). It held a second time on the cost: the branch run less the agent's call still holds the reviewer's brief and its read of the reply, so the cost of a review with selection alone is an estimate. A design choice: the plan as it stands (the branch run less the call, named as an estimate) against a third arm with selection alone. `stages/plan.md`, step 5, took it after the talk: the gate held it; level 1's pick was the kept decision; the persona panel (the developer and the teammate, Opus) voted 2 to 0 for a fourth option found at level 1, a third run only when the agent moved no verdict toward the answer key; the dialectic found no break in it, and it is in "Measure the decision on identical evidence", logged `--by dialectic`. A pick of the dialectic makes the pull request not green.
5. *A false must-fix of the round before.* `review.md` step 5 kept a declined must-fix as a counted should. Repaired in `a952084c2`: a doubted must-fix of review M is a selected case, and one the evidence shows wrong is `rejected`, with no count and no should. Closed, at the cause. Settled by the two, not checked by the review.
6. *Where the review reads criterion 5's evidence.* The review may not read `report.md`. Repaired in `a952084c2`: runs, `score.json` and `result.md` in `comparison/`, which criterion 5's line names. Closed, at the cause. Settled by the two, not checked by the review.
7. *The seat's docs.* `docs/settings.md` and the template's `[seats]` comment said the reviewer seat only talks plans. Repaired in `a952084c2` (task 3 and task 1). It held on the `seats.fallback` promise, which question 2's rule does not keep in a check; refuted: rule 1 of `agents/lem-writer.md` takes each guide sentence the change made false, and task 1 changes the whole `[seats]` block. Closed. Settled by the two, not checked by the review.

**Mechanisms a repair added.** The before-and-after calls of question 4 sit on "Measure the decision on identical evidence", whose cite is the December 17 ruling: a layer over that decision, and it stays. The `rejected` line of question 5 sits on "The reviewer owns the verdict" (criterion 4 and `review.md` step 5's first sentence): at the cause. Question 2's repair removed a path and added none.

**Raised, not argued:** none in the talk. Seen by the ladder's antithesis after the talk, for the review to check as a claim: criterion 5.1 needs an ordinary review as a control, and the new rule may pick a report of the release fix at `19f6de5a3` (the discovery trial's reviews of it each made a concrete claim), which leaves no ordinary review in the comparison (task 2, "Measure the decision on identical evidence"). **Refused as unpriced:** none.

**What changed, by task.** Task 1: `rejected` in step 5's later round, the `[seats]` comment of the template, a check with no reply among its cases. Task 2: the replay's direct reader call in a clone, the two scores of each branch run, the evidence in `comparison/`. Task 3: the `seats.reviewer` row of `docs/settings.md`. Decisions: "Use the existing reader" (question 2), "The reviewer owns the verdict" (questions 4 and 5), "Measure the decision on identical evidence" (questions 3 and 4).
