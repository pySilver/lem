# Uninstall keeps the worktrees outside Lem

careful: yes, because the change reaches the topic "Lem changes a developer's repository without his word: a push, a merge, a removed worktree or branch": it changes which worktrees `lem uninstall` removes and what git does to the worktree records of the developer's repository.

## Acceptance criteria

Size: full, because the change takes a repository-wide git step out of `lem uninstall`, which reaches what the owner says must never go wrong, and an autonomous task takes the standard track.

1. With the answer `all`, `lem uninstall` removes each worktree of an ended task under `.lem/worktrees/` with its own `git worktree remove`, and runs no `git worktree prune`: a repository whose `.lem/worktrees/` holds `the-ended-task` gets one `git worktree remove` of that folder and no other git call on its worktrees.
2. With the answer `all` and no worktree of Lem that may go, `lem uninstall` runs no git call on the worktrees at all: a repository with an empty `.lem/worktrees/` gets no `git worktree remove` and no `git worktree prune`.
3. With `--force`, the worktrees of an open task stay: with `the-open-task` open, its folder `the-open-task` and its probe `the-open-task.probe-1` get no `git worktree remove`, and the report names each as kept.
4. A worktree of the developer's own outside `.lem/worktrees/`, whose disk is not connected, keeps its entry and its index after `lem uninstall` with the answer `all`.
   1. The developer has a worktree at `/Volumes/Ext/shop-feature`, and the disk is not connected.
   2. He runs `lem uninstall` and answers `all`.
   3. Lem removes its own worktrees of ended tasks, each with `git worktree remove`.
   4. He connects the disk again, and `git worktree list` still shows `/Volumes/Ext/shop-feature`, with its index as it was.

## How it works

`repos.removed_trees` in `src/lem/cli/uninstall/repos.py` walks the folders of `.lem/worktrees/`.
A folder whose name up to its first dot is an open task's slug stays; each other folder goes with
`git worktree remove`, which drops its own entry under `.git/worktrees/`. Today the function then
runs `git worktree prune` in the repository's root, once, whatever the walk found. That prune
reads every entry of the repository, and drops each whose folder is missing: a worktree of the
developer's own on a disk that is not mounted loses its entry and its index
(`src/lem/adapters/git_cli_worktrees.py` and `src/lem/app/tasks/probes_gone.py` say the same and
run no prune for that reason). The change removes the prune step and nothing else: the walk, the
open-task guard and the step reports stay as they are.

```mermaid
flowchart TD
  A["The owner answers all"] --> B{"A folder of .lem/worktrees/ whose name starts with an open task's slug?"}
  B -->|"yes"| C["It stays, and the report names it"]
  B -->|"no"| D["git worktree remove of that folder"]
  C --> E["No git worktree prune: each entry outside .lem/worktrees/ stays"]
  D --> E
```

## Tasks

1. Remove the repository-wide prune from `repos.removed_trees`, and make the module's docstring and
   the function's docstring say that each worktree goes by its own `git worktree remove` and that no
   prune runs, with the reason (a worktree on a disk that is not mounted). Serves criteria 1 to 4.
   Files: `src/lem/cli/uninstall/repos.py`; the tests in `tests/unit/cli/test_uninstall_guards.py`
   and, for criterion 4, a contract case beside the other git cases in `tests/contract/` when the
   tester finds it worth it. Tests first: the double of the git port records each call, so a red
   test names the prune call to remove before any code changes.

## Decisions

- No documentation task. `docs/update.md` says "Lem removes each worktree with `git worktree
  remove`", which stays true; no page names the prune (`grep -rn -i prune docs/*.md README.md`
  found none of uninstall).
- No other uninstall step changes: the walk, its guard by the slug before the first dot, the state's
  removal and the branches that stay are out of this task.
- Criterion 3 keeps the guard of today as the ask says ("protect open tasks"); it adds no new rule.

## What it will not verify

- A real disk that is not connected. A contract case can stand in for it with a worktree whose
  folder is removed after `git worktree add`, which git reads the same way (a missing folder).
