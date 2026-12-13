---
worth: later
where: hooks/mod/reload.ts:hostOf
added: 2026-12-13
---
# The hooks module writes its reload record into Lem's home with no marker, so the home reads as Lem 0.3's

On a machine whose Lem home holds only settings.toml or does not exist, the module's first try writes reloads/SESSION.json with no lem-state.json; folders.form then reads the home as old, and every later write of Lem refuses with old-state and a message about Lem 0.3.

Seen in the change by review round 2 of task live-sessions-take-a-new-release-without-a-stop (2026-12-13), as a should over the bar.
