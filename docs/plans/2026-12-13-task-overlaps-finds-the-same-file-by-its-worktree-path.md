# lem task overlaps finds the same file by each way of writing it

careful: no. `lem task overlaps` reads branches and prints a list; it writes no record, moves no branch, decides no landing and changes no setting, so no topic of `flow.topics` is in reach, and the change is no pattern other product code copies.

Backlog item: `docs/backlog/lem-task-overlaps-lists-nothing-for-a-path-written-another-way-than-git-names-it.md`.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change is one rule of one command.

1. A path that does not start with `/` always counts from the top of the worktree, never from the current folder or the `--repo` folder, so `shop/export.py`, `./shop/export.py` and the file's full path on disk all list the same tasks, files and lines, even from inside `shop/`, where `./export.py` means a top-level `export.py`.
   1. Tasks fix-a and fix-b of a throwaway repository both change `shop/export.py`; the task SLUG that asks has its worktree at `/tmp/lem-x/wt`.
   2. From `/tmp`, `lem --repo /tmp/lem-x/wt task overlaps SLUG shop/export.py` lists fix-a and fix-b, each with `shop/export.py` and the lines its branch changes there.
   3. `lem --repo /tmp/lem-x/wt task overlaps SLUG ./shop/export.py` prints the same list, and so does `./shop/export.py` with `--repo /tmp/lem-x/wt/shop`, or run from `/tmp/lem-x/wt/shop` with no `--repo`; there `./export.py` names `export.py` at the top of the worktree, not `shop/export.py`.
   4. `lem --repo /tmp/lem-x/wt task overlaps SLUG /tmp/lem-x/wt/shop/export.py` prints the same list, and so does the same file through `/private/tmp`, which `/tmp` links to on macOS.
   - no test: a read for a builder, which writes no record and decides nothing, reaches no topic and no form of a record; the builder's check by hand from /tmp (its report, "== criterion 1") is the proof
2. A folder written with a final slash, as `shop/`, `./shop/` or `/tmp/lem-x/wt/shop/`, matches every file under it, so each lists fix-a and fix-b with `shop/export.py`.
   - no test: the folder match of a read for a builder reaches no topic and no form of a record; the builder's check by hand from /tmp (its report, "== criterion 2") is the proof
3. A path with no final slash, written as Git names it, with `./` in front, or as its full path on disk, matches that exact path or, for a folder, the files under it, and never a longer path that only begins with the same letters: fix-a also changes `shop/exports/x.py` and fix-b also changes the submodule `vendor/lib`, which Git names as one path; `shop` lists fix-a and fix-b with `shop/export.py`, and fix-a with `shop/exports/x.py` too, `shop/export` lists neither task, and `vendor/lib` still lists fix-b with `vendor/lib`.
   - no test: Git's pathspec rule in the match of a read for a builder reaches no topic and no form of a record; the builder's check by hand from /tmp (its report, "== criterion 3", with shop/export and vendor/li) is the proof
4. A third open task, fix-c, whose branch is not on this machine, is listed with no file and the reason "its branch is not here", whether the file is written `shop/export.py`, `./shop/export.py` or `/tmp/lem-x/wt/shop/export.py`, and nothing is fetched to look for it.
   - no test: the change leaves the branch reads and the fetch-free rule of app/tasks/branch_paths.py as they were, and a read for a builder reaches no topic; the builder's check by hand (fix-c with "its branch is not here", refs and FETCH_HEAD unchanged) is the proof
5. Any path that points outside the worktree that holds the `--repo` folder (the current folder when there is no `--repo`) is refused, with the reason and the advice to write it as Git names it, so `/tmp/lem-x/main/shop/export.py` in another checkout of the same repository, `/tmp/other/shop/export.py` and `../main/shop/export.py` never match `shop/export.py`, and one such path makes the whole call fail. The check looks only at where a path points, not at whether its file exists: `shop/new.py`, a file only another task's branch adds, is accepted and still lists that task.
   - no test: the refusal path-outside only stops a read for a builder, writes no record and is no form of a record, so it reaches no topic; the builder's check by hand from /tmp (its report, "== criterion 5", and shop/new.py accepted) is the proof

## How it works

```mermaid
flowchart TD
  A["A PATH of the call"] --> B{"Absolute?"}
  B -->|"yes"| C{"Under the worktree that --repo names?"}
  C -->|"yes"| D["The path from the worktree's top, final slash kept"]
  C -->|"no"| E["The call is refused: the path is outside the worktree, write it as Git names it"]
  B -->|"no"| F["Read from the worktree's top: ./ and empty steps go, final slash kept"]
  F --> G{"Does it leave the worktree with .. steps?"}
  G -->|"yes"| E
  G -->|"no"| D
  D --> H{"Ends in a slash?"}
  H -->|"yes"| I["Meets each changed path under that folder"]
  H -->|"no"| J["Meets the exact path, and each changed path that starts with it and a slash"]
```

## Tasks

1. **Each PATH of `lem task overlaps` takes its Git form before the match** (criteria 1 to 5). Tests after: no criterion reaches a topic or the two-release rule, so the tester's run gives each criterion its `- no test:` line by rule 2, and the builder's check from `/tmp` with a throwaway repository is the proof in its report.
   - A pure rule in `src/lem/model/task/overlap.py` turns one PATH into the path from the worktree's top, given that top: `./` steps and empty steps go, `..` steps fold, a final `/` stays. A PATH that leaves the top, absolute or by `..`, is refused for the whole call (criterion 5): a refusal of `src/lem/kernel/errors.py` whose why names the PATH and the worktree and whose fix says to write it as Git names it, from the worktree's top. The command still writes nothing.
   - `meets` in the same file takes Git's pathspec rule for a PATH with no final slash (criterion 3): it meets a changed path that is that PATH, or that starts with the PATH and a `/`. A PATH with a final slash meets as today. It reads no disk and no index.
   - `src/lem/app/tasks/overlaps.py:overlaps` finds the top of the worktree that holds `folder` (the folder of the nearest `.git` mark above it, the same walk `store/places.py:checkout_of` takes for the main checkout, which may become a shared helper there) and turns each asked PATH before `found`.
   - An absolute PATH is under the top when the top is a prefix of it after the prefix's own links resolve (`/tmp` is `/private/tmp` on macOS, and `--repo` already gives the resolved top); the part under the top is never resolved, since a link the repository tracks is a path of its own in Git.
   - The module docstrings of `src/lem/model/task/overlap.py`, `src/lem/app/tasks/overlaps.py` and `src/lem/cli/task/overlaps.py` say that a PATH may be written as Git names it, with `./`, or as an absolute path under the worktree.
   - The check from `/tmp`, in a throwaway repository with `lem init` and three tasks (two whose branches change one file, one whose branch is gone), and a branch that changes `shop/exports/x.py` and a submodule `vendor/lib` for criterion 3, runs each case of criteria 1 to 5 and gives each command's output in the report. It uses `lem probe` or a folder under `/tmp` that the builder removes before its report.

## Decisions

- A relative PATH is read from the top of the worktree, also when `--repo` names a folder inside it, as a Git path is today: a `./` from a subfolder would make one PATH mean two files by where the call runs. It rests on the ask's "use the selected worktree as the base".
- The worktree's top (`./`, `.`, `/tmp/lem-x/wt/`, `/tmp/lem-x/wt`) is a folder like any other and meets every changed path.
- Criteria 1, 3 and 5 changed after the personas' read: decisions 4, 5 and 6 of `lem decisions list` (the dialectic for 1 and 5; no level settled 3, and the lead took Git's pathspec rule that one expert named).
- The output keeps each file as Git names it, so the three ways of writing give the same text.
- No test: the change reaches no topic of `flow.topics` and no form of a record (the owner's rule of 2026-12-11 in `AGENTS.md`, "Checks"); the check by hand from `/tmp` is the evidence.

## Not verified

- A path on a case-insensitive file system written in another case than Git names it (`Shop/Export.py`) is not matched; Git names one case, and the ask does not name this form.
