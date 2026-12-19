# The check of the criteria removes only its own worktrees

careful: yes, because the change decides which worktrees Lem removes in a developer's repository, and the owner's topic says "Lem changes a developer's repository without his word: a push, a merge, a removed worktree or branch".

## Acceptance criteria

Size: full, because the change reaches a careful topic, a removed worktree in a developer's repository, so it cannot take the fast track.

1. The check of the criteria removes only the temporary worktrees of its own task, whose names start with `gift-note.red-`, and leaves every other worktree registered as it is, also one whose folder is out of reach, so the developer's staged and uncommitted work is still there when its folder comes back.
   1. Bob's repository registers his own worktree `/Volumes/Ext/shop-feature`, and the disk `Ext` is not mounted.
   2. Before the pull request of the task `gift-note`, Lem runs the check of the criteria, which makes and then removes `gift-note.red-tip` and `gift-note.red-base`.
   3. `git worktree list` still names `/Volumes/Ext/shop-feature`.
   4. Bob mounts the disk, and his worktree is there as before, with his staged and uncommitted changes.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_probes.py` in `tests/contract/test_probes.py`
2. After the check, `git worktree list` names neither `gift-note.red-tip` nor `gift-note.red-base`, also when an earlier check stopped partway and left one of them registered, whether or not its folder is still there.
   - no test: loud: a worktree of the check that stays registered is listed as stuck, and lem criteria red refuses with its line and the command to run again

## Context

`removed` in `src/lem/app/landing/checks_red_places.py` removes each worktree of the check with `git worktree unlock` and `git worktree remove --force --force`, then runs `git worktree prune` in the task's checkout. The prune reads every worktree of the repository, and it drops the entry and the index of each one whose folder git cannot reach. A developer's worktree on a disk that is not mounted is such a one. The cleanup then says nothing, and the check goes on as green.

`lem uninstall` took the same fix (bba2bf71e, `src/lem/cli/uninstall/repos.py`): each worktree goes by its own `git worktree remove`, which drops its own entry, and no prune runs. `src/lem/adapters/git_cli_worktrees.py` and `src/lem/app/tasks/probes_gone.py` name the case too, and run no prune.

A probe of git 2.55.0 on this Mac by the task before this one (2026-12-18, a throwaway repository, removed after): `git worktree remove --force --force PATH` on a registered worktree whose folder was deleted exits 0 and drops that entry alone; another entry whose folder was deleted stays, listed as `prunable`. A second probe (2026-12-19, in the task directory, removed after): on a registered worktree whose folder is there with no `.git` file, the same `remove` exits 128 with "validation failed", and the entry stays; once the folder is removed, the same `remove` drops the entry. So the check's own entries need no prune, also after a run that stopped partway, when `removed` tries the `remove` once more after the `shutil.rmtree`.

Other places that name a prune, read and left alone: `src/lem/app/main_build/calls.py` prunes in Lem's own build clone, which is no repository of the developer's; `src/lem/model/landing/clean.py` and `src/lem/model/landing/start_said.py` only say a prune to the owner as a step of his, and run none.

## Tasks

1. **The check removes only its own worktrees** (criteria 1 and 2), tests first: a red test on the base shows the builder the one call to remove, since the prune is the cause. In `src/lem/app/landing/checks_red_places.py`, `removed` runs no `git worktree prune`; each worktree of the check goes by its own `git worktree remove`, as today, and when its entry is still listed after the `shutil.rmtree`, by one more `git worktree remove --force --force` of that path, which then has no folder (criterion 2: a probe of git 2.55.0 showed that a leftover folder with no `.git` file makes the first `remove` exit 128, and that the second one, after the folder is gone, drops the entry). `ready` removes before the run only the two paths it gives, `SLUG.red-tip` and `SLUG.red-base`, and no longer every folder that the glob `SLUG.red-*` finds: the check has made no other name since it came (437efb2a0), and a worktree of the developer's under that prefix, such as a branch checkout `gift-note.red-backup`, stays. The module docstring says why no prune runs, in the words of `src/lem/cli/uninstall/repos.py`, and names the two paths in place of the prefix, within the docstring caps. In `src/lem/app/landing/checks_criteria.py`, `red` enters `checks_red_places.ready` also for a run with no tests, and leaves it at once: under the check's lock it removes what a dead run left, makes no worktree and takes no place of the machine, and an entry that stays refuses as it does in a run with tests (criterion 2: today a run with no tests never enters `ready`, so an entry that a killed run left stays with no refusal). The docstring of `red` says so. The branch removes the backlog item `docs/backlog/the-check-of-the-criteria-runs-git-worktree-prune-across-the-whole-repository.md`. Files: `src/lem/app/landing/checks_red_places.py`, `src/lem/app/landing/checks_criteria.py`, the test file the tester names, the backlog item.

## Decisions of the plan

- Criterion 1 gets a test: its break is silent (the cleanup reports success while another worktree loses its entry and index) and it reaches the careful topic of a removed worktree. The case runs the check's own cleanup through `ready` (in and out of it, with no test run inside) on a throwaway repository with real git, since only git shows which entries stay: a registered worktree whose folder is moved away stands for the disk that is not mounted, and a second worktree of Bob's beside the task's, `gift-note.red-backup`, with a staged change, stands for one under the check's prefix. Through `ready`, the case fails on the base for both causes, the prune and the glob, which a call of `removed` alone would not show for the glob (the point the plan talk raised and did not argue).
- Criterion 2 gets no test of its own: a worktree of the check that stays registered is loud, since `removed` lists it as stuck and `lem criteria red` refuses with its line and the command to run again, in a run with tests and, after task 1, in a run with none, which enters `ready` too. The tester may let the case of criterion 1 also check that the check's own two entries are gone, at no extra case.
- A run with no tests enters `ready` (task 1). It sits on the decision of the code today that such a run "needs no worktree and takes no place" (`red` in `src/lem/app/landing/checks_criteria.py`), and keeps it: the run still makes no worktree and takes no place, and only the removal of a dead run's leftovers, under the check's lock, reaches it. It prevents an entry of a check that a hard kill left (its `finally` never ran) from staying registered after a later check whose tests were all replaced by reasons for none, with no refusal; that input is rare (unmeasured estimate), but criterion 2 names a check that stopped partway. Without it, the entry stays until a later run with tests.
- The check removes its two paths by name, not the prefix `SLUG.red-*` (task 1). Criterion 1 allows the prefix ("whose names start with `gift-note.red-`") and is met by the two names alone, which are all the check makes; the glob was the only reach of `ready` into a worktree it did not make.
- No documentation task: no guide or page of `docs/` names the prune of the check of the criteria.

## What it will not verify

- A real disk that is not mounted: the case moves the worktree's folder away, which gives git the same missing folder.
- Other versions of git than 2.55.0 for `git worktree remove` on a missing folder: on a version that refuses it, the entry stays and the check says so loudly (criterion 2), so no worktree of the developer's is at risk.

## Plan talk

Who argued the plan:

- Reviewer: Codex, `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice); its status line showed "GPT 6.3 Astra high". It sat alone, with no stand-in. Another family than the defender's.
- Defender: Claude Code, Opus 5.5 at high effort, as its status line showed.

The say-back of the reviewer's first turn agreed with the approved criteria and with `removed` in `src/lem/app/landing/checks_red_places.py`, so there was no question 1. The talk had 6 turns, under its bound of 10. The turns are in `talk-turns.md` of the task directory.

The list:

2. **`ready` takes every `SLUG.red-*` folder as the check's own** (`ready` in `checks_red_places.py`): a developer's own branch checkout at `gift-note.red-backup` would be removed with its staged changes. The defender first refuted it with criterion 1's prefix; the reviewer held that the prefix does not prove the worktree is temporary. Settled by a repair at 95a66fa16: `ready` removes only its two paths by name, and the glob goes (the check has made no other name since 437efb2a0). Closed at the cause. Settled by the two, not checked by the review.
3. **A run with no tests never enters `ready`** (`red` in `src/lem/app/landing/checks_criteria.py`): an entry a killed run left stays with no refusal, against criterion 2. Settled by a repair at 24f1431d2: `red` enters `ready` also with no tests and leaves it at once. The reviewer then asked which topic the retention breaks, to price the plan's "no test" line for criterion 2; the defender answered that none of `flow.topics` names a leftover of Lem's own, and the reviewer agreed: criterion 2 keeps no test of its own. Closed at the cause. Settled by the two, not checked by the review.

Mechanisms the repairs added:

- `red` enters `ready` with no tests (question 3). It sits on the code's decision in `red` that a run with no test "needs no worktree and takes no place", which it keeps; the reviewer's word: at the cause.

Raised, not argued:

- The case of criterion 1, as "Decisions of the plan" writes it, calls `removed` directly, so it would still pass if `ready` kept the glob and removed `gift-note.red-backup` after the prune fix (`ready` in `checks_red_places.py`; the case's place in "Decisions of the plan").

Refused as unpriced: none.

What changed in the plan, by question and by task:

- Question 2, task 1: `ready` removes only `SLUG.red-tip` and `SLUG.red-base`, the module docstring names the two paths in place of the prefix, and a decision line says why.
- Question 3, task 1: `red` enters `ready` also with no tests, its docstring says so, `src/lem/app/landing/checks_criteria.py` joins the task's files, and two decision lines say what it sits on and why criterion 2 still has no test.
