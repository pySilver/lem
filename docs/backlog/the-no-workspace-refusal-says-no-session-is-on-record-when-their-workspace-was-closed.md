---
worth: later
where: src/lem/app/sessions/placing.py:workspace_for
added: 2026-12-06
---
# The no-workspace refusal says no session is on record when their workspace was closed

Lem opened sessions of task `fix-login` in the agterm workspace `lem`, so the task's session log and the repository's newest session both name `lem`. The owner then closes the workspace `lem` in agterm. Later, from the Inbox, where no agterm session is the caller, he says "go alone" for `fix-login`, which waits at its plan with no live session. Lem opens a session, and `workspace_for` finds `lem` by `workspace_of` and by `repository_newest`, but `lem` is not among the workspaces agterm lists, so it refuses `no-workspace` with the why "no workspace of agterm is known for fix-login: no session of it or of this repository is on record, and this runs in no session of agterm". That why goes into `Roused.stranded`, and the owner's line (`src/lem/app/tasks/alone.py:STRANDED`) reads "Lem could not wake or open a session of fix-login (no workspace of agterm is known for fix-login: no session of it or of this repository is on record, and this runs in no session of agterm): the owner's same word again wakes or opens one." Sessions of the task are on record: what is gone is their workspace. So the line gives him a false reason, and his same word again fails the same way until a workspace of the repository is open in agterm, which the line does not say.

Seen outside the change by the fix builder of review round 3 of task later-go-alone-runs-to-a-pull-request (2026-12-06); the base commit has the refusal's words, and this task's change puts them in the owner's line. Jev scored it over the bar at 0.91 at `lem land propose`.
