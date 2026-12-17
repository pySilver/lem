# Keep reasons through compaction

careful: yes. The owner chose Careful. Task 1 reaches “A task’s record is lost or wrong” if a stale handoff overrides his decision.

## Acceptance criteria

Size: full, because recovery must respect the current task record and work with older handoffs.

1. When the repository alone cannot explain a decision, the agent records the reason at once in the existing task records.
   1. Repeat the sequence from `adjustable-mockups` with the review choice from this task.
   2. The agent chooses `codex-only` because Claude Code has no quota.
   3. Compaction occurs before the first phase change.
   4. The agent can recover the reason from the task files alone.
   ```mermaid
   flowchart TD
     A{"Can the repository explain the choice?"} -->|"Yes"| B["Use the existing evidence"]
     A -->|"No"| C["Save the reason at once"]
   ```
2. When another agent could reasonably repeat a failed approach, the agent records the attempt and its cause as soon as it fails.
   1. An unquoted shell heredoc executes the file names in backticks and removes them from the handoff.
   2. Compaction occurs in the same phase.
   3. The next agent can explain the lost text and avoid the same mistake.
   ```mermaid
   flowchart TD
     A{"Could another agent reasonably try it again?"} -->|"Yes"| B["Keep the attempt and the reason it failed"]
     A -->|"No"| C["Continue"]
   ```
3. A short Constraints section in `handoff.md` keeps the limits that still apply after each update.
   1. Before the first phase change, the handoff calls for Astra at high effort and full review coverage.
   2. The agent adds the requirement to use `codex-only` and updates the handoff in the same phase.
   3. After compaction, the agent follows all three directions and can still recover the decision reason and the failed attempt.
4. The task record takes priority whenever the handoff disagrees with it.
   1. The task record says that the owner chose Careful.
   2. A handoff says that the choice still awaits an answer.
   3. After compaction, the agent follows the recorded choice and proceeds with the careful review.
   ```mermaid
   flowchart TD
     A{"Does the handoff agree with the record?"} -->|"Yes"| B["Use its context"]
     A -->|"No"| C["Follow the task record"]
   ```
5. An older handoff still works for recovery and phase changes. For example, the agent can use Next step when the handoff lacks Constraints.
6. Each agent controls when it compacts. A small task keeps its usual approvals, waits and agents.
   1. A developer corrects a typo on the fast track.
   2. Lem uses the existing task files and the usual builder.
   3. The change adds no approval, wait, agent, periodic summary or separate `NOTES.md` file.

## Tasks

1. **Keep the context when it changes and read it back against the record** (criteria 1–6).
   Tests first. The commands in the compact event and the headings in the two separate sets
   of instructions are outputs we can check before the edit.
   - Put the rule for the task's session in `skills/lem/SKILL.md` and
     `skills/lem/prompts/session.md`. Give the handoff its short Constraints part in
     `skills/lem/templates/handoff.md`. Follow that form at a stop in
     `skills/lem/stages/breaker.md` too.
   - Match the instructions in `src/lem/hooks/precompact.py`, the compaction sections of
     `skills/lem/harness/codex.md` and `skills/lem/harness/claude-code/task-session.md`,
     and the stand-alone handover in `src/lem/cli/plugin_gone.py`.
   - Check the hook and the update refusal beside the cases in `tests/hooks/test_versions.py`
     and `tests/hooks/test_host_versions.py`. Check the choices a session makes on the run below.

## Decisions

- The task's session writes at the event, even in the shape. Give a decision its reason at
  once in the decision it already logs. Where the repository cannot tell why and the choice
  belongs only to the session, keep the reason in Settled. Refer to an existing decision by
  number. A second log entry would reach the pull request (`app/decisions/said_after.said`)
  and the merge commit (`model/landing/merge_decided.line`). Keep private detail out of both.
- Write or update the one handoff when a limit must carry over or changes, or a failure
  is worth another agent knowing about. Keep the attempt and cause in the first sentence
  of its Failed item (`model/task/learned.stopped`). Keep the limits still in force, remove
  spent ones, and carry the useful facts through each whole rewrite, including a change
  of phase. Use the existing header and sections. A plain typo needs no early handoff.
  The session owns this file. A worker gives its facts to the session in its usual report.
- On recovery read `lem task show SLUG` and `lem decisions list SLUG` before acting on the
  handoff or the summary, even with no handoff. The first gives the state and owner marks
  (`app/tasks/listing.Row`), the second the choices and reasons (`model/decisions/book.listed`).
  `book.appended` adds a decision without a state line. Follow the record on every conflict,
  whatever the dates, and keep the other facts even from an older handoff.
- Give those reads in the context that `hooks/session.recorded` returns after a compact event.
  The hook still reads the files. The session runs the commands. The update refusal must
  stand alone because the plugin can be gone. The fresh session reads the decisions there
  (`cli/gone_words.HANDING` limits the old one). Keep the required parts and phase and time
  checks of `app/sessions/handoff_parts.py` and `handoff.checked`. An extra heading works now.

## The recovery check

1. Use a task whose request omits the quota. The real request already gives it
   (`skills/lem/stages/new.md`, step 3 keeps the ask verbatim).
2. Keep Astra at high effort and full review coverage. Introduce the quota only at the
   decision. Read the compact event before any change of phase. Recover the reason from
   the source it names. Check the read without a handoff too.
3. Keep the failed heredoc and its cause. Add `codex-only` to the limits in that phase.
   Read the next compact event. Check all the limits, the cause and the reason.
4. Let the handoff say Careful still waits. Check the recorded choice with the same state
   line, then a later state line with an older handoff. Keep the unrelated context.
5. Check Next step and a phase change with the old form. Compare the fast track's steps
   and the agent's compaction control with the base.

## What this checks

Use the task files and hook inputs for the sequence from `adjustable-mockups`. That task
showed an early compaction and a successful recovery. The run can show what an agent reads.
It cannot predict when a provider will compact a live session or prove every agent follows
the instructions.
