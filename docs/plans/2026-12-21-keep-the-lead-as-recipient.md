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

The task's own session is the one that its launch line started. Each later start in the pane is the task's session only when it carries the launch's mark.

```mermaid
flowchart TD
  A["A new start in the task's pane"] --> B{"The same agent session id?"}
  B -->|"yes: a compaction"| R["It is the task's session"]
  B -->|"no"| D{"Did the task's open carry the launch mark?"}
  D -->|"no: an open of the release before"| O["The rule of the release before"]
  D -->|"yes"| C{"Does the start's line carry the mark?"}
  C -->|"the launch's mark"| R
  C -->|"no launch mark"| N["A child: the recipient stays"]
```

## Rules and their places

**A start in the task's pane is the task's session only when the task's launch started it: the agent of the launch line, or that agent again (agterm's re-run of the line, a clear, a resume), never a process that one of its commands started.**

Search: `child_of`, `child`, `LEM_SEAT_WORKER`, `LEM_REVIEW`, `followed`, `reached`, `RESTARTS`, `launch_words`, `lead_words`, `CLAUDE_ENV_FILE`, `keep_root`, `put_on_record`, "restart", "re-run", "launch line", one layer up (`addons/inbox/live.py:session_of`, `app/sessions/listing.py:entry`) and one down (`records/sessions.py:SessionLine`, `store/sessions.py:read`).

- `src/lem/adapters/claude_launch.py:launch_words` and `src/lem/adapters/codex_launch.py:lead_words`: the launch line carries the launch's mark. Task 1.
- `src/lem/hooks/session.py:framed`: the line of a start says whether the mark was there. Task 1.
- `src/lem/hooks/session.py:keep_root`, and the Codex launch line: each command of the agent runs with the mark hidden, so that a process it starts carries none. Task 1.
- `src/lem/records/sessions.py:SessionLine`: the new key beside the old ones. Task 1.
- `src/lem/app/sessions/reply_line.py:followed`: the line rule. Task 1.
- `src/lem/app/sessions/opening_here.py:put_on_record`: a here open, which has no launch line, keeps its rule. Task 1.
- `src/lem/hooks/session.py:child_of`, `src/lem/adapters/seat_process.py:environment` and `src/lem/app/landing/round_runner.py`: the child list where the launch mark makes it redundant for the line rule. Task 2.

## Tasks

1. **The launch mark and the line rule** (criteria 1, 2, 3, 4, 5). Tests first: the replay of the line sequence of criterion 1, and the rows of criteria 2 to 4, are a table of unit cases of `reply_line.reached` that fail on the base, and a red row tells the builder what to make. First write `evidence.md` (criterion 8's evidence part): which variables the hook of a `claude -p` probe and of a `codex exec` started from a Bash command of a Claude Code session sees, and whether `CLAUDE_ENV_FILE` reaches the commands of a subagent. Then the launch lines of a Claude and a Codex task session carry the mark; the session-start hook writes on its line whether it saw the mark, and hides the mark from the commands of the agent; `followed` takes a start of another agent session id in the pane only with the mark; a line with no key of the mark keeps the rule of the release before; a here open keeps its rule. Files: `src/lem/adapters/claude_launch.py`, `src/lem/adapters/codex_launch.py`, `src/lem/hooks/session.py`, `src/lem/records/sessions.py`, `src/lem/app/sessions/reply_line.py`, `src/lem/app/sessions/opening_here.py` when it needs it, and their unit tests (`tests/unit/sessions/test_here_shape.py` and the cases of the reply line).
2. **The child list goes where the mark makes it redundant** (criteria 2, 6, 8). Tests after: whether a mark stays depends on what task 1 made. `child_of` keeps `LEM_REVIEW` only where another reader needs it (`precompact.in_review`), and `LEM_SEAT_WORKER` goes when the worker's line carries no launch mark by task 1's rule; a mark a Codex lead's children still need stays, with its reason in the docstring. The backlog item of criterion 8 goes. Files: `src/lem/hooks/session.py`, `src/lem/adapters/seat_process.py`, `src/lem/app/landing/round_runner.py`, `docs/backlog/an-agent-started-in-the-task-s-pane-with-no-child-mark-becomes-the-session-the-owner-s-reply-reaches.md`.
3. **The real re-run** (criteria 3, 7). No code: a builder opens a disposable task in a throwaway repository with the branch's `lem`, runs a `claude -p` probe in its pane, has agterm run the launch line again, and writes `live-check.md` with the session lines, what `lem session list` names and what the Inbox's recipient is. It removes the disposable task, its session and its probe processes the way they were made. Its report states the result of the check in one line, and the result of `evidence.md` in one line, which the lead's report and the pull request carry (decision 10).
4. **The documents** (documentation task, last). The writer corrects what the change makes false: `skills/lem/harness/claude-code/task-session.md` (its paragraph on `LEM_REVIEW=1` and the lines of a review), `skills/lem/harness/claude-code/review-tool.md` (what `LEM_REVIEW=1` is for), `skills/lem/harness/codex.md` (`LEM_REVIEW=1` on every round), and the docstrings of the modules task 1 and 2 changed when a builder left one false.

## Decisions of the plan

- The mark is a variable of the launch line that the hook reads and that the agent's commands do not see. For Claude Code the hook already appends to `CLAUDE_ENV_FILE` (`keep_root`), whose lines each Bash command reads; Codex has no such file, so its launch line asks Codex to leave the variable out of its shell commands. It rests on the task's own launch being the one start that no agent's command made. Task 1 checks it in `evidence.md` before it builds; if Codex cannot hide the variable, a Codex lead keeps the child marks of today, and task 2 keeps them.
- The rule reads the open, not the line alone (decision 9, both experts): a task whose open came from a launch line with no mark (an open of 0.4.37, or a line of its sessions with no key of the mark) keeps the rule of the release before for every later line, also for a re-run, clear or resume after the update, so a task opened on 0.4.37 keeps its recipient (criterion 4) and its restarts after the update still move it (criterion 3). The test of criterion 4 compares with `reached` of the tag `v0.4.37` on the same lines; Fable found that the branch's `followed` already departs from it for a `startup` with no `child` key (a 0.4.37 task that agterm re-ran), which task 1 repairs.
- A here open has no launch line, so its rule stays: a clear in the owner's pane is his session again.
- The key `child` that `reach-the-task-session` added came in no release yet (0.4.37 has none); task 2 may drop it only when no reader of a release needs it.

## What it will not verify

- A Codex lead's expert in a real Codex session: no record shows one, and the live check of task 3 runs a Claude Code session.

## Tests

The fix's bug was silent (the reply waits, and nothing is red) and reaches the owner's decision, a topic: criteria 1 to 5 take tests by the tester's rule 2. Criterion 6: no test, the change adds no step. Criteria 7 and 8: no test, their evidence is a file of the task directory.
