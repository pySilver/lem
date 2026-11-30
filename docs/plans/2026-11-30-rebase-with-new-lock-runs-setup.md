# A rebase that changes a lock file runs the worktree's setup again

careful: no, because the change runs the owner's own `checks.setup` commands, from the main checkout's settings as today, in the task's own worktree under `.lem/worktrees/`, where `lem task worktree` already runs them; a setup that Lem misses leaves the checks red, never green, so no topic of `flow.topics` is in reach, and the change starts no pattern that product code copies.

## Acceptance criteria

Size: full, because the landing's base step, a new rule of which files bring the setup, its tests and the docs of the setup and of the landing change.

1. After the landing rebases a task onto a base that changed a dependency file, Lem runs the settings' `checks.setup` in the task's worktree again, before the checks, with no hand step.
   1. Task A has its worktree, set up with `uv sync --locked` and `npm ci` when Lem made it.
   2. A commit on `main` adds the package python-multipart to `pyproject.toml` and `uv.lock`.
   3. Task A's landing runs `lem land base`, and the branch now holds the new `uv.lock`.
   4. Lem runs `uv sync --locked` and `npm ci` in task A's worktree, and their output goes to `setup.log` in the task's folder.
   5. The checks run with python-multipart installed.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_setup.py::test_a_rebase_onto_a_base_that_changed_the_lock_file_runs_the_setup_on_it tests/unit/landing/test_base_setup.py::test_a_builders_rebase_past_a_conflict_runs_the_setup_at_the_next_base` in `tests/unit/landing/test_base_setup.py`, `tests/unit/landing/test_base_rebuild.py`, `tests/unit/landing/worlds.py`, `tests/fakes/git.py`
2. A rebase onto a base that changed no dependency file runs no setup.
   1. Task B has its worktree, set up when Lem made it.
   2. A commit on `main` changes only `README.md` and `src/lem/board/app.py`.
   3. Task B's landing runs `lem land base`, and no command of `checks.setup` runs.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_setup.py::test_a_rebase_onto_a_base_that_changed_no_dependency_file_runs_no_setup tests/unit/landing/test_base_setup.py::test_a_rebase_onto_a_base_that_changed_the_lock_file_runs_the_setup_on_it` in `tests/unit/landing/test_base_setup.py`, `tests/unit/landing/test_base_rebuild.py`, `tests/unit/landing/worlds.py`, `tests/fakes/git.py`
3. A setup that fails after such a rebase stops the landing with the command, its exit and its output, and the next `lem land base` runs the setup again.
   1. A commit on `main` changes `uv.lock`, and task C's landing runs `lem land base`.
   2. `uv sync --locked` exits 1 in task C's worktree.
   3. `lem land base` refuses with the code `setup`, and names the command, the exit 1 and `setup.log`.
   4. After a fix, the next `lem land base` runs `uv sync --locked` again before the landing goes on.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_setup.py::test_a_failed_setup_refuses_and_the_next_base_runs_it_again tests/unit/landing/test_base_setup.py::test_a_features_merge_of_the_base_runs_the_setup_and_again_after_a_failure` in `tests/unit/landing/test_base_setup.py`, `tests/unit/landing/test_base_rebuild.py`, `tests/unit/landing/worlds.py`, `tests/fakes/git.py`

## How it works

What `lem land base` does about the setup, after its move of the branch.

```mermaid
flowchart TD
  A["lem land base moves the branch onto the base"] --> B{"Did the move change a dependency file?"}
  B -->|"no"| C["No setup runs, and the step ends as today"]
  B -->|"yes"| D["Lem runs checks.setup in the task's worktree"]
  D --> E{"Did each command exit 0?"}
  E -->|"yes"| F["The step records the move, and the checks come next"]
  E -->|"no"| G["The step refuses setup, with the command, its exit and setup.log"]
  G --> H["The next lem land base runs the setup again"]
```

## Tasks

1. **The setup after a move of the base.** Serves criteria 1, 2 and 3.
   - A pure rule in `src/lem/model/landing/` (a module of its own, such as `setup_due.py`): of the paths a move changed, the ones that bring the setup, by the decision below on which files count.
   - In `src/lem/app/landing/base.py`, `act`: before `moved()`, take the tip before the move: the `before` of a builder's resolution that waits (`landing.resolution` with `after == before`: a builder rebased past a conflict by hand, and `stayed` then sees no move of its own), else the tip on record (`landing.based.tip`: a move on record, or the mark of a rebase a stop cut or of a move whose setup failed), else `context.world.tip`. Read the paths between the commit it forked from origin's base and origin's base with the git port's `diff_stat`. When the rule finds a path, keep that commit on the record as the setup that waits (`landing.setup_due`); after `moved()` and before `recorded()`, while a setup waits and the paths from it still hold one the rule finds, run `context.world.rules.setup` in the worktree with `set_up` of `src/lem/app/tasks/setup.py`, its log in the task's folder. The commands come from `world.rules`, which `app/landing/world.py` reads from the main checkout's settings as the base has them, so a branch cannot change them.
   - A setup that fails raises its refusal before `recorded()`, and the setup that waits stays on the record until a setup after a move passes, so the next `lem land base` runs the setup again, also after origin's base moved on and after a builder's merge or rebase past a conflict. The merge of a feature's base (`base_merge.py`) gets the same retry, and writes the mark of the tip before it when its setup runs.
   - The refusal of a failed setup after a move says that the base brought in a changed dependency file, names the command, its exit and `setup.log`, and its fix says to repair the command or the environment in the worktree and run `lem land base SLUG` again. Today's text of `set_up` ("in the new worktree", "correct the command in .lem/settings.toml") stays for a new worktree.
   - One key beside the old ones on the landing's record, `setup_due`, which the release before reads past (the two-release rule of `AGENTS.md`); what ran is in `setup.log`.
   - The module docstrings of `setup.py`, `base.py` and the new module say when the setup runs.
   - Tests: unit cases of the rule; cases of the step in a throwaway git repository, as `tests/unit/landing/test_base_rebuild.py` and `tests/unit/landing/test_base.py` make them, for each criterion: a base commit that changes `uv.lock` runs a setup command that leaves a mark file, a base commit of `README.md` alone leaves no mark, a failing command refuses `setup` and runs again on the next `lem land base`, and a builder's own rebase past a conflict onto a base that changed `uv.lock` runs the setup at the next `lem land base`.
   - Files: `src/lem/model/landing/setup_due.py` (new), `src/lem/app/landing/base.py`, `src/lem/app/tasks/setup.py`, tests under `tests/unit/landing/` and `tests/unit/model/` where the rule's cases fit the tree.
2. **The documentation.** Serves no criterion; the change makes these texts false or incomplete:
   - `docs/settings.md`, the row of `checks.setup`: it says "what a new worktree needs"; add that Lem runs it again after a rebase in the landing that brings in a changed dependency file.
   - `docs/install.md`, the paragraph on `checks.setup`, when it needs the same sentence.
   - `skills/lem/stages/land.md`, step 2 (`base`): one sentence on the setup after a rebase, and what the session does with the refusal `setup` (it names the command and `setup.log`; a builder with the job "the repair of the setup after a rebase" repairs it, as for a red run, then the step runs again).
   - `skills/lem/stages/start.md`, step 2, and `skills/lem/stages/build.md`, the line on `checks.setup`: each says the setup runs in a worktree Lem makes; add "and again after a rebase that brings in a changed dependency file" where the sentence would otherwise be false.

## Decisions

- **Which files bring the setup: a fixed list of the dependency files of the well-known package managers, in Lem's code, matched by file name in any folder.** The list: `uv.lock`, `pyproject.toml`, `poetry.lock`, `Pipfile`, `Pipfile.lock`, `requirements*.txt`, `package.json`, `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lockb`, `bun.lock`, `Gemfile`, `Gemfile.lock`, `Cargo.toml`, `Cargo.lock`, `go.mod`, `go.sum`, `composer.json`, `composer.lock`, `mix.lock`, `.python-version`, `.nvmrc`, `.node-version`, `.tool-versions`. It assumes that a setup reads its package manager's files, which the two commands of this repository's `checks.setup` do (`uv sync --locked`, `npm ci`). The other two options: a new settings key that lists what the setup reads (one more key for every project to learn and keep true, against "Lem should not make simple things complicated", 2026-11-16), and a setup after every rebase (the cost the ask rules out: `npm ci` reinstalls every package). A file the list misses leaves the checks red with the error of the missing package, as today, never green. Taken by the lead.
- **The setup runs in `lem land base`, right after the move, not at the start of the checks.** The polish pass and a repair builder after the rebase then work in the right environment too, and the facts of the move (the tip before, the tip after) are there already. Taken by the lead.
- **The commit whose setup the worktree has goes on the landing's record before the move, as `setup_due`, until a setup after a move passes.** The mark of a rebase names only the tip before the last move, so a failed setup followed by a move onto a base that moved on again, and a feature's first merge past a conflict, which writes nothing on the record, lost the move that brought in the dependency file (review 1, findings 1 and 2). The key is new beside the old ones, so the release before reads past it. Taken by the builder that fixed the review's findings.
- **A change of a dependency file that the task's own branch makes is no part of this plan** (the decision of the shape, number 1 in `lem decisions list`). Its builder runs the setup in the worktree while it works.

## What it will not verify

- A real `uv sync --locked` or `npm ci` in a test: the tests use a setup command that leaves a mark file, since a package install needs the network and takes minutes.
