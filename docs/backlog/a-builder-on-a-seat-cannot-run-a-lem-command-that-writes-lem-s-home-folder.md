---
worth: later
where: src/lem/board/workspaces.py:changed
added: 2026-12-21
---
# A builder on a seat cannot run a lem command that writes Lem's home folder

In task keep-the-experts-answers on 2026-12-21, the builder, the tester and the polish pass ran as
workers on seats of the settings (`lem seat run`). In that worker's sandbox,
`LEM_SERVE=off lem --repo WORKTREE settings show` exits 1 with the refusal `workspaces-write`:
"the list of workspaces ~/.config/lem/workspaces.json could not be written: [Errno 1] Operation not
permitted: '~/.config/lem/workspaces.lock'". `lem fence -- COMMAND` is refused the same way.

Rule 4 of the builder's standing rules says to run each test as `lem fence -- COMMAND`, and to find
a `checks.serial` test with `lem --repo WORKTREE settings show`. So a builder on a seat cannot
follow its own rules. The task's session found the cause by hand and wrote into each brief a
`XDG_CONFIG_HOME` in the task directory, with `LEM_SERVE=off`, and runs with no fence. The refusal
comes from `changed`, which writes the list of workspaces under its lock for a folder the list
does not hold yet.

A near item, `docs/backlog/a-builder-on-a-seat-cannot-take-a-picture-of-the-product.md`, is the
same worker's sandbox refusing a local port, a different failure.
