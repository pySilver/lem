# wemake's limits of a module go from 7 members and 12 imports to 15 and 20

careful: yes, because two topics are in reach: "A change bends a ruling of the owner" (the change writes his ruling of 2026-12-08 into `docs/rulings/rulings.md`, beside his confirmation of the wemake gate on 2026-11-25, which `docs/rulings/history.md` keeps as "Lem's code has a modern style that tools hold"), and "A pull request says green when it should not: ... the bar went lower" (the gates level passes modules it refused before).

## Acceptance criteria

Size: full, because the change has three rules (a larger module passes, a module past the new bound still fails, every other rule of the gates stays) and writes a ruling of the owner, which a topic of the project names, and a plan never takes the fast track.

1. In Lem's own code (`src/lem`), a module may hold up to 15 functions and classes and 20 imports and still pass the gates level, so a builder who adds a function to a module of 7 keeps it there; the checks of a repository that uses Lem do not change.
   1. A module of `src/lem` holds 7 functions and 12 imports.
   2. A builder adds an eighth function and a thirteenth import to it.
   3. The gates level passes, and the function stays in that module.
   4. A module of 15 functions and classes and 20 imports passes too.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_wemake_limits.py::test_wemake_lets_a_module_hold_fifteen_members_and_twenty_imports` in `tests/unit/guides/test_wemake_limits.py`
2. A module that grows past the new bound still fails the gates level, and the failure names wemake's code and the bound.
   1. A module holds 16 functions, or 21 imports.
   2. The gates level fails with `WPS202 Found too many module members: 16 > 15`, or with `WPS201 Found module with too many imports: 21 > 20`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/guides/test_wemake_limits.py::test_wemake_refuses_a_module_of_sixteen_members_or_twenty_one_imports` in `tests/unit/guides/test_wemake_limits.py`
3. Only the limits on functions and classes a module and on imports a module change: every other rule of the gates stays as it is, `src/lem` passes the gates on the branch, and the branch adds no `noqa` line.
   - no test: the change keeps every other rule, so the gates level in the checks before the pull request holds it, and the review reads the diff for a `noqa` line, which the gates pass
4. The texts say what holds now: the comment of `.flake8` says that the owner's ruling of 2026-12-08 took away wemake's limits of 7 members and 12 imports a module and why the bound is now 15 and 20, the sentence of `AGENTS.md` on the gates names the new bound, and one bullet in `docs/rulings/rulings.md` holds his ruling with his day and his words.
   - no test: the criterion is the words of three texts, which the review reads; `tests/unit/guides/test_rulings.py` in the checks holds the form of the ruling's bullet
5. This change edits no file under `src/lem`, so no code moves, and it asks no later change to join the small modules that exist today.
   - no test: the review reads the diff, whose list of files names none under `src/lem`

## Tasks

1. **The two limits, their test and their texts.** Serves criteria 1 to 5. Files: `.flake8`, `tests/unit/guides/test_wemake_limits.py` (new), `AGENTS.md`, `docs/rulings/rulings.md`, `pyproject.toml` (its comment only, when it is made false).
   - `.flake8`: under `[flake8]`, beside `select = WPS`, add `max-module-members = 15` and `max-imports = 20`. Its first comment says today "with its own limits (7 members a module, 12 imports, 5 locals, cognitive complexity 12) and none of ours": make it say that the owner's ruling of 2026-12-08 took away wemake's limits of 7 members and 12 imports a module, that the bound is now 15 and 20 and why (the measurement under "Decisions", in one line), and that the rest are wemake's own limits. Every other line stays.
   - `tests/unit/guides/test_wemake_limits.py`, a new file of the unit level beside the other guards of the owner's rulings: two cases. They are not in `tests/gates.py`, since `--level gates` takes no path and the test entry has no `-k` (`tests/levels.py`, `selection`; `tests/__main__.py`, its parser), so a criterion's test line could not name one case there; the unit level takes `FILE::CASE`. Each case writes one module into `tmp_path` and runs the checkout's `flake8` (`Path(sys.executable).parent / "flake8"`, as `tests/gates.py` finds it) on it with `--config` the checkout's `.flake8`, so the cases read the limits from the one place that sets them. The first writes 15 functions and 20 imports and finds no `WPS202` and no `WPS201` in the output; the second writes one module of 16 functions and one of 21 imports and finds `WPS202 ... 16 > 15` and `WPS201 ... 21 > 20`. Each module has an ordinary name (`crowded.py`), never `__init__.py`: wemake skips the import count of an `__init__.py` that only re-exports (`_is_reexport_module` in `ImportMembersVisitor._check_imports_count`), and that exception stays (Decisions). A synthetic module may break other WPS rules (short names, for one): write the module so that no other rule fires, and assert the whole run of the first case passes (exit 0): criterion 1 says the module passes the gate, not only that two codes are absent. On the base commit the first case fails (8 members is past 7 there), so the case is a proof of criterion 1.
   - `AGENTS.md`, "The app is Python 3.14 ...": the sentence "The gates hold the style with no `noqa`: ruff, pyrefly, wemake-python-styleguide and import-linter" names wemake's limit of a module as 15 members and 20 imports. `tests/unit/guides/test_rulings.py::test_agents_md_is_short` bounds the file: keep the addition to a few words.
   - `docs/rulings/rulings.md`: one bullet under "The plan, the build and the tests", in the form `AGENTS.md` gives for a new ruling. The rule: wemake stays, and its limits of 7 members and 12 imports a module go; all its other rules stay. The bound that replaces them (15 and 20) is the session's choice, so the bullet names `.flake8` for the numbers and does not make them his. His words: "The limit of 7 members and of 12 imports for a module goes. All other rules stay." and, as its limit, "Typically in python projects its not expected to have thousands of small files as well as its not expected to have long large files that are hard to digest by human or by AI Agent." Day: (2026-12-08). The bullet has at most three lines after its sentence in bold.
   - `pyproject.toml`, line 222: "The size rules (C901 and PLR0911 to PLR0917) have ruff's own limits, and wemake's are tighter (.flake8)" stays true for the size of a function; change it only if the builder finds it false.
   - Leave the plans in `docs/plans/` as they are: each is the record of its own day.
   - Run: `.venv/bin/python -I -B tests --level gates`, then `.venv/bin/python -I -B tests --level unit tests/unit/guides/`, then each criterion's test line as it is written above.

## Plan talk

Who argued the plan:

- Reviewer: Codex, GPT 6.2 Sol, high (its pane's status line), on the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender. It sat alone; no stand-in.
- Defender: Claude Code, Opus 5.5, high (its pane's status line).

The talk had 7 turns and 4 questions, all settled; the bound of the rules is 18 turns.

The list, numbered as the reviewer gave it:

1. **The member bound held as a line bound.** "No line bound of our own" rested on "the members bound holds a module near 240 lines"; wemake counts a class as one member whatever its length, and a merge of `checks_red_run.py` with `checks_red_words.py` passes at 355 lines, 13 members, 13 imports. Settled: one repair (e5c92d428) that makes 240 an estimate, records the 355-line merge, rests the decision on criteria 1 to 3 and adds the case to "What it will not verify"; the reviewer held once more ("the other rules keep each member short" is not shown: `checks_red_run.py::Run` is one member of 140 lines that passes), and closed on the refutation that the decision rests on criteria 1 to 3, not on that sentence. Both agree that "short" in the Decisions overstates what the kept rules give: they bound a member (7 methods a class, 5 locals and cognitive complexity 12 a function, ruff's C901 and PLR0911 to PLR0917), and do not keep it short. Settled by the two, not checked by the review.
2. **The test lines could not run.** The test entry refuses `-k`, and `--level gates` takes no path (`tests/levels.py`, `selection`; `tests/__main__.py`, its parser). Settled: one repair (e5e1490ff) moves the two cases to `tests/unit/guides/test_wemake_limits.py`, whose test lines name `FILE::CASE` at `--level unit`; the reviewer closed it "at the cause" and read that `checks_red_run.py::Run.side` lays the new file over the base, which reads its own `.flake8`. Settled by the two, not checked by the review.
3. **The 21-import failure has an exception.** wemake skips the import count of an `__init__.py` that only re-exports (`ImportMembersVisitor._check_imports_count`, `_is_reexport_module`). Settled: one repair (296a8df82), a Decisions bullet that keeps the exception under criterion 3, and the test's modules are named `crowded.py`. Settled by the two, not checked by the review.
4. **The count of 28 imported names cited the wrong measurement.** `measure/sizes.py` read WPS235, the names of one `from` import. Settled: one repair (d73be8e1f) that cites the WPS203 run (28, `src/lem/adapters/forge_gh_pulls.py`). Settled by the two, not checked by the review.

Mechanisms a repair added: none. Questions raised after the first turn: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task (task 1, the only task):

- Question 1: the Decisions on the bound and on no line bound, and a new line under "What it will not verify".
- Question 2: criteria 1 and 2's test lines, task 1's files (`tests/unit/guides/test_wemake_limits.py`, new, in place of `tests/gates.py`), its test bullet and its run line.
- Question 3: a Decisions bullet on the `__init__.py` exception, and the test's module name.
- Question 4: the cite of the count of imported names in the Decisions.

## Decisions

- **The bound is wemake's own two options, at 15 members and 20 imports a module.** ruff has no rule on a module's length (`ruff rule PLC0302` is an invalid value, 2026-12-08), and its C901 and PLR09xx rules bound one function; wemake has no rule on a module's lines. So only `max-module-members` and `max-imports` bound a module. Measured on `src/lem` with `flake8` at the lowest limits on 2026-12-08: 1,725 modules, 129,002 lines; 381 modules at exactly 7 members and 168 at exactly 12 imports, none above either; a module of 7 members has a median of 15.9 lines a member, so 15 members of today's kind is about 240 lines, under today's largest module (280 lines, `src/lem/app/landing/checks_red_run.py`). That is an estimate from today's median, not a bound on lines: wemake counts a class as one member whatever its length (`ModuleMembersVisitor._check_members_count`), and a merge of `checks_red_run.py` with its helper `checks_red_words.py` (386 lines in the two files) passes ruff and wemake at 355 lines, 13 members and 13 imports (the reviewer's probe in the plan talk, question 1). What holds a member short is the rest of wemake and ruff, which criterion 3 keeps: 7 methods a class (`max-methods`), 5 locals and cognitive complexity 12 a function, and ruff's C901 and PLR0911 to PLR0917. Larger modules themselves need no evidence here: the owner ruled that the two limits go; the plan only picks how far the bound moves. 20 imports is a guess that keeps pace with the members. `max-imported-names` stays at wemake's 50; the largest count today is 28, in `src/lem/adapters/forge_gh_pulls.py` (WPS203, `.venv/bin/python -I -B -m flake8 --jobs 1 --select WPS203 --max-imported-names 1 src/lem`, 2026-12-09; the task's `measure/sizes.py` read WPS235, which counts the names of one `from` import, so its maximum of 1 for names says nothing about a module: plan talk, question 4). Decision 3 of the task's log.
- **wemake's exception for an `__init__.py` stays.** wemake counts no imports in an `__init__.py` that only re-exports (`_is_reexport_module`, read in the `.venv`'s wemake on 2026-12-08), so the bound of 20 imports, as the 12 before it, holds every module of `src/lem` but such a file. Criterion 3 keeps every other part of the rule as it is, and criterion 2's 21 imports mean a module that is not one. The plan talk's reviewer showed it: the same 21 imports failed as `ordinary.py` and passed as `__init__.py` (question 3).
- **No line bound of our own.** Neither tool the ask names has a rule on a module's lines (ruff has no PLC0302; wemake has none), so a line bound would be a test of Lem's own, a new rule of the gates, which criterion 3 ("only the limits on functions and classes a module and on imports a module change: every other rule of the gates stays as it is") and criteria 1 and 2, which name the bound as 15 members and 20 imports, leave out. The owner's "long large files" end is held by the count, not by lines: about 240 lines at today's median a member, and 355 lines in the largest merge measured (the decision above). A module past that, made of long classes, is what this plan does not verify (below).
- **Criteria 1, 3, 4 and 5 took the words the ladder picked.** The personas flagged them in their first read; the dialectic settled 1 and 4 (decisions 4 and 5 of the task's log), and the experts of two families settled 3 and 5 after the dialectic confirmed a break in the personas' rewrite (decisions 6 and 7): the gates pass a `noqa` line, and "nothing moves only to fit the new limits" contradicted criterion 2.
- **No sweep.** The owner refused a clean-up role on 2026-12-08 ("That role feels like patching real problem"); the ask says files join again when a change touches them.

## What it will not verify

- That the number of files falls: no file merges in this task, so the count stays 1,725 until later changes join modules.
- That the branch adds no `noqa` line, by a test: the gates pass a line with `# noqa: E501` (a probe of 2026-12-08), so the review reads the diff for one, and a new suppression is a must-fix there.
- That a module stays under a number of lines: the gates count members and imports, and a class counts once, so 15 members can pass at more lines than the 240 of today's median (355 lines at 13 members in the merge the plan talk measured). The owner's "long large files" end rests on the count and on the rules that keep each member short.
- That 15 and 20 are the best numbers: they rest on one measurement of today's code and one guess (the imports), named above.
