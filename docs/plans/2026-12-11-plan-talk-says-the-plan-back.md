# The plan talk says the plan back, and a direction is a cite

careful: no, because the owner answered "Not careful" (2026-12-11), and the read of the topics finds none that a task changes: the record's form and its checks stay ("A task's record is lost or wrong"; `refusal()` of `src/lem/model/task/talk.py` takes 1 question settled in 4 turns today), the sentence of the closed-list ruling stays and question 1 comes from the first turn ("A change bends a ruling of the owner"), and a direction as a cite lets the owner's own word close a question ("A decision that is the owner's is taken without him").

## Acceptance criteria

Size: full, because two texts of the plan talk change in five places, and the talk's record must count a new kind of question.

1. The reviewer's first turn in the plan talk opens with two short paragraphs in its own words, before its numbered list: what the plan builds, and how the code works today as the plan says it. For task `gift-note-in-export` it opens with "The plan adds the gift note to the export." and "Today the export writes one row for each order.", then its questions.
   - no test: a text for agents (skills/lem/prompts/reviewer.md, skills/lem/stages/talk.md) that adds two paragraphs to the reviewer's first turn; it changes no record, no check and no ruling's words, so it reaches no topic; its test is a real plan talk (AGENTS.md, "Checks")
2. The defender checks the first paragraph against the acceptance criteria, and the second against the code and the task's `scout.md` when there is one. When both agree, the list stays as the reviewer gave it: in the case of criterion 1, the code writes one row for each order, and the talk goes on with the reviewer's questions alone.
   - no test: a text for agents (skills/lem/stages/talk.md) that tells the defender how to check the two paragraphs; when both agree the list stays as it came, so no record, check or ruling changes and it reaches no topic; its test is a real plan talk (AGENTS.md, "Checks")
3. A wrong paragraph is question 1 of the closed list: the defender repairs the plan for it and does not refute it, and the reviewer's questions follow it. It counts in the questions that `lem task talked` records, also when the reviewer's own list is empty.
   1. The plan of `gift-note-in-export` says the export writes one row for each order.
   2. The reviewer's second paragraph says that back, and its list has no question.
   3. In `shop/export.py` the export writes one row for each line of an order.
   4. The defender makes the wrong paragraph question 1 and repairs the plan to one row for each line.
   5. The talk does not close at once: it records 1 question, settled, and more than 2 turns.
   - no test: a text for agents that no test can hold, and it reaches two topics, "A change bends a ruling of the owner" (the closed list) and "A task's record is lost or wrong" (the record's questions count includes question 1). The ruling's sentence "The list closes with the reviewer's first turn." stays word for word, and tests/unit/criteria/test_texts.py RULINGS already holds it. The count is the defender's, by talk.md, and only a real talk tests it. The record's form and checks do not change: refusal() of src/lem/model/task/talk.py returns None for 4 turns, 1 question, 1 settled, 1 repaired on the base and on the branch, so a test of it passes on the base. The Python change is the words of TALK_SAYS, a refusal and a --help
4. The say-back stays word for word in `talk-turns.md`, as the start of the reviewer's first turn, and the talk's record gets no new key. A second reviewer of a talk that goes on reads it there, and makes no first read and no say-back of its own.
   - no test: a text for agents (skills/lem/stages/talk.md, skills/lem/prompts/reviewer.md) about what talk-turns.md holds and what a second reviewer reads. It reaches "A task's record is lost or wrong" through talk-turns.md, which the defender writes by that text, and a real talk is its test (AGENTS.md, "Checks"). The talk's record gets no new key (src/lem/records/work.py Talk is not in the diff), so the two-release rule is not reached
5. A decision of the plan that follows a line of the owner's `directions.md` has a cite, as one that follows an acceptance criterion, a ruling or existing code has. The plan keeps notes as msgspec structs because `directions.md` says "use msgspec"; a repair that adds a layer over that decision can close in the talk, and the question does not go to the ladder as "only the planner's choice". Each place in the two texts that lists what a decision may rest on names the direction.
   - no test: a text for agents (skills/lem/prompts/reviewer.md, skills/lem/stages/talk.md) that no test can hold. It reaches "A decision that is the owner's is taken without him": a line of directions.md with the owner's words or his pick now closes a question. A real plan talk is its test (AGENTS.md, "Checks")
6. The reviewer's first message names the task's `directions.md` by its absolute path when the file is there, beside the plan, the worktree, the task and the rule files. A task with no `directions.md` gets the first message of today, with no line for it.
   - no test: a text for agents (skills/lem/stages/talk.md "Open the seat", skills/lem/harness/claude-code/second-opinion.md step 3, skills/lem/prompts/reviewer.md) that no test can hold; the defender writes the reviewer's first message, and no code of src/ builds it. In doubt it reaches "A decision that is the owner's is taken without him", because it gives the reviewer the owner's directions so that their cites can be checked. A real plan talk is its test (AGENTS.md, "Checks")

## How it works

The defender checks both paragraphs, each against its own source. One wrong paragraph or two make one question 1, with one repair.

```mermaid
flowchart TD
  A["The reviewer's first turn: two paragraphs, then its questions from 2"] --> B{"Paragraph 1 agrees with the criteria?"}
  B --> C{"Paragraph 2 agrees with the code of the worktree?"}
  C -->|"both agree"| L["The reviewer's questions, as today"]
  C -->|"one or both wrong"| K{"Does the repair need a criterion changed?"}
  K -->|"no"| R["Question 1: the defender repairs the plan"]
  K -->|"yes"| D["Question 1 stays open: the ladder after the talk"]
  R --> L
  D --> L
```

## Tasks

1. **The talk's texts say the plan back and take a direction as a cite** (criteria 1 to 6). Tests after: these are texts for agents, whose test is a real talk (`AGENTS.md`, "Checks").
   - `skills/lem/prompts/reviewer.md`: the first-turn bullet asks for the two short paragraphs in the reviewer's own words before its list (what the plan builds; how the code works today, as the plan says it; "The plan says nothing of how the code works today." when it says nothing), then the questions numbered from 2, because number 1 is kept for the defender's question on a wrong paragraph. The empty-list rule: the reviewer adds no turn unless the defender opens question 1, which it answers as any question. The "no first read" bullet: a reviewer of a talk that goes on makes no say-back either; the say-back is in the turns its message gives. The `layer over D` bullet: a decision that cites an acceptance criterion, a ruling, existing code or a line of the owner's `directions.md` with his words or his pick (a `Layout open` line is none) can close; the "same decision as N" rule is not for question 1.
   - `skills/lem/stages/talk.md`: "Open the seat" names `directions.md` by its absolute path in the first message when the task directory has it, and nothing for it when it does not. "The list closes with the reviewer's first turn." stays word for word; the rule under it gives the say-back as part of that turn, and the defender's check: the first paragraph against the acceptance criteria, the second against the code of the task's worktree, with `scout.md` as where to look (the code wins where the two differ); both agree, the list stays as it came; one or both wrong, one question 1 of the closed list, named in the defender's first answer with the cite of what is right, and the reviewer's questions follow from 2. A wrong paragraph that only a changed criterion can repair is no repair (`prompts/defender.md`, step 4): question 1 stays open and goes to `stages/plan.md`, step 5. The empty list closes at once only when both paragraphs agree; otherwise question 1 is argued, and the talk has more than two turns. "One repair per question": question 1 takes no refutation; a hold of its repair gets one more repair, and a second hold closes it as a design choice, so the bound of 4 × questions + 2 holds. "The turns go into `talk-turns.md`": the reviewer's first turn word for word, the say-back with it, then the line `1: opened by the defender` with which paragraph is wrong and why, when there is one. "A talk that goes on": the new reviewer's message holds the say-back with the turns, and that reviewer makes no say-back. "A repair that adds a mechanism says what it sits on" and its first sub-bullet name the direction beside a criterion, a ruling and existing code, with the same `Layout open` limit; the "same decision" rule is not for question 1: a listed question on the decision question 1 repaired is answered on its own, and that repair, by its commit, may be its answer. The record's part: `questions` counts the questions of the closed list, question 1 among them; a talk of no question is an empty list with both paragraphs agreed.
   - `skills/lem/harness/claude-code/second-opinion.md`, step 3 "Send the request": the request names `directions.md` by its absolute path too, when the task has it.
2. **The record's words say "the closed list"** (criterion 3). Tests after: the change is the words of a count and a refusal that exist on the base. `src/lem/app/landing/pr_talk.py`, `TALK_SAYS["questions"]`: "question in the closed list" and "questions in the closed list". `src/lem/model/task/talk.py`: the module docstring and the refusal of `turns()` say "the closed list" for "the reviewer's first list". `src/lem/cli/task/talked.py`, the help of `--questions`: "the questions of the closed list, the defender's question 1 on a wrong say-back among them". No key, no check and no count changes.

## Decisions of the plan

- **The reviewer numbers its questions from 2, and number 1 is kept for the say-back's question** (obstacles 1 and 12). Criterion 3 says "question 1", and criterion 2 keeps the list "as the reviewer gave it": a defender that numbered the list again would break the second, and a mark `S` the first. With the numbers from 2, no number names two questions in an answer, a repair commit or a talk that goes on. The cost: a list with no question 1 when the say-back agrees.
- **Question 1 takes repairs only: a hold of its repair gets one more repair, and a second hold closes it as a design choice** (obstacle 2). Criterion 3 forbids its refutation, and today's rule allows the second answer only as a refutation. The turns of question 1 stay within the bound of 4 × questions + 2.
- **The three Python texts say "the closed list"** (obstacles 3 and 13). The pull request would else say "1 question in the reviewer's first list" for a list that was empty. No key changes, so the two-release rule is not reached.
- **Only a line of `directions.md` with the owner's words or his pick is a cite; a `Layout open` line is none** (obstacles 4 and 14). That line says he made no pick (`skills/lem/stages/interview.md`, the sketch), so the decision under it is the lead's.
- **`second-opinion.md`, step 3, names `directions.md` too** (obstacle 5), so the two descriptions of the first message agree.
- **The say-back is part of the first turn, so question 1 is in the list when it closes** (obstacle 6). The sentence that the guard test `the-plan-talk-is-predictably-short` finds in `talk.md` stays word for word.
- **A paragraph that only a changed criterion can repair goes to the ladder as an open question 1** (obstacle 7). `prompts/defender.md`, step 4, already says a criterion stays as the owner approved it.
- **Both paragraphs are checked, and two wrong ones make one question 1 with one repair** (obstacle 8). The chart of the approved criteria skips the second check; this plan's chart replaces it, as a chart may change with no record (`prompts/writing.md`).
- **The code of the task's worktree wins over `scout.md`** (obstacle 9). The scout read the main checkout before the plan; `scout.md` shows where to look.
- **A reviewer with an empty list answers question 1 when the defender opens it** (obstacle 10). Else criterion 3's case cannot run.
- **The "same decision" rule is not for question 1** (obstacle 11). A listed question on the decision question 1 repaired is answered on its own, and the repair may be its answer, by its commit.
- **No documentation task.** No page of `docs/` describes the reviewer's first turn or the cite list; `docs/settings.md` says only that the planner defends the plan and the reviewer argues against it, which stays true.

## What it will not verify

- That a real reviewer writes the two paragraphs and a real defender finds a wrong one: the first plan talk after the release shows it.
- That the extra paragraphs make the first turn slower in a way that matters: no talk of the new form is measured yet.
