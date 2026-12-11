---
worth: later
where: src/lem/board/pages/kept.py:Kept.settings
added: 2026-12-11
---
# A board page of a workspace whose settings Lem refuses is a bare 500

A repository is made with `git init`, `git remote add origin` and a push. Its `main` holds a
committed `.lem/settings.toml`, and the main checkout is on `fix/x`. Git has no record of origin's
default branch, so `lem settings show` refuses with `settings-base` and the fix
`git remote set-head origin --auto`. The board's page of that workspace answers with Starlette's
plain "Internal Server Error", status 500: `Kept.settings` in `src/lem/board/pages/kept.py` calls
`for_views` of `src/lem/settings/board.py`, which raises that `Refusal`, and `handlers` of
`src/lem/board/shield.py` gives a page only to a `Fault`. The owner sees a bare 500 that names
neither the refusal nor its fix. A bad value in `.lem/settings.local.toml`, which the settings
refuse too, gives the same 500.

Seen by the builders of task team-settings-read-from-the-base-or-refused (the browser level failed
so before its fixture recorded origin's default), and filed by its polish pass (2026-12-11).
