# Match worker seats and steps

careful: yes. Task 2 moves where a lead writes the persona panel's files, next to the reach rule
that keeps a lead's edits inside its own task (the owner's topic "A builder or a lead works
outside its brief: it edits the main checkout ..."); a defect there could open another task's
files to a lead.

Three places where what Lem says and what Lem does disagree: the backlog items
`the-builder-seat-lem-seat-show-prints-names-no-effort-while-lem-seat-run-starts.md`,
`a-lead-s-edit-tool-cannot-write-the-persona-panel-s-criteria-md-in-the-main-checkout.md` and
`the-lead-can-mistake-a-missing-breaker-page-for-a-failed-seat.md`.

## Acceptance criteria

Size: full, because three separate repairs touch the seats, the panel's folder and the plan talk's stage text.

1. When the project's own builder file names a model and an effort, a task led on Codex shows and starts its builder with that model and that effort.
   1. The task's session runs on Codex, and the builder's seat is Lem's default, `claude/opus:high`.
   2. The project keeps `.claude/agents/lem-builder.md` with `model: sonnet` and `effort: low`.
   3. `lem seat show SLUG builder` prints the seat `claude/sonnet:low`.
   4. `lem seat run SLUG builder` starts `claude` with `--model sonnet --effort low`.
   - no test: the base holds it already (`builder_definition.named` and `selection` both read `model: sonnet` and `effort: low`, and `seat_command.claude` passes both flags), so no test of it can fail on the base (rule 5 of `agents/lem-tester.md`); the ask's check of an explicit effort is task 1's run of both commands, whose output its builder's report holds.
2. When the project's own builder file names a model and no effort, a task led on Codex shows and starts its builder on the file's model at Lem's default effort, `high`, and `lem seat show` says that the model comes from the file and the effort from Lem's default.
   1. The task's session runs on Codex, and the builder's seat is Lem's default, `claude/opus:high`.
   2. The project keeps `.claude/agents/lem-builder.md` with `model: sonnet` and no `effort:` line.
   3. `lem seat show SLUG builder` prints the seat `claude/sonnet:high`: the model from the file, the effort from Lem's default seat.
   4. `lem seat run SLUG builder` starts `claude` with `--model sonnet --effort high`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py` in `tests/unit/sessions/test_worker_seats.py`
3. In a task led on Claude Code, with the same file of `model: sonnet` and no effort, `lem seat show SLUG builder` prints `claude/sonnet` with no effort, names the file's path as the source, and says that Claude Code chooses the effort itself.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/sessions/test_worker_seats.py` in `tests/unit/sessions/test_worker_seats.py`
4. A lead gives its criteria to the persona panel inside its own task's folder: for the task `fix-export`, `lem cast run-dir fix-export` prints a folder under `.lem/state/tasks/fix-export/`, the lead writes `criteria.md` there with its normal edit tool and the write succeeds, and git ignores the file, so it never appears in the pull request.
   - no test: loud: on the base the reach rule refuses the lead's edit of the panel's `criteria.md` with its reason; on the branch the panel's folder is in the task's own folder, whose files the reach rule already lets the task's agents edit (`made.folder / "report.md"` in `test_criterion_12_no_edit_tool_writes_outside_the_task_or_into_lems_records` of `tests/unit/hooks/test_reach.py`); a break that puts the old folder back is that same refusal, and a task folder with no record is the loud `unread-task-record`.
5. Another task's panel stays out of a lead's reach: when the lead of `fix-export` edits `.lem/state/tasks/fix-import/panels/2026-12-20/criteria.md`, Lem refuses the edit and names the lead's own task folder as the place to write.
   - no test: the base holds it, and the change does not touch the reach rule: another task's folder is a file of the main checkout, which `reach_edit.path_refusal` refuses with a reason that names the task's folder, as `test_criterion_12_no_edit_tool_writes_outside_the_task_or_into_lems_records` holds for `made.main / "src" / "shop" / "export.py"`; the ask's check of a foreign panel is task 2's run of the hook on that path, whose output its builder's report holds.
6. When the plan discussion stops and Lem cannot make the page that explains the stop because a skill is not installed, the task waits for the owner on that cause, and no model is tried again.
   1. The plan discussion stops the task, and the skill `plannotator-visual-explainer`, which makes the stop's page, is not installed.
   2. The task waits with the line "the page of the breaker's stop cannot be made: the skill plannotator-visual-explainer is not installed", and its fix names `lem doctor`; the line names no model.
   3. The lead says that line to the owner.
   4. After the owner installs the skill and says go on, the lead makes the page and puts the stop to him again.
   5. The lead never runs `lem seat again` for this wait.
   - no test: a stage text; its test is a real plan discussion whose page skill is missing.
7. When a model of the plan discussion gives an error and no other model may stand in, the task waits with a line that names the model that failed, the planner's or the reviewer's; after the owner says go on, the lead runs `lem seat again SLUG` and starts the discussion again.
   - no test: a stage text; its test is a real plan discussion whose model fails.
8. The branch removes exactly the three backlog items this task repairs from `docs/backlog/`: `the-builder-seat-lem-seat-show-prints-names-no-effort-while-lem-seat-run-starts.md`, `a-lead-s-edit-tool-cannot-write-the-persona-panel-s-criteria-md-in-the-main-checkout.md` and `the-lead-can-mistake-a-missing-breaker-page-for-a-failed-seat.md`, and the pull request names each one and says which change fixes it.
   - no test: loud: `ls docs/backlog` lists an item while it stays.

## How it works

A plan talk that ends with the task blocked is taken up by the cause of its block (criteria 6 and 7).

```mermaid
flowchart TD
  A["The plan talk's pair ends with the task blocked"] --> B{"Does the block name a seat?"}
  B -->|"yes"| C["On the owner's go on: lem seat again, the pair opens again"]
  B -->|"no: the breaker's page cannot be made"| D["On the owner's go on: the block's own fix, the page, the breaker again"]
```

## Tasks

1. **The seat a Codex lead reads is the seat its worker starts.** Criteria 1, 2 and 3. Tests after:
   the shape of the shared seat function decides where its table test belongs.
   `lem seat run` takes a default Claude worker's model and effort from
   `builder_definition.selection(own, configured.selected())` (`src/lem/cli/seat/run.py`,
   `seat_of`), while `lem seat show` takes them from `builder_definition.named(path)`
   (`src/lem/app/sessions/seats.py`, `worker_seat`), which leaves the effort out when the file has
   none. A Codex lead starts every worker with `lem seat run` (`skills/lem/harness/codex.md`,
   "spawn-builder", which says it starts the seat `lem seat show` prints); a Claude Code lead
   starts a default worker with the Agent tool, which reads the file itself. So `worker_seat`
   reads the agent of the task's session (the newest line of the task's sessions that a lead wrote, as
   `lem cast run-dir` reads its `family`, `src/lem/addons/cast/setup.py`): on Codex it gives the
   seat of the one function `lem seat run` also calls, so the two cannot part again; on Claude
   Code it keeps today's `named` values. Beside `source`, `seat` and `definition`, which stay as they are (a Claude Code lead reads `source` to choose its Agent tool, `skills/lem/harness/claude-code.md`, "A seat from the settings"), the output gets one more part that says where the model and the effort come from: the file, Lem's default seat, or Claude Code, which chooses the effort itself when the file names none (decisions 9 and 10). The function moves out of the command line layer into
   `src/lem/app/sessions/seats.py` or a module beside it, within the import-linter layers. Bring
   the docstrings of `builder_definition`, `seats.worker_seat`, `WorkerShown` and
   `src/lem/cli/seat/show.py` in line with the change. The ask's check, kept apart from the tests:
   in a throwaway project with a task led on Codex, run `lem seat show SLUG builder` and read the
   flags `lem seat run SLUG builder` builds (`seat_command.claude` on the seat `seat_of` gives),
   once with `effort: low` in the file and once with no `effort:` line, and put both outputs in the
   report. Then, in a commit of its own, remove
   `docs/backlog/the-builder-seat-lem-seat-show-prints-names-no-effort-while-lem-seat-run-starts.md`.
   Files: `src/lem/app/sessions/seats.py`, `src/lem/cli/seat/run.py`, `src/lem/cli/seat/show.py`,
   `src/lem/adapters/builder_definition.py`.
2. **The panel's folder is in the task's own folder.** Criteria 4 and 5. Tests after: the folder's
   new place decides which reach cases change. `setup.run_dir` (`src/lem/addons/cast/setup.py`)
   makes `.lem/state/tasks/SLUG/panels/DAY`, then `DAY-2`, `DAY-3` and on for a further panel of
   the task that day, in place of `.lem/state/panels/DAY-SLUG`, when the task `SLUG` has its
   record (`places.task_folder(state, SLUG) / task_file.RECORD` is a file). A panel of no task
   keeps today's `.lem/state/panels/DAY-SLUG`: the owner's `/lem panel layout breaks on a phone`
   (`skills/lem/commands.md`) names a slug, `layout`, of no task, and a folder `tasks/layout/`
   with no record would make `task_file.published` count it as a task whose record does not read,
   so that `tasks.every` refuses every step that needs all records (`unread-task-record`, as in
   `app/tasks/open.py`, `recorded`). Such a panel runs in no task's session, where the reach rule
   does not apply. The reach rule
   (`src/lem/hooks/reach_edit.py`) does not change: a file of the task's folder that is not one of
   Lem's records is free to the task's agents already, and another task's folder is a file of the
   main checkout, which it refuses. The retention of the old `panels/` folder
   (`src/lem/store/retention/live.py`, `folders.py`, `src/lem/cli/prune/command.py`) stays, so
   the panels of a release before, and a panel of no task, still go by its rules. Change the place in
   `skills/lem-panel/SKILL.md` ("Steps", the paragraph of `PANEL_DIR`: the task's folder for a
   task, the old folder for a panel of no task) and in the docstrings of `setup.run_dir` and
   `src/lem/cli/cast/run_dir.py`. The ask's check, kept apart from the tests: run the edit hook
   through its dispatcher, as `tests/unit/hooks/test_reach.py` does, for the lead of a task on
   `criteria.md` in the folder `lem cast run-dir` printed for it (not refused) and in another
   task's `panels/` folder (refused, with the lead's task folder in the reason), and put both
   outputs in the report. Then, in a commit of its own, remove
   `docs/backlog/a-lead-s-edit-tool-cannot-write-the-persona-panel-s-criteria-md-in-the-main-checkout.md`.
   Files: `src/lem/addons/cast/setup.py`, `src/lem/cli/cast/run_dir.py`,
   `skills/lem-panel/SKILL.md`.
3. **A blocked plan talk is taken up by its cause.** Criteria 6 and 7. No tests: a stage text.
   In `skills/lem/stages/plan.md`, step 4.3, the bullet of a `blocked` hold names one cause, a
   seat. A breaker that the defender trips with the page skill missing blocks the task with no
   seat (`src/lem/model/task/stop_pages.py`, `block`; `src/lem/app/decisions/stop_block.py`),
   and `lem seat again` then refuses with `no-seat-block`
   (`src/lem/app/sessions/seats_again.py`). The value that tells the two blocks apart is the
   block's line, `hold_line` of `lem task show SLUG`: the page's block opens with "the page of the
   breaker's stop cannot be made" (`stop_pages.PAGE`, `block`) and carries no seat, while a seat's
   block names its seat. `seat_blocks` is not that value: it lists seats under any hold. The page's
   block has one route, written once in `skills/lem/prompts/session.md`, "What comes next", as a
   bullet beside "A worker's block" and before "The build", so that a fresh lead takes it too
   (today "The build" sends every block to `brief.md` and `stages/plan.md`, whose step 3 skips the
   talk when `talk` is on the record, and step 6's move to `building` would clear the hold,
   `holds.left`): mark the session as waiting (`mark-waiting`), say the block's line, and on his
   go on run the block's own fix (`lem task move SLUG STATUS --line "go on"`), then make the page by
   `load-skill` of the page skill and trip the breaker again from `handoff.md` and `breaker.md`
   (`skills/lem/stages/breaker.md`, steps 4 and 5); never `lem seat again`. Step 4.3's `blocked`
   bullet of `skills/lem/stages/plan.md` splits by that line: a seat's block takes today's path,
   the page's block that route. In `skills/lem/SKILL.md`, the `blocked` row's "it leaves no
   breaker's document" gets its one exception: the block of the breaker's page keeps `breaker.md`
   for the trip after his go on (`app/decisions/breaker.py`, `tripped`). Check
   `skills/lem/stages/talk.md` for the same one-cause reading, and change it only where it sends
   this block to the seat retry. The check before the removal: read the three texts against
   criteria 6 and 7 and the chart under "How it works", and say in the report which line of each
   text takes each case. Then, in a commit of its own, remove
   `docs/backlog/the-lead-can-mistake-a-missing-breaker-page-for-a-failed-seat.md`.
   Files: `skills/lem/stages/plan.md`, `skills/lem/prompts/session.md`, `skills/lem/SKILL.md`,
   perhaps `skills/lem/stages/talk.md`.

Criterion 8's pull request text is the lead's: its `report.md` names each of the three items with
the task and the commit that fixed it and the commit that removed it, under a heading of its own,
so that `notes.md` of `stages/land.md`, step 6, which is written from `report.md`, carries them.
The record holds only the seat's item (`backlog_item`); the report says that the branch removes the
other two, so that the notes do not list them under `## Not done` as items that stay.

No documentation task: no page of `docs/`, `README.md` or `landing/` names the panel's folder, the
worker's seat or the plan talk's block (`grep -rn "panels/" docs/*.md README.md`, 2026-12-20,
found none); the skill texts the change makes false are in the tasks that change them.

## Decisions

- **A Codex lead's `lem seat show` gives the seat `lem seat run` starts, and a Claude Code lead's
  keeps the file's own values.** It assumes that the reader of `lem seat show` is the task's lead,
  whose agent is the agent of the task's newest session line that a lead wrote (a Codex reviewer
  of a round writes one of its own in the lead's pane, review 1). It rests on the two harness files:
  Codex starts every worker through `lem seat run`, and Claude Code starts a default worker
  through its Agent tool, which reads the file. Dropping the default effort from `lem seat run`
  instead would start a Codex lead's worker below the seat's effort, against the ruling that every
  builder runs on the model and effort of its seat (2026-12-11).
- **The panel's folder moves into the task's folder, and the reach rule stays as it is.** It
  assumes that the ask's "with the existing write limits" rules out a wider reach rule. It rests on
  `reach_edit.path_refusal`, which lets an agent of the task edit any file of the task's folder but
  Lem's records, and refuses every other file of the main checkout. A panel of no task keeps the
  old folder, since a task folder with no record stops every read of all tasks
  (`task_file.published`, `tasks.every`).
- **Criteria 2 and 3 get tests; 1, 4 and 5 none.** The base already holds criteria 1 and 5, and
  criterion 4's bug is a refusal, loud; the ask's checks of the explicit effort and of a foreign
  panel are runs whose output the builders' reports hold, not tests. This changes decision 14,
  which gave criteria 1 to 5 tests.
- **The old `.lem/state/panels/` folder keeps its retention.** It assumes that panels a release
  before made still exist on the developers' Macs. It rests on `store/retention/live.py`, which
  removes them only when their task ended.

## What this plan will not verify

- A real plan talk with the page skill missing, and a real Codex-led task: the stage text of task 3
  and the seat of task 1 are checked by the tests of criteria 2 and 3, the builders' check runs and
  the next real tasks.
- The join with the tester probe changes: the maintainers check it outside this task, as the ask
  says.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.3 Astra, effort high, as its pane's status line showed them
  (seat `codex/gpt-6.3-astra:high`, from `.lem/settings.local.toml`, this machine's choice); it
  sat alone, with no stand-in.
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The say-back agreed with the criteria and the code, so the list has no question 1. Six turns, five
questions, each repaired in commit 8cdda3d03 and closed. Each is settled by the two, not checked by
the review.

2. **A panel of no task.** Task 2 put every panel under `tasks/SLUG`, and `/lem panel layout breaks
   on a phone` (`skills/lem/commands.md`) would make `tasks/layout/` with no record, which
   `task_file.published` counts and `tasks.every` refuses (`unread-task-record`). Settled: the task's
   folder only when the task's record is a file; a panel of no task keeps `.lem/state/panels/`.
   Mechanism: that condition in `setup.run_dir`. It sits on the decision "The panel's folder moves
   into the task's folder", which rests on the ask's "with the existing write limits" and on
   `reach_edit.path_refusal`; it reaches `run_dir` only. The reviewer: closed, at the cause.
3. **A fresh lead and the page's block.** A fresh lead went from "The build" to `stages/plan.md`,
   whose step 3 skips the talk when `talk` is recorded, and step 6's move clears the hold
   (`holds.left`); `SKILL.md`'s `blocked` row said no breaker document remains, while
   `breaker.py`, `tripped`, keeps it. Settled: the page's block has its own route in
   `prompts/session.md`, "What comes next", before "The build"; plan.md step 4.3 points to it;
   `SKILL.md`'s row names the exception. The reviewer: closed, at the cause.
4. **What tells the two blocks apart.** The plan split by `seat_blocks`, which lists seats under any
   hold. Settled: the split reads `hold_line`, whose page block opens with
   `stop_pages.PAGE`. The reviewer withdrew the late seat error under the page's block as a case of
   a normal talk: the defender closes the reviewer before the breaker (`prompts/defender.md`,
   step 6). The reviewer: closed, at the cause.
5. **Which test fails on the base.** Criteria 1 and 5 hold on the base, and criterion 4's bug is a
   refusal. Settled: criteria 2 and 3 get tests; 1, 4 and 5 none; the ask's checks are runs whose
   output tasks 1 and 2 put in their reports (a new decision beside decision 14). It held once: the
   repair said the existing case of `tests/unit/addons/outside/test_cast.py` (its `first_dir`)
   changes under rule 7, but that case writes no `task.json`, so the repaired `run_dir` keeps its
   old path. **Correction: that case does not change; it now holds the branch of a panel with no
   task record, and rule 7 removes nothing.** The defender refuted the need for a change with that
   cite, and the reviewer closed it.
6. **Who owns criterion 8's text and the check before each removal.** Settled: each task removes
   its item in a commit of its own after its check; the lead's `report.md` names each item with
   its fix's and its removal's commits under a heading of its own, and says that the branch removes
   the two items the record does not hold, so that the notes of `stages/land.md`, step 6, do not
   list them under `## Not done`. The reviewer: closed.

No question was raised after the first turn, and no addition was refused.

What changed in the plan: criteria 1, 4 and 5 now read "no test" with their reasons (question 5);
task 1 has the check run of both efforts and the removal in its own commit (5, 6); task 2 has the
panel of no task, the hook's check run and the removal in its own commit (2, 5, 6); task 3 splits by
`hold_line`, writes the page's route in `prompts/session.md` and the exception in `SKILL.md`, and
checks its texts before the removal (3, 4, 6); a paragraph after the tasks gives criterion 8's text
to the lead's report (6); the decisions name the panel of no task (2) and the tests of criteria 2
and 3 only (5).
