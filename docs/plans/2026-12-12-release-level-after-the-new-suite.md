# The release level is green again, and one command moves the release before

careful: yes, because the command writes the records of the release before that C084, X024 and C085 of `tests/unit/store/test_release_pair.py` read, the one guard that a release still reads the task records of the release before (the topic "A task's record is lost or wrong"): a command that takes the shape from this release's types, or the records from the wrong tag, makes that guard compare a release with itself and pass for a break.

## Acceptance criteria

Size: full, because the ask holds two rules, the package check and the command that moves the release before, and the command reaches a topic.

1. With the version set to 0.4.31 on main, the release's package check passes when the wheel installs `lem` (from `lem.launch:lem`) and `lem-hook` (from `lem.launch:hook`), and it fails when the wheel leaves out either one.
   1. `pyproject.toml` installs `lem = lem.launch:lem` and `lem-hook = lem.launch:hook`.
   2. The maintaining session sets the version to 0.4.31 and runs `.venv/bin/python -I -B tests --level release`.
   3. The case of `tests/release/test_package.py` passes; today it fails, since it expects `lem.__main__:main` and `lem.hooks.main:main`.
2. On main with the version set to 0.4.31, `.venv/bin/python -I -B tests/unit/store/move_before.py 0.4.30` sets `BEFORE` to 0.4.30 and rewrites the three files of `tests/unit/store/records/` with the code of the tag `v0.4.30`, changes no other file and leaves no worktree, branch or checkout behind, and the unit and release levels are green after it.
   1. `BEFORE` in `tests/unit/store/before.py` is 0.4.29, and the tag `v0.4.30` exists.
   2. The session runs the command with 0.4.30.
   3. `before.py` says 0.4.30; `before-rich.json` and `before-leaving.json` say `release` and `went_on` 0.4.30, written by the `encode` of the tag; `before-shape.json` says `release` 0.4.30 and holds the shape of the tag's `Record`.
   4. `git status` shows those four files changed and no other.
3. Run with a version that has no tag, such as 0.4.99, the command exits with an error whose message names `v0.4.99` and gives the exact command that fetches the tags, and it leaves `before.py` and the three saved record files unchanged.
4. Step 2 of "A release" in `AGENTS.md` shows the full command, `.venv/bin/python -I -B tests/unit/store/move_before.py PREVIOUS`, where PREVIOUS is the number of the last published release (for example 0.4.30), says to run it after the version change and before the release checks, and no longer asks anyone to copy the files by hand.

## Tasks

1. **The command** `tests/unit/store/move_before.py RELEASE`. It runs with no network, from the checkout's `.venv`. Serves criteria 2 and 3. Tests after: the command's shape (one process or a child process on the tag's code) decides where its test can hold it.
   - It checks first that the tag `vRELEASE` exists in the checkout. When it does not, it exits with a status other than 0 and a message that names `vRELEASE` and the command `git fetch --tags`, before it writes any file (criterion 3).
   - It extracts the tag's `src` (`git archive vRELEASE src`, never a checkout, a worktree or a branch) into a temporary folder that it removes at its end, also on a failure, and runs the tag's code in a child Python of the checkout's `.venv` with that `src` and the folder of `release_shape.py` first on `sys.path`, so that no module of this checkout's `src/lem` is read. In that child: decode each of `before-rich.json` and `before-leaving.json` with the tag's `records/record.py:Record`, set `release` and `went_on` to RELEASE, write it with the tag's `store/tasks.py:encode`; write `before-shape.json` as `{"release": RELEASE, "shape": shape(Record)}` in the form the file has now.
   - It writes the three records only after the child ended with no failure, and then writes `BEFORE = "RELEASE"` into `before.py` and keeps the rest of that file: a failure of the tag's code leaves the four files as they were.
   - The command keeps the coverage of the two records as it is: it decodes and encodes them again with the tag's code, and adds no value for a key that the tag added (at `v0.4.30`, `landing.proposed.details`, which a record of the tag holds as null). The two records of 0.4.29 hold no value for 124 of the 1,191 key paths of `before-shape.json` (a probe of the defender, 2026-12-12, that counts a null, an empty list and an empty object as no value), so the words "fills every key of the record types" in the docstring of `test_release_pair.py` were never true: the builder writes there what the records hold (every key path they held when they were made, and no value for a key that a later tag added), and files the gap as one backlog item by rule 6 of its standing rules: C084 does not hold a key path that the records hold no value for, and a fill of those paths from the tag's types (a value for each atom, one member of each tagged union) is the work that closes it.
   - The docstrings of `tests/unit/store/before.py` and `tests/unit/store/test_release_pair.py`, which tell the copy by hand, name the command in place of it (a docstring of the code is the builder's, rule 14 of its standing rules).
   - Files: `tests/unit/store/move_before.py` (new), `tests/unit/store/before.py`, `tests/unit/store/test_release_pair.py` (its docstring only).
2. **The documentation**: step 2 of "A release" in `AGENTS.md` shows the full command, `.venv/bin/python -I -B tests/unit/store/move_before.py PREVIOUS`, says that PREVIOUS is the number of the last published release (0.4.30 for the release 0.4.31), that it runs after the version change and `uv sync --locked` and before the release level, and drops the copy by hand and the reference to the docstring of `test_release_pair.py` for it. Its writer reads task 1's report for the exact command. Another open task, `codex-can-drive-a-task` (landing), changes lines 88 to 91 of `AGENTS.md` in "A release": the writer edits step 2 alone. Serves criterion 4.

## Criterion 1 and the tester

Criterion 1 needs no code, and it gets no test line: `- no test: its change is the expectation of the release level's own case, tests/release/test_package.py; pyproject.toml on the base already installs lem.launch:lem and lem.launch:hook, so the corrected case passes on the base too and proves nothing there (src/lem/model/landing/checks_red.py:problem_of); its proof is the release level of the run on the copy at 0.4.31 (task.md, "Done when"), whose last line the report gives`. No landing runs the release level, so that run is the one place the case runs before a release. `COMMANDS` of that case names the entry points from before #326. The tester's run corrects that case: `COMMANDS` becomes the literal `{"lem": "lem.launch:lem", "lem-hook": "lem.launch:hook"}`, the two targets criterion 1 names, and the case still compares the wheel's `console_scripts` with it whole. The targets are never read from `pyproject.toml`, the file the wheel is built from: a check that reads them there passes a `lem-hook` that starts the CLI (plan talk, question 4). A wheel without one of the two commands, or with another target, fails it; a later move of an entry point edits `COMMANDS` in the same commit, which the review reads.

## Decisions

- The command takes the release as a number (0.4.30), as `BEFORE` holds it, and reads the tag `v` and that number; it takes no default, since the release before is the session's to name in the release (no silent default).
- The command lives under `tests/unit/store/`, beside `before.py`, `release_shape.py` and `records/`, which it writes. Pytest does not collect it: its name does not start with `test_`.
- The tag's code runs in a child process, never by import in the command's own process: the checkout's `lem` package is on the path of the `.venv`, and two packages named `lem` in one process read each other's modules.
- Step 4 of criterion 2's case says that `git status` shows the four files and no other; with the version edit not committed, `git status` shows that edit too. The owner approved the text as it is (card 2a was not taken), so the build reads step 4 as the files that the command changes, and its test checks that the command changes those four and no other.
- The release 0.4.31 itself (its commit, tag, push, formula and site) is out of this task (decision 1 in the task's log).
- The command carries the records of the release before to the new tag and makes them no richer (task 1, its fourth line): criterion 2 asks for the three files "with the code of the tag", the docstring of `test_release_pair.py` names the same decode and encode, and a fill of the key paths the records leave empty is a generator of values from the types (patterns such as `Sha`, tagged unions, arrays) that the ask does not name. The gap is the builder's backlog item (plan talk, question 2).

## What it will not verify

- The run on a copy with the version 0.4.31 is the done-when of `task.md`, and the review reads its result in the report. When C084, X024 or C085 fail after the move to 0.4.30, that is a change of the record's form since v0.4.30 that breaks the two-release rule, not a fault of the command: the build stops on it as a choice that no option of the criteria keeps (`stages/breaker.md`), and records it with what failed.
