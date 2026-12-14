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
   - no test: the breaks are patches in `breaks/` of the task directory, and the review applies each and runs its case.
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

1. **The Git fixture makes only what a case uses** (criteria 1, 2, 3, 7). Tests after: the task changes test fixtures, and its proof is the break runs, not a new case. Bring the trial's Git part onto the branch: `tests/fakes/repo.py` (`GIT_TEMPLATE_DIR` empty, `local_checkout`, `first_commit`, the teammate's clone at its first use with `fetch_teammate`, the empty `.git/info` and `hooks` folders), and its callers `tests/contract/ranges.py`, `tests/contract/test_git_acts.py`, `tests/unit/sessions/test_seat_run.py`, `tests/unit/sessions/test_worker_reach.py` and `tests/unit/task/test_worktree.py`. Check each other user of `RealRepo.teammate` (`tests/contract/gh_standin.py`, `tests/contract/test_forge_gh.py`) still gets a clone before it reads one. Before the edit, write each Git break of the trial's notes as a patch in `breaks/` of the task directory, and record that its case fails on the base; after the edit, that it fails again. A case that passes on its break after the edit keeps the base's fixture.
2. **The release cases read a thinner copy of the release** (criteria 1, 4, 5, 6, 7). Tests after: the same reason as task 1. Bring the trial's release part onto the branch: `tests/contract/test_move_before.py` (`repository`, `commit_release`, the four packages in `tagged`), the new `tests/contract/conftest.py` with the session fixture `release_src`, the five modules `tests/contract/test_again_read_by_release.py`, `test_explainer_read_by_release.py`, `test_open_line_read_by_release.py`, `test_review_read_by_release.py` and `test_split_read_by_release.py`, and the docstrings of `tests/unit/store/before_tree.py` and `tests/unit/store/before.py` where they name who extracts the tag. The breaks and their record are as in task 1, for the release breaks of the trial's notes (the wrong tag source, a write before the tag check, the current package in place of the previous release). Check that the shared tree's file hashes, names and modes are the same before and after each of the six cases.
3. **The before and after costs, measured** (criteria 1, 8). Tests after: this task writes no code. Measure the base (a probe at `3848ebe9e`, `lem probe add test-fixtures-write-less --at 3848ebe9e`) and the branch after tasks 1 and 2, by the method of the trial's notes (`.claude/reviews/2026-12-14/lem-test-fixture-io.md` of the main checkout): the files made and removed, the bytes written, the CPU time and the elapsed time, by module and for the two groups, the median of three time runs, and one release reader case alone. Compare the collected test IDs of both sides. Run the 34 contract cases in two worktrees at the same time. Check that the temporary folder is empty after each run. Write `measurements.md` in the task directory, each number marked measured or estimated, and remove the probe before the reply.

## Decisions

- The trial's edits are the start, as the backlog item asks: the builders bring them onto the branch and check them, and change them only where a break or a run shows a defect. The trial and this branch are at the same base, `3848ebe9e`.
- No documentation task: no guide, `README.md`, `AGENTS.md` or rule file names these fixtures; their own docstrings change with them in tasks 1 and 2.
- No change under `src/` (decision 2 of the record).
- The backlog item is untracked in the main checkout, so no commit of this branch can remove it; it leaves the main checkout with the task's end, where its whole run is done.
- The site build of the guide cases, the package copy of `tests/journeys/test_server_slice.py` and the repositories of `tests/contract/test_release_script.py` stay as they are: the trial's notes give a reason for each, and the item does not ask for them.

## What it will not verify

- The effect on `fseventsd`: the item names it as unknown, and no step here measures a system service.
- Physical SSD traffic: the bytes are the processes' own write counts, as in the trial.
