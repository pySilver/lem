# Keep the folder of a child shell local

careful: yes, because "A builder or a lead works outside its brief" and "Lem changes a developer's repository without his word": the task changes the folder in which the command hook reads each git command of a line, and a wrong folder lets a builder commit in the main checkout while the hook reads the commit in its own worktree.

## Acceptance criteria

Size: full, because the change touches the reader of the hook that guards where a builder's git commands run.

1. A `cd` inside a group moves only the commands inside that group: from `/sample`, in `cd docs && (cd plans && pwd) && pwd` the hook reads the first `pwd` in `/sample/docs/plans` and the second `pwd` in `/sample/docs`, the folder where Bash runs it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

2. A `cd` inside an unquoted command substitution or a backtick span moves only the commands inside it: from `/sample`, in `cd docs && echo $(cd plans && pwd) && pwd` and in ``cd docs && echo `cd plans && pwd` && pwd`` the hook reads the inner `pwd` in `/sample/docs/plans` and the last `pwd` in `/sample/docs`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

3. A child shell starts in the folder that the outer shell is in at that point, and a `cd` inside it does not change the folder of later commands: from `/sample`, in `cd docs && (cd plans) && (pwd)` the hook reads `pwd` in `/sample/docs`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

4. A `cd` at the top level of the line, and one inside a double-quoted substitution, still give the same folders as before: from `/sample`, `cd docs && pwd` reads `pwd` in `/sample/docs`, and `cd docs && echo "$(cd plans && pwd)" && pwd` reads the inner `pwd` in `/sample/docs/plans` and the last `pwd` in `/sample/docs`.
   - no test: compared the folders `reach_bash.commands` gives the `pwd` of a top-level `cd` and of a `cd` in a double-quoted substitution, uncovered after merge

5. Every part of Lem that splits a line into commands still gets the same commands in the same order (`cd docs`, `cd plans`, `pwd`, `pwd` for `cd docs && (cd plans && pwd) && pwd`), and an escaped backtick or dollar sign inside double quotes stays plain text.
   - no test: caught by test_lem_fence_runs_a_codex_workers_command_in_its_profile in `tests/contract/test_worker_profile.py`, run with `.venv/bin/python -I -B tests --level contract tests/contract/test_worker_profile.py`

6. When the guard cannot tell which `(` a `)` closes, as in `(case x in a) cd plans;; esac); pwd`, it gives the `pwd` no folder and refuses a git change there with the existing fix, `git -C WORKTREE ...` (WORKTREE is the task's own worktree); a `case` in a line with no `( … )`, `$( … )` or backticks reads as before (`case x in a) pwd;; esac; cd docs; pwd` gives `/sample` and then `/sample/docs`).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/hooks/test_reach.py` in `tests/unit/hooks/test_reach.py`

7. The backlog no longer holds `docs/backlog/the-command-hook-moves-the-folder-of-later-commands-by-a-cd-inside-a-subshell.md`, which this change fixes.
   - no test: loud: `git ls-files docs/backlog` does not list the file

## How it works

```mermaid
flowchart TD
  A["The hook reads a line, from the folder of the call"] --> B{"Does the line open a child shell?"}
  B -->|"no"| C["Each cd moves the commands after it, as before"]
  B -->|"yes"| D{"Do the ends of its child shells pair up?"}
  D -->|"yes"| E["A cd moves only the commands of its own shell; a child shell starts and ends in its parent's folder"]
  D -->|"no"| F["Each command after the first cd that follows the line's first child-shell mark has no folder; a git change there is refused with git -C WORKTREE"]
  A --> G{"Does a $( or a backtick end the cd's own words?"}
  G -->|"yes"| H["The substitution runs in the folder before the cd; after it ends, the cd's shell has no folder"]
```

The approved record's chart (`lem criteria approved`) says "after the line's first cd" in its node F. The plan reads it narrower, after question 3 of the plan talk: a `cd` before the line's first `(`, `$(` or backtick sits outside every mark that may not pair, and criterion 6's own case reads the same under both.

## Rules and their places

**A `cd` moves the folder of its own shell only: a group `( … )`, an unquoted `$( … )` and a backtick span each start in the folder of the shell around them, and give that folder back at their end.**

The search: `MOVES`, `cd`, `pushd`, `place =` and `folder(` in `src/lem/hooks/` and `src/lem/adapters/`, and the callers of `shell_parts.read`, `shell_parts.parts` and `shell_parts.tokens` (one layer up).

- `src/lem/hooks/shell_parts.py`, `read` and its token loop: the one scanner of the hook's line, which sees each cut (`(`, `)`, `$(`, a backtick). Task 1 gives each command the child shell it runs in, from the same loop. Its result for `read` and `parts` (the commands, their words, their order) does not change.
- `src/lem/hooks/reach_bash.py`, `commands`: the folder of each command. Task 1 keeps one folder for each child shell open at that point, in place of one folder for the line.
- `src/lem/adapters/part_folders.py`, `Shell`: the folder of each test run for the fence's question. It already keeps a folder for each child shell (`OPENS`, `CLOSES`), and refuses a `cd` in a line with a `case` or another compound command. No change; the hooks layer cannot import an adapter, so task 1 follows the same pairing rule (a `)` closes `(` or `$(`, a backtick closes a backtick) in `shell_parts`.
- `src/lem/hooks/reach_git.py`, the refusal of a change in an unknown place: it names `git -C WORKTREE` as the fix. No change; criterion 6 reaches it through a command whose place is None.
- `src/lem/hooks/test_runs.py`, `offered`, `text_parts`, `test_start` and `fenced`, and `src/lem/adapters/part_folders.py`, `placed`: readers of `shell_parts.parts` and `shell_parts.tokens`. No change; `fenced` puts the fence's prefix at a word's position, so `parts` gives each word with the same position as before, not only the same text and order (criterion 5).

**A folder the reader cannot tell is None, which `reach_git.placed` refuses with `git -C WORKTREE`: in the shell of a `cd` or `pushd` that a `$(` or a backtick ends, from the end of that substitution on (its folder is a command's output; the substitution itself runs in the folder before the `cd`), and, in a line whose child-shell marks do not pair, after the first `cd` or `pushd` at or past the line's first `(`, `$(` or backtick.**

The search: `HOME`, `after(`, `or HOME`, `None` and `MOVES` in `src/lem/hooks/reach_bash.py`; `folder(` in `src/lem/hooks/reach_place.py`; `moved(` and `placed(` in `src/lem/hooks/reach_git.py`.

- `src/lem/hooks/reach_bash.py`, `commands`: today a `cd` part that a `$(` ends has no word after `cd`, and `after(words, words[0]) or HOME` moves it to the home folder. Task 1 starts that substitution in the folder before the `cd`, and gives the `cd`'s shell None when the substitution ends.
- `src/lem/hooks/reach_place.py`, `folder`: a relative `cd` from None stays None, an absolute one gives a folder. No change; in a line whose marks do not pair the reader cannot tell which shell a later absolute `cd` moves, so task 1 keeps None there to the line's end.
- `src/lem/hooks/reach_git.py`, `moved`: `git -C /ABSOLUTE` from None gives that folder (`reach_place.folder`, an absolute name from an unknown base), so the refusal's fix works after any None. No change.
- `src/lem/hooks/reach_git.py`, `placed`: refuses a change whose place is None. No change.

## Tasks

1. **The folder of each child shell** (criteria 1 to 7; tests first: the rows of criteria 1, 2, 3 and 6 are calls of `reach_bash.commands` on inert `pwd` lines, which a red row shows before the code). In `src/lem/hooks/shell_parts.py`, the token loop of `read` records for each command the child shell it runs in, by the pairing of `part_folders.CLOSES`, with no second pass and no new grammar (two sibling groups, as in `(cd plans) && (pwd)`, are two shells, not one), whether a `$(` or a backtick ends the command, and whether the line's child shells pair up (each `)` closes an open `(` or `$(`, and none stays open at the line's end, in a line that opens one). `read` and `parts` give the same commands, words, word positions and order as before. In `src/lem/hooks/reach_bash.py`, `commands` keeps a folder for each open child shell: a new child shell starts with the folder of its parent, a `cd` moves only its own shell's folder, and the code of a double-quoted word is read from its command's folder, as before. A `cd` or `pushd` that a `$(` or a backtick ends takes its folder from that command's output: the commands of that substitution run in the folder before the `cd`, as Bash runs them (criterion 3), and the `cd`'s own shell gets the place None when the substitution ends (`cd docs && cd $(pwd) && pwd` reads the inner `pwd` in `/sample/docs` and the last `pwd` with no folder; `cd $(git rev-parse --show-toplevel) && git commit` has no folder for the commit). Today the `cd` part reads the home folder before its substitution: `cd $(git rev-parse --show-toplevel) && git commit` reads the commit in the home folder, where a git change counts as outside every checkout and goes through, and `cd $(cd /sample/docs && pwd) && pwd` reads `/sample/docs` only because the inner `cd` moves the one folder of the line. In a line whose child shells do not pair up, the folders are those of one shell for the whole line, as on the base, up to the first `cd` or `pushd` at or past the line's first `(`, `$(` or backtick, and each command after that `cd` gets the place None (`cd docs && pwd && (case x in x) pwd;; esac)` reads both `pwd` in `/sample/docs`, as Bash runs them). The module docstrings say the rule. The task removes `docs/backlog/the-command-hook-moves-the-folder-of-later-commands-by-a-cd-inside-a-subshell.md`, and files one `worth: later` item for the members of the class this task leaves (below). Files: `src/lem/hooks/shell_parts.py`, `src/lem/hooks/reach_bash.py`, `docs/backlog/`. The cases: the rows of the tester in `tests/unit/hooks/test_reach.py`, and the probe `probe_scope.py` in the task directory, whose lines read as the criteria say at the tip.

## Plan talk

Who argued it: the reviewer, codex, model GPT 6.3 Astra, effort high, as its pane's status line showed (seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`; another family than the defender's); the defender, claude, model Opus 5.5, effort high, as its pane's status line showed. Six turns, within the bound of 22. The say-back held, so the list has no question 1.

The list:

2. A `cd` whose argument is a substitution (`cd $(cd /sample/docs && pwd) && pwd`): the plan's restore of the parent's folder put the home folder, a definite wrong folder, after it. Repaired in 3a55445a4 at the cause: the reader took a `cd` part that a `$(` ends as a bare `cd` (`after(words, words[0]) or HOME`); such a `cd` gives its shell None. The reviewer then held it at the cause a second time: the repair starts the substitution from None too, while Bash runs it in the folder before the `cd` (criterion 3), and the repair's sentence "today both read the home folder" is wrong for the first example (the base reads `/sample/docs`). A design choice: the plan's position (3a55445a4: None from the `cd` on, its substitution too; never a wrong folder, and simpler) against the reviewer's (the substitution starts in the folder before the `cd`, and the outer shell is None after it ends; criterion 3 and Bash's order). `stages/plan.md`, step 5, decided it at the gate (level 0, checkable): criterion 3 and Bash (`bash -c 'cd /tmp && cd $(pwd >&2; echo /)'` prints `/tmp`) pick the reviewer's position, which task 1 and the Decisions now hold.
3. In a line whose marks do not pair, every folder after the line's first `cd` was None, also a folder before any disputed mark (`cd docs && pwd && (case x in x) pwd;; esac)`). Repaired in 3a55445a4 by a change of decision 2: the one-shell folders of the base hold up to the first `cd` or `pushd` at or past the line's first `(`, `$(` or backtick. The reviewer held it once more (`cd docs && (pwd) && cd plans && pwd && (case …)` loses a known folder); refuted with the counter-case `(case x in a) pwd;; esac; cd /tmp); git commit -m x`, whose misread `)` comes before the `cd` (the base reads `/private/tmp`, Bash the start folder). Settled, at the cause: settled by the two, not checked by the review.
4. Criterion 5 against the mixed line `echo "\$(pwd)" $(pwd)`. Refuted: criterion 5 keeps main's reading after read-escaped-code-marks (task.md, "Done when"), pinned by the rows `live-mark-beside-escaped` and `live-mark-beside-escaped-unsplit` of `tests/unit/hooks/test_reach.py`. Settled: settled by the two, not checked by the review.
5. "Rules and their places" missed the unknown-folder rule with its places, and the readers that need each word's position (`test_runs.fenced`, `part_folders.bounds_of`). Repaired in 3a55445a4 (a second rule and its places; task 1 says "word positions"). Its claim that the `git -C WORKTREE` fix needs the reader to recover a folder was refuted: `reach_git.moved` gives an absolute `-C` a folder from None (`reach_place.folder`). Settled: settled by the two, not checked by the review.
6. Decisions cited import-linter for the hooks' imports; `pyproject.toml` leaves `lem.hooks` out of its layers. Repaired in 3a55445a4: the cite is AGENTS.md and `test_the_hooks_reach_no_writer_of_lems_home`. Settled: settled by the two, not checked by the review.

Mechanisms a repair added: the None of a `cd` that a substitution ends (question 2), at the cause, in place of the home folder of `after(words, words[0]) or HOME` (existing code); the start of doubt at the first `cd` past the first mark (question 3), at the cause, a change of decision 2, which rests on the maintainer's note. No layer stayed.

Raised, not argued: none. Refused as unpriced: none.

What changed, by question and by task: task 1 records whether a `$(` or backtick ends each command and keeps word positions (2, 5); its rule for an unpaired line starts at the first `cd` past the first mark (3); "How it works" names both cases and says that the approved chart's node F reads wider (2, 3); "Rules and their places" holds a second rule (5); Decisions cite the hooks' test (6), and hold the new decision of question 2 and the narrower decision 2 (2, 3).

## Decisions

- The pairing comes from the token loop of `shell_parts.read`, which the hook already runs, and not from `part_folders`: a hook imports the standard library and `lem.hooks` only (AGENTS.md; `test_the_hooks_reach_no_writer_of_lems_home` in `tests/unit/addons/flow/test_corrections.py` holds it, and `pyproject.toml` leaves `lem.hooks` out of import-linter's layers), and the maintainer's note asks for a local fix and no second parser.
- A line whose child shells do not pair up gets no folder after its first `cd` or `pushd` at or past its first `(`, `$(` or backtick, and the existing refusal of `reach_git` names `git -C WORKTREE`. Before that `cd`, no folder moved inside a mark that may be misread, so the one-shell folder of the base is the folder Bash runs in. After it, the reader cannot tell which shell the `cd` moved, also for a later absolute `cd`. It rests on the maintainer's note ("Price the existing refusal with its explicit folder remedy for a genuinely ambiguous folder before adding a second parser"). Its price: a git change after such a `cd` in a line with a `case` inside a child shell is refused with that fix; a `case` with no child shell, and every line whose child shells pair up, read as before. A read of `case` patterns would be a second parser.
- A `cd` or `pushd` that a `$(` or a backtick ends gets None for its shell, in place of the home folder that `after(words, words[0]) or HOME` gives a `cd` part with no word today. Bash runs the substitution first and moves to its output, which the hook cannot tell. It rests on the ask ("a line whose folder the reader cannot tell" takes the existing refusal) and closes a hole on the base: `cd $(git rev-parse --show-toplevel) && git commit` reads the home folder, which `reach_place.kind_of` calls `OUTSIDE`, so the change goes through. The substitution's own commands come after the `cd` in the reader's order, but Bash runs them first, in the folder before the `cd`: they start there (criterion 3), and the `cd` gives its shell None at the substitution's end, not at the `cd` (the gate's pick for question 2 of the plan talk, checked with `bash -c 'cd /tmp && cd $(pwd >&2; echo /)'`, which prints `/tmp`).
- A `cd` in a pipeline (`cd docs | pwd`) or in a list sent to the background (`cd docs & pwd`) also runs in a child shell, and the hook moves the folder after it today too (`probe_scope.py` on the base). The ask names the group, the unquoted substitution and the backticks; a `&` sends a whole and-or list to a child shell, which needs a rule of its own. Task 1 files them as one `worth: later` item.

## What it will not verify

- A line whose child shells pair up by chance while a `)` of a `case` pattern closes a group that a `(` in a parameter expansion (`${x:-(}`) opened. Bash reads `${x:-(}` as text, and the scanner as a cut: such a line is rare, and the tests do not cover it.
- Bash's own run of the lines: the criteria name the folder Bash runs each `pwd` in, which `bash -c` shows by hand; the tests call the reader alone.

## Tests

The suite is at its budget (1,181 test functions, `tests/budget.py`). The rows of criteria 1, 2, 3 and 6 share one table test of `reach_bash.commands` with `pwd` lines, each a `pytest.param` with its id; when that table is a new test function, the tester removes one function that the rules of a test give no place, with its line under `## The bar`.

## The bar

- tests/unit/hooks/test_reach.py: 1 tests removed, `test_criterion_2_an_agent_lem_never_heard_of_is_refused_too` moved into `test_criterion_1_no_agent_the_session_starts_runs_his_word`: its agent `PROJECTS_OWN` joins that loop, which checks the same deny and reason for each command in the owner's name (its `lem land answer ... --round 3 merge` among them) from both folders; the new table `test_a_cd_moves_the_folder_of_its_own_shell_only` takes its place in the budget.
