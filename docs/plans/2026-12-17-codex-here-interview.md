# A Codex thread takes the shape of a task on `here`

Status: dropped as a task of its own. Tasks 1, 2 and 4 were built on `fix/codex-here-interview`
(up to `c19d5394c`), which `docs/plans/2026-12-17-codex-shapes-here-and-brainstorms.md` merged and
joined (task 1 there); task 3, the live check, is task 4 there.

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

The failure that reaches the open: a Codex CLI thread that Codex's shared daemon runs (task 1).
Its shell commands carry the agterm ids of the pane that started the daemon, so the open cannot
tell which pane is his. The open refuses, says why in one line, and the stage opens the task in a
session of its own (`skills/lem/stages/new.md`, "Open the task", step 5), as it does today for
Claude Code.

The open also refuses a child thread, a thread of `codex exec`, and a thread whose rollout Lem
cannot find (`codex_talk.belongs`), but none of them reaches it on this path: no owner types
`/lem new` and `here` in a child or an exec thread, and a CLI thread whose rollout Lem cannot read
fails at step 4's copy of the talk first (`lem session talk`, through `codex_talk.talk`, with
`no-transcript` or `talk-from`; a daemon's thread can stop there too, since `codex_start.typed_first`
cannot attest its first turn), and at the `--typed` proof of his answer. Criterion 2, step 3 asks
for the reason and a separate session in that case too, so task 1 gives step 4 a route on his
`here`: the refusal is said in one line, and the task opens with `--why new`, as step 5's fallback
(the gate's pick on plan talk question 4).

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
session's id on a line whose agterm session the task's carrier open names (`log.carrier`), or when
Lem's own launch line or start mark in its transcript names it (`word_typed.standing_word`). A here
open puts the line in `sessions.jsonl` and the open that carries the task, so the here thread holds
its task until the shape lets it go.

## Tasks

1. **A Codex thread takes a here shape.** Serves criteria 1, 2 (its step 3) and 3. Tests first: the
   tests of `tests/unit/sessions/test_here_open.py` give the shape, and a red test tells the
   builder what to make.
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
   - The same file, for a Codex caller, before any write: the nearest ancestor process of the
     command named `codex` (`psutil`, as `adapters/codex_start.py` reads Codex's processes) must
     not be Codex's shared daemon, the subcommand `app-server`. The daemon runs every client's
     commands with the `AGTERM_SESSION_ID`, `AGTERM_PANE` and `AGTERM_PANE_ID` of the pane that
     started it (the mailbox recipe's `is_codex_daemon`, which refuses such a Codex for the same
     reason; `skills/lem/harness/codex.md`, "The launch and the plugin"). Refused with the code
     `codex-daemon` and the fix `NEW`. A process tree that names no `codex` ancestor refuses
     too: nothing then shows whose pane the ids are. The read is a small adapter function beside
     `codex_start`, which the open calls.
   - `skills/lem/stages/new.md`, "Open the task", step 4: on his `here`, when `lem session talk`
     refuses (the thread does not read), say its `why` in one line and take step 5's fallback:
     `lem session open SLUG --why new`, with the talk left to the new session by hand (the
     refusal's own fix). His answer then has no proof that reads: log the place
     `lem decisions log SLUG --by lem --what "where the shape runs" --chose new --why "his here;
     this thread does not read: WHY"`, never `--by owner`. Criterion 2, step 3. A stage text:
     no test, as `AGENTS.md` says for a stage file.
   - `skills/lem/harness/codex.md`, "The owner and the terminal": one bullet, "A here shape": the
     open reads this thread's rollout by `CODEX_THREAD_ID`; a thread of the shared daemon is
     refused (start `codex --no-daemon` for a here shape), and on a refusal the task opens in a
     session of its own.
   - Tests: a Codex caller's open writes the line `agent: codex` with the thread's id and rollout,
     and the open act of its pane; a child thread, a thread with no rollout and a caller under the
     daemon are refused with the fix `lem session open SLUG --why new` and write nothing; a
     Claude caller's open writes what it writes today (criterion 3: `test_here_session.py` and
     `test_here_open.py` already hold the Claude path, and stay green unchanged).
   - `shape_place.py` does not change: for a Codex caller `talk_model` finds no Claude Code
     transcript and gives no model, so the line is the plain "Shape SLUG here or in a new
     session? (here/new)", as for any caller whose transcript does not read.
2. **Only the shape's own thread proves his yes or No to the criteria and his answers to the
   shape's questions.** Serves criterion 2 (its steps 1 and 2). Tests first: the rows of
   `test_criteria_3_and_5_his_typed_word_counts_by_the_task_the_session_holds_and_its_moment` in
   `tests/unit/owner/test_owner_word.py` give the form.
   - `src/lem/app/owner/word.py`, `Act`: a new field `held: bool = False`, "the act needs a
     session that holds its task". `asked.criteria` (his yes or No) and `asked.question` (his
     answer to a question of the talk, `lem ask took`) set it. A call's value, kept in no record,
     like `reads` and `note_proves`.
   - `src/lem/app/owner/word_typed.py`, `standing_word`: when the session holds no task and the
     act is `held`, refuse with a new code, `owner-word-no-task`, whose `why` says that this
     session holds no task and its words prove no `act.what`, and whose fix names the task's
     session, `--reply ID` and, for the criteria, `--source page`. Every other act keeps today's
     rule: a merge's standing word, and the moment for the rest. The decisions of the open, which
     `new.md` steps 2, 3 and 5 log `--by owner` from his session that holds no task
     (`decisions.owner_word.act_of`, kind `question`), and a start again (`again_word.act_of`)
     do not set it. The row `no-task-stop-after` stays green.
   - `lem decisions log` gets the switch `--task-session`: "a decision of the interview, which
     only the session that holds the task proves". `decisions/owner_word.act_of` sets `held` on
     the act when the call passes it, through `Logged` or one more argument; no record keeps it.
     `skills/lem/stages/interview.md`, step 2, passes it on each of its own `--by owner` logs
     typed with `--typed` (careful or not, the stop after the plan, brainstorm first or the
     interview, and the logs that say "as above"). His corrections of `stages/correct.md`, the
     open's decisions of `stages/new.md`, the brainstorm's pick, the split, a breaker and a start
     again do not pass it, and keep today's rule. An older app that does not know the switch
     gives the older app's line. The four: the failure is an interview answer saved from a
     session that holds no task; the input is an agent in such a session that runs step 2's log
     for the task; it is rare, and was traced in code, not seen; without it, criterion 2's first
     sentence does not reach the interview's answers. It holds only when the agent takes the
     interview's text, since a correction saves "careful" with the same command and no switch.
     The ladder's pick on plan talk question 3, at the dialectic.
   - `src/lem/hooks/here.py`, `names`: when the open names a `pane_id` and the hook's
     environment has `AGTERM_PANE_ID`, the pane matches by that token, as `seen.side_of` matches
     it; else by the side, as today. A thread started in a new pane of the same agterm session
     after agterm moved the shape's terminal then finds no task, and its start hook writes no line
     of `sessions.jsonl` that would make it hold the task. The shape's own thread keeps its
     token, and its `/clear`, compaction and resume still go on record. Standard library only.
   - `src/lem/app/owner/word_typed.py`, `recorded`: a task's `sessions.jsonl` line counts for
     the session only while the task's carrier open (`log.carrier` of `log.read`) names the
     line's agterm session (`SessionLine.pane`, by `log.same`). A line with no such carrier, or
     with no `pane`, makes the session hold nothing by that line; `LEM_TASK` and the placing marks
     hold a task as today. So a line that a stopped here open left before its open act, and the
     line of a here thread after the shape let it go (`closing.released`), prove nothing. The
     second is the defect of
     `docs/backlog/a-session-that-once-ran-a-here-shape-refuses-the-owner-s-typed-word-for-a-new.md`,
     which this task removes with its fix. The docstring of `word_typed.py` says the new rule.
     The ladder's pick on plan talk question 2, at the dialectic.
   - Tests: a here thread's line proves its yes while its here open carries the task; the same
     line after a close of that session proves nothing (`owner-word-no-task` for the criteria),
     and a `new` decision for another task from it is no longer refused as `owner-word-other-task`;
     a line with no open act on record proves nothing.
   - `skills/lem/SKILL.md`, "His word carries its proof": the sentence "A session that holds a
     task proves only an act of that task." gets its second half: a session that holds no task
     proves no yes or No to the criteria and no answer to a question of the talk or of the interview.
   - Tests: a session of no task, his `Yes` typed after the ask, act `criteria`: refused with
     `owner-word-no-task`; the same for `asked.question` and for a decision logged with `--task-session`; a decision of the open logged from a
     session of no task still proves; two Codex threads, the first with the here line on record:
     his `Yes` in the first proves the criteria, his `Yes` in the second is refused; the hook in a
     new pane on the shape's side with another token finds no task, and with the open's token
     finds it; a line the mailbox queued into the first thread proves nothing (today's
     `test_his_answer_typed_in_a_codex_leads_terminal_proves_his_word_and_lems_line_does_not`
     holds it; the tester adds no case for it unless that test does not fail on a break).
3. **A live check of both paths, in a throwaway repository.** Serves criteria 1, 2 and 3. No
   tests: it runs the real programs once and reports what it saw. A builder, after tasks 1 and 2,
   with the branch's app (`.venv/bin/lem` of the worktree first on the `PATH`):
   - in a scratch agterm session it starts itself, a Codex CLI thread A (`codex --no-daemon`) in
     a throwaway repository onboarded with `lem init`: `lem task open`, `lem session open --why
     here` from A, and the line of `sessions.jsonl` and the open act it wrote;
   - a question of the talk put with `lem ask put`, his answer typed in A proves `lem ask took
     --typed` there;
   - the criteria's ask put once, and while it waits, the same `Yes` typed in a second Codex
     thread B of another agterm session: `lem criteria approve SLUG --file FILE --typed "Yes."`
     (`FILE` the criteria the ask showed) run in B is refused with `owner-word-no-task`, and the
     ask still waits (`lem ask show`); then the same command with the `Yes` typed in A proves it
     there;
   - the fallback of criterion 2, step 3: `lem session open --why here` for a second throwaway
     task from a thread the shared daemon runs (`codex` with no `--no-daemon`, where the
     installed codex-cli starts one) is refused with `codex-daemon` and writes nothing; its `why`
     is the one line the stage says, and `lem session open SLUG --why new`, the refusal's fix,
     opens the task's own session, which `agtermctl tree --json` lists;
   - after the yes, `lem task move SLUG building` (`skills/lem/stages/start.md`, step 3), since
     the approval leaves the task in `shaping` and `handing.py` refuses a hand-over in the same
     phase;
   - `lem session next` from A, then the `lem session close` line it prints
     (`handing.handed`): the acts file shows the release of A
     (`closing.released`) and the open of the build's session in phase `build`; `agtermctl tree
     --json` shows A with its first name and still open, its thread still at its prompt;
   - the same open, answer, approval and hand-over in a Claude Code session, for criterion 3;
   - then it drops the throwaway task, closes each session it started, and removes the
     repository, so that nothing it made stays.
   When agterm, Codex or a login refuses a step, the report names the step and its words, and the
   lead logs that the step was not verified live.
4. **The Codex guide says how a here shape starts.** The documentation task, the writer's.
   `docs/codex.md` does not say that a shape in the owner's own Codex thread needs a thread outside
   Codex's shared background server: `codex --help` (codex-cli 0.178.0) says a plain `codex` joins
   that server when it runs, and task 1's open then refuses with `codex-daemon`. The page gets the
   step: start Codex with `codex --no-daemon` in agterm to answer `here`, and what the developer
   sees when the open refuses (the task opens in a session of its own). Added after task 1's
   report, which saw the gap.

## Decisions of the plan

- **The agent of the caller is `identity.codex(environ)`.** It is the rule `lem session talk` and
  the Inbox address already use: a Codex thread's id and no Claude Code session id. A shell with
  both ids reads as Claude Code, as everywhere else in Lem.
- **The proof rule narrows for the criteria and the talk's answers, by a mark on the act.**
  Criterion 2 says that only his replies from the correct thread prove what he typed, and the
  shape's typed replies are his yes or No to the criteria and his answers to the talk's questions.
  The kind `question` cannot carry the rule: the open's decisions (`new.md` steps 2, 3 and 5) use
  it and are logged from his session that holds no task, and a start again may run where the
  task's session is not. So `Act.held` marks the two acts, and the interview's own decision logs mark it with `--task-session` (plan talk, question 3, at the dialectic). The review's stop and a breaker keep
  the row `no-task-stop-after`. Rests on: the criterion's own words and the callers of `word.Act`
  named here (plan talk, question 3).
- **The hook matches the shape's pane by its token.** `hooks/here.py` matched by side alone, so a
  new thread in a pane that took the shape's old side, after agterm moved the shape's terminal,
  went on the task's record and held the task (plan talk, question 2). Rests on: the open's
  `pane_id`, which `seen.side_of` already uses for the same move.
- **A session line holds its task only while the task's carrier open names its session.** A line
  alone let a here thread that a stopped open left behind prove a later Yes, and kept the old here
  thread tied to its task after the shape (plan talk, question 2; the ladder's pick at the
  dialectic, with both personas for it). Rests on: criterion 2 and `log.carrier`.
- **A Codex thread of the shared daemon takes no here shape.** Its commands carry the ids of the
  pane that started the daemon (plan talk, question 5). Rests on: the mailbox recipe's
  `is_codex_daemon` and `harness/codex.md`, "The launch and the plugin".
- **The shape's line names no model for a Codex caller.** No criterion asks for a model or agent
  comparison, and `talk_model` already gives none for a caller with no Claude Code transcript
  (plan talk, question 7).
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

## Plan talk

Who argued the plan:

- Reviewer: Codex, GPT 6.3 Astra at high effort, as its pane's status line showed it (seat
  `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, this machine's choice).
- Defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed it.
- Different families.

The say-back agreed with the criteria and the code, so there is no question 1. The list:

2. **Does a session line alone prove that a thread took the here task?** Design choice.
   - Repaired at the cause for the pane move (e2ea6fd52): `hooks/here.py`, `names`, matches the
     open's `pane_id` token, as `seen.side_of` does.
   - Open: a stop between `sessions.append` and `log.reached` in `opening_here.opened_here`.
     `log.reached` waits for `task.lock`. Then the owner's click on the board can open B
     (`board/acts/going.py`, `gone_to`), and A's line still lets a later Yes in A prove B's
     criteria (`word_typed.recorded`). The reviewer traced this in code and did not test it live.
   - The defender's position: the input is not realistic, and A is the thread where he chose here
     for this task. A check of each line against the carrier open would be an addition, unpriced.
   - Step 5 of `stages/plan.md` decided it (decision 4, by the dialectic): a line holds its task only while the carrier open names its session (task 2, 74c5ae111). The gate held it, the lead kept A, both personas chose B, the antithesis found no break.
3. **Do the interview's own decisions need the shape's thread?** Design choice.
   - Repaired (e2ea6fd52, root): `Act.held` binds his yes or No to the criteria and his answers
     to the talk's questions to the session that holds the task.
   - Open: `interview.md` step 2 logs his careful answer by `lem decisions log --by owner`, and
     `decisions/owner_word.act_of` gives it the same unmarked act as the open's decisions, which
     `new.md` steps 2, 3 and 5 log from his session of no task.
   - Step 5 decided it (decision 5, by the dialectic): the interview's own `--by owner` logs pass `--task-session` (task 2). The gate held it, the lead kept A, both personas chose C, the antithesis found no break.
4. **How does a thread Lem cannot read reach the fallback of criterion 2, step 3?** Design
   choice.
   - Repaired (e2ea6fd52): the story names the refusals and which step meets them first.
   - Open: a thread whose first turn `codex_start.typed_first` cannot attest fails at step 4 of
     "Open the task" with `talk-from`, and that step has no route to step 5's open with
     `--why new`.
   - Step 5 decided it (decision 3, by the gate, checkable against criterion 2, step 3): step 4 of the open takes a here refusal to `--why new` (task 1, 7d0c5da31).
5. **What binds the rollout to the pane under Codex's shared daemon?** Settled: the open refuses
   a thread of the daemon (`codex-daemon`), by the mailbox recipe's `is_codex_daemon`. The
   reviewer called it a layer over the decision that the pane comes from the environment
   (`terminal_agterm.AgtermTerminal.here`, `opening_here.caller_of`). Settled by the two, not
   checked by the review.
6. **What does task 3 check?** Design choice.
   - Repaired (e2ea6fd52): it now checks the shared pending ask, a talk answer, the daemon
     refusal and the release.
   - Open: `lem criteria approve` needs `--file`. The fallback check stops at the refusal. The
     task stays in `shaping` after the approval until `start.md` step 3, so `lem session next`
     refuses the same phase before then.
   - Step 5 decided it (decision 2, by the gate, checkable): task 3 names `--file`, checks the fallback's line and session, and moves the task to `building` first (ce9c4715f).
7. **Which model line does a mixed-agent caller see?** Settled at the cause: the plan drops the
   change to `shape_place.py`, so a Codex caller sees the plain line, as any caller whose
   transcript does not read sees it today. Settled by the two, not checked by the review.

Mechanisms that repairs added:

- `hooks/here.py` token match: at the cause, on existing code (`seen.side_of`).
- `Act.held`: at the cause. It changes the decision "the proof rule narrows only for the criteria"
  and rests on criterion 2.
- The `codex-daemon` refusal: a layer over the decision that the pane comes from the environment.
  It rests on existing code (`opening_here.caller_of`) and on the mailbox recipe's
  `is_codex_daemon`.

Raised, not argued: none.

Unpriced additions in the talk: a check that each `sessions.jsonl` line matches the carrier
open's agterm session (question 2). The ladder priced it after the talk and picked it.

What changed in the plan:

- Task 1: the daemon refusal; the harness bullet; no change to `shape_place.py`.
- Task 2: `Act.held`, the hook's token match, and their tests.
- Task 3: rewritten.
- "The story": the failure paragraphs.
- "Decisions of the plan": four decisions changed or added.
