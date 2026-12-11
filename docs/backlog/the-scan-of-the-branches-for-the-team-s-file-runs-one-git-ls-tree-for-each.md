---
worth: later
where: src/lem/adapters/git_cli_refs.py:holders
added: 2026-12-11
---
# The scan of the branches for the team's file runs one git ls-tree for each branch

In a repository where Lem is not set up, every read of the team's file runs git ls-tree once per local and origin branch: with 300 branches of origin base.team_text took 4.48 s against 0.02 s on the base (load 20, 2026-12-11), and lem doctor reads it in up to five rows

Seen in the change by review round 2 of task team-settings-read-from-the-base-or-refused (2026-12-11), as a should over the bar.
