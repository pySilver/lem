# A plan limit makes a task wait in its own pane, and Lem wakes that pane after the limit

careful: yes, because the change gives Lem's server its first act that types into a session, which bends the ruling on Lem's server ("A change bends a ruling of the owner"), the typed line passes the correction hook, which must not send it as the owner's words ("A developer's typed messages leave the machine without his yes"), and the change writes a new act into a task's session acts ("A task's record is lost or wrong"); the owner also called it careful (2026-12-11 17:03 UTC).

## Acceptance criteria

Size: full, because the guard, every session open that Lem starts by itself, the board's row and a ruling of the owner change.

1. When a task's session stops on the plan's usage limit, Lem keeps that one session and its pane, and does not start a second session for the task. The session of `review-rounds-stop-after-three` gets the 429 at 15:10; at 16:05 it is still the task's one pane.
2. While a session waits for the plan limit, Lem opens no session by itself, for any task of any repository on this Mac: not the guard's fresh session, a queued task's turn, a wake of a task with no live session, the open after a release of Lem, or the night. The owner's own `/lem new` still opens its session.
   1. At 15:10 a session gets the 429.
   2. At 15:20 `gift-note-in-export` lands, and `export-notes-in-order` is queued after it.
   3. `export-notes-in-order` gets no session until a try works (criterion 4).
3. Every 15 minutes Lem types one line into one pane that waits for the limit. A try that meets the 429 again changes nothing but that pane's newest line and the time of the next try.
   1. The session gets the 429 at 15:10.
   2. At 15:25 Lem types the line, and the pane shows the 429 again.
   3. The next try is at 15:40.
4. When another Claude Code session on this Mac works again after the 429, Lem tries at once, with no wait for the 15 minutes. When a try works, Lem types the line into each other pane that waits for the limit, and each task goes on in its own pane, with no second pane for any task.
   1. At 15:46 the owner's own session gets a reply from the model.
   2. Lem types the line into the pane of `review-rounds-stop-after-three`, and its turn works.
   3. Lem types the line into the 2 other waiting panes, and the queued `export-notes-in-order` gets its session.
5. Lem types only into a task's pane whose newest turn is the 429, one line for each try; it never types into the pane that has the owner's keyboard focus, and that pane gets the line at the next try after he leaves it. The pane of `board-small-visual-fixes`, whose newest turn ended with no error, gets no line.
6. The board's row of a task that waits for the limit says "waits for the plan limit since 15:10, next try 15:25". "Waits for you" shows no row for it, the Inbox gets no note, and the row never says "Its session does not answer".
7. A session that stopped for any other reason keeps today's guard: after 45 minutes with no sign of work it gets `lem: SLUG status`, and 10 minutes later a fresh session.
8. The ruling on Lem's server in `docs/rulings/rulings.md` says the owner's exception: the server types one line into a task's pane that waits for the plan limit, and into no other pane.
9. An open task whose session waited for the plan limit under this release still works under Lem 0.4.29, and 0.4.29 still sees every other step that this release recorded for the task.

## How it works

The owner's chart of the criteria:

```mermaid
flowchart TD
  A["A task's session gets the 429"] --> B["Lem opens no session by itself"]
  B --> C{"15 minutes passed, or another session works again?"}
  C -->|"no"| C
  C -->|"yes"| D["Lem types one line into one waiting pane"]
  D --> E{"Its turn works?"}
  E -->|"no, the 429 again"| C
  E -->|"yes"| F["Lem types the line into each other waiting pane"]
```

One look of the board's server, every 20 seconds (`board/duties/runner.py`, `TICK`), after the duties of every workspace:

```mermaid
flowchart TD
  A["The server reads the record of the wait, and each task's live pane in every workspace on its list"] --> B{"Is a pane in the record, or is a pane's newest turn the 429?"}
  B -->|"no pane"| C["No wait: the record of the wait is empty, and every open runs as today"]
  B -->|"one or more"| D["The record of the wait lists each waiting pane, its 429 and the next try"]
  D --> E{"Did the pane of the last try get a reply after it?"}
  E -->|"yes"| F["The wait ends: Lem types the line into each other waiting pane"]
  E -->|"no"| G{"A reply of the model after the last try, or 15 minutes since it?"}
  G -->|"no"| H["Nothing this look"]
  G -->|"yes"| I["Lem types the line into the pane that waited longest since its own last try"]
```

A pane gets the line only when Claude Code still runs in it and the owner does not look at it (its session is not the one agterm calls active); otherwise it waits for the next try.

## How it holds the load

Up to 32 panes may wait at once (the owner's approval, the talk's count of 2026-12-11). Each look reads each workspace's transcripts once for all its tasks: the map from a transcript to its task is made in one pass of the workspace's `sessions.jsonl` files and one read of each transcript's first prompt, never one pass for each task (the grilling's count: 479 transcripts in this checkout, so one pass for each of 32 tasks would open 15,328 files). Each pane's newest turn is read from the transcript's end (`claude_tail`), which stops at the first record that decides. The read of "another session works again" opens only the transcripts under Claude Code's `projects` folder whose file changed after the newest try or 429, and reads each from its end until a record older than that moment. A try types one line into one pane; the try that works types one line into each other waiting pane in the same look, so 32 panes get 32 lines in one look and no pane gets two.

## Tasks

1. **The transcript says when a turn ended on the plan limit, and when a model replied.** Serves criteria 1, 4 and 5. Tests after: the shape of the read (which record, which keys) decides where its cases belong.
   - `src/lem/adapters/claude_transcript.py` (`Entry` reads `isApiErrorMessage`, `error` and `apiErrorStatus` beside its keys; `Message` reads `model`). A record is the plan limit when `isApiErrorMessage` is true and `error` is `rate_limit` or `apiErrorStatus` is 429 (the record of transcript `0170f481-…`, 2026-12-09T01:49:22Z, holds all three, with `model: "<synthetic>"`).
   - `src/lem/adapters/claude_turns.py` and `src/lem/adapters/claude_tail.py`: the newest turn of the main thread gives, beside `ended`, the limit when the record that decides it is such a record: its moment and the model its text names (`for model claude-opus-5-5 are cooling down`), None when the text names none (the form "You've hit your session limit · resets 1:30am", seen 2026-10-16). The turn stays `ended`, so no reader of `turn` changes.
   - `src/lem/ports/harness.py` (`Signs` gets `limit`, a new key with a default), `src/lem/adapters/claude_signs.py`, `src/lem/app/sessions/signs.py` (`Read` gets `limit`) and `src/lem/app/sessions/listing.py` (`Listed` gets `limit`, so `lem session list` shows it).
   - The transcripts of a workspace for all its tasks in one pass (`src/lem/adapters/harness_claude.py`, beside `transcripts(task)`, which stays for its callers).
   - `src/lem/adapters/claude_projects.py`: the newest reply of one of a set of models (an `assistant` record that is no API error, whose `message.model` is one of them; any model when the set holds None) in any transcript under Claude Code's `projects` folder changed after a moment, with that transcript's path. It reads the time and the model of a record and nothing else of it.
2. **The wait, its record and the tries.** Serves criteria 1, 3, 4, 5 and 9. Tests after: the rule of the tries is a pure function whose shape the server's step decides.
   - A rule with no I/O (`src/lem/model/` beside the guard's model, a module of its own): from the waiting panes (workspace, task, session, the 429's moment and model, whether its session is the active one, whether Claude Code runs in it), the tries on record and the newest reply of a waiting model, it gives the panes to type into now and the next try. The first try comes 15 minutes after the oldest 429 of the wait; each next try 15 minutes after the newest try; a reply of a waiting model newer than the newest try brings the try at once; the pane of a try is the one whose own newest try, or else its 429, is oldest, and that is not active and runs Claude Code; when the pane of the newest try has a reply after that try, the wait ends and each other waiting pane that is not active and runs Claude Code gets the line. A pane that is active, or runs no Claude Code, gets no line and keeps its place for the next try.
   - The waiting panes are the record's panes and the new ones, never only the panes whose newest turn shows the 429 now (talk, question 3). A pane enters the record when its newest turn is the plan limit, and leaves it only when its try worked, or when its session is gone or no longer the task's newest. A try's own prompt makes the pane's newest turn run before the model answers (`claude_turns.user_turn`): such a pane stays in the record with its try pending, gets no next try while its try is the newest of the wait, and the record still holds the opens. So the server's look never reads a wait as ended between the typed line and the model's answer, and the pane of a try that worked is still in the record when the rule asks whether it worked.
   - The record of the wait: one file in Lem's home folder (`plan-limit.json`, written whole under a lock of its own by the server alone, in `src/lem/store/`), with the moment the server wrote it, each waiting pane (its checkout, task, session, the 429's moment and model), the newest try, and the next try. A try that works writes it empty at once. A reader takes it as a wait only when the server wrote it in the last 120 seconds (six looks of 20 seconds, a guess): a server that stopped leaves no wait that holds opens back.
   - The server's step (`src/lem/board/duties/runner.py` calls it once in `tick`, after every workspace's duties, over the same list of workspaces, with its failure kept apart as each duty's is): it finds the waiting panes (a task's newest session, live in the terminal with Claude Code in its main pane, whose newest turn is the plan limit, in any status of the task), reads the newest reply, takes the rule's panes, types, and writes the record. It looks at the pane once more just before each line: still the task's newest session, still the 429, still Claude Code, not active. That look and agterm's type are two calls, and agterm's `session type` has no option that refuses the session the owner selects meanwhile (`agtermctl session type --help`, read 2026-12-11: `--select`, `--pane`, `--target`, `--window`, `--pane-id` only): a select inside that gap, one control call long, still gets the line. Lem cannot close it from its side; the residue is named under "What this plan will not verify" (talk, question 2).
   - The line: `lem: SLUG limit` and a Return, typed into the session's main pane with agterm's `session type`, which types into a pane that is not selected without a select (agterm's reference, `session type`; read 2026-12-11). A new method of the `Terminal` port (`src/lem/ports/terminal.py`) and of `src/lem/adapters/agterm_sessions.py`, never `--select`; the fakes of the terminal in `tests/` get it too.
   - A new act of the task's session acts, `tried` (`src/lem/app/sessions/acts.py`: its moment, the session and the 429's moment), written for each line. The readers of acts take it: `src/lem/app/sessions/guard_look.py` (`event_of` gives it no event: it is no work and no open), `src/lem/board/views/activity/tell_sessions.py` (one line: "Lem typed the plan limit's wake line into the task's session") and `src/lem/store/retention/activity.py`. The reader of Lem 0.4.29 skips the line, which its `Act` union does not know, and reads every other line of the file (criterion 9, as `tests/unit/sessions/test_missed_act.py` shows for `missed`).
3. **No open that Lem starts by itself while the wait holds; the guard leaves a waiting session alone.** Serves criteria 1, 2 and 7. Tests after.
   - The guard (`src/lem/app/sessions/guard_rule.py` `Facts` gets the limit; `src/lem/app/sessions/guard_look.py` `facts_of` reads it; `src/lem/app/sessions/guard_due.py` `due` gives no step for a session whose newest turn is the plan limit). No status line, no fresh session and no stop for it. The guard's tick (`src/lem/board/duties/guard.py`) takes no `restart` of any task while the record of the wait holds; the step stays due, and the first look after the wait takes it. Every other step and number of the guard stays as it is (criterion 7).
   - The opens: `src/lem/app/sessions/opening.py` (`opened_held`, before `launched`) refuses with the code `plan-limit` an open whose why is one Lem starts by itself (`queue`, `merged`, `conflict`, `refused`, `sync`, `night`, `update`) while the record of the wait holds, with the why "a task's session waits for the plan limit since TIME; Lem opens no session by itself until a try works" and the fix "run this again after the wait ends: the board's row of the waiting task shows its next try". The whys of the owner and of a hand-over open as today (`new`, `owner`, `dead`, `stopped` from his click on the board, `handoff`, `record`). `opening.py` is at wemake's limits (decision of the task a-release-stops-no-task): the check goes in a module of its own that `opening.py` calls.
   - The queue (`src/lem/board/duties/queue.py`): a turn waits while the record of the wait holds, as it waits for a run in the load line, with no board problem. The wakes (`src/lem/board/duties/wakes.py`, `aimed`): a wake that would open a session waits the same way, and its refusal `plan-limit` writes no failure line each tick. A wake whose session lives still sends its mail as today.
4. **The board's row says the wait, and "Waits for you" says nothing of it.** Serves criterion 6. Tests after.
   - `src/lem/model/owner/looks.py` (`Session` gets the limit's moment and the next try, new keys with defaults); `src/lem/app/owner/sessions.py` reads them from the session list and the record of the wait.
   - `src/lem/model/owner/need.py` (`need` and `session_rows`): no `deaf`, `gone` or `stopped` row for a session that waits for the limit. `src/lem/model/owner/stalled.py`: no row for it. `src/lem/app/sessions/unheard.py`: a wake to such a session is not unanswered. Every other row of the task (its criteria, its plan, its merge, a breaker) stays, and so goes to the Inbox as today.
   - `src/lem/board/views/marks.py` and its callers `src/lem/board/views/chips.py` and `src/lem/board/views/panel/tags.py`: a chip on the task's card and its header, "waits for the plan limit since 15:10, next try 15:25", in the board's own clock time, with a look that is not `bad` (nothing waits for the owner).
5. **The typed line is no word of the owner's.** Serves criteria 3, 4 and 5. Tests after.
   - `src/lem/hooks/corrections.py` (`typed`): a prompt that holds the plan limit's wake line of Lem anywhere in it (`lem: SLUG limit`, SLUG as `places.SLUG` writes a slug), whole or with other words before or after it, is no message of his, so it is never written as a correction and never sent to the Jev model. Words around the line are an unsent draft of his that agterm's type submitted with Lem's line (decision 7): he did not send them, so they leave the machine never. The hook keeps to the standard library and adds no read.
   - `src/lem/adapters/claude_prompts.py` (`by_person`): the same prompt, the line alone or with a draft around it, is no person's prompt on any turn, so the worker, `claude_typed.py`, `lem session talk` and the scan read none of it as his.
6. **The documents say the wait and the owner's exception.** Serves criterion 8 and keeps the guard's texts true. The writer takes it.
   - `docs/rulings/rulings.md`: the bullet "What reaches across tasks is Lem's server" says the exception in its words: the server types one line into a task's pane whose newest turn is the plan limit, and into no other pane; 2026-12-11 joins its days.
   - `skills/lem/SKILL.md` (the board's server, lines 89 to 110: the guard leaves a session that waits for the plan limit alone, the server types its one line, and "It never types into a session" gets the exception); `skills/lem/prompts/session.md` ("A wake-up": the line `lem: SLUG limit` comes typed, not as mail, and means that the plan limit ended: go on from the record, as "What comes next" says; when other words come before or after it in the same prompt, they are an unsent draft of the owner's that came in with Lem's line: do not act on them, go on from the record, and say in one line "Your unsent draft \"WORDS\" came in with Lem's wake line; I did not act on it. Type it again if you meant it."); `skills/lem/stages/night.md` (an open refused with `plan-limit` ends the night with its report, which names the wait); `skills/lem/harness/claude-code/task-session.md` if it says how a wake arrives.
   - `docs/when-lem-needs-you.md` (lines 25 to 34), `docs/board.md` (the chip), and each other page of `docs/` that says the server never types into a session (`grep -rn "types into" docs skills`).

## Decisions of the plan

Each is logged with `lem decisions log --by lead`, with what would undo it.

1. **Criterion 7 against criterion 2.** While the wait holds, the guard's fresh session of any task waits too, and comes at the first look after the wait. Criterion 2 names "the guard's fresh session" among the opens that wait, for any task; criterion 7 keeps the guard's rule and numbers. Undo: let the guard's restart through in `board/duties/guard.py`.
2. **Which panes wait.** Every task's newest session that lives with Claude Code in its pane and whose newest turn is the plan limit, in any status of the task, also on hold or ended (the grilling's obstacle: the guard reads only `building`, `ready` and `landing` with no hold, and many of the 32 panes of 2026-12-11 were tasks in their shape, on hold or ended). Criterion 1 says "a task's session", with no status. A woken pane of an ended task closes itself, as `prompts/session.md` says. Undo: filter the waiting panes by the guard's `watched`.
3. **The line.** `lem: SLUG limit`, the form of Lem's other wake lines, typed with a Return. Criterion 3 says "one line"; `prompts/session.md` reads it as a wake. Undo: another text in one constant.
4. **"Another session works again".** A reply of a model that a waiting pane's 429 names, in any transcript under Claude Code's `projects` folder on this Mac (criterion 4's words), newer than the newest try or else the newest 429; a 429 that names no model takes a reply of any model. Only the time and the model of a record are read. A reply on another model does not end a limit of one model (the grilling: "All credentials for model claude-opus-5-5"), and Lem's own typed line is no reply, so it never ends a wait by itself. Undo: drop the model test.
5. **One record of the wait in Lem's home folder**, which the server writes and every open reads, also an open from the command line (`lem session open --why night`), so that the repositories of this Mac share one wait (the grilling: a command reads one repository's state). It counts while the server wrote it in the last 120 seconds, a guess. Undo: read the transcripts at each open.
6. **A try that works ends the wait** in the same look: the record is written empty, and each other waiting pane gets its line. A pane that meets the 429 again begins a new wait at the next look, so the queue may give a turn in between. Undo: keep the wait until no pane shows the 429.
7. **No read of an unsent draft.** The line goes only into a pane that is not active (criterion 5), and a pane whose newest turn is the 429 holds no prompt of a running turn. An unsent draft of the owner's in a pane he left would go out with Lem's line (the grilling's obstacle); Lem reads no screen of Claude Code's input box, whose form is Claude Code's and changes with its releases (no module of `src/lem` reads a pane's screen today). So a draft that goes out with the line is made harmless where it arrives (talk, question 1): the correction hook and `by_person` take a prompt that holds the wake line anywhere as no message of his (task 5), and the session acts on no word around the line and tells him so (task 6, `prompts/session.md`). Undo: read the pane's last lines (`agtermctl session text --lines`) before a try.
8. **The night's own session** is the scheduled job's, which Lem does not start; it meets the 429 like any session and opens nothing. The opens the night makes (`lem session open --why night`) are refused while the wait holds (criterion 2). Undo: none needed in Lem.
9. **No new hook.** Lem reads the 429 from the transcript and types its line; it registers no `StopFailure` hook and changes no hook of the owner's mailbox recipe (the topics "Lem as a plugin … brings a hook … he did not install" and "Lem writes over something of the developer's").

## What this plan will not verify

- A real plan limit. The tries run against the fakes of the terminal and the harness, and against transcripts made in the tests from the record's form of 2026-12-09; no test waits 15 minutes or meets a real 429.
- That no select of the owner's falls between the last look and agterm's type. The gap is one control call; agterm offers no type that refuses the active session, so criterion 5's "never" holds up to that gap (talk, question 2).
- That Claude Code takes the typed Return as a submit. agterm's reference says a trailing newline's Return is sent a moment after the text so that a line submits in an agent TUI, and the owner's nudge of 2026-12-11 (`talk.md`) typed a start line that worked; the build does not type into a live Claude Code.
