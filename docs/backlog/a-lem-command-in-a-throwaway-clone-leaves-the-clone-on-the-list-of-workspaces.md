---
worth: no
where: src/lem/cli/listing.py:noted
added: 2026-11-30
---
# A lem command in a throwaway clone leaves the clone on the list of workspaces

Every `lem` command puts the main checkout of the repository it runs in on `workspaces.json` in
Lem's home (`src/lem/cli/listing.py`, `listed_then` and `noted`), with `LEM_SERVE=off` too. A
probe such as `LEM_SERVE=off lem --repo CLONE settings show` in a throwaway clone of a repository
with `.lem/settings.toml` leaves the clone on the list after the clone is removed. On 2026-11-30
two such entries stood in the owner's `~/.config/lem/workspaces.json` and `push.json`:
`.lem/state/tasks/merge-agent-merges-careful-change/probe-settings` and
`.lem/state/tasks/settings-careful-agent-and-built-file/settings-probe`. A probe that sets
`XDG_CONFIG_HOME` to a throwaway folder leaves the owner's list as it was.

Decided against: the board shows no dead entry, since `found` in `src/lem/board/workspaces.py`
takes only a path whose `.lem` folder exists, and a probe can take a throwaway Lem home.
