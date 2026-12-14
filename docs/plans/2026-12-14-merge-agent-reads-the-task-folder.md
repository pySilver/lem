# A reader seat reads the task folder

careful: yes, because the merge agent's read decides a merge ("The landing lets through a change that should not land"), and a reader that gets a read of the task folder must not get a write of `task.json` there ("A task's record is lost or wrong").

## Acceptance criteria

Size: full, because the change touches how Lem starts every reader seat on Claude and on Codex, the merge agent's brief and its standing text.

1. A Claude merge agent reads, with its file tools, each file of the task folder that its brief names.
   1. The task `artifacts-shows-one-map` is `open`, and round 2 of its review wrote a must-fix into `reviews/review-2.md` of its task folder.
   2. Lem starts its merge agent on the seat `claude/opus:high` with `lem seat run artifacts-shows-one-map merger`.
   3. The agent opens `reviews/review-2.md`, `report.md` and the pictures of `media/` with its Read tool.
   4. Its review names that must-fix, and it never says that it could not read a file of the task folder.
2. The merge agent runs no `lem` command for its read: its brief gives what its standing text asked a `lem` command for.
   1. The task `board-offers-the-new-release-with-its-changelog` holds 32 decisions, an explainer page and the project's 13 topics.
   2. Its merge agent's shell runs in a sandbox, where `lem decisions list` fails.
   3. The brief holds each decision with its story, as `lem decisions list` prints it, the path of each explainer page, and the topics.
   4. The review judges decision 4 from its story, and reads the explainer page, on a Claude seat and on a Codex seat alike.
3. A reader seat still writes nothing: Lem refuses each write of a reader in the task folder, in the worktree and in the worktree's git folders.
   1. The merge agent of `artifacts-shows-one-map` runs `touch` on a new file in the task folder, and then on one in the worktree.
   2. Each write fails with "Operation not permitted".
   3. `task.json`, the worktree and the branch are as they were before the agent started.
4. Each other reader that Lem starts reads each file outside its working folder that its brief names: the planner and the reviewer of `lem seat run`, the experts and the grilling agents, the scout and the fast track's read review. The report lists each reader, the files its brief names outside its working folder, and what changed. Example: a Claude grilling agent that Lem starts from a Codex session in the task's worktree reads `criteria.md` of the task folder.

## Tasks

1. **A Claude reader of `lem seat run` reads the task folder and writes nothing** (criteria 1 and 3; tests first: the command line of a reader is a pure function, `seat_command.claude`, and a red test of its words tells the builder what to make). `Access` gets the task folder for a reader, `cli/seat/run.py:access_of` gives it to every reader role (the merger, the planner, the reviewer, and the scout, whose working folder is the main checkout), and `seat_command.claude_reach` adds `--add-dir` with it. The merge agent's shell sandbox gets the task folder in `denyWrite` beside the worktree and its git folders, since Claude Code's sandbox writes each folder that `--add-dir` adds (`seat_command.claude_reach`'s docstring, Claude Code's sandboxing docs read 2026-12-11). Probe once with a real `claude --print` in a throwaway repository with a linked worktree and a task folder inside its main checkout, as the seat's line builds it: the Read tool reads a file of the task folder, and a `touch` in the shell is refused in the task folder, the worktree, the main checkout and the common git folder, and no branch and no ref of the repository moves. Probe a Codex merge agent's line the same way (`codex exec --sandbox read-only`): it reads the task folder, and each write it tries is refused (`task.md`, done when, names the main checkout; the experts' answers to criterion 3). Write the probe's commands and output into the task folder as `probe-reader.md`, and leave nothing else behind. Files: `src/lem/adapters/seat_command.py`, `src/lem/cli/seat/run.py`, `tests/unit/sessions/test_seat_run.py`.
2. **The merge agent's brief gives what its `lem` commands gave** (criterion 2; tests after: where the decisions go in the facts decides where their test belongs). `merge_facts.Facts` gets the task's decisions with their stories, as `lem decisions list SLUG` prints them, under a new key beside `decisions`, which stays as it is; the Markdown path of each explainer page the proposal names; and the topics of `flow.topics` as the main checkout's settings give them. `skills/lem/prompts/merge.md` reads them from the brief, names no `lem` command for its read, and asks the review to quote the line of a review file that it reads for a must-fix (`task.md`, done when: "its `merge-review.md` quotes it"). An explainer page has no Markdown file of its own: Lem folds the Markdown into the page (`src/lem/model/task/explainer_fold.py`), and a page with none is read as it is. Files: `src/lem/app/landing/merge_facts.py`, `skills/lem/prompts/merge.md`, `skills/lem/harness/claude-code/ask-merger.md`, the tests of `merge_facts`.
3. **Each other reader reads what its brief names** (criterion 4; no mark of the tests: it changes harness texts, and the code of `lem seat run` is task 1's). Read every place that starts a reader: `skills/lem/harness/claude-code.md`, its parts `ask-experts.md`, `second-opinion.md`, `plan-talk.md`, `start-nap.md`, `skills/lem/harness/codex.md`, and the briefs each reader gets (`src/lem/app/criteria/grill_brief.py`, `lem experts brief`, `prompts/scout.md`, `prompts/review.md`). For each, write one row into `report-readers.md` in the task folder: the reader, its agent and its start, its working folder, the files its brief names outside it, whether it reads them, and what keeps it from a write (a sandbox, a tool list with no write tool, or only its instructions). Repair each that does not read them: the Claude line of `codex.md`'s experts and grilling gets `--add-dir "TASK_DIR"`, and a brief that names a file it cannot reach gets that file's text or a path it can read. A reader that only its instructions keep from a write is a defect outside this task: file it by rule 6 of the builder's standing rules. The lead copies the table into the notes of the build, under the heading `stages/land.md` gives for a check the build made, so that the pull request's details carry it. Files: `skills/lem/harness/codex.md`, the parts above where a row needs it.

No documentation task: `docs/merge.md` says that the merge agent reads the task files and the reviews, which this change makes true, and no page of `docs/` says what a reader seat cannot read.

## Decisions

- Every reader of `lem seat run` gets the read of its task folder, not the merge agent alone: the planner and the reviewer read the plan and the talk's turns there too, and a `--add-dir` with no write tool gives a reader no write (Claude Code's help for `--restricted`, 2.1.346: the file tools stay inside the working directories, `--add-dir` included).
- The decisions go into the brief, not into a file of the task folder: "A task's folder keeps a file only when a later step of Lem reads it" (the owner's ruling of 2026-12-13), and the brief is a file that the step writes already.
- `decisions` keeps its command as its value, and the decisions go under a new key: a brief that an older release wrote, read again for a repeated start, keeps its meaning.
- Out of scope: GitHub from the merge agent's shell, which its sandbox's network refused on 2026-12-14; its standing text reads the pull request from the task's files.

## What it will not verify

- The read of the four merge reviews of the ask again: their tasks moved on. Task 1's probe shows the read on the line that Lem builds, with a real `claude`.
