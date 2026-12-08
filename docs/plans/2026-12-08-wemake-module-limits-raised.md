# wemake's limits of a module go from 7 members and 12 imports to 15 and 20

careful: yes, because two topics are in reach: "A change bends a ruling of the owner" (the change writes his ruling of 2026-12-08 into `docs/rulings/rulings.md`, beside his confirmation of the wemake gate on 2026-11-25, which `docs/rulings/history.md` keeps as "Lem's code has a modern style that tools hold"), and "A pull request says green when it should not: ... the bar went lower" (the gates level passes modules it refused before).

## Acceptance criteria

Size: full, because the change has three rules (a larger module passes, a module past the new bound still fails, every other rule of the gates stays) and writes a ruling of the owner, which a topic of the project names, and a plan never takes the fast track.

1. In Lem's own code (`src/lem`), a module may hold up to 15 functions and classes and 20 imports and still pass the gates level, so a builder who adds a function to a module of 7 keeps it there; the checks of a repository that uses Lem do not change.
   1. A module of `src/lem` holds 7 functions and 12 imports.
   2. A builder adds an eighth function and a thirteenth import to it.
   3. The gates level passes, and the function stays in that module.
   4. A module of 15 functions and classes and 20 imports passes too.
   - test: `.venv/bin/python -I -B tests --level gates -k test_wemake_lets_a_module_hold_fifteen_members_and_twenty_imports` in `tests/gates.py`
2. A module that grows past the new bound still fails the gates level, and the failure names wemake's code and the bound.
   1. A module holds 16 functions, or 21 imports.
   2. The gates level fails with `WPS202 Found too many module members: 16 > 15`, or with `WPS201 Found module with too many imports: 21 > 20`.
   - test: `.venv/bin/python -I -B tests --level gates -k test_wemake_refuses_a_module_of_sixteen_members_or_twenty_one_imports` in `tests/gates.py`
3. Only the limits on functions and classes a module and on imports a module change: every other rule of the gates stays as it is, `src/lem` passes the gates on the branch, and the branch adds no `noqa` line.
   - no test: the change keeps every other rule, so the gates level in the checks before the pull request holds it, and the review reads the diff for a `noqa` line, which the gates pass
4. The texts say what holds now: the comment of `.flake8` says that the owner's ruling of 2026-12-08 took away wemake's limits of 7 members and 12 imports a module and why the bound is now 15 and 20, the sentence of `AGENTS.md` on the gates names the new bound, and one bullet in `docs/rulings/rulings.md` holds his ruling with his day and his words.
   - no test: the criterion is the words of three texts, which the review reads; `tests/unit/guides/test_rulings.py` in the checks holds the form of the ruling's bullet
5. This change edits no file under `src/lem`, so no code moves, and it asks no later change to join the small modules that exist today.
   - no test: the review reads the diff, whose list of files names none under `src/lem`

## Tasks

1. **The two limits, their test and their texts.** Serves criteria 1 to 5. Files: `.flake8`, `tests/gates.py`, `AGENTS.md`, `docs/rulings/rulings.md`, `pyproject.toml` (its comment only, when it is made false).
   - `.flake8`: under `[flake8]`, beside `select = WPS`, add `max-module-members = 15` and `max-imports = 20`. Its first comment says today "with its own limits (7 members a module, 12 imports, 5 locals, cognitive complexity 12) and none of ours": make it say that the owner's ruling of 2026-12-08 took away wemake's limits of 7 members and 12 imports a module, that the bound is now 15 and 20 and why (the measurement under "Decisions", in one line), and that the rest are wemake's own limits. Every other line stays.
   - `tests/gates.py`: two cases beside `test_wemake_holds_src_lem_to_its_limits`. Each writes one module into `tmp_path` and runs the checkout's `flake8` on it with `--config` the checkout's `.flake8`, so the cases read the limits from the one place that sets them. The first writes 15 functions and 20 imports and finds no `WPS202` and no `WPS201` in the output; the second writes one module of 16 functions and one of 21 imports and finds `WPS202 ... 16 > 15` and `WPS201 ... 21 > 20`. A synthetic module may break other WPS rules (short names, for one): write the module so that no other rule fires, and assert the whole run of the first case passes (exit 0): criterion 1 says the module passes the gate, not only that two codes are absent. On the base commit the first case fails (8 members is past 7 there), so the case is a proof of criterion 1.
   - `AGENTS.md`, "The app is Python 3.14 ...": the sentence "The gates hold the style with no `noqa`: ruff, pyrefly, wemake-python-styleguide and import-linter" names wemake's limit of a module as 15 members and 20 imports. `tests/unit/guides/test_rulings.py::test_agents_md_is_short` bounds the file: keep the addition to a few words.
   - `docs/rulings/rulings.md`: one bullet under "The plan, the build and the tests", in the form `AGENTS.md` gives for a new ruling. The rule: wemake stays, and its limits of 7 members and 12 imports a module go; all its other rules stay. The bound that replaces them (15 and 20) is the session's choice, so the bullet names `.flake8` for the numbers and does not make them his. His words: "The limit of 7 members and of 12 imports for a module goes. All other rules stay." and, as its limit, "Typically in python projects its not expected to have thousands of small files as well as its not expected to have long large files that are hard to digest by human or by AI Agent." Day: (2026-12-08). The bullet has at most three lines after its sentence in bold.
   - `pyproject.toml`, line 222: "The size rules (C901 and PLR0911 to PLR0917) have ruff's own limits, and wemake's are tighter (.flake8)" stays true for the size of a function; change it only if the builder finds it false.
   - Leave the plans in `docs/plans/` as they are: each is the record of its own day.
   - Run: `.venv/bin/python -I -B tests --level gates`, then `.venv/bin/python -I -B tests --level unit tests/unit/guides/`.

## Decisions

- **The bound is wemake's own two options, at 15 members and 20 imports a module.** ruff has no rule on a module's length (`ruff rule PLC0302` is an invalid value, 2026-12-08), and its C901 and PLR09xx rules bound one function; wemake has no rule on a module's lines. So only `max-module-members` and `max-imports` bound a module. Measured on `src/lem` with `flake8` at the lowest limits on 2026-12-08: 1,725 modules, 129,002 lines; 381 modules at exactly 7 members and 168 at exactly 12 imports, none above either; a module of 7 members has a median of 15.9 lines a member, so 15 members is about 240 lines, under today's largest module (280 lines, `src/lem/app/landing/checks_red_run.py`). 20 imports is a guess that keeps pace with the members. `max-imported-names` stays at wemake's 50; the largest count today is 28. Decision 3 of the task's log.
- **No line bound of our own.** A test that counts a module's lines would be a mechanism of its own beside the gates; the members bound holds a module near 240 lines at today's median, which answers the owner's "long large files" end. Rests on the measurement above.
- **Criteria 1, 3, 4 and 5 took the words the ladder picked.** The personas flagged them in their first read; the dialectic settled 1 and 4 (decisions 4 and 5 of the task's log), and the experts of two families settled 3 and 5 after the dialectic confirmed a break in the personas' rewrite (decisions 6 and 7): the gates pass a `noqa` line, and "nothing moves only to fit the new limits" contradicted criterion 2.
- **No sweep.** The owner refused a clean-up role on 2026-12-08 ("That role feels like patching real problem"); the ask says files join again when a change touches them.

## What it will not verify

- That the number of files falls: no file merges in this task, so the count stays 1,725 until later changes join modules.
- That the branch adds no `noqa` line, by a test: the gates pass a line with `# noqa: E501` (a probe of 2026-12-08), so the review reads the diff for one, and a new suppression is a must-fix there.
- That 15 and 20 are the best numbers: they rest on one measurement of today's code and one guess (the imports), named above.
