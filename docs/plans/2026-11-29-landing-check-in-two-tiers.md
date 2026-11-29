# The landing check in two tiers

careful: yes, because it changes which test levels a landing runs ("A pull request says green when it should not: a check failed"; "The landing lets through a change that should not land: one the checks ... did not pass"), and it edits `.lem/settings.toml`, which the landing's own rule makes careful.

## Acceptance criteria

Size: full, because the test entry gets a new level that reads the diff, the settings and two parts of `AGENTS.md` change with it, and a measurement comes with it.

1. A landing of Lem runs one command, and a diff that reaches no slow level runs the six fast levels only: a task that changes only `skills/lem/stages/land.md` runs gates, unit, model, histories, contract and hooks, and runs neither journeys nor browser.
2. Only a diff that touches `tests/journeys/` adds the journeys level, and the last line names the files that brought it in: a task that changes `tests/journeys/test_night.py` runs the six fast levels and journeys, and not browser. A task that changes only the app, `src/lem/app/landing/merge.py`, runs the six fast levels and no journeys; the journeys run on `main` in the full level before the next release (criterion 8).
3. A diff that touches what the browser cases open adds the browser level, and the last line names the files that brought it in, up to three and then "and N more": the browser cases themselves, the board's pages, scripts and styles, and the site's pages. A task that changes `skills/lem/assets/board.css` runs the six fast levels and browser; a task that changes only `docs/board.md` runs them too, and its last line says that `docs/board.md` reached browser.
4. A diff that changes the test entry itself runs every level: a task that changes `tests/levels.py` runs the six fast levels, journeys and browser.
5. When the landing cannot tell what the diff touches, it runs every level and says why and what repairs it: in a checkout with no `origin/main`, the landing runs all eight levels, and its last line says that it could not read the base and that `git fetch origin` repairs that.
6. The last line of a landing's check names each level that ran and each slow level it left out:
   1. A task changes only `skills/lem/stages/land.md`.
   2. The landing runs the six fast levels, and they pass.
   3. Its last line gives the cases collected, passed, skipped and failed, added up over the levels that ran, then "ran gates, unit, model, histories, contract, hooks", then "not reached: journeys, browser".
   4. The pull request shows that line beside the landing's command, so a reader of the pull request sees what ran and what did not.
7. Two landings never run the browser level at the same time on one machine: when both reach it, the second waits for the first, and its output says what it waits for.
8. "A release" in `AGENTS.md` names one green `--level full` on `main` before the tag, `uv sync --locked` after the version change, and, after the push of the tag, the edit of the formula of `pySilver/homebrew-tap` to that tag, all by the session that makes the release on the owner's word.
9. "Checks" in `AGENTS.md` and the comments of `[checks]` in `.lem/settings.toml` say the loop as it now is: the landing level, the one command of a landing, with the folders that bring in each slow level; and the full level before a release.
10. The pull request gives the wall time of one landing's checks with the full level and with the landing level, on the same commit and on the same machine, which it names, each from a command's output.

## How it works

A landing runs one command. The command always runs the six fast levels, and adds a slow level only when the diff against the base reaches that level's ground.

```mermaid
flowchart TD
  A["A landing runs the landing level"] --> B["The six fast levels run"]
  B --> C{"Can it read the diff against origin/main?"}
  C -->|"no"| F["Journeys and browser run, and the last line says why"]
  C -->|"yes"| D{"Does the diff touch the test entry?"}
  D -->|"yes"| F
  D -->|"no"| E1{"Does it touch tests/journeys?"}
  E1 -->|"yes"| J["Journeys runs"]
  E1 -->|"no"| J0["Journeys is not reached"]
  J --> E2{"Does it touch what the browser cases open?"}
  J0 --> E2
  E2 -->|"yes"| W["Browser runs, one landing at a time on the machine"]
  E2 -->|"no"| W0["Browser is not reached"]
  W --> L["The last line names what ran and what was not reached"]
  W0 --> L
  F --> L
```

## Tasks

1. **The landing level** (criteria 1 to 7). In `tests/levels.py` and `tests/__main__.py`: a level `landing`, which takes no paths, as `full` takes none. It reads the base from `branch.base` of the main checkout's `.lem/settings.toml` (with `tomllib`; the main checkout is the folder above `git rev-parse --path-format=absolute --git-common-dir`), never the worktree's, takes the files `git diff --name-only --no-renames` gives between `git merge-base origin/BASE HEAD` and `HEAD`, and chooses the levels by a pure function of that list of paths, which unit cases call with each example of criteria 1 to 5. It runs the chosen levels as `full` runs its levels, one child each with the workers each takes alone, without the full run's lock, and prints a line after each level and one last line by criterion 6, which names, for each slow level that ran, the changed files that brought it in, up to three and then "and N more" (criteria 2 and 3), or why it ran without one and what repairs that (criteria 4 and 5). The browser level, when chosen, runs under the lock file that `lem serial` holds, `.lem/state/locks/serial.lock` of the main checkout (found from `git rev-parse --path-format=absolute --git-common-dir`), taken with `holding` of `src/lem/app/landing/checks_serial.py`, which writes the holder's line into the file and, while another holds it, says who on standard error; `--level full` takes the same lock around its browser level. `--level browser` alone takes no lock, as now, so `lem serial` running it under the old settings does not wait for itself. Files: `tests/levels.py`, `tests/__main__.py`, `tests/unit/core/test_entry.py`, `tests/unit/core/test_runner.py`, and a new unit file when those grow past one subject.
2. **The settings and the maintainer's text** (criteria 8 and 9). `.lem/settings.toml`: `checks.commands` is the one landing command, `checks.serial` is empty, and the comments of `[checks]` say what the level runs and why. `AGENTS.md`: "Checks" names the landing level in the list of levels and in the loop; "A release" gets its three missing steps in their order, and what a red full run does. Files: `.lem/settings.toml`, `AGENTS.md`.
3. **The measurement** (criterion 10). On one commit of the branch and the one machine: the wall time of `--level full`, and of `--level landing` with a diff that reaches no slow level, each a command's output with `date -u` before and after, kept in the task directory as `measurement.md` with the commands and their last lines. No file of the repository changes.

## Decisions of the plan

- **The ground of each slow level.** Journeys: `tests/journeys/`, by the ask. Browser, what the browser cases open or read by path (criterion 3):
  - the cases: `tests/browser/`, and the files they read from elsewhere, `tests/unit/board/pages/browser.js` (`test_board_kit.py`), `tests/unit/guides/built.py` (the site's build, through `site_server.py`) and `skills/lem/harness/claude-code/take-screenshot.md` (`test_board_acts_screenshot.py`);
  - the board's pages, scripts and styles: `skills/lem/assets/`, `tools/board-kit/`, `src/lem/board/`, and the pages that render outside it, `src/lem/cli/ask/` (the question page, `test_type.py`, `test_cards.py`) and `src/lem/addons/peers/` (the joined computers' routes and rows, `test_joined_switcher.py`, `test_remote_jump.py`);
  - the site: `docs/` but the paths `exclude_docs` of `zensical.toml` keeps off the site, read from that file at the run, so that `docs/plans/`, `docs/backlog/`, `docs/rulings/` and `docs/free-hour.md` reach no browser case (each task on the standard track commits its plan under `docs/plans/`); then `landing/`, `overrides/`, `zensical.toml`, `assets/`, and `.github/workflows/pages.yml`, whose step "Build the site" `built.py` runs.

  The records, the store and the use cases a browser case imports for its data (`lem.records`, `lem.store`, `lem.app`) are not in it: they are no page, script or style, and the full run before a release runs browser on them, as criterion 2 says of the app and journeys. Builder 1 checks the list against `tests/browser/` once more, and the list lives in one constant of `tests/levels.py` (question 3 of the talk).
- **The test entry is ground of both.** `tests/__main__.py`, `tests/levels.py`, `tests/conftest.py`, `tests/fakes/` and `tests/fixtures/` reach every level, so a change of them runs all eight (criterion 4). It rests on each level's cases taking the entry and the conftest.
- **The Python dependencies are ground of browser, and no lock of the dependencies is ground of journeys.** `uv.lock` and `pyproject.toml` pin Playwright, which runs the browser cases, and Zensical, which builds the site pages they open, so a change of them adds browser (criterion 3; the third persona read, developer). They add no journeys: criterion 2 says that only `tests/journeys/` adds it, and a dependency that breaks a journey is found by the full run before the release, as an app change is. `package-lock.json` at the root pins ESLint, which only the gates level runs, and gates runs in each landing, so it adds no slow level; `tools/board-kit/package-lock.json` is in `tools/board-kit/`, which is browser ground already (question 9 of the talk).
- **The browser lock's wait names who holds it.** The wait line is the one of `checks_serial.waits`, which names the worktree and the command of the run that holds the lock, which is the other task's, and the landing's last line says how long it waited when it waited (criterion 7; the third persona read, developer and teammate).
- **"A release" says what a red full run does** (criterion 8; the third persona read, developer and teammate): it stops the release, and the session that makes it finds the merge that broke the level and has it repaired in a task before the tag.
- **The base is `origin/BASE`, never the local base branch**, since the landing's checks run on the task rebased onto origin's base. With no such ref, or a `git` that fails, the level runs every level and its last line says why (criterion 5): running more is the safe side, and the line keeps it from being silent.
- **The base comes from the main checkout's settings, and the last line names the ref it diffed against.** Lem's landing reads its own settings from the main checkout (`world.rules`), so a branch cannot lift what guards it; the worktree's `branch.base` is the branch's, and a branch that set it to its own name would diff against itself and run no slow level. A part of a feature lands on the feature's branch (`tasks/bases.py::chosen`), which the entry does not know; its diff against `origin/BASE` holds the feature's changes beside the part's own, so a part may run a slow level its own change does not reach, and never fewer, since the feature's branch starts from the base. The last line says "against origin/BASE", so a reader of such a part's pull request sees where a file that brought in a level came from. Passing the landing's recorded base to the command would change how Lem runs the checks, which is out of this change (question 5 of the talk).
- **One command, with the browser's lock inside the entry**, instead of the browser level in `checks.serial`. A serial command runs whatever the diff touches, and its own last line would say nothing of the levels of the first command; the entry's lock keeps the browser level one at a time as `checks.serial` did (criterion 7). A full run takes the same lock around its browser level, so a landing's browser cases and a full run's never run together.
- **The entry's browser lock is the file of `lem serial`**, not a new path. A landing builds its settings before the load gate (`checks_step.act` reads `context.world.rules`, then waits in `checks_ready.gated`), so a landing that read the old settings can start `lem serial -- … --level browser` after the new settings are in the main checkout, while a landing on the new settings runs its browser level from the entry. One file for both keeps them one at a time across the change, and keeps the holder's line and the wait line `lem serial` already writes ("another serial test holds the lock (pid …, since …, in WORKTREE: COMMAND); this one waits"). It rests on existing code, `checks_serial.holding` and `LOCK`, and reaches every landing and full run of one repository's checkouts and worktrees; a second clone of Lem keeps a lock of its own, as `checks.serial` did (question 2 of the talk).
- **A stop ends the wait for the browser lock.** The entry's `Stop` raises only while `raising` is set, and `run_full` clears it once the full run's lock is held, so a blocking wait for the browser lock would go on after a Ctrl-C or a SIGTERM, with the full run's lock still held. The wait for the browser lock sets `raising` as the wait for the full run's lock does; a stop there starts no browser level, prints "stopped while it waited for the browser lock", and ends with the stop's status, in the landing level and in the full level alike (question 7 of the talk).
- **A chosen level with no folder fails the landing.** `--level full` names a level with no folder and goes on ("no folder, not run", `run_levels`), since there a level may have no case yet. In the landing level a slow level is chosen because the diff reached it, so a chosen level whose folder is gone (a diff that removes `tests/browser/`) is a level with no result: the last line names it under "no result", and the command exits 1. A diff that removes a fast level's folder fails the same way (question 8 of the talk).
- **A moved file counts at both of its paths.** The diff is read with `--no-renames`, so a file moved out of `tests/browser/` or `tests/journeys/` names its old path as well as its new one, and the level of its old folder runs. With git's rename detection, `git diff -M --name-only 2bd3aa0f '2bd3aa0f^' -- tests/browser tests/unit/board/pages` names only `tests/unit/board/pages/test_browser.py`, and the same command with `--no-renames` names `tests/browser/test_board_kit.py` too (question 6 of the talk).
- **The browser and the journeys of a full run stay as they are**: `--level full` still runs every level under `FULL_LOCK`.
- **The branch starts from `origin/main`**, which has neither the settings commit nor the "A release" commit of the local `main` (5 commits not pushed, seen at 2026-11-29 23:35 UTC). Task 2 writes `[checks]` and "A release" whole, so the rebase after those commits reach origin is a conflict that the landing's conflict step settles by keeping this branch's `[checks]` and both texts of "A release".

## What it will not verify

- A real landing's timing beside other landings: the measurement is one machine and one commit (criterion 10).
- That the ground lists stay right as the code moves: the constant and its comment name what each list stands for, and a new folder a browser case opens joins it by hand.
