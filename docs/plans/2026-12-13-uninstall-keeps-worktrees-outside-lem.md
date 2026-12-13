# Uninstall keeps the worktrees outside Lem

careful: yes, because the change reaches the topic "Lem changes a developer's repository without his word: a push, a merge, a removed worktree or branch": it changes which worktrees `lem uninstall` removes and what git does to the worktree records of the developer's repository.

## Acceptance criteria

Size: full, because the change takes a repository-wide git step out of `lem uninstall`, which reaches what the owner says must never go wrong, and an autonomous task takes the standard track.

1. With the answer `all`, `lem uninstall` runs one `git worktree remove` for each folder under `.lem/worktrees/` of a task that has ended, leaves that task's branch as it is, and never runs `git worktree prune`: a repository whose `.lem/worktrees/` holds `the-ended-task` gets one `git worktree remove` of that folder, its branch `fix/the-ended-task` stays, and no prune runs.
2. With the answer `all`, when `.lem/worktrees/` is empty, or under `--force` holds only the folders of open tasks, `lem uninstall` runs neither `git worktree remove` nor `git worktree prune`: a repository with an empty `.lem/worktrees/` gets neither, and one that holds only `the-open-task` gets neither.
3. When `lem uninstall --force` runs and the owner answers `all` while `the-open-task` is open, it runs no `git worktree remove` on `the-open-task` or on `the-open-task.probe-1`, the extra copy that task made beside its own worktree, and the report names both as kept.
4. If the developer has his own worktree outside Lem's folder on a disk that is not plugged in, then after `lem uninstall` with the answer `all` and plugging the disk in again, `git worktree list` still shows that worktree and the changes he had staged in it are still staged.
   1. The developer has a worktree at `/Volumes/Ext/shop-feature` with one staged file, and the disk is not connected.
   2. He runs `lem uninstall` and answers `all`.
   3. Lem removes its own worktrees of ended tasks, each with `git worktree remove`.
   4. He connects the disk again: `git worktree list` still shows `/Volumes/Ext/shop-feature`, and the file is still staged there.

## How it works

`repos.removed_trees` in `src/lem/cli/uninstall/repos.py` walks the folders of `.lem/worktrees/`.
A folder whose name up to its first dot is an open task's slug stays; each other folder goes with
`git worktree remove`, which drops its own entry under `.git/worktrees/`. Today the function then
runs `git worktree prune` in the repository's root, once, whatever the walk found. That prune
reads every entry of the repository, and drops each unlocked one whose folder is missing (a
worktree that `git worktree lock` locked keeps its entry, the git-worktree manual, "Details"): an
unlocked worktree of the developer's own on a disk that is not mounted loses its entry and its
index
(`src/lem/adapters/git_cli_worktrees.py` and `src/lem/app/tasks/probes_gone.py` say the same and
run no prune for that reason). The change removes the prune step and nothing else: the walk, the
open-task guard and the step reports stay as they are.

```mermaid
flowchart TD
  A["The owner answers all"] --> B{"A folder of .lem/worktrees/ whose name up to its first dot is an open task's slug?"}
  B -->|"yes"| C["It stays, and the report names it"]
  B -->|"no"| D["git worktree remove of that folder"]
  C --> E["No git worktree prune: each entry outside .lem/worktrees/ stays"]
  D --> E
```

## Tasks

1. Remove the repository-wide prune from `repos.removed_trees`, and make the module's docstring and
   the function's docstring say that each worktree goes by its own `git worktree remove` and that no
   prune runs, with the reason (a worktree on a disk that is not mounted), and remove the backlog
   item `docs/backlog/uninstall-runs-git-worktree-prune-across-the-whole-repository.md`, whose
   whole work this is. Serves criteria 1 to 4.
   Files: `src/lem/cli/uninstall/repos.py`, the backlog item; the tests of criteria 1 to 3 in
   `tests/unit/cli/test_uninstall_guards.py`, and for criterion 4 a contract case beside the other
   git cases in `tests/contract/`. Criterion 4 is a fact only git can show (the entry and the
   staged change of the developer's worktree), and the double of the git port records calls only,
   so its test is the contract case, never a unit one (rules 2 and 3 of `agents/lem-tester.md`;
   `AGENTS.md`, "Checks"). The contract case, in a throwaway repository with the real git adapter:
   one unlocked worktree outside `.lem/worktrees/` with one staged file, its folder moved aside
   (the disk not connected), one ended task's worktree under `.lem/worktrees/`, `repos.cleaned`
   with `remove=True`, then the folder moved back, and `git worktree list` shows the worktree and
   `git diff --cached --name-only` in it shows the staged file. On the base the prune drops both,
   so it fails there. Tests first: the double of the git port records each call, so a red test
   names the prune call to remove before any code changes.

## Decisions

- No documentation task. `docs/update.md` says "Lem removes each worktree with `git worktree
  remove`", which stays true; no page names the prune (`grep -rn -i prune docs/*.md README.md`
  found none of uninstall).
- No other uninstall step changes: the walk, its guard by the slug before the first dot, the state's
  removal and the branches that stay are out of this task.
- Criterion 3 keeps the guard of today as the ask says ("protect open tasks"); it adds no new rule.
- The personas flagged all four criteria on their words, none on a rule. Criteria 1, 3 and 4 take
  the personas' rewrites (the dialectic found no break in them; for criterion 4 it found one in
  the teammate's wider "every worktree", since Lem's own build of `main` is a worktree in Lem's
  home folder that the uninstall deletes). Criterion 2 takes the lead's repair, which both
  experts picked: the personas' rewrite named "ended tasks", and the code removes every folder
  whose name up to its first dot is no open task's slug (`repos.py`, `removed_trees`). Decisions
  2 to 5 of `lem decisions list` hold each.
- "The folders of open tasks" in criteria 2 and 3 are as the code reads them: the task's own
  folder, its probes `SLUG.probe-N` and a check's `SLUG.red-*`.

## What it will not verify

- A real disk that is not connected. The contract case of criterion 4 stands in for it with a
  worktree whose folder is moved aside after `git worktree add` and a staged change, which git
  reads the same way (a missing folder), and moved back after the uninstall's step.
