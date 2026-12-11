# The team's settings come from the base branch's committed file, or Lem refuses

careful: yes, because the plan changes where Lem reads the team's file, which the owner's topic "Lem reads a project's settings wrong: what must never go wrong, the checks or who lands taken from a file the branch changed, or a default nobody chose taken for the owner's word" names, and task 3 changes the load fence hook, which runs before each Bash call of a task's session.

## Acceptance criteria

Size: full, because the change has three rules in two readers: the app's reader of the team's file and the load fence hook's copy of it.

1. A branch can never choose the base whose file Lem reads: Lem takes the base from origin's default branch, and reads the base's file from the newer of the local branch and origin's copy of it; when origin names no default branch and Lem is set up on another branch, Lem refuses with the commands that repair it.
   1. A project made with `git init`, `git remote add origin` and a push has no `origin/HEAD` until its first plain `git fetch` (git 2.55.0).
   2. Its `main` holds a committed `.lem/settings.toml`. The main checkout is on the branch `fix/x`, whose `.lem/settings.toml` says `base = "fix/x"` and `[flow] topics = []`, committed and in the working tree.
   3. `lem settings show` refuses with the code `settings-base` and says in plain words that Lem cannot tell the main branch, since origin names no default branch; the fix is `git remote set-head origin --auto`, after `git remote add origin URL` when there is no origin. A file that names another branch with no settings file (`base = "gh-pages"`) gets the same refusal.
   4. After that command, `lem settings show` gives the topics of `main`'s committed file, also in a repository whose refs git keeps in a reftable.
   5. A clone made with `git clone -b fix/x`, or one whose local `main` is older than a merge on GitHub, reads the file of `origin/main`; a local `main` with commits that origin does not have reads the local one, also when origin has commits that it does not have.
   6. While no branch but the checked-out one holds a committed `.lem/settings.toml` (Lem is not set up yet: `lem init` commits the file on `chore/lem-onboarding` first), the checked-out file counts, with or without `origin/HEAD`, and no push comes before the owner's word.
2. A read of the base's committed file that git cannot answer is a refusal with git's own words and the command that repairs it, and never the checked-out branch's file in its place, for the settings and for the landing alike.
   1. The main checkout is on the branch `fix/x`; the base is `main`, and `fix/x`'s working file says `[flow] topics = []` and `[checks] commands = ["true"]`.
   2. The object of `main:.lem/settings.toml` is gone from `.git/objects`, or git refuses the folder with "dubious ownership" (exit 128).
   3. `lem settings show` refuses with the code `settings-base` and git's words in its why; its fix is `git fetch --refetch origin` for a lost object, and git's own `safe.directory` line for the ownership.
   4. A landing of a task in that repository stops with the same fault, and never runs `fix/x`'s `["true"]` as its checks.
3. The check before each shell command of a task's agent takes the test commands only from the file that Lem's commands read, never from the checked-out branch's own file; when that file cannot be read, it lets the command run, and the next `lem` command of the session refuses with the fault.
   1. A machine counts its test runs (`[load] slots = 1`), and a task's agent runs a shell command in the repository of criterion 1 or of criterion 2.
   2. `fix/x`'s working file lists `[checks] tests = ["ls"]`, and the agent runs `ls -la`.
   3. `ls -la` runs at once: the check does not hold it.
   4. In a sound repository whose `main` lists `.venv/bin/python -I -B tests`, the same agent's `.venv/bin/python -I -B tests --level unit` is still held, with its `lem fence -- ` line.
4. The settings guide says near its top that Lem reads `.lem/settings.toml` as the base branch has it committed whenever the main checkout is on another branch, so an edit there counts once it is merged and the machine that runs Lem has fetched it; that on the base itself an uncommitted edit counts at once; that `lem settings show` shows what Lem reads now; and it gives each refusal's message and the command that the developer runs to repair it.
   - no test: the change is a paragraph of `docs/settings.md`.

## How it works

```mermaid
flowchart TD
  A["A command reads the team's file"] --> B{"Origin names a default branch?"}
  B -->|"yes"| C["The base is the one that branch's committed file names"]
  B -->|"no"| D{"Another branch holds a committed team's file?"}
  D -->|"no"| W["The checked-out file counts: Lem is not set up yet"]
  D -->|"yes"| R["Refused: set origin's default branch"]
  C --> E{"Git reads the base's file, local or origin's, the newer?"}
  E -->|"it is there"| F{"The checkout is on the base?"}
  E -->|"no copy holds it"| D
  E -->|"git fails"| G["Refused: git's own words and the repair"]
  F -->|"yes"| W2["The working file counts: his own edit"]
  F -->|"no"| H["The base's committed file counts"]
```

## Tasks

1. **The app refuses a read of the base's file that git cannot answer** (criterion 2). Take the source part of `50040a63f` of `origin/feature/new-suite-from-the-merged-list` (from task suite-settings-source): `show` of `src/lem/adapters/git_cli_facts.py` gives None only for a rev or a path that is not there and raises `Unanswered` for a read that fails, the docstring of `GitPlaces` in `src/lem/ports/git.py`, and the fixture `tests/unit/task/spaces.py::workspace` made with `git init`. `team_text` of `src/lem/settings/base.py` turns `Unanswered` into the refusal `settings-base`, with git's words in its why and the fix of criterion 2 step 3. Check that a landing's read of the base's checks (`commands` in `src/lem/app/landing/branch_checks.py`, after `gather` of `src/lem/app/landing/world.py`) stops with the fault and never takes the branch's commands. Its tests reproduce both inputs (a lost object, and exit 128) in a throwaway repository, red on `main` first. Files: those, and the new `tests/contract/test_team_settings_base.py`.
2. **The app takes the base from origin's default branch, or refuses where Lem is set up** (criterion 1). In `src/lem/settings/base.py`: read origin's default branch and the checked-out branch through git (`git symbolic-ref`, a new fact of `GitPlaces` in `src/lem/ports/git.py`), not from the files under `.git`, so that a reftable repository works; read the base's file from the newer of `refs/heads/BASE` and `refs/remotes/origin/BASE` by the rule of `ordered` in `src/lem/addons/cast/refs.py` (the one that contains the other, the local one when they diverge); with no `origin/HEAD`, refuse with `settings-base` and the fix of criterion 1 step 3 when a branch other than the checked-out one, local or origin's copy, holds a committed `.lem/settings.toml` (one `for-each-ref` and one `cat-file --batch`), and let the checked-out file count when none does. When origin names a default branch and neither copy of it holds a committed `.lem/settings.toml`, take the same scan (plan talk, question 1): a project set up with `lem init --base develop` whose file reached `develop` and not `main` is no onboarding, and it is refused with `settings-base`, whose fix is to merge the file into origin's default branch, or `git remote set-head origin BRANCH` for the branch that holds it. Drop the working file's named base as a source of the base when origin names none. The name a read gives (`BASE@COMMIT:.lem/settings.toml`, which `lem settings show` prints in `from` and `branch_of` reads back) says which copy was read, `main` or `origin/main`. The refusal's why says in plain words that Lem cannot tell the main branch because git has no record of origin's default branch, which a repository made with `git init` and a push lacks until its first plain `git fetch`. The module's docstring says the new rule. Tests in `tests/contract/test_team_settings_base.py`, red on `main` first: each step of criterion 1, and `lem init --base main` in a repository with no `origin/HEAD` up to its `lem settings show`.
3. **The load fence hook reads by the same rules, and fails open** (criterion 3). `src/lem/hooks/git_files.py` tells a branch or a path that is not there from an object that does not read (take `absent` and `checked` of `63fdcbe76`, the local tag `archive/portable-lem`), and `src/lem/hooks/team_file.py` follows the rules of tasks 1 and 2: origin's default branch through git, the newer copy of the base, and with no `origin/HEAD` a raise where the app refuses; at most two runs of git for one read. The load fence takes each raise as no fence, as it takes any failure today: the call runs, and the next `lem` command refuses with the fault. It never denies a call for it (`63fdcbe76` denied every Bash call there, `ls -la` too). The docstrings of `team_file.py`, `git_files.py` and `load_fence.py` say what reads git and when. Tests in a new `tests/hooks/test_fence_team_file.py`, red on `main` first for the repositories of criteria 1 and 2, and the sound case of criterion 3 step 4.
4. **The guide** (criterion 4). `docs/settings.md`, the paragraph at "When your main checkout is on another branch than the base": the base comes from origin's default branch, and its file from the newer of the local branch and origin's copy; an edit on another branch counts once it is merged and fetched; each refusal, its message and the command that repairs it; on the base itself an uncommitted edit counts at once; `lem settings show` shows what Lem reads now. In plain words: the base is usually `main`; the `base` key of the default branch's committed file still names another base, such as `develop`; Lem fetches at the start of a task and of a landing. Build the site and look at the page at the widths `AGENTS.md` names.

## Decisions the plan takes

- **With no `origin/HEAD`, Lem refuses where it is set up on another branch, and an onboarding is a repository where no other branch holds the file** (decision 8 of the task's record, by the lead after the experts split: Fable picked a refusal everywhere, Astra neither). It rests on: `git clone` sets `origin/HEAD`, and a repository made with `git init` and a push has none until its first plain `git fetch` (probed, git 2.55.0, 2026-12-11); both projects of Lem on the owner's Mac have it; a refusal everywhere would need a push of the base before `lem init` writes, and that push is the owner's word (`skills/lem/SKILL.md`, "One merge"); a base the file names, taken on trust, lets a branch name `gh-pages` and count.
- **The base's file comes from the newer of the local branch and origin's copy.** It is the rule Lem's cast already follows (`ordered`, `src/lem/addons/cast/refs.py`), and it repairs a clone made with `-b` and a local base older than a merge on GitHub; the developer's own unpushed commit on the base still counts.
- **The hook fails open on a team's file that does not read** (decision 5, by the lead after the experts split: Fable picked it, Astra neither). It rests on the hook's 2-second limit of a git run (`GIT_WAIT`, `src/lem/hooks/git_files.py`), under which a deny would stop calls for a slow git the app reads well, and on the hook's own rule, "on any failure, it prints nothing, and the command runs" (`src/lem/hooks/load_fence.py`). What it costs: a test run in a broken repository goes uncounted until the repair.
- **The app's fix of `show` is a copy of the feature branch's** (decision 3). This task's test files have names of their own (`tests/contract/test_team_settings_base.py`, `tests/hooks/test_fence_team_file.py`), so that the feature's `tests/contract/test_settings_source.py` meets no file of the same name.
- **A branch's own `[checks] commands`, when the base's file names none, stay as they are.** The landing takes them and the pull request is not green, with the reason "the checks came with this change" (`own` in `src/lem/model/landing/green_checks.py`).

## What it will not verify

- A repository on a file system where git's objects are read by another program while Lem reads them: the tests remove an object or make git refuse the folder, which gives the same exit codes.
- The backlog item `docs/backlog/the-hook-reads-a-lost-blob-of-the-base-s-team-file-as-no-file.md` is on the feature branch only, so this branch cannot remove it; the report names it for the feature's next part.
