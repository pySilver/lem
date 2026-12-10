---
worth: no
where: src/lem/settings/shared.py
added: 2026-12-08
---
# lem settings show lists the keys of the ask and auto_pick tables, which have no effect

`lem --repo . settings show` prints `ask.style`, `ask.size`, `ask.review`, `ask.browser`,
`ask.status`, `auto_pick.on`, `auto_pick.minutes` and `auto_pick.while_active` in its `settings`,
each from "Lem's default" in `from`, on a repository whose files hold neither table (read on
2026-12-08 in the worktree of one-contract-autonomous-from-the-start). Lem loads the two tables and
reads none of their keys: `docs/settings.md` says they have no effect, and `lem doctor` names a
table a file holds as a note. A developer who reads the settings that Lem shows sees eight keys
that change nothing.

Decided against: the docs and `lem doctor` say the keys have no effect, and the tables stay loaded only until a later release drops them
