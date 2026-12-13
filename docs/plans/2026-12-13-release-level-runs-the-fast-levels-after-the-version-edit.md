# The release level runs the fast levels after the version edit

careful: no, because the release level runs only by hand in step 2 of "A release", never in a landing or a full run, so it reaches no check of a pull request, no merge and no record; it pushes nothing, and each topic of `flow.topics` was read against it with none reached.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change is one plain change of the test entry, and the fast track would have fit.

1. After the version edit, the one command `.venv/bin/python -I -B tests --level release` runs the release checks first and then the six fast levels on the checkout, in the order gates, unit, model, histories, contract, hooks, and it stops at the first level that fails, with a non-zero exit, so the release session sees the red before step 3 commits, tags and pushes.
   1. The release session sets the version to 0.4.33 and runs `uv sync --locked` and `tests/unit/store/move_before.py 0.4.32`.
   2. It runs `.venv/bin/python -I -B tests --level release`.
   3. The release checks pass, and gates, unit, model and histories pass.
   4. Two contract cases look for the git tag of the new version, `v0.4.33`, which step 3 makes later, and fail.
   5. The run prints a line for each level that ran, does not run hooks, ends with a last line that names each failed case and that hooks did not run, and exits 1.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/core/test_release_runs_the_fast_levels.py` in `tests/unit/core/test_release_runs_the_fast_levels.py`
2. When a release check fails, no fast level runs: when the session set the version to 0.4.33 and forgot `uv sync --locked`, so the installed package still says 0.4.32, the release level fails, its last line names the failed release check and says that gates, unit, model, histories, contract and hooks did not run, and it exits 1.
   - no test: a red release check already exits 1 and stops the release before step 3, and the fast levels it skips only add minutes, so no pull request, landing, record or release-before check reads the difference; the builder shows the run in its report
3. The release checks themselves stay as they are: the installed package and the running release say the plugin's version, the marketplace entry clones its tag, `BEFORE` names the previous release tag, and the built sdist and wheel carry the plugin's files and install `lem` and `lem-hook`.
   - no test: the change keeps behavior; the suite holds it
4. Step 2 of "A release" in `AGENTS.md`, the release level's line in the block of "Checks" in `AGENTS.md`, and the docstrings of `tests/levels.py` and `tests/__main__.py` say that the release level runs its own checks and then the six fast levels, and that a landing (the checks before a pull request merges) and a full run (each night and before a release) still do not run it.
   - no test: the change is the text of a document and of docstrings

## How it works

```mermaid
flowchart TD
  A["The release session runs the release level"] --> B{"Did it name files of tests/release?"}
  B -->|"yes"| C["Only those files run, as before"]
  B -->|"no"| D["The release checks run"]
  D --> E{"Green?"}
  E -->|"no"| F["Red: no fast level runs, the last line names them as not run"]
  E -->|"yes"| G["gates, unit, model, histories, contract, hooks run in turn"]
  G --> H{"A level failed?"}
  H -->|"yes"| I["Red: the run stops there and names the failed case and the levels not run"]
  H -->|"no"| J["Green: the release may go on to its commit, tag and push"]
```

## Tasks

1. Make `--level release` with no paths run the release level's child, then each level of
   `levels.FAST` in its order, each the way a landing runs it (`Run.level` in
   `tests/__main__.py`, one child each with the workers it takes alone), up to the first level
   that fails or has no result, and end with one last line in the form of a landing's
   (`levels.total_line`, the level parts, the failed cases by name, and `did not run:` with each
   level after the stop), with exit 1 when a level failed. `--level release PATHS` runs only
   those files of `tests/release/`, as today. Make the docstrings of `tests/levels.py` (the module
   docstring and the comment of `RELEASE`) and of `tests/__main__.py` say it. Serves criteria 1
   to 4 (4 for the docstrings). Tests after, because the shape of the entry's code decides where
   the case of criterion 1 belongs; the builder shows the two runs of criteria 1 and 2 in a
   scratch copy and in its report.
   Files: `tests/__main__.py`, `tests/levels.py`. The shared rule: the release level's own
   checks, `tests/release/test_version.py` and `tests/release/test_package.py`, do not change.
2. Documentation, by the writer: step 2 of "A release" in `AGENTS.md` says only the four release
   checks; it must say that the same command then runs the six fast levels on the checkout after
   the version edit and stops at the first red, before the commit, tag and push of step 3. The
   line of `--level release` in the block of "Checks" in `AGENTS.md` says "the version and
   archive checks of step 2 of \"A release\" only"; it must name the fast levels after them.
   Step 2 also says in one clause why the fast levels run again after the full run of step 1:
   the version edit and `move_before.py` change what those levels read (the developer persona's
   second read asked for it). Serves criterion 4.

## Decisions

- **No machine lock.** The release level's fast levels take no full-run lock, as a landing's
  fast levels take none: it rests on `run_landing` in `tests/__main__.py`, which runs the same
  levels with no lock, and the release session runs it right after the full run of step 1, which
  has let its lock go.
- **The release checks first.** A red release check means the version edit itself is wrong, so
  the fast levels would only add minutes; the ask says "after its own checks".
- **Paths keep today's meaning.** `--level release PATHS` stays a run of those files alone, the
  way every level with a folder takes paths (`levels.selection`), so a repair of one release case
  needs no six-level run.
- **No journeys and no browser.** The ask names the six fast levels; the full run of step 1 runs
  journeys and browser whole, and a version edit that breaks only a journey or a browser case is
  an unmeasured estimate this task does not cover.

- **The time it adds.** The fast levels took a median of 6.7 minutes in 236 check runs of Lem's
  tasks (the comment of `FAST` in `tests/levels.py`, counted 2026-12-08); the release level adds
  about that to step 2, which is the price of a red that today shows only after the push.
- **The red it will meet first.** On this base the two contract cases of criterion 1 fail on
  every release after the version edit, until the task `release-before-test-reads-before` lands;
  that is this change working, not a defect of it.

## What it will not verify

- A real release: the builder shows the two runs on a scratch copy of the checkout with a
  version edit that is not committed, never on `main`.
