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
   what each command gives the worktree. A unit test holds the list, and the journey that makes a
   worktree of Lem expects both commands. Serves criterion 1. Files: `.lem/settings.toml`,
   `tests/unit/core/test_repository.py`, `tests/journeys/test_task_proofs.py`.

## Decisions

- **Plain `npm ci`, as `AGENTS.md`, "Checks", writes it** [decided, the lead]. Measured in this
  task's worktree on 2026-11-28: `npm ci` took 1.37 s real (`/usr/bin/time -p`), with the packages
  in the machine's npm cache. The check of the criteria runs `checks.setup` in a fresh worktree on
  each side (`src/lem/app/landing/checks_red_run.py`, `setup`), so a landing pays it two or three
  times. `npm ci` asks the registry for its audit; the comment says the setup needs the network
  for that, and does not repeat the line that the setup needs no network.
- **The unit test reads the repository's own settings file** [decided, the lead]. It fails on the
  base, where the list has one command, and passes on the branch: the check of the criteria needs
  that. The journey `test_lems_own_setup_installs_the_suite_in_its_new_worktree` runs only with
  `UV_CACHE_DIR` given, so it cannot be the criterion's proof.
- **The journey under its own home** [decided, the lead]. The test entry gives each test its own
  `HOME` (`tests/conftest.py`, `isolate`), so its npm cache is empty. The journey points
  `npm_config_cache` at the cache it is given, as it does with `UV_CACHE_DIR`, and with
  `npm_config_offline=true`, or skips with the reason when none is given. The builder chooses
  which from what the journey can reach.

## What it will not verify

- The worktrees of tasks that exist already: `checks.setup` runs once, when Lem makes a worktree
  (`src/lem/app/tasks/worktree.py`, `made`). The worktree of this task had `npm ci` by hand, since
  the landing reads the main checkout's settings, where the list has one command still.
- A machine with no `node`: there `npm ci` fails and `lem task worktree` refuses with its fix, as
  it would for a failed `uv sync` (`src/lem/app/tasks/setup.py`). Lem's own tasks run on the
  owner's Mac, which has `node` v26.9.0.
