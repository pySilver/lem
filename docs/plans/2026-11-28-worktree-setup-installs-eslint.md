# A new worktree installs ESLint before its checks

careful: yes, because the change edits `.lem/settings.toml`, which names the checks a landing runs: "Lem reads a project's settings wrong: what must never go wrong, the checks or who lands taken from a file the branch changed".

## Acceptance criteria

Size: full, because the change edits `.lem/settings.toml`, which the landing calls careful, though it is one line.

1. Lem's setup of a new task's worktree installs the JavaScript linter, so that the landing's ESLint gate runs with no step by hand.
   1. Lem makes the worktree of a new task, `fix-readme-typo`.
   2. It runs `uv sync --locked`, then `npm ci`, in that worktree.
   3. The worktree has `node_modules/.bin/eslint` before the builder starts.
   4. The full level's ESLint gate reads the task's JavaScript, and does not fail with "run npm ci at the root of the checkout".

## Tasks

1. `checks.setup` in `.lem/settings.toml` is `["uv sync --locked", "npm ci"]`, and its comment says
   what each command gives the worktree. A unit test holds the list. The journey that makes a
   worktree of Lem expects both commands with exit 0, finds `node_modules/.bin/eslint` in the new
   worktree, and runs that ESLint on the worktree with exit 0. The builder runs the journey once
   with both caches given and keeps its output in the task directory. Serves criterion 1. Files:
   `.lem/settings.toml`, `tests/unit/core/test_repository.py`, `tests/journeys/test_task_proofs.py`.

## Decisions

- **Plain `npm ci`, as `AGENTS.md`, "Checks", writes it** [decided, the lead]. Measured in this
  task's worktree on 2026-11-28: `npm ci` took 1.37 s real (`/usr/bin/time -p`), with the packages
  in the machine's npm cache. Once the change is on `main`, a task pays it once when Lem makes its
  worktree (`src/lem/app/tasks/worktree.py`, `made`), and twice in each run of the check of the
  criteria that has a test to run, once in the fresh worktree of each side
  (`src/lem/app/landing/checks_red_run.py`, `Run.setup`). This task's own landing pays it nowhere:
  both reads take the main checkout's list (`src/lem/app/landing/checks_criteria.py`, `inputs`).
  `npm ci` asks the registry for its audit; the comment says the setup needs the network
  for that, and does not repeat the line that the setup needs no network.
- **The unit test reads the repository's own settings file** [decided, the lead]. It fails on the
  base, where the list has one command, and passes on the branch: the check of the criteria needs
  that. No test that needs `node_modules` can be the criterion's test in this task's landing:
  both sides of the check of the criteria run the main checkout's list, which has no `npm ci` yet
  (`src/lem/app/landing/checks_criteria.py`, `inputs`), so it fails on the branch too. The journey
  `test_lems_own_setup_installs_the_suite_in_its_new_worktree` runs only with its caches given, so
  it cannot be the criterion's proof either. It is the evidence of steps 3 and 4 of the criterion:
  it runs `lem task worktree` on a copy of the branch's tracked files, so it reads the branch's
  list, and it runs the ESLint that the setup installed. The builder's run of it, with its output
  in the task directory, is that evidence, and the report names it.
- **The journey under its own home** [decided, the lead]. The test entry gives each test its own
  `HOME` (`tests/conftest.py`, `isolate`), so its npm cache is empty. The journey runs only when
  the caller gives both `UV_CACHE_DIR` and `npm_config_cache`, and sets `UV_OFFLINE=1` and
  `npm_config_offline=true` as it sets `UV_OFFLINE` today. It keeps its one skip: the condition
  and the reason's string name both caches, and the line `pytest.skip(` stays as it is, so the
  change adds no mark of the bar (`src/lem/model/landing/bar_marks.py`, `BAR_MARKS`, counts a
  mark only on a line that did not have it). No second skip call.

## What it will not verify

- The worktrees of tasks that exist already: `checks.setup` runs once, when Lem makes a worktree
  (`src/lem/app/tasks/worktree.py`, `made`). The worktree of this task had `npm ci` by hand, since
  the landing reads the main checkout's settings, where the list has one command still.
- A machine with no `node`: there `npm ci` fails and `lem task worktree` refuses with its fix, as
  it would for a failed `uv sync` (`src/lem/app/tasks/setup.py`). Lem's own tasks run on the
  owner's Mac, which has `node` v26.9.0.
