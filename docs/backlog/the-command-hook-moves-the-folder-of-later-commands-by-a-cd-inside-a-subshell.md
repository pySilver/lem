---
worth: later
where: src/lem/hooks/reach_bash.py:commands
added: 2026-12-21
---
# The command hook moves the folder of later commands by a cd inside a subshell

Lem's command hook reads where each command of a Bash line runs with `reach_bash.commands`. Its
line scanner reads `$(...)`, an unquoted backtick span and a `( … )` group as plain cuts of the
line, so a `cd` inside one of them moves the folder of every command after it. Bash runs each of
those in a subshell, and the folder outside does not move.

The fix builder of review 1 of the task read-escaped-code-marks found it on 2026-12-21, and a probe
of `reach_bash.commands` from the folder `/start`, on the branch `fix/read-escaped-code-marks` at
aef467448, gave:

- `cd /main && echo $(cd /wt) $(git commit -m x)` reads `git commit -m x` at `/wt`.
- ``cd /main && echo `cd /wt` `git commit -m x` `` reads it at `/wt`.
- `cd /main && (cd /wt); git commit -m x` reads it at `/wt`.
- `cd /main && git commit -m x` reads it at `/main`, as Bash runs it.

Bash runs the commit of each of the first three lines in `/main`. So a builder whose worktree is
`/wt` can commit in the main checkout `/main`, and the hook reads that commit as one in the
builder's own worktree and lets it through. `src/lem/hooks/test_runs.py`, which puts
`lem fence -- ` before each test run of a line, reads the same scanner through
`shell_parts.parts`.
