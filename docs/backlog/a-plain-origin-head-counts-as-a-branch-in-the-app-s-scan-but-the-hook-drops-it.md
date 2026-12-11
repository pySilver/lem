---
worth: later
where: src/lem/hooks/git_files.py:Refs.add
added: 2026-12-11
---
# A plain origin/HEAD counts as a branch in the app's scan, but the hook drops it

With no symbolic origin/HEAD, a plain refs/remotes/origin/HEAD at main's commit that holds the team's file, and the checkout on main, lem.settings.base.team_text refuses with settings-base (git_cli_refs.tips keeps origin/HEAD as a branch), while lem.hooks.team_file.team_text gives the working file (Refs.add drops the tip), so the fence holds test runs by a file the app refuses; probed 2026-12-11, the same code on the base.

Seen outside the change by review round 1 of task hook-and-app-agree-on-a-lost-settings-file (2026-12-11); the base commit has it.
