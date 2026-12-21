# Keep the experts' answers

careful: yes. Two topics are in reach: "A task's record is lost or wrong: its state, its decisions and its approved criteria, which nothing rebuilds and the pull request reads", since task 1 refuses some writes of a decision and must keep the records of the release before readable; and "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads", since an experts' decision with no answer reaches the pull request as a pick by the experts that no expert made.

## Acceptance criteria

Size: full, because the change refuses a write of `lem decisions log` and changes two stage texts that a lead follows.

1. `lem decisions log --by experts` writes no decision without an expert's answer saved in the experts' record, whoever runs it, and its refusal says how to log the experts' pick.
   1. Task `export-notes` has criterion 2 flagged, and its lead runs `lem decisions log export-notes --by experts --what "criterion 2" --option "one cell" --option "two cells" --chose "one cell" --why "both experts picked it"`, with its story (`--case`, `--case-was`, `--cause`) and with no `--experts`, the task's question folder for the experts.
   2. Lem refuses it with the code `decision-form`, its fix says to name the question folder with `--experts FOLDER` and to leave out `--what` and `--option`, and `lem decisions list export-notes` shows no new decision.
   3. The lead runs `lem decisions log export-notes --by experts --experts 2026-12-21-010100-criterion-2 --chose "one cell" --why "both experts picked it"`, with its story, and no expert's answer is saved in that folder yet.
   4. Lem refuses it again: its fix says to save each expert's answer with `lem experts record`, or, when no expert answers, to log the pick as the lead's own and unsettled (`--by lead --unsettled`), and no decision is written.
   - test: `.venv/bin/python -I -B -m pytest "tests/unit/criteria/test_decisions.py::test_ladder[C107-experts-no-brief]" "tests/unit/criteria/test_decisions.py::test_ladder[C107-experts-brief-no-answer]"` in `tests/unit/criteria/test_decisions.py`
2. An experts' pick whose answers are saved logs as it does today, with each answer and its model family: `claude` or `codex` when the agent that answered is its seat's, else `unknown`, which settles nothing. Example: the experts on the seats `claude` and `codex` both pick "one cell" in the question folder `2026-12-21-010100-criterion-2`, and `lem decisions log export-notes --by experts --experts 2026-12-21-010100-criterion-2 --chose "one cell" --why "both experts picked it"`, with its story (`--case`, `--case-was`, `--cause`), writes the decision with both answers, and the pull request names how many experts answered and their two model families. One expert alone logs the same way, with one answer. Lem still refuses three cases, as it does today: experts that disagree, a `--chose` that is not the option every expert picked, and a second decision of the same question folder.
   - no test: the change keeps this behavior; the rows `C107-experts-agree`, `C107-experts-split`, `C107-chose-not-the-one-pick` and `C108-brief-used-twice` of `test_ladder` in `tests/unit/criteria/test_decisions.py` hold it.
3. Every decision not logged as the experts' (by the lead, the gate, the personas, the owner, Lem, or the dialectic, the two-agent debate) logs as it does today, with no new read, field, model or wait. Example: the dialectic's pick of flagged criterion 2, `lem decisions log export-notes --what "criterion 2" --option "one cell" --option "two cells" --chose "one cell" --by dialectic --why "the debate found no break"`, with its story (`--case`, `--case-was`, `--cause`), writes decision 1.
   - no test: the change keeps behavior; the suite holds it.
4. A task's record of the release before that holds a decision by the experts with no answer saved still reads, lists and takes new decisions, and its pull request stays not green for that decision, as it does today. Example: decision 3 of task `old-export`, `by: experts` with no answers, shows in `lem decisions list old-export`, a new `lem decisions log old-export --by lead ...` writes decision 4, and the pull request names decision 3 as taken without the owner.
   - no test: the record's form does not change, and the refusal runs only where a new decision is written; a read that refused the record would be loud: `lem decisions list` refuses.
5. The ladder's stage file gives one form of the experts' log. In its part "A flagged criterion without him" (`skills/lem/stages/ladder.md`), the example with `--what "criterion N"` and `--option` is the dialectic's pick alone, and for the experts' pick it points to the ladder's level of the experts (level 4), whose log takes the question, the options and the answers from `--experts FOLDER`; `skills/lem/stages/plan-criteria.md` says the same.
   - no test: two stage texts; their test is a real task, and task keep-the-settled-fast-criterion showed the need.
6. The backlog item `docs/backlog/two-forms-of-the-experts-log-for-a-flagged-criterion-in-the-ladder-s-stage-file.md` leaves the backlog with this change.
   - no test: loud: the file is gone from `docs/backlog/` in the branch's diff.

## How it works

What `lem decisions log` does with a decision of the experts, after this change:

```mermaid
flowchart TD
  A["lem decisions log with --by experts"] --> B{"Does --experts name the task's brief?"}
  B -->|"no"| R1["Refused: the fix names --experts FOLDER"]
  B -->|"yes"| C{"Does the brief hold an expert's answer?"}
  C -->|"no"| R2["Refused: record each answer, or --by lead --unsettled"]
  C -->|"yes"| D{"Did every answer pick the option of --chose?"}
  D -->|"no"| R3["Refused, as today: experts that split settle nothing"]
  D -->|"yes"| E{"Did the brief feed a decision already?"}
  E -->|"yes"| R4["Refused, as today: one brief, one decision"]
  E -->|"no"| W["The decision is written with each answer and its family"]
```

## Rules and their places

- **A decision by the experts carries at least one expert's answer from the experts' record of the task.** Search: `experts.refused`, `by == "experts"`, `experts.LEVEL`, `by="experts"` and `--by experts` over `src/lem`, `skills/`, `agents/` and `docs/`, and one layer up, the callers of `log.checked` and `log.taken_of` (`src/lem/app/decisions/log.py`, `taking` and `saved`; `src/lem/cli/decisions/log.py`, `run`). The code writes no decision by the experts of its own: each `by == "experts"` outside `src/lem/app/decisions/log.py` reads one (`src/lem/model/landing/green_owner.py`, `src/lem/model/landing/green_words.py`, `src/lem/board/views/criteria/says.py`, `src/lem/board/views/criteria/story.py`). Places: `refused` in `src/lem/model/decisions/experts.py` and its call in `checked` of `src/lem/model/decisions/log.py`, task 1; "A flagged criterion without him" in `skills/lem/stages/ladder.md` and the autonomous paragraph of `skills/lem/stages/plan-criteria.md`, task 2. Level 4 of `skills/lem/stages/ladder.md` and step 3 of "Which question" in `skills/lem-ask-expert/SKILL.md` give the right form already.

## Tasks

1. **The refusal** (criteria 1, 2, 3 and 4). In `refused` of `src/lem/model/decisions/experts.py`, a decision `--by experts` with no answer is refused with the code of the ladder (`decision-form`), before the checks of today: with no brief (`--experts` not given), the fix names `--experts FOLDER` and level 4's log with no `--what` and no `--option`; with a brief whose record holds no answer, the why names the brief and the fix names `lem experts record --folder FOLDER --task SLUG --agent AGENT` for each answer and `--by lead --unsettled` when no expert answers. `checked` of `src/lem/model/decisions/log.py` passes the brief. Every other level takes the same path as today, and no field, record form or read is added: the refusal runs only where a new decision is written (`taken_of`), never where a record is read, so a record of the release before reads as it is. Reproduce the case first on a disposable task through the normal CLI (the worktree's `.venv/bin/lem` in a throwaway repository made with `lem init`, never the owner's tasks): `--by experts` with no `--experts` writes a decision today; then, on the branch, each case of the ask: no folder, a brief with no answer, one expert alone, two that agree, two that split, a reused brief and a dialectic pick; keep the outputs in the task directory as `media/cli-cases.txt`. Each experts' or dialectic's call carries its story (`--case`, `--case-was`, `--cause`), which the log requires of both; an experts' folder is the one `lem experts brief --task SLUG` makes, whose name holds a six-digit time, and each answer goes in with `lem experts record`; a call with `--experts` takes no `--what` and no `--option`, which `taken_from` refuses before any answer is read. Files: `src/lem/model/decisions/experts.py`, `src/lem/model/decisions/log.py`. Tests first: the two new rows of `test_ladder` can be written before the code, and a red row tells the builder what to make.
2. **The stage texts and the item** (criteria 5 and 6). In "A flagged criterion without him" of `skills/lem/stages/ladder.md`, the log example with `--what "criterion N"` and the two `--option`s is `--by dialectic` alone; an experts' pick takes level 4's log, `--by experts --experts FOLDER` with no `--what` and no `--option`, whose brief's question names criterion N and whose two options are the criterion as written and as the persona expected it. In the autonomous paragraph of `skills/lem/stages/plan-criteria.md`, "log it with that level (`--option` as you wrote it, `--option` as the persona expected it)" points to that part of the ladder in place of its own form. Remove the backlog item of criterion 6. Files: `skills/lem/stages/ladder.md`, `skills/lem/stages/plan-criteria.md`, the item. No tests: two stage texts and a removed item.

No document of `docs/` names the experts' log, so the plan has no documentation task.

## Decisions

- The refusal goes into `refused` of `src/lem/model/decisions/experts.py`, where the rules of the experts' answers are, and not into the command line: every write of a decision goes through `checked`, so the app's callers and the tests meet the same rule.
- A brief with no answer is refused too, and not written as a decision with advisers and no answer: it is the same decision with no expert behind it, and the ladder sends a choice the experts did not settle to `--by lead --unsettled`.
- No new key of the record, so no form changes and the two-release rule asks nothing more: the record of the release before reads as it is, and `green_words.without_him` keeps such a decision the owner's, as it does today.
- The text of criteria 1 to 5: the personas flagged them for internal words, the dialectic found that their rewrites narrow rules of the request and that some sentences of both texts were false against the code, and both experts answered that no text fit as it was; the lead's pick stands, its own text with the experts' two corrections (decision 4, unsettled, so the pull request is not green for it).
- Tests: criterion 1 takes a test, because an experts' decision with no answer is a silent break of the topic of a task's decisions: it writes, lists and shows in the pull request with no error. Criteria 2 and 3 keep the behavior of today, held by the rows of `test_ladder`; criterion 4 changes no read; criteria 5 and 6 are texts.

## What it will not verify

- A real ask of the experts' models: the CLI cases write the experts' record with `lem experts record` from answer files the builder writes, with no model started.
