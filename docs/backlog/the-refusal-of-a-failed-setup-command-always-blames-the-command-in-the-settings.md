---
worth: later
where: src/lem/app/tasks/setup.py:set_up
added: 2026-12-10
---
# The refusal of a failed setup command always blames the command in the settings

`lem task worktree` runs `checks.setup` in the new worktree. On 2026-12-10 its command `npm ci`
aborted with exit -6 because the machine's `node` (26.9.0) could not load a library; the command
in `.lem/settings.toml` was right, and `brew upgrade node` repaired it. The refusal `setup` of
`set_up` still said "correct the command in .lem/settings.toml, then run it there by hand", as
it says for every failure of a setup command, so it sent the owner to a setting that had no
fault.
