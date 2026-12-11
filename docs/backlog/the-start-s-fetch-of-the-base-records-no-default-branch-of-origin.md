---
worth: no
where: skills/lem/stages/start.md
added: 2026-12-11
---
# The start's fetch of the base records no default branch of origin

Step 2 of `skills/lem/stages/start.md` gives the task its base "as origin has it after
`git fetch origin BASE`". A fetch that names a branch records no `refs/remotes/origin/HEAD` (git
2.55.0, 2026-12-11). In a repository made with `git init`, `git remote add origin` and a push,
the start's fetch so leaves git with no record of origin's default branch; once a branch other
than the checked-out one holds `.lem/settings.toml`, every `lem` command refuses with
`settings-base` until the owner runs `git remote set-head origin --auto`. A plain
`git fetch origin` would record it.

Seen by the builders of task team-settings-read-from-the-base-or-refused, and filed by its polish
pass (2026-12-11).

Decided against: the onboarding's plain fetch records origin's default before any task starts,
and the refusal names the command that repairs it.
