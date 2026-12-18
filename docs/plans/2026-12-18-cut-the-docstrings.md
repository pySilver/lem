# Plan: cut the long docstrings of src/lem

careful: no — only docstrings and comments change, and no topic of `flow.topics` reads them: no code under `src/lem` reads a `__doc__`, every command of `lem` gives its help with `help=` (checked by a dump of the help of its 167 commands, the same before and after the cut), and a check compares the code of each changed file with the base, docstrings taken out.

## Acceptance criteria

Size: full, because the cut touches about 440 files in every folder of `src/lem`, and the owner's request asked for a lead and its builders.

1. No docstring of `src/lem` is longer than 15 lines for a module or 5 for a class or a function, and each cut docstring still says what its code does and why: the module docstring of `src/lem/addons/proposals/review_sent.py` goes from 54 lines on the base to at most 15. On the base 329 module docstrings and 207 others are longer than that; on the branch none is.
   - no test: a one-off cut, which `docstring-check.py` of the task directory counts as `over: 0`, and the review reads a sample of the cut docstrings for what and why; from now on the docstring gate of `tests/docstrings.py` stops a docstring that a branch adds over its cap or makes longer.
2. No docstring or comment of `src/lem` names a plan, a numbered decision or the day someone decided something; that history stays in git's log of the line and in `docs/plans/`. On the base the module docstring of `src/lem/__main__.py` names "the plan live-sessions-take-a-new-release-without-a-stop, task 1, on the owner's word of 2026-12-13"; on the branch it keeps only its rule, that no command refuses to run because of the versions of the plugin and the app. A date that says when a tool version or a measurement was read stays next to its source ("codex-cli 0.176.0 and git 2.55.0, 2026-12-11").
   - no test: a one-off cut, which `docstring-check.py` counts as `mark: 0`; the review reads each date it still lists.
3. Apart from docstrings and comments, which only get shorter or go, no line of `src/lem` changes, so no behavior changes: each changed file runs the same code as on the base, and each of the 167 commands of `lem` prints the same help text as on the base, since every command gives its help in its own `help=` text and none takes it from a docstring.
   - no test: the change keeps behavior; the suite holds it, and `docstring-check.py --base` counts `code: 0` and `help-dump.py` prints the same text on the base and on the branch.
4. On the branch, each commit of the cut changes one folder of `src/lem`, and one more commit changes the files directly in `src/lem` (`launch.py`, `__main__.py`), so the review and a repair read one folder at a time: `docs(model): ...` changes only `src/lem/model`. The pull request lands as one commit on `main`, as the project's settings say (`branch.history = "squash"`).
   - no test: loud: `git log --stat BASE..HEAD` shows the folder of each commit.

## The way it runs

The owner picked Codex Astra for the cut ("C Astra's cut of the docstrings", his reply to the interview of fewer-tests-shorter-docstrings, 2026-12-17), and the ask names Astra at medium effort. This Mac's seats are all `claude/opus:high` (`.lem/settings.local.toml`), and `lem seat run` takes the seat from the settings, so each task runs through `seat-astra.py` of the task directory: `lem seat run`'s own code (`lem.cli.seat.run.run`, the installed app's), with the seat `codex/gpt-6.3-astra:medium` in place of the configured one and the role `builder`, whose standing rules make the docstrings and comments a builder's work. The worker has the same reach as any Codex worker of Lem: it writes the worktree, its git folders and the task directory, with no network.

Each run reads two checks of the task directory:

- `docstring-check.py WORKTREE FOLDER... --base 112909d570c341bfc887191657b48fdc2a3f1c3b` prints each docstring over its cap (`over`), each plan and decision number in a docstring or a comment (`mark`), each date there to judge (`date`), and each file whose code differs from the base with the docstrings out (`code`); exit 1 on `over`, `mark` or `code`.
- `help-dump.py`, run with the worktree's `.venv/bin/python -I -B`, prints the help of every command; `help-base.txt` is its output on the base.

A run that ends with lines of its folders left is started again on the same brief, since the check says what is left.

## Tasks

1. The cut in `src/lem/model`, `src/lem/kernel`, `src/lem/ports`, `src/lem/records`, `src/lem/settings`, `src/lem/store` and the package's own files (`launch.py`, `__main__.py`, `__init__.py`): 229 docstrings over their caps, 289 marks on the base. One commit per folder. Serves criteria 1 to 4. Tests: none, each criterion says no test.
2. The cut in `src/lem/app`, `src/lem/adapters` and `src/lem/hooks`: 182 docstrings over their caps, 281 marks. One commit per folder. Serves criteria 1 to 4. Tests: none, each criterion says no test.
3. The cut in `src/lem/addons`, `src/lem/board` and `src/lem/cli`: 125 docstrings over their caps, 224 marks. One commit per folder. Serves criteria 1 to 4. Tests: none, each criterion says no test.

The tasks run one after the other: each worker commits in the same worktree, and two at a time would take each other's `git add`.

## Decisions

- **Astra at medium, through `seat-astra.py`.** The answer it assumes: the owner's pick of Astra for this cut, newer than his ruling that every builder runs on the model of its seat (2026-12-11), holds for this task; medium is the ask's word. It rests on his reply to the interview of fewer-tests-shorter-docstrings and on his "yes" to this ask. When the first run's diff reads poorly, the next runs take `high`.
- **A date of a measurement stays.** The ruling names "no date of a decision"; a date beside a tool's version or a measurement is its source, which the skill's rule for numbers asks for.
- **A docstring under its cap keeps its words, but for a plan, a decision number or a date of a decision.** The ruling: Lem leaves alone a docstring it does not otherwise change.
- **No documentation task.** No document says that the long docstrings are there: `AGENTS.md` and `tests/docstrings.py` say that one too long before the gate stays until someone cuts it, which is still true.

## What it will not verify

- Whether a cut docstring keeps the most useful sentence: that is the review's read, and the check counts only lines and marks.
- The docstrings of `tests/` and the texts of the skills and agents, out of scope (decisions 2 and 3 of the task).
