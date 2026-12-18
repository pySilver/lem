---
worth: later
where: src/lem/app/update/installs.py:codex_part
added: 2026-12-18
---
# the refusal's fix names the plugin list when the marketplace list is the one that failed

The owner whose `codex plugin marketplace list --json` fails while the plugin list answers reads a why that names the marketplace command and a fix that says to run `codex plugin list --json -m lem`, which works; the why beside it still names the failed command.

Seen outside the change by review round 2 of task board-update-waits-for-codex (2026-12-18); the base commit has it.
