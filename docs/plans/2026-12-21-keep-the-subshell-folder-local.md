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
   - no test: the tester fills this line after its break check, as rule 2 of its rules says

5. Every part of Lem that splits a line into commands still gets the same commands in the same order (`cd docs`, `cd plans`, `pwd`, `pwd` for `cd docs && (cd plans && pwd) && pwd`), and an escaped backtick or dollar sign inside double quotes stays plain text.
   - no test: the tester fills this line after its break check, as rule 2 of its rules says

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
  D -->|"no"| F["Each command after the line's first cd has no folder; a git change there is refused with git -C WORKTREE"]
```

## Rules and their places

**A `cd` moves the folder of its own shell only: a group `( … )`, an unquoted `$( … )` and a backtick span each start in the folder of the shell around them, and give that folder back at their end.**

The search: `MOVES`, `cd`, `pushd`, `place =` and `folder(` in `src/lem/hooks/` and `src/lem/adapters/`, and the callers of `shell_parts.read`, `shell_parts.parts` and `shell_parts.tokens` (one layer up).

- `src/lem/hooks/shell_parts.py`, `read` and its token loop: the one scanner of the hook's line, which sees each cut (`(`, `)`, `$(`, a backtick). Task 1 gives each command the child shell it runs in, from the same loop. Its result for `read` and `parts` (the commands, their words, their order) does not change.
- `src/lem/hooks/reach_bash.py`, `commands`: the folder of each command. Task 1 keeps one folder for each child shell open at that point, in place of one folder for the line.
- `src/lem/adapters/part_folders.py`, `Shell`: the folder of each test run for the fence's question. It already keeps a folder for each child shell (`OPENS`, `CLOSES`), and refuses a `cd` in a line with a `case` or another compound command. No change; the hooks layer cannot import an adapter, so task 1 follows the same pairing rule (a `)` closes `(` or `$(`, a backtick closes a backtick) in `shell_parts`.
- `src/lem/hooks/reach_git.py`, the refusal of a change in an unknown place: it names `git -C WORKTREE` as the fix. No change; criterion 6 reaches it through a command whose place is None.

## Tasks

1. **The folder of each child shell** (criteria 1 to 7; tests first: the rows of criteria 1, 2, 3 and 6 are calls of `reach_bash.commands` on inert `pwd` lines, which a red row shows before the code). In `src/lem/hooks/shell_parts.py`, the token loop of `read` records for each command the child shell it runs in, by the pairing of `part_folders.CLOSES`, with no second pass and no new grammar, and whether the line's child shells pair up (each `)` closes an open `(` or `$(`, and none stays open at the line's end, in a line that opens one). `read` and `parts` give the same commands, words and order as before. In `src/lem/hooks/reach_bash.py`, `commands` keeps a folder for each open child shell: a new child shell starts with the folder of its parent, a `cd` moves only its own shell's folder, and the code of a double-quoted word is read from its command's folder, as before. In a line whose child shells do not pair up, each command after the line's first `cd` or `pushd` gets the place None. The module docstrings say the rule. The task removes `docs/backlog/the-command-hook-moves-the-folder-of-later-commands-by-a-cd-inside-a-subshell.md`, and files one `worth: later` item for the members of the class this task leaves (below). Files: `src/lem/hooks/shell_parts.py`, `src/lem/hooks/reach_bash.py`, `docs/backlog/`. The cases: the rows of the tester in `tests/unit/hooks/test_reach.py`, and the probe `probe_scope.py` in the task directory, whose lines read as the criteria say at the tip.

## Decisions

- The pairing comes from the token loop of `shell_parts.read`, which the hook already runs, and not from `part_folders`: the hooks layer imports no adapter (import-linter), and the maintainer's note asks for a local fix and no second parser.
- A line whose child shells do not pair up gets no folder after its first `cd`, and the existing refusal of `reach_git` names `git -C WORKTREE`. It rests on the maintainer's note ("Price the existing refusal with its explicit folder remedy for a genuinely ambiguous folder before adding a second parser"). Its price: a git change after a `cd` in a line with a `case` inside a child shell is refused with that fix; a `case` with no child shell, and every line whose child shells pair up, read as before. A read of `case` patterns would be a second parser.
- A `cd` in a pipeline (`cd docs | pwd`) or in a list sent to the background (`cd docs & pwd`) also runs in a child shell, and the hook moves the folder after it today too (`probe_scope.py` on the base). The ask names the group, the unquoted substitution and the backticks; a `&` sends a whole and-or list to a child shell, which needs a rule of its own. Task 1 files them as one `worth: later` item.

## What it will not verify

- A line whose child shells pair up by chance while a `)` of a `case` pattern closes a group that a `(` in a parameter expansion (`${x:-(}`) opened. Bash reads `${x:-(}` as text, and the scanner as a cut: such a line is rare, and the tests do not cover it.
- Bash's own run of the lines: the criteria name the folder Bash runs each `pwd` in, which `bash -c` shows by hand; the tests call the reader alone.

## Tests

The suite is at its budget (1,181 test functions, `tests/budget.py`). The rows of criteria 1, 2, 3 and 6 share one table test of `reach_bash.commands` with `pwd` lines, each a `pytest.param` with its id; when that table is a new test function, the tester removes one function that the rules of a test give no place, with its line under `## The bar`.
