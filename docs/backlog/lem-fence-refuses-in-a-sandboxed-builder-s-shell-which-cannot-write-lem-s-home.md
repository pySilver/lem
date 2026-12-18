---
worth: later
where: src/lem/board/workspaces.py:changed
added: 2026-12-18
---
# lem fence refuses in a sandboxed builder's shell, which cannot write Lem's home

In the landing of codex-shapes-here-and-brainstorms on 2026-12-18, the polish pass, a lem-builder
that the task's session started with Claude Code's Agent tool, ran its tests as rule 4 of its rules
says: `lem fence -- .venv/bin/python -I -B tests --level unit tests/unit/sessions/test_here_open.py
...`. Lem refused with `workspaces-write`: "the list of workspaces
~/.config/lem/workspaces.json could not be written: [Errno 1] Operation not permitted:
'~/.config/lem/workspaces.lock'" (the home folder written `~` here). `lem --repo WORKTREE fence -- true` and `lem --repo
WORKTREE settings show` gave the same refusal; `lem --repo WORKTREE land alike` ran.

The builder's shell runs in Claude Code's sandbox, which writes only the worktree, the task
directory and the git folder. Each `lem` command in a workspace puts its checkout on the list of
workspaces (`workspaces.changed`, with `add=True`), and it takes the list's lock before it reads
the list, also when the checkout is on it already and nothing changes. The lock is a file in Lem's
home, so the command fails before it runs. The same task's builders and tester, on `lem seat run`
(a Claude worker), met the refusal earlier (`reports/tests-first.md` in the task directory). Every
agent of the task ran its tests directly, outside the load slots that `lem fence` keeps, though
`AGENTS.md` and the builder's rules ask for `lem fence`.
