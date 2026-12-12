---
worth: later
where: skills/lem-panel/SKILL.md
added: 2026-12-12
---
# The Codex seat's command line shows its paths unquoted

codex exec -C REPO -o PANEL_DIR/... with a checkout under a folder with a space splits the paths when the placeholders are written as shown.

Seen outside the change by review round 1 of task shorter-skill-texts-from-the-blind-test (2026-12-12); the base commit has it.
