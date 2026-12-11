---
worth: no
where: src/lem/cli/doctor/project_rows.py
added: 2026-12-11
---
# The doctor's project rows keep their own path of the team's file

`src/lem/cli/doctor/project_rows.py` defines its own `TEAM = Path(".lem") / "settings.toml"`
beside `TEAM` of `src/lem/settings/places.py`, and names it in the fix of the doctor's fence row
("The owner adds `tests` under [checks] in .lem/settings.toml"). Both give the same path today; a
move of the team's file in `places.py` would leave the row naming the old one.
`src/lem/cli/doctor/personas.py` had the same copy, which task
team-settings-read-from-the-base-or-refused removed.

Seen by the builders of task team-settings-read-from-the-base-or-refused, and filed by its polish
pass (2026-12-11).

Decided against: only a reader of the code meets it, and the path has not moved.
