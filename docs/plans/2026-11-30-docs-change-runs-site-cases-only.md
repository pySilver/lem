# A landing runs the browser cases of the part its diff reaches: the site's or the board's

careful: yes, because it changes which browser cases a landing runs ("A pull request says green when it should not: a check failed"; "The landing lets through a change that should not land: one the checks ... did not pass"): a file put in the wrong part would let a landing skip the cases that would fail.

## Acceptance criteria

Size: full, because the browser level of a landing splits into two parts with grounds of their own, the last line of the landing changes, and the agent document changes with them.

1. A landing whose diff reaches the browser level only through the site runs the site's browser cases and none of the board's: a task that changes only `docs/install.md` runs `test_site_layout.py`, `test_site_scheme.py` and `test_site_opening.py` of `tests/browser/`, and not `test_keys.py`. The site is its pages of `docs/`, `landing/`, `overrides/`, `zensical.toml`, the pictures of `assets/`, the workflow `pages.yml`, the site's build for the tests (`tests/unit/guides/built.py`), its server for the tests (`tests/browser/site_server.py`) and the site's own case files.
2. A landing whose diff reaches the browser level only through the board runs the board's browser cases and none of the site's: a task that changes only `skills/lem/assets/board.css` runs `test_keys.py` and every other case file of `tests/browser/` that is not the site's, and not `test_site_layout.py`.
3. A landing runs the whole browser level, as today, when its diff reaches both parts or changes a file that both parts read:
   1. A task changes `docs/install.md` and `skills/lem/assets/board.css`: the whole browser level runs.
   2. A task changes only `uv.lock`, `pyproject.toml`, `tests/browser/conftest.py` or another file of `tests/browser/` that is no case file of one part: the whole browser level runs.
   3. A task changes only `skills/lem/assets/vendor/pele.js`, which the board serves and the site links: the whole browser level runs.
4. The last line of a landing names the part of the browser level that ran with the files that brought it in, and the part it did not reach: for a task that changes only `docs/install.md`, the line says `browser site cases (reached by docs/install.md)` among what ran and `browser board cases` among what was not reached; a task that runs the whole level says `browser` as today.
5. The full level, the night's full run on `main` and `--level browser` run every browser case, as today.

## How it works

```mermaid
flowchart TD
  A["The task's diff"] --> B{"Reaches the browser level?"}
  B -->|"no"| N["No browser case runs"]
  B -->|"yes"| C{"Which part does it reach?"}
  C -->|"only the site"| S["The site's cases run"]
  C -->|"only the board"| D["The board's cases run"]
  C -->|"both, or a file both read"| W["The whole browser level runs"]
```

## Tasks

1. **The two parts of the browser level in the landing** (criteria 1 to 5). In `tests/levels.py`, the ground of the browser level becomes three lists: the site's, the board's and the ground both parts read. The site's case files are `tests/browser/test_site_*.py`. The board's part is the folder `tests/browser/` with each site case file left out by pytest's own `--ignore`, so that pytest collects every other file its `python_files` takes (`test*.py`, `pyproject.toml`), with no pattern of ours beside it (question 1 of the talk). As ground, a changed `test_site_*.py` brings in the site, a changed `test_*.py` the board, and every other file of `tests/browser/` both: a case file named `testkeyboard.py`, which pytest collects, brings in both, the safe side. `chosen` gives, for the browser level, which part it reached (site, board or both) with the files that brought it in; the landing's run in `tests/__main__.py` gives pytest the site's case files for the site, the folder with those files ignored for the board, and the whole folder for both. `landing_line` names the part as criterion 4 says, and `left` names the part not reached. The browser lock, the full level and `--level browser` stay as they are. Unit cases in `tests/unit/core/test_landing_level.py` for each criterion: a parametrized case for each part's ground, one for each case of criterion 3, the selection of each part (no site file in the board's selection, the three site files in the site's), and the last line of each. Two more unit cases keep the lists true as files come: the parts of the case files, read from their imports with `ast` and followed through every module of `tests/browser/` they import, a case file's import of another case file too (question 2 of the talk): a case file that reaches `browser.site_server`, `unit.guides.built` or a `test_site_*` module is named `test_site_*.py`, and a `test_site_*.py` file that reaches `browser.server`, or one of whose functions takes the fixture `board` (a parameter of that name, or `usefixtures("board")`), fails, and so does a `conftest.py` that imports `browser.server` at its top; and every link in `docs/`, `landing/` and `overrides/` whose target is in a folder of the board's ground is in the ground both parts read. `tests/browser/conftest.py` imports `browser.server` inside its `board` fixture, and `Board` for its types only, under `TYPE_CHECKING` as `test_keys.py` does, so that the collection of a site case imports no module of `src/lem/board/`: no file of the board's ground is then read by both parts (question 3 of the talk). The real entry is checked in `tests/unit/core/test_runner.py` (question 4 of the talk): `landing_scratch` gets a site case `browser/test_site_page.py` beside its board case; the case of a site-only diff (`docs/board.md`) asserts that the site case ran and the board case did not, and the line `browser site cases (reached by docs/board.md)` with `browser board cases` among what was not reached; a new case of a board-only diff (a file of `skills/lem/assets/`) asserts the reverse; and the lock case, whose diff is a board case file, takes the line of the board's part. So a `run_landing` that still gave pytest the whole folder fails there. Files: `tests/levels.py`, `tests/__main__.py`, `tests/browser/conftest.py`, `tests/unit/core/test_landing_level.py`, `tests/unit/core/test_runner.py`.
2. **The documentation** (no criterion). `AGENTS.md`, "Checks": the sentence on `browser` says that a diff that reaches only the site runs the site's cases, one that reaches only the board runs the board's, and one that reaches both, or a file both read, runs the whole level. The docstrings of `tests/levels.py` and `tests/__main__.py` that say what a landing runs, when task 1 left them false. Files: `AGENTS.md`, and those docstrings.

## Decisions

- **A diff that reaches only the board runs only the board's cases** (criterion 2). The request says "a diff that touches the board runs the board's cases"; the site's cases open every page at five widths in two schemes, and no board file but `pele.js` reaches the site. Rests on: the links of `docs/assets/` (`find docs landing overrides -type l`, 2026-11-30), which point only into `assets/` and `skills/lem/assets/vendor/` (`pele.js`, `pele-LICENSE.txt`).
- **Each file of `tests/browser/` that is no case file brings in both parts.** `conftest.py`, `chromium.py` and `board_ui.py` are read by the site's cases too (`test_site_scheme.py` imports `box` and `in_screen` from `board_ui.py`); a helper that only the board reads (`server.py`) runs the site's cases too: the safe side, at the cost of one site run. Today `conftest.py` imports `browser.server` at its top, and through it `lem.board`, so the site's cases read the board's modules at their collection; task 1 moves that import into the `board` fixture, which makes the board's ground one that the site's cases do not read (question 3 of the talk). A board break at import fails every board case at its collection too, so the board's part, which runs, finds it.
- **The two files of `skills/lem/assets/vendor/` that the site links are ground of both**, by path, as the rest of the ground is a list by hand (the comment above `GROUND`). A new link from the site into the board's folders joins that list by hand, and a unit case fails until it does (the developer persona's doubt on criterion 3: "If one day it links `lem.css` directly, and nobody adds that file to the shared group, a board change could break the site").
- **A site case file is named `test_site_*.py`, and a unit case holds it** (the teammate persona's doubt on criterion 2: "someone who adds a site case with a different name gets it run with the wrong part, and nothing tells them"). The case follows each case file's imports through the modules of `tests/browser/`, so a file that takes a site fixture from a site case file (`homepage` of `test_site_opening.py`) is a site case, as a case file's import of another exists today (`test_showcase.py` imports from `test_sheets.py`); and a `test_site_*.py` file that reaches the board's server or takes the `board` fixture of `conftest.py` fails it. The criteria name the parts by case file (criterion 1 names the site's three, criterion 2 "every other case file of `tests/browser/` that is not the site's"), so a case file in the wrong part is the failure this case guards; without it, such a case skips at a landing whose diff reaches its part, and only the next full run on `main` finds it.
- **A file on no list brings in no browser case, as today** (the developer persona asked on criteria 1 and 2 for the whole level then). Every file of the app outside the lists (`src/lem/app/`, the stages) would then run the browser level, which is the cost the landing check in two tiers removed; the full run on `main` at 04:00 each night (the cronn job "lem: full run on main", the owner's N1 of 2026-11-30) and before each release runs every case.
- **The files of `docs/` that the site does not build bring in no browser case, as today** (the teammate persona's question on criterion 1): `exclude_docs` of `zensical.toml` keeps `plans/`, `backlog/`, `rulings/` and `free-hour.md` off the site, and `on_site` reads it.
- **The pictures of `assets/` are the site's only.** No board case reads that folder; `test_showcase.py` writes into it only with its own variable set, and the normal run writes to its temporary folder.
- **The part is a list of case files given to pytest**, not a new level: the level stays `browser`, under the same lock, with one line and one count, so `full`, `total_line` and the merge read nothing new.

## What it will not verify

- The time a landing saves: the site's case files hold 12 test functions of the browser level's 143 cases (`grep -c "def test_"`, 2026-11-30; a function with parameters counts once), and no run measured the time of each part. An unmeasured estimate, so the report gives no number.
- A browser case that opens a file the lists do not name: the full level before each release runs every case, by the owner's ruling of 2026-11-30.

## Plan talk

Who argued the plan:

- Reviewer: Codex, `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its pane's status line showed `GPT 6.2 Sol high`. Another family than the defender.
- Defender: Claude Code; its pane's status line showed `Opus 5.5 high`.

The list, as the reviewer gave it, and how each question ended:

1. **The board's part as a list of `test_*.py` misses a case file pytest collects** (`python_files = ["test*.py"]`, `pyproject.toml`). Settled: repaired in adb41fb6. The board's part is the folder `tests/browser/` with the site's case files left out by pytest's `--ignore`, and a changed file of `tests/browser/` that is neither `test_site_*.py` nor `test_*.py` brings in both parts. Settled by the two, not checked by the review.
2. **The name check by imports misses a site case that takes a site fixture from another case file, and a `test_site_*.py` that takes the `board` fixture.** Repaired in 39ade9f8: the unit case follows each case file's imports through the modules of `tests/browser/`, and fails a `test_site_*.py` that reaches `browser.server` or takes `board`. The reviewer held it against the repair's own text: the walk also follows the type-only import of `OpenWindow` (`test_site_opening.py:11`, `test_site_layout.py:25`, `test_site_scheme.py:27`) into `conftest.py`, reaches `browser.server`, and rejects the three site files. The defender found no refutation. A design choice: the kept decision (a unit case holds each case file's part, by its imports) against the reversed one (no unit case on the parts beyond the name; the full run on `main` finds a case in the wrong part). The ladder of `stages/plan.md`, step 5, takes it.
3. **`conftest.py` imports `browser.server`, and through it `lem.board`, before either part collects, so a board module is read by both parts** (criterion 3). Settled: repaired in 26f8f752. Task 1 moves that import into the `board` fixture, so the site's cases read no module of `src/lem/board/`. Settled by the two, not checked by the review.
4. **Task 1 does not change or check the real landing entry** (`landing_scratch` in `tests/unit/core/test_runner.py`). Settled: repaired in 4c09a4c6, with a site case in `landing_scratch` and the two cases that check which cases ran. The reviewer held it once: the new default changes the counts of the unreadable-base case. The defender refuted that: the file is task 1's, and rule 4 of `agents/lem-builder.md` runs its tests, so the stale count is a red case in the same run. Closed. Settled by the two, not checked by the review.

Mechanisms a repair added:

- The import walk of question 2: a layer over the decision that a case file belongs to one part, which rests on criteria 1 and 2 (they name the parts by case file). The reviewer's word: `holds, layer over` that decision. It goes to the ladder.
- The move of the import in `conftest.py` (question 3): the reviewer's word: `closed, at the cause`.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by question and by task:

- Task 1: the board's part is the folder with the site's files ignored, with the ground of a changed file of `tests/browser/` by its name (question 1); the unit case on the parts follows imports and the `board` fixture, and fails a `conftest.py` that imports `browser.server` at its top (questions 2 and 3); `tests/browser/conftest.py` imports the board's server inside its `board` fixture (question 3); `tests/unit/core/test_runner.py` joins its files, with the site case in `landing_scratch` and the cases of a site-only and a board-only diff (question 4).
- Decisions: the bullet on a site case file's name says what the walk follows and why (question 2); the bullet on the helper files of `tests/browser/` says that task 1 moves the import of the board's server (question 3).
- Task 2: no change.
