# A Codex thread takes the shape of a task on `here`

careful: yes. The owner called the task careful (2026-12-17T21:18:25Z), and the plan reaches two of
his topics: "A decision that is the owner's is taken without him" (task 2 changes which session's
typed words prove his yes to the criteria) and "A task's record is lost or wrong" (task 1 writes the
session line and the open act of a Codex thread).

A part of `codex-shape-and-brainstorm`. The brainstorm's Codex seat is the other part,
`codex-brainstorm-seat`, and this plan does not touch it.

## Acceptance criteria

Size: full, because the task must use the correct thread for your answers and the correct agent for the brainstorm.

1. When you choose `here` in Codex, you can complete the interview and approve the criteria in that thread.
   1. Start a task in Codex in agterm and choose `here`.
   2. Answer the interview in the original thread. Lem records your answers for this task.
   3. Approve the criteria there. The build starts in a separate session.
   4. You can still use the original thread under its original name.
2. Lem uses only your own replies from the correct thread as proof of what you typed.
   1. You have two Codex threads open. You choose `here` in the first.
   2. A Yes in the second thread or a message from an agent cannot approve the criteria in the first.
   3. If Lem cannot verify the thread at the start, it explains why and opens a separate session for the task.
   ```mermaid
   flowchart TD
     A["Choose here"] --> B{"Can Lem verify the thread?"}
     B -->|"Yes"| C["Use this thread for the interview"]
     B -->|"No"| D["Show the reason and start a separate session"]
   ```
3. In Claude Code, you can still choose `here`, approve the criteria and keep your original session after the build starts elsewhere.

## The story

Today:

1. The owner types `$lem new let the export keep gift notes` in a Codex thread in agterm.
2. Lem asks "Shape export-gift-notes here or in a new session? (here/new)". He types `here`.
3. `lem session open export-gift-notes --why here` reads `CLAUDE_CODE_SESSION_ID`, finds none, and
   refuses with `no-claude-session`.
4. The shape opens in a new session. His Codex thread is not used.

After:

1. The same request, and the same answer `here`.
2. The open reads `CODEX_THREAD_ID`, finds the thread's one root CLI rollout, and puts the thread on
   record: a line of `sessions.jsonl` with `agent: codex`, and the here open act of this agterm
   pane.
3. The interview and the criteria run in his thread. His typed `Yes` there proves his approval.
4. `lem session next` opens the build in a new session. His thread keeps its name and stays open.

The one failure: the thread is a child thread, a thread of `codex exec`, or one whose rollout Lem
cannot find. The open refuses, says why in one line, and the stage opens the task in a session of
its own (`skills/lem/stages/new.md`, "Open the task", step 5), as it does today for Claude Code.

## How it works

Which session's typed words prove his yes to the criteria, after the change:

```mermaid
flowchart TD
  A["A command proves the owner's yes to the criteria with --typed"] --> B{"Does this session hold a task?"}
  B -->|"It holds this task"| C["His sentence after Lem's ask proves it"]
  B -->|"It holds another task"| D["Refused: another task (as today)"]
  B -->|"It holds no task"| E["Refused: a session of no task proves no yes to criteria"]
```

A session holds a task when `LEM_TASK` names it, when the task's `sessions.jsonl` names the
session's id, or when Lem's own launch line or start mark in its transcript names it
(`word_typed.standing_word`). A here open puts the line in `sessions.jsonl`, so the here thread
holds its task.

## Tasks

1. **A Codex thread takes a here shape.** Serves criteria 1, 2 (its step 3) and 3. Tests first: the
   tests of `tests/unit/sessions/test_here_open.py` and `test_shape_place.py` give the shape, and a
   red test tells the builder what to make.
   - `src/lem/app/sessions/opening_here.py`: `talk_of` reads the caller's agent by
     `identity.codex(environ)`, the rule `lem session talk` uses (`cli/session/talk.py`). For a
     Codex caller it takes `codex_talk.own_transcript(environ)`, which refuses a thread with no
     UUID, a child thread, a thread whose source is not the CLI and a rollout it cannot find
     (`codex_talk.belongs`); each refusal keeps its code and gets the fix `NEW`, as today. The
     session line gets `agent="codex"` and, under its key `claude`, the id that
     `word_typed.session_of` reads (`CODEX_THREAD_ID`, stripped), so that `word_typed.recorded`
     finds it; `transcript` is the rollout's path; `seat` stays None (the owner started the thread,
     and no launch line names a seat). `Caller` and `OpenedHere` get `agent`; `OpenedHere.claude`
     stays, since the result's keys are what a caller of the release before reads. The docstring
     says Claude Code or Codex.
   - `src/lem/app/sessions/shape_place.py`: `talk_model` reads a Codex caller's model from the
     newest `turn_context` row of the rollout (`payload.model`, seen in a codex-cli 0.178.0
     rollout of 2026-12-17), in a new adapter function beside `claude_model.newest_model`.
     `differs` compares the agent too: when the caller's agent is not the seat's
     (`seating.seat_of("session", ...).agent`), the line names both agents and models and ends
     "type new for the seat's agent"; `/model` is named only when the agents are the same.
     A Claude caller's line stays as it is.
   - `skills/lem/harness/codex.md`, "The owner and the terminal": one bullet, "A here shape": the
     open reads this thread's rollout by `CODEX_THREAD_ID`; when it refuses (a child thread, a
     thread of `codex exec`, a rollout Lem cannot find), the task opens in a session of its own.
   - Tests: a Codex caller's open writes the line `agent: codex` with the thread's id and rollout,
     and the open act of its pane; a child thread and a thread with no rollout are refused with
     the fix `lem session open SLUG --why new` and write nothing; a Claude caller's open writes
     what it writes today (criterion 3: `test_here_session.py` and `test_here_open.py` already
     hold the Claude path, and stay green unchanged).
2. **A session that holds no task proves no yes or No to the criteria.** Serves criterion 2 (its
   steps 1 and 2). Tests first: the rows of
   `test_criteria_3_and_5_his_typed_word_counts_by_the_task_the_session_holds_and_its_moment` in
   `tests/unit/owner/test_owner_word.py` give the form.
   - `src/lem/app/owner/word_typed.py`, `standing_word`: when the session holds no task and the
     act's kind is `criteria`, refuse with a new code, `owner-word-no-task`, whose `why` says that
     this session holds no task and its words prove no yes or No to the criteria of `act.task`,
     and whose fix names the task's session, `--reply ID` and `--source page`. Every other kind
     keeps today's rule: a merge's standing word, and the moment for the rest (the row
     `no-task-stop-after` stays green).
   - `skills/lem/SKILL.md`, "His word carries its proof": the sentence "A session that holds a
     task proves only an act of that task." gets its second half: a session that holds no task
     proves no yes or No to the criteria.
   - Tests: a session of no task, his `Yes` typed after the ask, act `criteria`: refused with
     `owner-word-no-task`; two Codex threads, the first with the here line on record: his `Yes`
     in the first proves the criteria, his `Yes` in the second is refused; a line the mailbox
     queued into the first thread proves nothing (today's
     `test_his_answer_typed_in_a_codex_leads_terminal_proves_his_word_and_lems_line_does_not`
     holds it; the tester adds no case for it unless that test does not fail on a break).
3. **A live check of both paths, in a throwaway repository.** Serves criteria 1, 2 and 3. No
   tests: it runs the real programs once and reports what it saw. A builder, after tasks 1 and 2,
   with the branch's app (`.venv/bin/lem` of the worktree first on the `PATH`):
   - in a scratch agterm session it starts itself, a Codex CLI thread in a throwaway repository
     onboarded with `lem init`: `lem task open`, `lem session open --why here` from the thread,
     and the line of `sessions.jsonl` and the open act it wrote; a sentence typed in that thread
     after an ask proves `lem criteria approve --typed`; the same sentence typed in a second Codex
     thread is refused with `owner-word-no-task`; `lem session next` opens the next session, and
     the first thread keeps its name and stays open;
   - the same in a Claude Code session, for criterion 3;
   - then it drops the throwaway task, closes each session it started, and removes the
     repository, so that nothing it made stays.
   When agterm, Codex or a login refuses a step, the report names the step and its words, and the
   lead logs that the step was not verified live.

## Decisions of the plan

- **The agent of the caller is `identity.codex(environ)`.** It is the rule `lem session talk` and
  the Inbox address already use: a Codex thread's id and no Claude Code session id. A shell with
  both ids reads as Claude Code, as everywhere else in Lem.
- **The proof rule narrows only for the criteria.** Criterion 2 names the yes to the criteria. A
  talk's answer (`lem ask took`) and a start again (`app/tasks/again_word.py`) use the kind
  `question`, and a start again may run where the task's session is not; the review's stop and a
  breaker keep the row `no-task-stop-after`. Rests on: the criterion's own words and the callers
  of `word.Act` named here.
- **No check of the Codex plugin at the here open.** `lem session open` checks Lem's Codex hooks
  for a seat it launches (`codex_plugins.installed`). The here thread is the owner's own, already
  running, and the shape writes no code; the build's session is checked when `lem session next`
  opens it. Left out: the failure it would prevent (a here thread whose reach hook does not run)
  touches no file of the build.
- **No new key in a record.** The Codex line uses the keys a Codex lead's line already has
  (`agent`, `claude`, `transcript`, `pane`); the release before reads it.

## What it will not verify

- The live check of task 3 types the owner's words itself, in sessions it started: it shows the
  path, not a person at the keyboard.
- The persona read in a Codex here thread runs on the thread's own model, since its line names no
  seat (`lem cast run-dir` gives `seat: null`); no test reads it.
