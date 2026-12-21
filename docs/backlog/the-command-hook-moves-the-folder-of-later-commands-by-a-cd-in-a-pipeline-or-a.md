---
worth: later
where: src/lem/hooks/reach_bash.py:Folders
added: 2026-12-21
---
# The command hook moves the folder of later commands by a cd in a pipeline or a background list

Lem's command hook reads where each command of a Bash line runs with `reach_bash.commands`. A `cd`
inside a group `( … )`, an unquoted `$( … )` or a backtick span moves only the commands of its own
child shell. But Bash also runs each command of a pipeline in a child shell, and a whole and-or
list that a `&` sends to the background. The hook reads both as commands of the line's own shell,
so a `cd` there moves the folder of every command after it.

A probe of `reach_bash.commands` from the folder `/sample`, on the branch
`fix/keep-the-subshell-folder-local` on 2026-12-21, gave:

- `cd docs | pwd; pwd` reads both `pwd` in `/sample/docs`. Bash runs the last `pwd` in `/sample`.
- `cd docs & pwd` reads `pwd` in `/sample/docs`. Bash runs it in `/sample`.

So a builder in the main checkout `/main`, whose worktree is `/wt`, can write
`cd /wt & git commit -m x`. The hook reads the commit in the builder's own worktree and lets it
through, while Bash runs it in the main checkout. A `&` sends the whole and-or list before it to
the background, so the rule needs to know where that list starts: `cd /wt && make & pwd` runs
both `cd` and `make` in one child shell.
