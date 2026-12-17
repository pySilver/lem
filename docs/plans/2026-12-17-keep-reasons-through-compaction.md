# Keep reasons through compaction

Status: built in da560ad7a and d6965c3a3. The plan talk changed the decisions in 022bda3ab.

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
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_versions.py::test_compact_points_to_the_decisions_without_a_handoff` in `tests/hooks/test_versions.py`
2. When another agent could reasonably repeat a failed approach, the agent records the attempt and its cause as soon as it fails.
   1. An unquoted shell heredoc executes the file names in backticks and removes them from the handoff.
   2. Compaction occurs in the same phase.
   3. The next agent can explain the lost text and avoid the same mistake.
   ```mermaid
   flowchart TD
     A{"Could another agent reasonably try it again?"} -->|"Yes"| B["Keep the attempt and the reason it failed"]
     A -->|"No"| C["Continue"]
   ```
   - no test: The topic is “A task's record is lost or wrong.” Only a real task shows whether the agent saves the cause in Failed and gives it to the next worker.
3. A short Constraints section in `handoff.md` keeps the limits that still apply after each update.
   1. Before the first phase change, the handoff calls for Astra at high effort and full review coverage.
   2. The agent adds the requirement to use `codex-only` and updates the handoff in the same phase.
   3. After compaction, the agent follows all three directions and can still recover the decision reason and the failed attempt.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_versions.py::test_the_compaction_summary_has_a_part_for_constraints tests/hooks/test_host_versions.py::test_the_handoff_after_an_update_has_a_part_for_constraints` in `tests/hooks/test_versions.py` `tests/hooks/test_host_versions.py`
4. The task record takes priority whenever the handoff disagrees with it.
   1. The task record says that the owner chose Careful.
   2. A handoff says that the choice still awaits an answer.
   3. After compaction, the agent follows the recorded choice and proceeds with the careful review.
   ```mermaid
   flowchart TD
     A{"Does the handoff agree with the record?"} -->|"Yes"| B["Use its context"]
     A -->|"No"| C["Follow the task record"]
   ```
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_versions.py::test_compact_puts_the_record_before_a_conflicting_handoff` in `tests/hooks/test_versions.py`
5. An older handoff still works for recovery and phase changes. For example, the agent can use Next step when the handoff lacks Constraints.
   - no test: The change keeps the old form readable under the two-release rule. The base already accepts a handoff without Constraints. Only a real task shows how the agent uses Next step.
6. Each agent controls when it compacts. A small task keeps its usual approvals, waits and agents.
   1. A developer corrects a typo on the fast track.
   2. Lem uses the existing task files and the usual builder.
   3. The change adds no approval, wait, agent, periodic summary or separate `NOTES.md` file.
   - no test: The owner's rule gives each agent control of compaction. The change keeps that behavior. Only a real task shows the approvals, waits and agents for a typo.

## Tasks

1. **Keep the context when it changes and read it back against the record** (criteria 1–6).
   Tests first. The commands in the compact event and the headings in the two separate sets
   of instructions are outputs we can check before the edit.
   - Put the rule for the task's session in `skills/lem/SKILL.md` and
     `skills/lem/prompts/session.md`. Give the handoff its short Constraints part in
     `skills/lem/templates/handoff.md`. Follow that form at a stop in
     `skills/lem/stages/breaker.md` too.
   - Follow a failed attempt from the worker's report to the next brief in
     `skills/lem/stages/build.md` and the report rules of `agents/lem-builder.md`,
     `agents/lem-tester.md` and `agents/lem-writer.md`. For the fast track use
     `skills/lem/prompts/small.md` and "The fast track" of `skills/lem/stages/new.md`.
   - Carry the limits on a review to its agent in `skills/lem/stages/land.md` and
     `skills/lem/prompts/review.md`. Match the rule for the default profile in
     `skills/lem/harness/codex.md` and `skills/lem/harness/claude-code/review-tool.md`.
     Say in step 6 of the landing which decisions go into the notes.
   - Match the instructions in `src/lem/hooks/precompact.py`, the compaction sections of
     `skills/lem/harness/codex.md` and `skills/lem/harness/claude-code/task-session.md`,
     and the stand-alone handover in `src/lem/cli/plugin_gone.py`.
   - Check the hook and the update refusal beside the cases in `tests/hooks/test_versions.py`
     and `tests/hooks/test_host_versions.py`. Check the choices a session makes on the run below.

## Plan talk

The defender and the reviewer both ran Codex, GPT 6.3 Astra, high, as their panes
showed. Same family. Both seats came from this Mac's `.lem/settings.local.toml`.
The two paragraphs agreed with the approved criteria and the code at `4dfdb57c9`.
The reviewer started the list at 2. All the repairs in `022bda3a` belong to task 1.

2. **Where can a local reason get published?** At the cause. Keep the reason in Settled
   and out of the report's decisions and the proposal notes. Check both inputs to
   `src/lem/app/landing/pr_text.py`, `decided`, on the first proposal —
   settled by the two, not checked by the review.
3. **Who applies the limits when the request lacks them?** At the cause. Pass the
   current limits to the agent that chooses the profile. Check the command and its
   coverage (`src/lem/app/landing/round_records.py`, `routed`). The reviewer called
   the check of an early answer a layer over the existing floor check. It stays.
   `src/lem/model/landing/early_taken.py`, `counts`, can accept an answer from another
   profile at the same floor. Check `ran` and the evidence of the run before reuse
   (`skills/lem/prompts/review.md`, step 8, criterion 3) —
   settled by the two, not checked by the review.
4. **Who keeps a failure when the next try works?** At the cause. Start the worker's
   own report at the failure. The session takes the cause into Failed and the next
   brief. The reviewer withdrew the hold on the repair run. Task 1 owns the presence
   check in `skills/lem/stages/build-repair.md`, “The repair run”.
   A draft of `reports/tests-repair.md` still needs the tester's result and replacement
   line (`skills/lem/stages/build.md`, step 7, and `agents/lem-tester.md`, “Your report”) —
   settled by the two, not checked by the review.
5. **What can a session recover without a handoff?** At the cause. Use separate inputs
   in check 2. The decision list gives the numbered reason, the first handoff the
   session's local one (`src/lem/model/decisions/book.py`, `listed`, and
   `src/lem/hooks/precompact.py`, `restored`) —
   settled by the two, not checked by the review.

The six turns in `talk-turns.md` closed all four questions. Each repair counts once
at the cause, including question 3 with its check of an early answer. No question
went up the ladder. None came after the list and no addition lacked its price.

## Decisions

- The task's session writes at the event, even in the shape. Give a decision its reason at
  once in the decision it already logs. Where the repository cannot tell why and the choice
  belongs only to the session, write Settled at once, even if that starts the handoff.
  A local limit on how to run a tool goes there with its reason (criterion 1). Keep that
  detail in the task folder. It supplies neither a decision for the owner nor a line for
  the report's decisions or the proposal notes. A real decision for the owner still gets
  its log entry with a reason fit to publish. Refer to it by number in Settled.
  The log reaches the pull request and merge commit (`app/decisions/said_after.said`,
  `model/landing/merge_decided.line`). The notes reach the first proposal too
  (`app/landing/pr_folds.parted` and `without`). A second entry in either place can
  publish a private reason before anyone reads the proposal.
- Write or update the one handoff when a limit must carry over or changes, or a failure
  is worth another agent knowing about. Keep the attempt and cause in the first sentence
  of its Failed item (`model/task/learned.stopped`). Keep the limits still in force, remove
  spent ones, and carry the useful facts through each whole rewrite, including a change
  of phase. Use the existing header and sections. A plain typo needs no early handoff.
  The session writes the handoff. At a plan talk's breaker, the defender reads it and
  writes in the lead's place while the lead waits.
- A worker with a report under `reports/` or `investigation.md` starts it at the first fact worth
  keeping (criteria 1 and 2). Write the attempt and cause there before the next try,
  even when the next try succeeds. Keep the line through the final write. Mark the
  draft unfinished until then. Several builders can work at once (`stages/build.md`,
  step 2). A shared write can lose another's line. A command's last output alone can
  miss why a shell removed the names, as happened in this task.
  Read the facts on return and on recovery before another start, even from a draft.
  A draft counts as no final report (`cli/seat/run.reported` keeps a nonempty write
  even if the worker stops). Keep the existing missing-report path in `prompts/session.md`.
  A worker with a reply alone, or a refused write, states the fact in its turn at once
  and includes it in its reply, on the checks line for the fast track. Its first write
  to the task files is the session's on receipt (`harness/claude-code.md`, "spawn-builder").
  A lost reply can lose that fact. In each case the session puts the failure in Failed
  as soon as it learns it and gives the next worker who could repeat it that line.
  Keep the stop after two tries in rule 8 of the builder's file.
- On recovery read `lem task show SLUG` and `lem decisions list SLUG` before acting on the
  handoff or the summary, even with no handoff. The first gives the state and owner marks
  (`app/tasks/listing.Row`), the second the choices and reasons (`model/decisions/book.listed`).
  `book.appended` adds a decision without a state line. Follow the record on every conflict,
  whatever the dates, and keep the other facts even from an older handoff.
- Apply each live limit where the work starts (criterion 3 and `directions.md`).
  The session checks the seat, model and effort. For each fresh review, the early read
  too, put just the applicable execution limits in the launch message with the brief's
  path. Give the profile, model, effort and required coverage, leaving the private reason
  and the builder's reasoning behind. The reviewer takes them from the session alone.
  Both launches mark the review tool with `LEM_REVIEW=1` so its agents keep the task's
  guards without the compaction hooks giving them the handoff or the decision command.
  `app/landing/review_brief.inputs` can carry a request and plan that predate the choice.
  Reading those alone can send the round to a provider with no quota.
  Use the named profile in place of the default after checking its roster against the
  full set. Keep the reviewer's independent call and the floor. A limit can raise the
  coverage of a conflict's resolution too. If no permitted
  profile can run the required set, name the reason in the existing silent attempt
  (`model/landing/review_form.silent`). Never lower coverage or silently switch.
  Reuse an early answer only if it meets the current limits too
  (`model/landing/early_taken.counts` checks the floor, not the profile). Otherwise
  take the whole read as for a mismatched range. With no limit, use the usual launch.
- Give those reads in the context that `hooks/session.recorded` returns after a compact event.
  The hook still reads the files. The session runs the commands. The update refusal must
  stand alone because the plugin can be gone. The fresh session reads the decisions there
  (`cli/gone_words.HANDING` limits the old one). Keep the required parts and phase and time
  checks of `app/sessions/handoff_parts.py` and `handoff.checked`. An extra heading works now.

## The recovery check

1. Use a task whose request and plan omit the quota and the profile. The real request gives both
   (`skills/lem/stages/new.md`, step 3 keeps the ask verbatim).
2. Read the compact event before a change of phase with two separate inputs.
   - No handoff yet. Give a numbered decision a reason found only in its log entry.
     Follow the hook's commands and recover that reason by number from the decision list.
   - Keep Astra at high effort and full coverage. Introduce the quota only when the
     session chooses the profile. Recover the reason from Settled in the first handoff.
     Check that the log and the first proposal's notes and text omit this local reason.
     Use the local rendering of the proposal. Keep a real decision and its reason in it.
3. Keep the failed heredoc and its cause. Add `codex-only` to the limits in that phase.
   Read the next compact event. Check all the limits, the cause and the reason. Follow
   the review dispatch to the chosen command. Compare the model and effort and the lenses
   in `.revmux/prompts/profiles/codex-only.md` with the directions and the full roster
   in `comprehensive.md`. Reject an early answer from the wrong profile. Check a
   worker that fixes the heredoc on its next try. Read
   the draft before that try, then the final report, Failed and the next worker's brief.
   Stop at the draft too and check that the session still needs the worker's result.
4. Let the handoff say Careful still waits. Check the recorded choice with the same state
   line, then a later state line with an older handoff. Keep the unrelated context.
5. Check Next step and a phase change with the old form. Compare the fast track's steps
   and the agent's compaction control with the base. Check a reply with a failure and
   a plain typo without one. Compare real tasks with and without the instructions for
   time, tokens, defects, repair rounds and owner interventions. Name each task and
   source and mark missing measures unmeasured.

## What this checks

Use the task files and hook inputs for the sequence from `adjustable-mockups`. That task
showed an early compaction and a successful recovery. The run can show what an agent reads.
It cannot predict when a provider will compact a live session or prove every agent follows
the instructions.
