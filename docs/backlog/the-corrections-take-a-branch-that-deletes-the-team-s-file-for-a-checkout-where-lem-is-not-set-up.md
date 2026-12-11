---
worth: no
where: src/lem/hooks/corrections.py
added: 2026-12-11
---
# The corrections take a branch that deletes the team's file for a checkout where Lem is not set up

A checkout is on a branch that deletes `.lem/settings.toml`, while `main` holds the committed
file. The corrections hook (`src/lem/hooks/corrections.py`, its check
`(Path(worktree) / TEAM).is_file()` where it finds a prompt's state folder) and
`src/lem/addons/corrections/switch.py` (its check `(worktree / TEAM).is_file()` of whether a
folder is Lem's) take the working file's absence for a checkout where Lem is not set up, so the
owner's corrections typed in that checkout are not collected. The Jev row of `lem doctor`
(`collects` in `src/lem/cli/doctor/jev_row.py`) asks the reader of the team's file
(`settings.load.onboarded`) and says that they are.

Seen by the builders of task team-settings-read-from-the-base-or-refused, and filed by its polish
pass (2026-12-11).

Decided against: a checkout on a branch that deletes the team's file is rare, and it loses only
the corrections typed there.
