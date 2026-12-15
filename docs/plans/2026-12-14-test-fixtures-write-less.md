# Git and release tests write fewer files and use less CPU

careful: yes — "A pull request says green when it should not: a check failed" and "A criterion's test is taken as its proof when it is not": tasks 1 and 2 make the Git and release fixtures thinner, and a fixture too thin lets a case pass on a break it caught before.

## Acceptance criteria

Size: full, because the change touches the Git fixture that 28 test files use and the release fixtures of six cases, and a fixture that is too thin could hide a break.

1. After the change, each changed test file collects the same tests as on the base commit and each one passes when run alone, with the other changed files, on four workers, and in two throwaway worktrees that the run makes and removes at the same time.
   1. On the base `3848ebe9e`, the 201 unit cases and the 34 contract cases of the trial's selection pass.
   2. After the change, the same 201 and 34 IDs are collected, and each passes.
   3. Two worktrees run the 34 contract cases at the same time, and both pass.
   - no test: the change keeps what each case proves; the landing's run of the suite holds it.
2. The dirty-reset test `test_a_reset_refuses_and_keeps_the_bytes[dirty]` makes one throwaway repository with one commit on `main`, and no longer makes a bare origin, a checkout, a push and a second clone that acts as another developer.
   - no test: the change keeps what each case proves; the landing's run of the suite holds it.
3. A test makes a second clone that acts as another developer only when it pushes a change from outside the checkout under test, or when it asks for that clone by name, and no test repository gets Git's sample hooks, so a `git init` in a test makes 2 files where it now makes 18.
   - no test: the change keeps what each case proves; the landing's run of the suite holds it.
4. The missing-tag test in `tests/contract/test_move_before.py` copies none of Lem's source: its repository holds only the record test files and a real tag `v9.9.9`, and when asked for `v0.4.99` the command refuses, names that tag, tells me to run `git fetch --tags`, and changes no file.
   - no test: the change keeps what the case proves; the landing's run of the suite holds it.
5. The valid-tag test in `tests/contract/test_move_before.py` copies only the four packages needed to read and write a record (`lem/__init__.py`, `kernel`, `records`, `store`), and still shows that the records were written by the tagged code, not the current code: the tag adds a `MARK` key and an extra blank line, and a later commit removes them.
   - no test: the change keeps what the case proves; the landing's run of the suite holds it.
6. One test process unpacks the previous release `v0.4.32` one time, and the six tests that use it to read records share that copy read-only; each test keeps its own records, repositories and worktrees, and the shared copy has the same bytes before and after each test.
   - no test: the change keeps what each case proves; the landing's run of the suite holds it.
7. Each deliberate break still makes its case fail after the change, and a case that no longer fails on its break keeps its old fixture.
   1. A builder breaks the code a case guards in a throwaway copy, for example a push that sends the branch's head in place of the commit it names.
   2. On the base, `test_a_push_sends_the_named_commit_and_keeps_a_commit_it_did_not_lease` fails on that break.
   3. After the change, the same case fails on the same break.
   4. When a changed case passes on its break, its fixture goes back to the base's for that case.
   - no test: it reaches "A criterion's test is taken as its proof when it is not", and no test can hold a change whose subject is the tests themselves: its proof is the break record, `breaks/record.md` in the task directory, one row for each changed case with its patch, its command, and the case's `FAIL NAME: WHY` line on the base and on the branch with each patch applied, which the builders write, and the same line from the tester's run 2, which applies each patch at the tip in its own `break-copy`. The review applies no patch: it reads the record, and its evidence for this line is a run it makes of the changed cases at the tip (`prompts/review.md`, step 7, a `no test` line with a reason). This is no `caught by` line, so the replay of an unchanged test file does not apply.
8. The before and after costs are on record: for each changed module and for the two groups together, the files made and removed, the bytes written, the CPU time and the elapsed time, and the cost of one release reader case alone; each number says whether it was measured or estimated, and the temporary folder is empty after each run.
   - no test: the numbers are a report in the task directory, not a behavior of the tests.

## How it works

Which repository a case gets after the change:

```mermaid
flowchart TD
  A["A case needs a repository"] --> B{"Does it push, fetch, lease or read origin?"}
  B -->|"no"| C["One local checkout with one commit"]
  B -->|"yes"| D["A bare origin and the main checkout"]
  D --> E{"Does someone else push, or does the case ask for the clone?"}
  E -->|"no"| F["No teammate's clone"]
  E -->|"yes"| G["The teammate's clone, made at its first use"]
```

## Tasks

**Who edits the tests.** The code of tasks 1 and 2 is test code: the fixtures, and in each existing case the lines that say which repository or release tree it gets. That is the builder's code for this plan, and rule 3 of the builder's file ("you commit and edit no test") does not reach it: that rule is about a test that proves a criterion, and no criterion of this plan gets a new test. A builder changes no assertion, no case's name and no parameter row; a case that would need one is a `disputed test` in its report. The tester's run 2 writes no test: each criterion's line stands as the plan gives it. It makes its `break-copy` at the tip (rule 2 of the tester's file, "The copy"), applies each patch of `breaks/` there, runs that row's command, and adds the case's `FAIL NAME: WHY` line to the row, or marks the row `passed on the break` when the case passed; it then corrects a criterion's line that the record does not hold, and removes the copy.

**Where the trial's edits come from.** `trial.diff` in the task directory, `/Users/Silver/Projects/GitHub/lem/.lem/state/tasks/test-fixtures-write-less/trial.diff`: the trial's 12 changed files, equal byte for byte to `git diff` of the trial's worktree when the plan was talked (2026-12-15). Apply the part of a task with `git -C WORKTREE apply --include=PATH ...`, never from the trial's worktree. Its 13th file, the untracked `tests/contract/conftest.py`, is not in the diff, and its whole text is in task 2.

**A break for each changed case.** A changed case is a case whose own lines the trial changed, or whose fixture call it changed (`local_checkout` in place of `RealRepo.init`, a `release_src` in place of `tree`), and each case of `tests/contract/test_commit_bodies.py` and `tests/contract/test_removed_lines.py`, which get `ranges.Real`. Each changed case gets a break of its own in the code it guards, one that this case catches by its assertion on the base, so that another check of the same case cannot catch the break in its place. One row for each in `breaks/record.md`: the case, the patch file in `breaks/`, the command, and the case's `FAIL NAME: WHY` line on the base and on the branch (printed by `tests/conftest.py` `Lines.say_result`; the run's last line, `tests/levels.py` `time_line`, gives no cause). A row whose `WHY` is an error of a fixture or of a setup step, not the case's assertion, is no catch. The trial's notes name 19 such tests; the rows are counted from the cases, not from the notes.

1. **The Git fixture makes only what a case uses** (criteria 1, 2, 3, 7). Tests after: the task changes test fixtures, and its proof is the break runs, not a new case. Bring the trial's Git part onto the branch: `tests/fakes/repo.py` (`GIT_TEMPLATE_DIR` empty, `local_checkout`, `first_commit`, the teammate's clone at its first use with `fetch_teammate`, the empty `.git/info` and `hooks` folders), and its callers `tests/contract/ranges.py`, `tests/contract/test_git_acts.py`, `tests/unit/sessions/test_seat_run.py`, `tests/unit/sessions/test_worker_reach.py` and `tests/unit/task/test_worktree.py`. Check each other user of `RealRepo.teammate` (`tests/contract/gh_standin.py`, `tests/contract/test_forge_gh.py`) still gets a clone before it reads one. In `tests/conftest.py`, `isolate` sets `GIT_TEMPLATE_DIR` to an empty value after its cut of `GIT_*`, and its comment says why: a test that runs `git init` or `git clone` with no `git_env()` (`tests/unit/landing/machines.py`, `test_lent_place.py`, `test_two_counts.py` and the other files that call git directly) then makes no sample hooks either, as criterion 3 asks of every test repository. Count the files of one such `git init` before and after, and give both numbers in the report. Before the edit, make each break of "A break for each changed case" in a probe at the base (`lem probe add test-fixtures-write-less --at 3848ebe9e`), never in the worktree, keep it as a patch in `breaks/`, and record that its case fails on the base; after the edit, in a probe at the branch's tip, that it fails again. Each row of `test_a_reset_refuses_and_keeps_the_bytes` has its own break: for `dirty`, the clean check of `Branches.reset` in `src/lem/adapters/git_cli_acts.py` taken out, which the `ignored` row's break, `ignored_collision` taken out, does not reach. A case that passes on its break after the edit keeps the base's fixture. Remove each probe before the report.
2. **The release cases read a thinner copy of the release** (criteria 1, 4, 5, 6, 7). Tests after: the same reason as task 1. Bring the trial's release part onto the branch: `tests/contract/test_move_before.py` (`repository`, `commit_release`, the four packages in `tagged`), the new `tests/contract/conftest.py` with the session fixture `release_src`, the five modules `tests/contract/test_again_read_by_release.py`, `test_explainer_read_by_release.py`, `test_open_line_read_by_release.py`, `test_review_read_by_release.py` and `test_split_read_by_release.py`, and the docstrings of `tests/unit/store/before_tree.py` and `tests/unit/store/before.py` where they name who extracts the tag. The breaks and their record are as in task 1, for each changed case of this task (the trial's notes name the wrong tag source, a write before the tag check, and the current package in place of the previous release). Check that the shared tree's file hashes, names and modes are the same before and after each of the six cases.

   **The missing-tag case follows criterion 4**, which the owner approved: its repository holds `tests/unit/store` alone, one commit and the real tag `v9.9.9` (`RELEASE`), with no source and no mark, as the trial's `repository` and `commit_release` make it. The sentence of `task.md`, Outcome, After 2, that the missing-tag test "still has both marks and a different commit after the tag", is the valid-tag case of criterion 5; where the two read differently, the approved criterion is right, and the builder's brief says so.

   **The whole text of `tests/contract/conftest.py`**, the trial's untracked file, as it stood when the plan was talked:

   ```python
   """The previous release is read-only input for the contract cases."""

   from typing import TYPE_CHECKING

   import pytest

   from unit.store.before_tree import tree

   if TYPE_CHECKING:
       from pathlib import Path


   @pytest.fixture(scope="session")
   def release_src(tmp_path_factory: pytest.TempPathFactory) -> Path:
       """Extract the tag once per worker. Each child runs with -B and its own task data.

       The open-line case reads the plugin files beside the source.
       """
       folder = tmp_path_factory.mktemp("release")
       return tree(folder, ("src", "skills", "agents")) / "src"
   ```
3. **The before and after costs, measured** (criteria 1, 8). Tests after: this task writes no code. Measure the base (a probe at `3848ebe9e`, `lem probe add test-fixtures-write-less --at 3848ebe9e`) and the branch after tasks 1 and 2, by the method of the trial's notes (`.claude/reviews/2026-12-14/lem-test-fixture-io.md` of the main checkout): the files made and removed, the bytes written, the CPU time and the elapsed time, by module and for the two groups, the median of three time runs, and one release reader case alone. Compare the collected test IDs of both sides. The runs of criterion 1 on the branch's tip, each with its command and its last line in `measurements.md`:
   - each changed test file alone, and `tests/contract/test_commit_bodies.py`, `tests/contract/test_removed_lines.py` and `tests/contract/test_forge_gh.py`, which call the changed helpers;
   - all of them together through the entry, the unit files on its four workers and the contract files in its one process;
   - the contract files of the 34 cases on four pytest-xdist workers too (`-p xdist --numprocesses 4`, as `tests/levels.py` `parallel` gives the unit level), since `release_src` is made once in each worker;
   - two probes at the branch's tip, made by the run and removed after it, each running the 201 unit cases and the 34 contract cases at the same time as the other; both pass, and each temporary parent is empty after. Write `measurements.md` in the task directory, each number marked measured or estimated, and remove the probe before the reply.

## Plan talk

**Who argued the plan.** The reviewer: Codex, `gpt-6.3-astra` at `high` (its pane's status line: "GPT 6.3 Astra high"), the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; one reviewer sat, with no stand-in. A different model family from the defender. The defender: Claude Code, Opus 5.5 at `high` (its pane's status line: "Opus 5.5 high"). Four turns; the turns are in `talk-turns.md` of the task directory.

**The say-back** agreed with the criteria and with the code (`RealRepo.init`, `test_move_before.tagged`, `before_tree.tree`): no question 1.

**The list**, as the reviewer gave it:

2. *Who edits the existing tests in tasks 1 and 2* (builder rule 3: "you commit and edit no test"). Settled: the paragraph "Who edits the tests" gives the fixtures and each case's setup lines to the builders, with no assertion, name or row changed, and the tester's run 2 writes no test. Cite: `agents/lem-builder.md` rule 3 is about a test that proves a criterion; no criterion here gets one. Settled by the two, not checked by the review.
3. *How the review replays every break of criterion 7.* A design choice, open: `stages/plan.md`, step 5, takes it after the talk, and its pick is below under "The talk's open question".
   - The plan's position: criterion 7's line names the record `breaks/record.md` (case, patch, command, last line on the base and on the branch) and the review's own run, a patch applied at the tip in its copy (`prompts/review.md`, step 7, a `no test` line with a reason, whose evidence is "a run you made").
   - The reviewer's position: the opening of `prompts/review.md` allows the review a patched copy only for the step 7 replay of `caught by` lines, so a review of this plan has no copy to patch; and the "last line" of a run is `tests/levels.py` `time_line` ("level NAME: TIME"), which does not tell a fixture error from the assertion's failure, while `tests/conftest.py` `Lines.say_result` prints `FAIL NAME: WHY` before it.
4. *Which cases get the before and after break.* Settled: "A break for each changed case" defines a changed case and gives each its own break; the `dirty` row of `test_a_reset_refuses_and_keeps_the_bytes` loses the clean check of `Branches.reset`, which the `ignored` row's break (`ignored_collision`) does not reach. Cite: `src/lem/adapters/git_cli_acts.py` `Branches.reset`. Settled by the two, not checked by the review.
5. *How task 3 proves criterion 1 for each changed file.* Settled: task 3 lists the runs on the branch's tip, the callers of `ranges.Real` and `test_forge_gh.py` among them, the contract files on four workers, and two probes at the tip at the same time. The reviewer's note: the four-worker run of the contract files takes the form `tests/__main__.py` `run_level` passes, since the entry's own parser refuses `-p xdist --numprocesses 4`. Settled by the two, not checked by the review.
6. *Criterion 3 and the tests that call git directly.* Settled: `isolate` in `tests/conftest.py` sets `GIT_TEMPLATE_DIR` empty after its cut of `GIT_*`. Cite: `tests/unit/landing/machines.py` `made`, `test_lent_place.py` and `test_two_counts.py` run `git init` with no `git_env()`. Settled by the two, not checked by the review.
7. *Which instruction rules the missing-tag case.* Settled: criterion 4, over the sentence of `task.md`, Outcome, After 2, which is the valid-tag case of criterion 5. Cite: `tests/unit/store/move_before.py` checks the tag before it extracts. Settled by the two, not checked by the review.
8. *Where the builder of task 2 gets `release_src`.* Settled: `trial.diff` of the task directory is the one source (byte for byte the trial's `git diff`, checked by both), and task 2 holds the whole text of `tests/contract/conftest.py`. Settled by the two, not checked by the review.
9. *What removes the untracked backlog item.* Settled: nothing does; the Decisions line leaves it with the owner, also after a drop. Cite: `src/lem/app/landing/merge_item.py` `removed` and `src/lem/store/reviewer_items.py` `relative` take only `.lem/state/backlog`. Settled by the two, not checked by the review.

**Mechanisms a repair added.**
- `GIT_TEMPLATE_DIR` empty in `isolate` of `tests/conftest.py` (question 6). It sits on criterion 3, which the owner approved ("no test repository gets Git's sample hooks"), and changes the plan's decision to set it in `git_env` alone. The reviewer: closed, at the cause.
- The record `breaks/record.md` (questions 3 and 4). It sits on criterion 7 and the `task.md` line "Each deliberate break of the trial's notes still makes its case fail". The reviewer: closed, at the cause, for question 4; question 3 held over its "last line" and its patched copy.

**Raised, not argued:** none. **Refused as unpriced:** none.

**What changed in the plan,** commit `fd3fd948`:
- before the tasks: the paragraphs "Who edits the tests" (question 2), "Where the trial's edits come from" (question 8) and "A break for each changed case" (question 4);
- criterion 7: its `no test` line (question 3);
- task 1: `GIT_TEMPLATE_DIR` in `isolate` with a count of one direct `git init` (question 6), the breaks in probes, and one break for each reset row (question 4);
- task 2: the missing-tag case under criterion 4 (question 7), and the whole text of `tests/contract/conftest.py` (question 8);
- task 3: the runs of criterion 1 on the branch's tip (question 5);
- Decisions: the untracked backlog item stays with the owner (question 9).

**The talk's open question.** Question 3 climbed the ladder after the talk (`stages/plan.md`, step 5) as decision 3 of the record. The gate's judge answered `checkable`, and the check, a read of the opening of `prompts/review.md` and of rule 2 of `agents/lem-tester.md`, shows option B: the review applies no patch; each row of `breaks/record.md` keeps the case's `FAIL NAME: WHY` line on the base and on the branch; the tester's run 2 applies each patch at the tip in its `break-copy` and adds its own `FAIL` line. The reversed decision is written into criterion 7's line, "Who edits the tests" and "A break for each changed case". No criterion's text changed.

Agreement carries no authority: the review before the pull request reads each settled position as a claim.

## Decisions

- The trial's edits are the start, as the backlog item asks: the builders bring them onto the branch and check them, and change them only where a break or a run shows a defect. The trial and this branch are at the same base, `3848ebe9e`.
- No documentation task: no guide, `README.md`, `AGENTS.md` or rule file names these fixtures; their own docstrings change with them in tasks 1 and 2.
- No change under `src/` (decision 2 of the record).
- The backlog item is untracked in the main checkout, so no commit of this branch holds or removes it, and no step of Lem deletes an untracked file there (the merge's removal reads only `.lem/state/backlog`, `src/lem/store/reviewer_items.py` `relative`). The task does not delete it either: a file of the main checkout is the owner's, also after a drop. The report's "worth a look" and the pull request's details name it as his file to delete once the change is on `main`.
- The site build of the guide cases, the package copy of `tests/journeys/test_server_slice.py` and the repositories of `tests/contract/test_release_script.py` stay as they are: the trial's notes give a reason for each, and the item does not ask for them.

## What it will not verify

- The effect on `fseventsd`: the item names it as unknown, and no step here measures a system service.
- Physical SSD traffic: the bytes are the processes' own write counts, as in the trial.
