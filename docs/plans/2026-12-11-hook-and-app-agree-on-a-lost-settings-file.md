# The load fence's hook and the app agree on a team's file that git cannot read

careful: yes, because task 1 changes which team's file the load fence's hook takes its test commands from, which the owner's topic "Lem reads a project's settings wrong: what must never go wrong, the checks or who lands taken from a file the branch changed, or a default nobody chose taken for the owner's word" names.

## Acceptance criteria

Size: full, because the change reaches a careful topic: which file the hook before each shell command of a task's agent reads.

1. When origin names no default branch and git cannot read the team's settings file that the checked-out branch has committed, a task's agent's shell commands run at once, a test run too, with no wait for a free place, and `lem settings show` in that repository refuses with `settings-base` and says how to repair it.
   1. A repository has no `origin/HEAD`, as after `git init`, `git remote add origin` and a push, and its main checkout is on `main`.
   2. `main`'s committed `.lem/settings.toml` lists `[checks] tests = [".venv/bin/python -I -B tests"]`, and the working file holds the same text.
   3. The object of `main:.lem/settings.toml` is gone from `.git/objects`.
   4. On a machine that counts its test runs (`[load] slots = 1`), a task's agent runs `.venv/bin/python -I -B tests --level unit`: it starts at once, and the check does not hold it to wait for a free place.
   5. `lem settings show` in that repository refuses with the code `settings-base`, and its fix names `git fetch --refetch origin`.
   - test: `.venv/bin/python -I -B tests --level hooks tests/hooks/test_fence_team_file.py::test_a_lost_blob_of_the_checked_out_branchs_file_holds_no_call` in `tests/hooks/test_fence_team_file.py`
2. The page of a task's session for Claude Code says that the check's read of the team's file usually starts two runs of git together, names each case that starts more (a branch whose local tip and origin's differ; a default branch of origin whose copies hold no team's file, which scans the other branches; a commit in which git answers that the file is missing, with one more run for each such commit; a base that the default branch's file names; a checkout on the base whose working file differs from the newer copy's committed file), and gives the time one more run adds, with its source and date or labeled as an unmeasured estimate.
   - no test: the change is a paragraph of `skills/lem/harness/claude-code/task-session.md`.

## How it works

The read with no `origin/HEAD`, after the change:

```mermaid
flowchart TD
  A["The hook reads the team's file"] --> B{"Origin names a default branch?"}
  B -->|"yes"| C["The base's file, as today"]
  B -->|"no, or no copy of it holds the file"| D["Git reads the file in every branch tip, the checked-out one too"]
  D --> E{"Every object reads?"}
  E -->|"no"| F["No fence: the command runs, and the next lem command refuses"]
  E -->|"yes"| G{"Another branch holds a committed file?"}
  G -->|"yes"| F
  G -->|"no"| H["The working file counts: Lem is not set up yet"]
```

"The next lem command" of node F is the next one that reads the team's settings, as `lem settings show` (criterion 1, step 5); a command that reads none, as `lem version`, does not refuse (question 4 of the plan talk). The chart stays as the criteria's read gives it.

## Tasks

1. **The hook's scan reads the checked-out branch's tips too** (criterion 1). Tests first, because the case of criterion 1 is one run of the hook in a throwaway repository, and its red result tells the builder what to make. Today `others` of `src/lem/hooks/team_file.py` leaves out the checked-out branch, local and origin's copy, before `scanned` asks git, so the hook never sees that object; `unset` of `src/lem/settings/base.py` reads every tip through `holding` of `src/lem/adapters/git_cli_refs.py`, which raises `Unanswered` for an object that does not read, and drops the checked-out branch only after that read. The hook takes the same order: the one `cat-file --batch` of `scanned` asks for every tip, the checked-out branch's local and origin's ones too, which adds names to that run, and one `ls-tree` for each of the checked-out branch's tips with no committed file, only where no other tip holds one, since a held file raises the `LookupError` first (question 3 of the plan talk); only an answer of "missing" for a tip goes to `absent`, which raises `OSError` for an object that does not read; an answer that names an object of another type than a blob (a tree at the file's path) is no file in the scan, as `holds` of `git_cli_refs.py` reads it, so `batch` tells the scan the two answers apart, which today's `blobs` gives both as `None` (question 1 of the plan talk). `shown`, the read of the base, keeps its rule, an `absent` for each `None`, since the app's `show` of `git_cli_facts.py` refuses a tree there too. The `LookupError` still comes only from a tip of another branch that holds the file. The module's docstring says that the checked-out branch's tips are read too, and why. Files: `src/lem/hooks/team_file.py`, `src/lem/hooks/git_files.py`. The tester adds one case, `test_a_lost_blob_of_the_checked_out_branchs_file_holds_no_call`, to `tests/hooks/test_fence_team_file.py`, the steps of criterion 1, red on 5a5637d4d at step 4 (`RUN` is held there today); the same case checks step 5 through the app's read of the same repository (`team_text` of `src/lem/settings/base.py` refuses with `settings-base` and a fix that names `git fetch --refetch origin`), since no case covers that refusal with no `origin/HEAD` (the experts' answer on criterion 1), and a case of its own would pass on the base commit too. Two more cases guard the branch-name rule of the wider scan (question 2 of the plan talk), each in the repository of `repository` with `LISTED` on `main`, its blob intact, no `origin/HEAD`, and the checkout on `main`: `test_the_checked_out_branchs_own_file_holds_a_test_run_with_no_default`, where the hook holds `RUN` with its `lem fence -- ` line, which fails when the checked-out branch's found file reaches the scan's `LookupError`; and `test_a_branch_at_the_checked_out_commit_that_holds_the_file_holds_no_call`, with a branch `scratch` at `main`'s commit, where the hook holds nothing, as the app refuses (`no_default` of `base_refusals.py`), which fails when the scan drops the checked-out branch's tips by their commit, not by their branch's name. Both pass on 5a5637d4d: they guard the change, they prove no criterion.
2. **The documentation task** (criterion 2). `skills/lem/harness/claude-code/task-session.md`, the sentence at "Each Bash call of a task's agent pays the hook's read of the team's file" (lines 125 to 127): it says two runs of git that start together and a third on the base for an edit. The code (`src/lem/hooks/team_file.py` and `src/lem/hooks/git_files.py`, after task 1) starts more, each after the one before:
   - a `merge-base` for each branch whose local tip and origin's differ: origin's default branch, and the base its file names (`newer`);
   - a second `cat-file --batch` when origin names a default branch whose newer copy holds no team's file, for the scan of the branches (`scanned`; with no default named, the scan takes the first batch). An older copy of the default may still hold the file: `read` reads only the newer tip (question 3 of the plan talk);
   - an `ls-tree` for each commit in which git answers that the file is missing (`absent`, in `shown` and in `scanned`'s loop);
   - the reads once more for a base that the default branch's file names (`committed`);
   - a `hash-object` when the checkout is on the base and its working file's bytes differ from the newer copy's committed file: an edit, or a local base older than origin's (`edited`); a deletion starts none.
   The sentence says the usual two first, then names these cases, then the time one more run adds: about 10 ms from Python at a load of 42 on the owner's Mac with 10 cores, 2026-12-11 (`git_files.py`, its docstring), more at a higher load, and the limit of all runs together, `GIT_WAIT`, 2 s, past which the read gives up and the hook holds nothing. The medians after it stay as they are, with one line that they were taken on a repository with none of these cases.

## Decisions

- The scan reads the checked-out branch's tips in the same batch, not in a run of its own: one batch is the hook's rule for its reads (`git_files.py`, its docstring), and the app reads them in one batch too (`holders` of `git_cli_refs.py`).
- The criteria are the ladder's picks (decisions 3 and 4 of `lem decisions list`): criterion 1 the experts' pick of the personas' rewrite, with the scope "when origin names no default branch" that the dialectic found; criterion 2 the lead's pick after the experts split, with the cases the dialectic and the experts found in the code.
- The hook does not tell the developer anything: a read it cannot make is no fence, and the next `lem` command that reads the team's settings (`lem settings show`, a landing's check) refuses with git's words, as criterion 3 of the plan of 2026-12-11, "team-settings-read-from-the-base-or-refused", says.

## What it will not verify

- The cost of the added names in the batch and of the `ls-tree` they may add: no measurement, since the scan runs only with no `origin/HEAD` or with a default whose newer copy holds no team's file, where Lem is not set up yet, refuses, or reads the working file of a checkout on a local default older than origin's (question 3 of the plan talk).
