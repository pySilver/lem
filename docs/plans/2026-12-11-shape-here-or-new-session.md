# Shape a task here or in a new session

careful: yes, because the owner called it careful (2026-12-11 17:41 UTC), and it reaches four topics: "Lem writes over something of the developer's" (Lem's close and rename of a task's session would reach his own session), "A task's record is lost or wrong" (the session acts every reader takes as the task's session), "A change bends a ruling of the owner" (the ruling on a session of its own), and "A decision that is the owner's is taken without him" (his here or new).

## Acceptance criteria

Size: full, because the change reaches the open of a task, the session record that every reader of a task's session takes, the hand-over at the end of the shape, and a ruling of the owner.

1. `/lem new WORDS`, typed in a session that shapes no task, asks one line before any other question: "Shape SLUG here or in a new session? (here/new)", with `here` first as Lem's guess. Lem reads no size of the context and no count of turns for it. When the model of his session, as its transcript gives it, is not the model of `seats.session`, the same line names both and tells him to switch with `/model` before he answers; the effort is not compared. Example: in a session on `claude-sonnet-5-5` where the owner talked about releases, with `seats.session` at `claude/opus:high`, `/lem new auto release on merge` asks "Shape auto-release-on-merge here or in a new session? Your session runs claude-sonnet-5-5, the seat is opus: switch with /model first, or type new. (here/new)" before the type, the track or the careful question; in a session on opus the line has no model part.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_shape_place.py::test_a_session_that_shapes_no_task_is_asked_with_the_models_when_they_differ` in `tests/unit/sessions/test_shape_place.py`
2. His `here` runs the whole shape in his session: the questions on the task's form, an investigation, the interview, the criteria and his yes, with his talk as their context. For that time, his session is the task's session: `lem session list` gives its id for the task, and the board's row of the task links to it. Example: he answers `here`; the first line of auto-release-on-merge and its interview questions come in that same session, and `lem session list` gives that session's id for auto-release-on-merge.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_open.py::test_the_owners_session_is_the_tasks_session_for_its_shape` in `tests/unit/sessions/test_here_open.py` `tests/unit/sessions/here_world.py`
3. His `new` gives what `/lem new` gives today: the task's own session opens with his talk copied into `talk.md`, and his session goes on with its own work. Example: he answers `new`; a session named auto-release-on-merge opens with no focus, and his session shows the task's first line when it comes.
   - no test: the change is the stage text of `stages/new.md` only (on `new`, steps 4 and 5 as today); the app's path of a new session is today's code, and a stage file's test is a real task
4. After a `here` shape, the next phase opens in a new session, and his session stays open with its own name: Lem does not rename it and does not close it. A fast-track task asks its one line in his session, then its builder and its landing run in a new session. Example: he approves the criteria of auto-release-on-merge; a session named auto-release-on-merge opens for the lead, and his session keeps its name after he leaves it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_session.py::test_lem_renames_and_closes_no_here_session_of_the_owner` in `tests/unit/sessions/test_here_session.py`
5. During a `here` shape, his session takes Lem's wakes as a task's session does today, and when he closes it before the shape ends, the task waits as a task whose session is gone: the board shows "no session", and his click on the row opens a new session that goes on from the task's files. The shape runs on the model of his session; the brainstorm keeps its own seat, and the sessions after the shape use `seats.session`. Example: he closes his session before his yes; the board shows auto-release-on-merge with "no session"; his click opens a session that asks the interview's next question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_shape.py::test_a_here_shape_takes_wakes_and_hooks_in_its_own_pane_and_a_closed_one_reopens` in `tests/unit/sessions/test_here_shape.py` `tests/unit/sessions/here_world.py` `tests/unit/sessions/terminal.py` `tests/fakes/terminal.py`
6. Lem asks no "here or new" for an autonomous open (`--auto`), for the night, and for `/lem new` typed in a session that shapes a task or is a task's own session: the task opens in a new session as today. Example: `/lem new fix the report dates --auto` opens its session with no question; `/lem new export notes` typed in the session of auto-release-on-merge during its `here` shape opens a session of its own with no question.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_shape_place.py::test_a_session_that_shapes_a_task_is_asked_nothing` in `tests/unit/sessions/test_shape_place.py`
7. His answer is a decision of his on the task's record: `lem decisions list SLUG` holds "where the shape runs" with `here` or `new`, by the owner, and the pull request lists it. Example: after `here`, the decisions of auto-release-on-merge hold "where the shape runs: here, by the owner".
   - no test: its change is the stage text of `stages/new.md` that runs `lem decisions log SLUG --by owner --what "where the shape runs"`; `lem decisions log` and the pull request's list of decisions are code the branch does not change, and a stage file's test is a real task
8. Lem 0.4.29 reads the session record of a task shaped `here` and gives the session where the person typed `/lem new` as the task's session, and the new release reads every session record that 0.4.29 wrote. Example: a task shaped `here` on the new release; `lem session list` of 0.4.29 gives the id of the session where `/lem new` was typed.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_open.py::test_lem_0_4_29_reads_a_here_record_and_this_release_reads_what_0_4_29_wrote` in `tests/unit/sessions/test_here_open.py` `tests/unit/sessions/here_world.py`
9. The owner's ruling in `docs/rulings/rulings.md` (group "A task's session, and whether he is there") and the docs pages that say the same (`skills/lem/SKILL.md`, `docs/index.md`, `docs/flow.md`) say what the change makes true. The ruling reads: "**Each task lives in a session of its own from its build to its merge, and there is no Lem session; its shape runs where he typed `/lem new` or in a new session, by his answer to one question.** (2026-11-19, 2026-11-20, 2026-12-01, 2026-12-11)".
   - no test: the ruling's words are criterion 9's, which the owner approved; a test of a sentence's exact words is no test, `tests/unit/guides/test_rulings.py` already holds the bullet's form and its group, and the review reads the words against criterion 9

## How it works

The opener session asks the one line before it opens the task, and the answer decides where the
shape runs. The shape's end always hands over to a new session, and Lem never closes or renames
the owner's session.

```mermaid
flowchart TD
  A["/lem new WORDS"] --> B{"Autonomous, the night, or typed in a session that shapes a task?"}
  B -->|"yes"| N["The task opens in a new session, as today"]
  B -->|"no"| Q["One line: here or new session, with the model part when the models differ"]
  Q -->|"new"| N
  Q -->|"here"| H["His session is on record as the task's session, and the shape runs there"]
  H --> E{"How does the shape end?"}
  E -->|"his yes, a complete request, the fast track's line"| S["A new session takes the next phase"]
  E -->|"answered, dropped, queued"| R["The record lets his session go"]
  S --> K["His session keeps its name and stays open"]
  R --> K
```

The record of the session (`session-acts.jsonl`) gets an open act of today's kind, with `why:
here`, the owner's agterm session and its pane. Each reader of the task's session takes it as
the task's session while the shape runs. When the shape ends, Lem's close of that session puts
the close on record and never closes the terminal. From then on his session carries the task no
more (`log.carrier`): the hand-over's open is newer, or, with no hand-over, a here open that a
later close of the same session follows carries nothing. The newest open on record
(`log.newest_open`) still names it, for the readers that ask where the task's sessions ran.

## Tasks

1. **The record of a `here` session, and what Lem does to it.** The open act takes `why: here`
   (a constant beside the act kinds) and a new key `pane` (`left` or `right`, from
   `AGTERM_PANE`), a key that 0.4.29 skips (`records/base.py`: `Frozen` sets no
   `forbid_unknown_fields`). `log.newest_open` keeps its meaning, the newest open on record. A
   read beside it, `log.carrier`, gives the session that carries the task now: the newest open,
   but none when that open is a here open that a later close of the same session follows. Each
   reader that asks which session carries the task now takes `carrier`: `waking.py`,
   `listing.py`, `guard_look.py`, `guarded.py`, `waiting.py`, `opening.open_session`,
   `app/owner/sessions.py`, `board/acts/going.py`, `board/acts/jump.py`,
   `addons/inbox/live.py` and `addons/inbox/move_step.py`. A reader that asks where or in which
   phase the task's sessions ran keeps `newest_open`: `placing.workspace_of`,
   `placing.repository_newest`, `opening_unread.logged_phase` and `handing.newest_of`. So a
   queued task whose here session was released still opens its next session in the workspace
   where it ran. `lem session close` of a here session
   puts the close on record at once and never closes the terminal, whatever its `--why` and
   `--when-unselected` (`closing.py`, `once`), and its outcome says that the session stays
   (`kept`), and removes the file `here/AGTERM_SESSION_ID` of task 4. Lem renames no here session: the two places that rename a task's old session,
   `handing.handed` (`SLUG · handed off`) and `guard_steps.tell_replaced` (`SLUG · replaced`,
   when the guard restarts a stopped task, for example a here investigation in `building`), take
   one helper that skips the rename for a here open. `tell_replaced` still sends `lem: SLUG
   replaced`, which the session answers with the close that keeps it ("A wake-up" of
   `prompts/session.md`); the guard's fresh open is newer, so his session carries the task no
   more. `lem session next`'s close line keeps working through that close. The pane the open
   names is the pane of every read and send of that session: the terminal port gives a
   session's foreground by pane (agterm's tree gives `foreground` for the left pane and
   `splitForeground` for the right one; `adapters/agterm_tree.py`, `Node.ground`), and `tell`,
   `seen.Seen.carries`, `listing.entry`, `guard_look.py`, `unheard.unheard_of`,
   `AgtermLooks.waiting` and `board/acts/going.carried` read the pane the open names. An open
   with no pane reads the left pane, as today. The open also names that pane's stable token
   (`pane_id`, agterm's `AGTERM_PANE_ID`), and each of those reads takes the pane that holds the
   token now (`seen.side_of`, the port's `slot`): agterm moves a terminal from the right pane to
   the left one when the left one's shell exits, and both ways at a swap (review 1). So a shape
   typed in the right pane is live while Claude Code runs there, whatever the left pane holds. A `queue` wake counts as the queued
   task's turn only while no close of the woken session follows it on record
   (`board/duties/wakes.py`, `since`, which `board/duties/queue.py`, `given`, asks): when the
   board woke his here session in the seconds between the queue's read and the close that
   releases it (`stages/new.md`, step 7), that wake is no turn, and the next tick opens a new
   session, since `log.carrier` gives none.
   Criteria 4, 5, 8. Files: `src/lem/app/sessions/acts.py`, `log.py`, `closing.py`,
   `handing.py`, `guard_steps.py`, `waking.py`, `seen.py`, `unheard.py`, `src/lem/ports/terminal.py`,
   `src/lem/adapters/agterm_sessions.py`, `src/lem/adapters/agterm_tree.py`,
   `src/lem/board/duties/wakes.py`,
   each reader of `log.carrier` named above, and the test doubles of the terminal port. Tests first: the rules of criteria 4 and 8 are
   plain facts of the record (an act line in, a session out; a close asked, no terminal close),
   and a red test tells the builder each one.
2. **`lem session open SLUG --why here`: his session becomes the task's session.** A new `why`
   of the open command (`cli/session/open.py`, `Why`). It refuses when the caller runs in no
   agterm session, when the caller is a task's own session (`LEM_TASK`, or the session that
   carries a task in its shape), and when the task already has an open on record. It reads all
   that the two records need before it writes any (the caller's agterm id, its name as agterm
   gives it, its workspace and its pane; `CLAUDE_CODE_SESSION_ID` and its transcript by
   `claude_talk.own_transcript`), and refuses before any write when one of them does not read;
   the stage then says the refusal and opens the task as `new` (task 5). Else it writes
   `session.md` with `opened because: here` (`brief.py`), and puts on record, in this order and
   at one moment, a line of `sessions.jsonl` for the caller's Claude Code session (its id, its
   transcript path, source `startup`, the agterm id) and the open act of task 1 (the caller's
   agterm id, its name, phase `shape`, its workspace, its pane), then the file
   `here/AGTERM_SESSION_ID` of task 4. The line at the open's moment
   is what the Inbox takes for a reply (`addons/inbox/live.py`, `claude_of`, a line at or after
   the newest open). A stop between the two writes leaves a line with no open, which nothing
   reads as the task's session, and the same command again writes both (plan talk, question
   11). It launches nothing, renames nothing and
   prints no `then`. Its `say` tells the session to read `session.md` and follow it. A here
   session's transcript is the owner's own before and after the shape, so the scan reads it only
   within the shape: the entries whose `timestamp` is from the here open's moment to the close of
   that session on record, or to now while there is none (`addons/scan/transcripts.py`,
   `counted` and the read of its entries); a line whose agterm id no here open names reads as
   today. The retro's read takes the same window (task 5, `stages/learn.md`) (plan talk,
   question 7). Criteria 2, 5. Files: `src/lem/cli/session/open.py`,
   `src/lem/app/sessions/opening.py` (or a module of its own beside it), `brief.py`,
   `src/lem/adapters/claude_talk.py`, `src/lem/addons/scan/transcripts.py`. Tests after: where the
   refusals and the two records sit is the builder's shape.
3. **`lem session place SLUG`: the one line, or none.** A command that the opener runs before
   `lem task open`, with the slug only. It prints whether to ask (`asks`) and the line. No ask
   when the caller runs in no agterm session, has `LEM_TASK`, or is the session that carries a
   task in its shape that has not ended (`log.carrier` of that task, task 1). The
   line is "Shape SLUG here or in a new session? (here/new)"; when `seats.session` names a model
   and the model of the newest assistant turn of the caller's transcript is not that model, the
   line is the one of criterion 1 with both names. A seat that names a full id compares it
   whole; a seat that names an alias (`opus`) compares it as a word of the transcript's id
   (`claude-opus-5-5`); a seat that names no model (`claude:high`) gives no model part. A
   bracketed suffix of either side (`opus[1m]`, the form of `seating.SEAT` that the launch line
   passes to Claude Code) goes before the comparison, so `claude/opus[1m]:high` compares as
   `opus` (plan talk, question 13). A
   transcript that does not read gives no model part, and says so in the result. Criteria 1, 6.
   Files: `src/lem/cli/session/` (a new verb, and `verbs.py`), a rule module in
   `src/lem/model/` or `src/lem/app/sessions/`, the transcript's model read in
   `src/lem/adapters/claude_talk.py` (or beside it). Tests first: the place rule takes facts and
   returns a line, and a red case tells the builder each branch.
4. **The hooks find the task of a `here` session.** With no `LEM_TASK`, `hooks/where.py` finds
   the task from `AGTERM_SESSION_ID` and `AGTERM_PANE`: the task of the checkout's state that
   `log.carrier` gives as a here open of that session and that pane (task 1), read with the
   standard library from each task's `session-acts.jsonl`. A Claude Code chat in the other pane
   of the same session finds no task: it writes no line into the task's `sessions.jsonl`, so the
   Inbox never takes its id for a reply, and gets no handoff after its compaction (plan talk,
   question 4). So the `session-start` hook writes
   the line of a `/clear`, a compaction and a resume of his Claude Code session, and gives the
   task's record and handoff back after a compaction (`hooks/session.py`, `hooks/precompact.py`),
   and the version guard treats his session as the task's while the shape runs (`__main__.py`).
   The load fence holds in a here shape too, since an investigation runs a test
   (`prompts/investigator.md`, step 1) from a subagent of his session, which has no `LEM_TASK`.
   `lem session open SLUG --why here` (task 2) writes an empty file named by the caller's agterm
   id, `here/AGTERM_SESSION_ID` in Lem's home (`hooks/marker.py`, `home_of`), and the close that
   releases the session (task 1) removes it. The shell line of `hooks/run` starts the app for
   `load-fence` when `LEM_TASK` is set or that file is there, and the Python hooks read the acts
   files only in a session with `LEM_TASK` or that file. The file decides nothing: the acts file
   gives the task, as above, and a file left behind (his session closed before its release)
   costs one start of the app for each Bash call of a session with that agterm id, which agterm
   gives no other session (plan talk, question 3). Criterion 5. Files: `hooks/run`,
   `src/lem/hooks/where.py`, `src/lem/hooks/session.py`, `src/lem/hooks/precompact.py`,
   `src/lem/hooks/load_fence.py`, `src/lem/__main__.py` where it calls `where.slug_of`. Tests after: the hook's read of the
   acts file is shaped by `where.py`.
5. **The stage texts.** `skills/lem/stages/new.md`, "Open the task": after the slug, `lem
   session place SLUG`, and when it asks, the one line in the terminal before any other question
   (a line of the opener, not of `ask-owner`: no task exists yet); then `lem task open`, then
   `lem decisions log SLUG --by owner --what "where the shape runs" --chose here|new --why ...
   --words "HIS ANSWER"`; on `new`, steps 4 and 5 as today; on `here`, step 4 as today (the
   talk into `talk.md`), so that a session that goes on from the task's files after he closes
   his reads the talk that led to the ask (criterion 5; plan talk, question 9), then `lem
   session open SLUG --why here`, and this session reads `session.md` and follows it; when that
   open refuses, say its `why` in one line and go on as on `new` (plan talk, question 11). No line for
   `--auto`, the night (`stages/night.md`) or a task's session. `skills/lem/prompts/session.md`:
   `opened because: here` takes the path of `new`; "A change of phase", step 5, in a here
   session: the close keeps the session, say the `say`, and the session is the owner's again;
   "First": words he types in his session after the hand-over that are not about the task are
   his work, and only words about the task get the line of where it goes on. The ends of a shape
   that close the task's session today keep his session through task 1's close and need no other
   step: an answer, a drop, a queue (`new.md` step 7, `investigate.md`, `correct.md`). Two ends
   change in a here session: a complete request's read hands over to a lead in a new session with
   `lem session next` in place of "This session is the lead" (`new.md` step 8, `start.md`), and
   the fast track hands over after its one line (`start.md` step 4) to a session of the phase
   `fast`: after his answer is logged and the read again lifted the hold, before the move of step
   3 and the builder. The new session goes in where a queued fast task goes in ("A queued task",
   step 3, of `prompts/session.md`): `prompts/session.md`, "The fast track", sends a session of
   the phase `fast` that opened by a hand-over from the shape to `stages/start.md`, whose step 4
   finds his answer on record, asks nothing, and starts the one builder; never the fast track's
   step 1 or step 7 of `new.md` again (plan talk, question 10). `skills/lem/stages/learn.md`, "retro", step 2: a transcript of a here session is
   searched only within the shape, as task 2 says for the scan (plan talk, question 7).
   Criteria 1 to 7. Files: `skills/lem/stages/new.md`, `start.md`, `investigate.md`,
   `night.md`, `correct.md`, `learn.md`, `skills/lem/prompts/session.md`, and
   `skills/lem/harness/claude-code/task-session.md` where it says what a task's session is.
   No test: a stage file's test is a real task.
6. **The documentation (the writer).** `docs/rulings/rulings.md`: the bullet "Each task lives in
   a session of its own, from its shape to its merge" takes the words of criterion 9, word for
   word. `skills/lem/SKILL.md`: its description, "One session for each task" ("It carries the
   task from its shape to its merge, and no session holds two tasks") and the row of `new`.
   `docs/index.md` line 108 and `docs/flow.md` line 8: a request opens its task, and its shape
   runs in this session or a new one, by one question. `skills/lem/harness/README.md`, the row of
   `open-task-session`, where it says a task's own session is one `lem session open` starts. Each
   other page of `docs/` that says a task's shape always runs in a session of its own. Criterion
   9.

## Plan talk

Who argued the plan:

- The reviewer: Codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml` on origin's
  main; its pane's status line showed "GPT 6.2 Sol high". It sat alone, with no stand-in.
- The defender: Claude Code; its pane's status line showed "Opus 5.5" and "high".
- Two families, so not the same family.

The talk had 7 turns and 14 questions, within its bound of 58. The turns are in `talk-turns.md`
in the task directory.

### The list, and how each question ended

1. **The guard's restart renames his session `SLUG · replaced`.** Settled: Lem renames no here
   session, `handing.handed` and `guard_steps.tell_replaced` take one helper that skips the
   rename (073ad65ea). Settled by the two, not checked by the review.
2. **A 0.4.29 app can close his session.** Design choice. The reviewer: a checkout's
   `.venv/bin/lem` at 0.4.29 first on the PATH beside the newer Homebrew app passes
   `version_guard.answers` (`own_close`) and reaches the old `closing.once`. The defender: only
   the newer app writes a here open (`lem session open --why here`, `lem session place`), and a
   0.4.29 app with the newer plugin refuses all but the hand-over, so the old writer needs two
   installs of Lem on one Mac (the plan's first decision). The ladder's decision is under "The ladder's decisions".
3. **A here investigation's test runs outside the load fence.** Repaired (c5823c9f6,
   b1f07df01): the file `here/AGTERM_SESSION_ID` in Lem's home lets the shell line of
   `hooks/run` start the load fence. Then a design choice. The reviewer: the open act is written
   before the file, so a stop between them leaves a shape the fence skips, and a retry refuses;
   a background close's start does not prove its record. The defender refuted the race of two
   tasks in one session (the release is on record at once, in the same turn as `lem session
   next`) and had no refutation of the order. The ladder's decision is under "The ladder's decisions".
4. **Both panes of one session claim the shape.** Settled: the hooks match `AGTERM_PANE` to the
   open's pane (ea4351a3e). Settled by the two, not checked by the review.
5. **The left pane decides whether a right-pane shape is live.** Settled: the pane of the open
   is the pane of every read and send, with `splitForeground` for the right pane (27dd8bf2d).
   Settled by the two, not checked by the review.
6. **A queued task loses its turn when the release follows the wake.** Repaired (dbc225102): a
   `queue` wake that a close of its session follows is no turn. Then a design choice. The
   reviewer: the close can land between the carrier read in `waking.sent` and `log.reached`, so
   the wake follows the close and still counts; not measured. The defender: that window is one
   agtermctl send inside a window of seconds that was already rare. The ladder's decision is
   under "The ladder's decisions".
7. **The scan and the retro read his own work as the task's.** Repaired (aea0497c7): they read a
   here transcript only from the here open to the close of the session. Then a design choice.
   The reviewer: a board click after he closes the terminal opens a replacement with no close of
   the old session (`board/acts/going.py:fresh`), so a later resume stays in the window; two
   tasks shaped in one transcript get one task (`addons/scan/counting.py:spots_of`). The defender
   had no refutation. The ladder's decision is under "The ladder's decisions".
8. **A `/clear` records an id with no task context.** Settled as refuted: `hooks/session.py`
   gives context only after `compact`, in a task's own session today too, and criterion 5 asks
   for parity. Settled by the two, not checked by the review.
9. **A recovery loses the talk that made `here` useful.** Settled: a here shape copies the talk
   into `talk.md` too (66aa81894). Settled by the two, not checked by the review.
10. **The fast session has no entry after his answer.** Settled: the new session goes in at
    `stages/start.md`, as a queued fast task does, and the hand-over comes before the move and
    the builder on every branch of step 4 (3aad33eb2). Settled by the two, not checked by the
    review.
11. **The two writes of the here open.** Repaired (aea0497c7): read all first, the line before
    the act, one moment. Then a design choice. The reviewer: a stop before the act leaves a
    `startup` line that `adapters/harness_claude.py:logged` reads as an ordinary task transcript
    (task 2's own text), and the refusal path opens a new session while "here" is his decision on
    record. The defender had no refutation. The ladder's decision is under "The ladder's decisions".
12. **A released session loses the task's workspace.** Settled: `log.newest_open` keeps its
    meaning and `log.carrier` is the read of who carries the task (7b1c3d0bb). Settled by the two,
    not checked by the review.
13. **A seat `opus[1m]` gives a false model warning.** Settled: a bracketed suffix goes before the
    comparison (4cc5a97a7). Settled by the two, not checked by the review.
14. **A ticket with no tracker asks before the place line.** Design choice. The reviewer:
    criterion 1 says "before any other question". The defender: the approved line names SLUG,
    which `stages/new.md` step 2 makes from the ask, and with no tracker the ask is not known; a
    line of another text would change an approved criterion. The ladder's decision is under "The ladder's decisions".

### The ladder's decisions

Each design choice climbed the ladder after the talk (`stages/plan.md`, step 5), and each kept the
plan as the talk left it, so the plan's text did not change for them. The decisions are on the
task's record (`lem decisions list shape-here-or-new-session`):

- Question 2, decision 5, by the gate (checkable): the two-release rule of `AGENTS.md` and
  criterion 8 rule out a form 0.4.29 does not read.
- Question 3, decision 6, by the gate (decided): the owner's rulings on the counted place and the
  30-minute limit of a test run (2026-12-10) rule out a here shape with no load fence. The judge
  named a write order inside the kept decision, the file before the open act, so that a stop
  between them leaves a file with no open and the same command again succeeds; the review before
  the pull request reads it as a claim.
- Question 6, decision 8, by the gate (checkable): no path of the stages closes a woken session
  while the task stays queued in the same wait, so the rule never opens a second session.
- Question 7, decision 9, by the dialectic: the personas split (the developer for the kept
  decision, the teammate against, both leaning), and the antithesis found no break; criteria 2 and
  8 and the retro ruling of 2026-12-07 hold it. A decision of the dialectic makes the pull request
  not green, so the owner reads it there. The judge of the gate named a repair inside the kept
  decision: a replacement session puts a close of the old one on record, and the scan reads a
  shared transcript once for each task within its own window; the review reads it as a claim.
- Question 11, decision 4, by the gate (cheap): a reverse costs one edit of the command and its
  stage text. The judge named a repair inside the kept decision: log "here" only after the open,
  and a retry that repairs an orphan line, or a scan that skips a line no open names; the review
  reads it as a claim.
- Question 14, decision 7, by the gate (cheap): the approved line names the slug, which needs the
  ask; the other option changes approved criterion 1.

### Mechanisms the repairs added

- The helper that skips a rename of a here session (question 1): sits on criterion 4; the
  reviewer: at the cause.
- The file `here/AGTERM_SESSION_ID` (question 3): it changed the decision "no marker file", which
  rested on the planner's choice only; the reviewer: at the cause.
- The read of a session's foreground by pane (question 5): it widened the decision on the pane of
  the open, which rests on criteria 2 and 5; the reviewer: at the cause.
- The rule that a `queue` wake a close follows is no turn (question 6): a layer over "A released
  session gets no wake", which rests on criterion 5 and `waking.sent`; the reviewer: layer over
  that decision.
- The window of a here transcript (question 7): a layer over "The open writes the
  `sessions.jsonl` line", which rests on `addons/inbox/live.py`, `claude_of`; the reviewer: layer
  over that decision.
- `log.carrier` beside `log.newest_open` (question 12): it changed task 1's new meaning of
  `newest_open`; the reviewer: at the cause.

### Raised, not argued

- A fresh Claude Code chat in the same pane after `/exit` inherits the active shape: task 4
  matches the agterm session and the pane, which do not change (task 4, `hooks/where.py`). The
  review before the pull request checks it as a claim.

### Refused as unpriced

None.

### What changed in the plan

- Task 1: `log.carrier` and its readers (12); no rename of a here session (1); every read and send
  by the open's pane (5); the queue turn rule (6); the release removes the file of task 4 (3).
- Task 2: the reads before any write, the line before the act (11); the file of task 4 (3); the
  scan's window (7).
- Task 3: `log.carrier` in the place rule (12); the bracketed suffix (13).
- Task 4: the pane match (4); the load fence through the file (3).
- Task 5: the talk copied on `here` (9); the fast session's entry (10); the refusal of the here
  open (11); the retro's window (7).
- Decisions of the plan: the release and the wake (12, 6), the pane (5), the hooks' file (3), the
  sessions line (11, 7), the model part (13).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim.

## Decisions of the plan

- **An open act of today's kind with a new `why`, not a new act kind** (grilling obstacles 1 and
  7). It rests on `log.read`, which skips a line it cannot decode: a new kind would be dropped by
  0.4.29 without a word, and criterion 8 needs 0.4.29 to give the session. The new key `pane`
  sits beside the old keys, by the two-release rule. A 0.4.29 that runs `lem session next` or
  `close` on a task shaped `here` on a newer release would rename or close his session; the input
  is not realistic: the owner's Mac takes each release first, and no step goes back a release.
- **Every end of a `here` shape keeps his session through one place, the close** (obstacles 2, 8,
  10). Today each end closes the task's newest session (`--why ended`, a queue's `--why
  handoff`, an answer); task 1 makes that close keep a here session and record it, so no stage
  needs a new branch for those ends, and `log.carrier` lets his session go after it.
- **His session after a `here` shape is no task's session** (obstacle 6). A here open that a
  later close of the same session follows carries nothing (`log.carrier`); the hand-over's open
  is newer. So the place rule of task 3, the board's jump (`board/acts/jump.py`) and a wake all
  see a released session as his. `log.newest_open` keeps its meaning for the readers of where
  the task's sessions ran (plan talk, question 12).
- **A released session gets no wake; a queued task's turn opens a new session** (obstacle 8):
  `waking.sent` reads `log.carrier`, which gives none, and opens a session. A `queue` wake that a
  close of the woken session follows is no turn (plan talk, question 6), so a wake that reached
  his session just before its release still leaves the turn to a new session.
- **The hooks find a `here` task by reading the acts files, once a file named by the agterm
  session says to look** (obstacle 3; plan talk, question 3, which changed this decision: it said
  "no marker file", and the load fence's shell line could then not hold a here investigation's
  test). The acts file is the one truth and gives the task; the file `here/AGTERM_SESSION_ID` in
  Lem's home only lets the shell line of `hooks/run` start the app, so a stale one costs app
  starts and never a wrong task. The read happens only in a session with that file, and reads
  one small file for each task folder: an unmeasured estimate of a few milliseconds for a
  hundred tasks.
- **The open writes the `sessions.jsonl` line for his Claude Code session, with source
  `startup`** (obstacles 4 and 14). `records/sessions.py` holds the sources as a fixed list, and a
  new one would make 0.4.29 skip the line; the Inbox reads only `source != "fork"`, the task and
  the moment. The line goes first and the open after it, at one moment, so that a stop between
  them leaves nothing that reads as the task's session (plan talk, question 11). The scan and the
  retro read that transcript only from the here open to the close of the session, since the
  owner's own work before and after the shape is in the same file (plan talk, question 7).
- **The model part compares a seat's model only when the seat names one, an alias as a word of
  the transcript's id, with a bracketed suffix such as `[1m]` left out on both sides** (obstacles
  5 and 11, Lem's read O5a and O11a; plan talk, question 13).
- **The line is the opener's, asked in the terminal before `lem task open`** (obstacle 12, Lem's
  read O12a): the question rule of `model/asks/place.py` is for a task's questions, and no task
  exists yet.
- **The pane of the open is the pane of every read and send of the session** (obstacle 13,
  Lem's read O13a; plan talk, question 5): a wake, the read of whether the session is live, and
  the read of its mail.
- **No change for a closed workspace** (obstacle 15). `placing.workspace_named` already falls
  back to the repository's newest session's workspace, and its refusal names the owner's fix:
  `lem session open SLUG` in a session of agterm in the repository.
- **The scan reads a shared transcript once** (obstacle 16, Lem's read O16b).
- **The ruling takes the approved words of criterion 9** (obstacle 17). Criterion 6 says when no
  question comes, and the ruling's words stay the ones he approved; Lem's read O17a would change
  an approved criterion, which is not the plan's to do.

## What it will not verify

- A real `here` shape with the owner at the terminal, end to end: it needs his session and his
  answers. The first task he shapes `here` after the release is that test.
- The model of a Codex session: Lem's harness for Codex has no task's session yet.

## The bar

None planned.
