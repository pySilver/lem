# Keep the lead as the recipient of the owner's Inbox reply

careful: yes, because the change decides which session takes the owner's Inbox reply, the proof of his word for acts such as Start again ("A decision that is the owner's is taken without him"), and the session lines it writes are a part of the task's record that the release before reads ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the rule of the reply's recipient changes in the hook, in the launch lines of two agents and in the reader of the session lines.

1. The owner's Inbox reply reaches the task's own session also after a probe ran in its pane and the session compacted.
   1. The session of task `gift-note-export` starts from its launch line in its agterm pane at 02:42.
   2. A builder of the task runs `claude -p` seven times in that pane; each probe starts, writes its start, and exits.
   3. The session compacts at 03:10.
   4. The owner replies in the Inbox at 03:15.
   5. The reply wakes the session of 02:42, and no probe.
2. A probe, an expert, a reviewer or a worker that any agent of the task starts in the task's pane never becomes the recipient of the reply: a `codex exec` expert that the lead starts at 07:47 leaves the lead as the recipient.
3. When the task's own session really starts again (agterm runs its launch line again, or it is cleared, resumed, compacted or handed to a fresh session), the owner's next Inbox reply reaches the newest of those sessions, never a helper.
4. A task whose session lines the release before wrote keeps the recipient that release gave it: a task opened on 0.4.37, read by this release, names the same session as before.
5. The Inbox and `lem session list SLUG` name the same session as the recipient in each case above.
6. A small task gets no new step, approval, wait or agent: the fast track of a one-line fix runs as it runs today.
7. One real agterm re-run of the launch line on a throwaway task, with a helper run in its pane first, sends the owner's reply to the re-run session, as live-check.md in the task directory, outside the tracked repository, shows, and the pull request names that check.
8. The backlog item docs/backlog/an-agent-started-in-the-task-s-pane-with-no-child-mark-becomes-the-session-the-owner-s-reply-reaches.md is deleted, and evidence.md in the task directory, outside the tracked repository, names what the helper lines of lem-subagents-keep-cache-an-hour were and what the two Codex lines of reach-the-task-session at 07:47 and 09:19 on 2026-12-21 were.

## How it works

The task's own session is the one that its launch line started. Lem writes on the task's open
which rule its lines take: `launch` of the `Open` act is true for an open whose launch line
carries the launch mark, false for a here open of this release, and absent for an open of the
release before. The hook writes on each line whether that start saw the mark and hid it from
the agent's commands.

```mermaid
flowchart TD
  A["A line of the task after its open"] --> K{"What does the open say?"}
  K -->|"launch true: a launch with the mark"| M{"A line with the mark, in the open's pane, and no fork?"}
  M -->|"yes"| R["It is the task's session"]
  M -->|"no: no mark, or no key of the mark"| N["A helper: the recipient stays"]
  K -->|"launch false: a here open"| H{"The same agent session id, a clear in the owner's pane, or a resume there of an id that was the recipient earlier in this open?"}
  H -->|"yes"| R
  H -->|"no: a startup of another id, or a resume of another conversation"| N
  K -->|"no launch key: an open of the release before"| O{"Did the release before write the line (no child key)?"}
  O -->|"yes"| T["The rule of v0.4.37: the newest line that is no fork"]
  O -->|"no"| C{"A line of the open's pane that is no child and no fork?"}
  C -->|"yes, a compact too"| R
  C -->|"no"| N
```

## Rules and their places

**A start in the task's pane is the task's session only when the task's launch started it: the agent of the launch line, or that agent again (agterm's re-run of the line, a clear, a resume, a compaction), never a process that one of its commands started. Who the task's lead is, for the reply and for the seat of its workers, is read by this rule.**

Search: `child_of`, `child`, `LEM_SEAT_WORKER`, `LEM_REVIEW`, `followed`, `reached`, `RESTARTS`, `opens`, `launch_words`, `lead_words`, `lead_line`, `review_child`, `lead_agent`, `CLAUDE_ENV_FILE`, `keep_root`, `put_on_record`, `Open(`, "restart", "re-run", "launch line", one layer up (`addons/inbox/live.py:session_of`, `app/sessions/listing.py:entry`, `app/tasks/again_ask.py:recipient`, `addons/inbox/again_wakes.py:fresh`, `addons/cast/setup.py:family`, `app/sessions/seats.py:worker_seat`) and one down (`records/sessions.py:SessionLine`, `store/sessions.py:read`, `app/sessions/acts.py:Open`).

- `src/lem/adapters/claude_launch.py:launch_words` and `src/lem/adapters/codex_launch.py:lead_words`: the launch line carries the mark `LEM_LAUNCH=1`, and the Codex line also `-c shell_environment_policy.set.LEM_LAUNCH=""`. Task 1.
- `src/lem/app/sessions/acts.py:Open`, `src/lem/app/sessions/opening.py:launched`, `src/lem/app/sessions/opening_unread.py:launched` and `src/lem/app/sessions/opening_here.py:put_on_record`: the open says its rule (`launch`). Task 1.
- `src/lem/hooks/session.py:framed` and a hide of its own beside `keep_root`: the line says whether the start saw the mark and hid it. Task 1.
- `src/lem/records/sessions.py:SessionLine`: the key `launch` beside the old ones. Task 1.
- `src/lem/app/sessions/reply_line.py:reached`, `opens`, `own_of` and `followed`: the rule of the chart, by the open. Task 1.
- `src/lem/addons/inbox/live.py:session_of` and `src/lem/app/sessions/listing.py:entry`: they pass the open to `reached`, so that both name one session (`again_ask.recipient` and `again_wakes.fresh` take `entry`'s answer and change with it). Task 1.
- `src/lem/app/sessions/worker_start.py:lead_line` (and through it `lead_agent`, `cast/setup.py:family`, `seats.py:worker_seat`): the lead's line is the line `reply_line.reached` names for the task's carrier open (`log.carrier`), the same rule as the reply, and None when it names none; `review_child` and `other_agent` go (decision 12, the maintainer note). Task 2.
- `src/lem/hooks/session.py:child_of`, `src/lem/adapters/seat_process.py:environment` (`LEM_SEAT_WORKER`) and `src/lem/app/landing/round_runner.py` (`LEM_REVIEW`): they stay, because the rule of an open of the release before reads the `child` key (the maintainer note's case); `reply_line.followed` reads `child` only for such an open. Task 1 for the reader, task 2 for the docstrings.

## Tasks

1. **The launch mark and the line rule** (criteria 1, 2, 3, 4, 5). Tests first: the replay of the line sequence of criterion 1, and the rows of criteria 2 to 5, are a table of unit cases that fail on the base; each row asserts the id that `live.session_of` and `listing.entry` name, both, so that a red row tells the builder what to make. The rows hold: a marked open with probe `startup` lines and a lead `compact` (criterion 1); a marked open with a reviewer, a worker, a `codex exec` expert and a keyless helper of an older hook (criterion 2); a marked open with a re-run, a clear, a resume, a compact, a lost first line of the lead, and a hand-over to a new open (criterion 3); a here open with the owner's clear, the owner's resume of the shape's own earlier conversation, a probe's `startup`, a probe's resume of its own conversation and a seat worker's resume (criteria 2 and 3, decision 14); an open of the release before on lines of v0.4.37 alone, compared with `reached` of the tag `v0.4.37` on the same lines, and on lines of v0.4.37 then lines with the `child` key: a 0.4.37 lead, a keyless reviewer, then the lead's `compact` after the update names the lead (criteria 3 and 4, decision 13). The rows of `tests/unit/sessions/test_here_shape.py:test_lem_session_list_names_the_agent_and_the_id_the_owners_inbox_reply_reaches` with keyless lines take the tag's answer by decision 9. One more case writes a line through `hooks/session.py:framed` (Claude Code, and a Codex lead with its seat), a line through `opening_here.put_on_record` and an `Open` act, and finds in each every key the release before reads (`v`, `at`, `source`, `claude`, `transcript`, `pane`, `task`, `agent`, `seat` on the Codex lead's, `child`; the act's keys of v0.4.37), and the reader of v0.4.37 reads them.
   First write the part "Environment" of `evidence.md`: which variables the hook of a `claude -p` probe sees when a Bash command of a Claude Code session started it, of the session and of one of its subagents (whether `CLAUDE_ENV_FILE`'s lines reach a subagent's commands); and whether a Codex lead's shell command sees `LEM_LAUNCH` empty under `-c shell_environment_policy.set.LEM_LAUNCH=""` while its hook sees `1`, and whether that override keeps the developer's own `set` keys. A result that says the mark reaches a helper on either agent stops task 1, and the lead takes criterion 2 for that agent up the ladder (the last of "Decisions of the plan").
   Then: the launch lines carry the mark; each opener writes `launch` on its `Open`; the session-start hook, on a start that sees `LEM_LAUNCH=1`, appends `export LEM_LAUNCH=''` to `CLAUDE_ENV_FILE` on Claude Code (apart from `keep_root`'s plugin condition, and with the write's result read), and writes `launch: true` on the line only when that write held (on Codex, the launch line's policy hides it); on a write that failed, `launch: false` and a `systemMessage` that names the failure; on a start with no mark, `launch: false`. `reached` takes the open and applies the chart.
   Files: `src/lem/adapters/claude_launch.py`, `src/lem/adapters/codex_launch.py`, `src/lem/hooks/session.py`, `src/lem/records/sessions.py`, `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/opening.py`, `src/lem/app/sessions/opening_unread.py`, `src/lem/app/sessions/opening_here.py`, `src/lem/app/sessions/reply_line.py`, `src/lem/addons/inbox/live.py`, `src/lem/app/sessions/listing.py`, and their unit tests: `tests/unit/sessions/test_here_shape.py`, the cases of the reply line and of the hook, and the launch lines' whole-list cases `tests/unit/sessions/test_codex_lead.py` (both seat launch assertions), `test_codex_harness.py:test_task_launch_keeps_model_effort_task_and_checkout_as_literal_words` and `test_default_seats.py:test_the_session_of_a_project_that_sets_no_seat_has_the_launch_line_of_main`.
2. **The lead's line, and what the mark makes redundant** (criteria 2, 8). Tests after: `worker_start.lead_line` takes the line `reply_line.reached` names for the task's carrier open, and None when it names none; `review_child` and `other_agent` go (decision 12, the maintainer note), so that a Codex reviewer or a Claude probe in a Codex lead's pane, and an old pane's late compaction after a hand-over, never give the lead's agent to `cast/setup.family` or `seats.worker_seat`; one row of the existing cases of `lead_agent` per case, the hand-over from a Claude lead to a Codex lead with the old pane's late compaction among them. `child_of`, `LEM_SEAT_WORKER` and `LEM_REVIEW` on the line, and the `child` key, stay: the rule of an open of the release before needs them (the maintainer note, its case 3), and the task files no backlog item for their removal. Their docstrings say that only that rule reads them. The backlog item of criterion 8 goes. Files: `src/lem/app/sessions/worker_start.py`, `src/lem/hooks/session.py` (docstrings), `src/lem/adapters/seat_process.py` (docstring), its unit cases, `docs/backlog/an-agent-started-in-the-task-s-pane-with-no-child-mark-becomes-the-session-the-owner-s-reply-reaches.md`.
3. **The real re-run and the evidence of the record** (criteria 3, 7, 8). No code. The live check: a builder opens a disposable task in a throwaway repository with the branch's app (the worktree's `.venv/bin` first on the `PATH`, and `LEM_HOOK_BIN` naming the worktree's `.venv/bin/lem-hook` in the launch's environment, so that `hooks/run` runs the branch's hook whatever plugin the line loads); the session lines it reads must carry the key `launch`, or the check did not run the branch and says so. The session asks a question in the task's Inbox thread; a `claude -p` probe runs in its pane; `lem session list` and the Inbox's recipient then name the first session; agterm runs the launch line again; both then name the re-run session; a reply in the thread reaches the re-run session, as its transcript shows the reply's text and the probe's transcript does not. `live-check.md` holds the session lines, the two reads of each step and the transcript lines. The record: the part "Record" of `evidence.md` reads the nine lines of `lem-subagents-keep-cache-an-hour/sessions.jsonl` and the first prompt of each transcript they name, and says which were the lead and which were probes and who started them; and for the Codex lines of `reach-the-task-session/sessions.jsonl` at 07:47:12 and 09:19:39 on 2026-12-21, the first prompt of each rollout and the task's events of its review rounds at those times, and says what each was. It removes the disposable task, its session and its probe processes the way they were made. Its report states the result of the check in one line, and the result of `evidence.md` in one line, which the lead's report and the pull request carry (decision 10).
4. **The documents** (documentation task, last). The writer corrects what the change makes false: `skills/lem/harness/claude-code/task-session.md` (the launch example under "A task's own session", and its paragraph on `LEM_REVIEW=1` and the lines of a review), `skills/lem/harness/claude-code/review-tool.md` (what `LEM_REVIEW=1` is for), `skills/lem/harness/codex.md` (the launch example under "The launch and the plugin", and `LEM_REVIEW=1` on every round), and the docstrings of the modules tasks 1 and 2 changed when a builder left one false.

## Decisions of the plan

- The mark is `LEM_LAUNCH=1` on the launch line, which the hook reads and the agent's commands do not see. On Claude Code the hook writes `export LEM_LAUNCH=''` into `CLAUDE_ENV_FILE`, whose lines each Bash command reads; Codex's hooks get the process's own environment while its shell tool applies `shell_environment_policy` (`hooks/codex_path.py`, codex-cli rust-v0.176.1, read through ctx7 on 2026-12-11), so its launch line sets the mark empty for its shell commands. It rests on the task's own launch being the one start that no agent's command made. Untested on both agents until task 1's "Environment" part.
- A line's `launch` is true only when the start saw the mark and, on Claude Code, its hide was written; a hide that failed writes `false` and warns the owner in the session, so the start is never taken on a mark it could not hide. Kept by decision 15 (no level of the ladder settled it: the experts split, Fable for a look at the running programs at each marked start, Astra for neither); the pull request is not green for it.
- The rule reads the open (decision 9, both experts), and the open says it in `launch` of its `Open` act: true, the mark's rule, where only a line with the mark counts, so a lost line of the lead leaves its next one and a helper's line is never the first; false, a here open, which has no launch line; absent, an open of the release before. A task opened on 0.4.37 keeps the recipient that release gave it: on the lines the release before wrote (no `child` key) the rule is v0.4.37's `reached`, the newest line that is no fork; on the lines its hooks write after the update, any line of the open's pane that is no child and no fork counts, a `compact` too, so a review or a seat's worker never takes it, and its own restarts and compactions do (criteria 3 and 4; decision 13, the ladder's gate). Decision 9, logged with the approved criteria, keeps such a task's restarts after the update on the rule of 0.4.37, which also takes a probe: so a probe's `startup` there is criterion 4's case, and no breaker.
- A here open follows a line that has the same id, or that is a `clear` in the owner's pane, or a `resume` there of an id that was the recipient earlier in this open; never a `startup` of another id, and never a resume of another conversation, a probe's own too (decision 14, the ladder's gate): the owner's own pane has no launch line to mark. It reads no `child` (the maintainer note, its case 2).
- The `child` key that `reach-the-task-session` added came in no release yet (0.4.37 has none); it, `child_of` and the two marks that feed it stay while an open of the release before needs them, and only that open's rule reads them (the maintainer note).
- A result of task 1's "Environment" part that shows the mark reaching a helper on an agent leaves criterion 2 unmet for that agent's lead; the lead takes it up the ladder (`stages/plan.md`, step 5), and no fallback keeps today's child marks as its answer.

## A maintainer note on the child marks

The maintainer's note in the task's session (2026-12-21, after the talk, not the owner's decision): at 72c6f5181 the plan proposed a backlog item to remove `child_of` once the last open of 0.4.37 ends, while the here rule of decision 14 read `child` too. The note asks to keep that fact here, to file no removal item while the code is needed, to remove in this change each check that the launch identity makes redundant, and to name for each check that stays a case that fails without it. The criteria stay as approved.

Each check of a child, by the kind of open:

1. **A marked open** (`launch` true): no check of `child` or of a reviewer stays. Only a line with the mark counts, and the hook hides the mark from every command of the lead and of its subagents, so a reviewer (`lem land round`), a seat's worker (`lem seat run`) and a probe all write `launch: false`. Their rows of criterion 2 stay, as rows of the mark's rule. The one start that carries the mark from a command is the one after a hide that failed, where the lead writes `launch: false` and warns (decision 15); a reviewer there is the case of "A helper started after a hide that failed" under "What it will not verify", and `child` would not help it, since the lead's own lines are no longer the mark's.
2. **A here open** (`launch` false): the check of `child` goes. The rule follows only the same id, a `clear` in the owner's pane, or a `resume` of an id that was the recipient earlier in the open. A reviewer or a worker in the owner's pane writes a `startup` of its own id, which the rule never follows, its `compact` carries that id, and a `resume` of its own conversation names no id that was the recipient. No reviewer or worker of Lem resumes or clears the owner's conversation, so no case fails without the check.
3. **An open of the release before** (no `launch` key): the check of `child` stays, and with it `child_of`, `LEM_REVIEW` and `LEM_SEAT_WORKER`. The case that fails without it: task `gift-note-export` opens on 0.4.37 at 02:42; the owner updates Lem at 03:00; at 03:05 the lead runs `lem land round`, and a Codex reviewer starts in the pane and writes a `startup` (with `child: true`, and `launch: false`, as the lead's own lines after the update also say, since the old launch line has no mark); at 03:10 the lead compacts. Without the check, the reviewer's `startup` is "a line of the open's pane that is no fork" and becomes the recipient, and the lead's `compact` of another id does not take it back: the owner's reply at 03:15 goes to the reviewer that exited. The same holds for a seat's worker with `LEM_SEAT_WORKER`.
4. **The lead's line** (`worker_start.lead_line`): `review_child` and `other_agent` go. The line is the one `reached` names for the carrier open, of any of the three kinds; a task with no such line gives None, and `lead_agent` gives Claude Code's, as it gives today for a task with no line. No case was found where the lines of a task hold a lead with no open of record.

The tests follow: a row that tests the `child` key in a marked or a here open goes, unless it is a row of the mark's rule (case 1) or of the here rule's ids (case 2); the rows of an open of the release before keep a reviewer and a worker after the update, each with the case above.

## What it will not verify

- A Codex lead's expert in a real Codex session: no record shows one, and the live check of task 3 runs a Claude Code session. Task 1's "Environment" part runs a Codex shell command under the launch line's policy.
- A task open at the update: a probe's `startup` in its pane after the update still becomes the recipient, as on the base and on 0.4.37; its next hand-over opens with the mark.
- The owner's resume, in a here pane, of a conversation from before the open is not followed.
- A helper started after a hide that failed carries the mark; the owner sees the warning at that start.

## Tests

The fix's bug was silent (the reply waits, and nothing is red) and reaches the owner's decision, a topic: criteria 1 to 5 take tests by the tester's rule 2, and the new key of a line and of an act takes the two-release case of task 1. Criterion 6: no test, the change adds no step. Criteria 7 and 8: no test, their evidence is a file of the task directory.

## Plan talk

Who argued the plan:

- The reviewer: Codex, `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice); its status line showed "GPT 6.3 Astra high". Another family than the defender's.
- The defender: Claude Code; its status line showed "Opus 5.5 high".

The say-back agreed with the criteria and with `hooks/session.py:child_of` and `reply_line.py:followed`: no question 1. Six turns, eleven questions, all repaired in 8a6f07cbb; the bound of the rules is 46 turns.

The list, as the reviewer gave it, and how each ended:

- 2. Which result governs an open of the release before? Repaired by splitting decision 9: v0.4.37's rule on the lines that release wrote, the base's child rule on the lines written after the update. It held: a 0.4.37 lead A, a reviewer R, then A's compact after the update still names R (criterion 3), and a probe's `startup` there still wins (criterion 2). A design choice: the kept split against a reversed rule for those lines; `stages/plan.md`, step 5, takes it (see "Picks of the ladder").
- 3. How is the open told when the lead's first line is lost, and what of a keyless helper after a marked lead? Repaired with `launch` on the `Open` act (true, false, absent) and the mark's rule in a marked open: only a line with the mark counts. The reviewer closed it as a layer over decision 9 (cited: criterion 4, both experts), and, since question 2 names the same decision, it is a design choice with question 2.
- 4. How does a here open keep helpers out? Repaired: the same id, a `clear` or a `resume` in the owner's pane, never a `startup` of another id. It held: a probe that resumes its own conversation in a here pane is accepted, and the repair's text dropped the base's child exclusion. A design choice; step 5 takes it.
- 5. How does the Codex fallback meet criterion 2? Repaired at the cause: the fallback goes, the Codex launch line sets the mark empty for its shell commands (`-c shell_environment_policy.set.LEM_LAUNCH=""`), task 1 checks it, and a leak goes up the ladder. Settled by the two, not checked by the review.
- 6. What makes a positive mark reliable on Claude Code? Repaired: `launch: true` only after the hide was written to `CLAUDE_ENV_FILE`, else `false` and a warning. It held, a layer over the planner's choice to hide the mark through `CLAUDE_ENV_FILE` (no cite): after a failed hide of the lead, a probe inherits the mark, hides it in its own file and writes `true`. A design choice; step 5 takes it.
- 7. Does the rule also govern `worker_start.lead_line`? Repaired: task 2 makes `lead_line` the newest line with the mark. It held: after a hand-over from a Claude lead to a Codex lead, the old pane's late compact (`handing.handed` closes it later) makes `lead_line` name the old Claude lead while the reply follows the open. A design choice; step 5 takes it.
- 8. What proves criterion 7? Repaired: task 3 runs the branch's hook through `LEM_HOOK_BIN`, proves it by the key `launch`, reads the recipient after the probe and after the re-run, and finds the reply's text in the re-run's transcript. Settled by the two, not checked by the review.
- 9. Which task owns the delivery paths? Repaired: task 1 owns `live.session_of` and `listing.entry`, each row checks both. It held on an unanswered wake; refuted: `again_wakes.one` and `fresh` take `current` from `live.live_of`, which names only a live, answered session (`addons/inbox/live.py:17-18, 29-35`). The reviewer withdrew it. Settled by the two, not checked by the review.
- 10. Which case proves the two-release write rule? Repaired: task 1 checks the old keys on a framed line, a here line and an `Open` act, read by v0.4.37's reader. Settled by the two, not checked by the review.
- 11. Who owns the exact launch lines? Repaired: task 1 names the whole-list launch tests, task 4 the launch examples of the two harness files. Settled by the two, not checked by the review.
- 12. Which task checks the evidence of the record? Repaired: task 3 writes the part "Record" of `evidence.md` from the two tasks' `sessions.jsonl`, transcripts and events. Settled by the two, not checked by the review. The reviewer's read of those files: both Codex rollouts open with "You are one reviewer on a panel.", rounds 4 and 5 of reach-the-task-session ran at 07:59:49 and 09:31:56 UTC, and the last `startup` of lem-subagents-keep-cache-an-hour at 03:10:58 follows a hand-over at 03:10:57.

Mechanisms the repairs added:

- `launch` on the `Open` act (question 3): a layer over decision 9, cited (criterion 4, both experts).
- the hide's write checked, and the warning (question 6): a layer over the planner's choice to hide through `CLAUDE_ENV_FILE`, with no cite; a design choice.
- the Codex launch line's policy (question 5): at the cause.

Raised after the first turn: none. Additions refused as unpriced: none.

What changed in the plan, by task: task 1 takes the `Open` act's key, the openers, the hide of the hook, both callers of `reached`, the two-release case and the whole-list launch tests, and its "Environment" part checks Codex too; task 2 takes `lead_line`, keeps the child marks this release and files their removal; task 3 takes the branch's hook, the intermediate reads, the reply in the transcript and the part "Record" of `evidence.md`; task 4 takes the two launch examples.

### Picks of the ladder

The design choices of the talk climbed the ladder after it (`stages/plan.md`, step 5); each pick is in the plan above.

- Questions 2 and 3, the rule of an open of the release before: decision 13, by the gate (checkable by criteria 3 and 4): v0.4.37's rule on its own lines, and on later lines any line of the open's pane that is no child and no fork. The probe after the update is criterion 4's case by decision 9, so no breaker.
- Question 4, the here open: decision 14, by the gate (checkable by criteria 2 and 3): the same id, a `clear`, or a `resume` of an id that was the recipient earlier in the open; never a `startup` of another id. At 72c6f5181 it also read "never a child"; the maintainer note removed that check, which no case needs.
- Question 6, the hide: decision 15, unsettled: the gate held, the personas split, the dialectic found a break in the other option as written (the hook's parent is a shell of `hooks/run`), and the experts split; the kept decision stands.
- Question 7, the lead's line: decision 12, by the gate (checkable by the plan's rule): `lead_line` takes the line `reached` names for the carrier open.
