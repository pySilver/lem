# Uninstall keeps the worktrees outside Lem

careful: yes, because the change reaches the topic "Lem changes a developer's repository without his word: a push, a merge, a removed worktree or branch": it changes which worktrees `lem uninstall` removes and what git does to the worktree records of the developer's repository.

## Acceptance criteria

Size: full, because the change takes a repository-wide git step out of `lem uninstall`, which reaches what the owner says must never go wrong, and an autonomous task takes the standard track.

1. With the answer `all`, `lem uninstall` runs one `git worktree remove` for each folder under `.lem/worktrees/` of a task that has ended, leaves that task's branch as it is, and never runs `git worktree prune`: a repository whose `.lem/worktrees/` holds `the-ended-task` gets one `git worktree remove` of that folder, its branch `fix/the-ended-task` stays, and no prune runs.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_uninstall_guards.py::test_all_removes_each_ended_worktree_by_itself_and_keeps_its_branch` in `tests/unit/cli/test_uninstall_guards.py`
2. With the answer `all`, when `.lem/worktrees/` is empty, or under `--force` holds only the folders of open tasks, `lem uninstall` runs neither `git worktree remove` nor `git worktree prune`: a repository with an empty `.lem/worktrees/` gets neither, and one that holds only `the-open-task` gets neither.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_uninstall_guards.py::test_all_runs_no_git_worktree_step_when_no_lem_worktree_may_go` in `tests/unit/cli/test_uninstall_guards.py`
3. When `lem uninstall --force` runs and the owner answers `all` while `the-open-task` is open, it runs no `git worktree remove` on `the-open-task` or on `the-open-task.probe-1`, the extra copy that task made beside its own worktree, and the report names both as kept.
   - no test: the change keeps the open-task guard as it is, so a test of it passes on the base too; the suite holds it with `test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed[open]` in `tests/unit/cli/test_uninstall_guards.py` and `test_uninstall_keeps_the_probe_of_an_open_task` in `tests/contract/test_probes.py`
4. If the developer has his own worktree outside Lem's folder on a disk that is not plugged in, then after `lem uninstall` with the answer `all` and plugging the disk in again, `git worktree list` still shows that worktree and the changes he had staged in it are still staged.
   1. The developer has a worktree at `/Volumes/Ext/shop-feature` with one staged file, and the disk is not connected.
   2. He runs `lem uninstall` and answers `all`.
   3. Lem removes its own worktrees of ended tasks, each with `git worktree remove`.
   4. He connects the disk again: `git worktree list` still shows `/Volumes/Ext/shop-feature`, and the file is still staged there.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_probes.py::test_uninstall_all_keeps_a_worktree_outside_lem_whose_disk_is_away` in `tests/contract/test_probes.py`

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

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.3 Astra, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; another family than the
  defender). It sat alone; no stand-in.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The say-back agreed with the criteria and with the code (`src/lem/cli/uninstall/command.py:87`,
`src/lem/cli/uninstall/repos.py` `removed_trees`), so there was no question 1. The talk had 4
turns and 3 questions, within its bound of 14.

The list, as the reviewer gave it:

2. **The contract case of criterion 4 was optional** ("when the tester finds it worth it"), while
   the double of the git port records calls only and cannot show the loss of the staged file.
   Settled: Tasks now requires the contract case, with real git, a folder moved aside and back,
   and checks of both the entry and the staged file (commit 5032d9f7f; `AGENTS.md`, "Checks": a
   fact only git can show is a contract or journey case; rules 2 and 3 of `agents/lem-tester.md`).
   The reviewer: closed, at the cause. Settled by the two, not checked by the review.
3. **Node B of the chart said "starts with" an open task's slug**, which would keep `shop-fix`
   beside an open `shop`; the code compares the whole name up to the first dot. Settled: node B
   names that rule (commit dca5c2ef9; `repos.py:157-158`). Settled by the two, not checked by the
   review.
4. **"How it works" said the prune drops each entry whose folder is missing**, while a locked
   worktree keeps its entry. Settled: the text says an unlocked one, and that a locked one keeps
   its entry (commit e47149f01; git-worktree(1), "Details", the `locked` file). Settled by the two,
   not checked by the review.

No repair added a mechanism. No question was raised after the first turn. No addition was refused.

What changed in the plan: task 1 makes the contract case of criterion 4 required and says its
steps (question 2); "What it will not verify" says the folder is moved aside and back, in place of
removed (question 2); the chart's node B (question 3) and the paragraph of "How it works" on the
prune (question 4) say what the code and git do.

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
