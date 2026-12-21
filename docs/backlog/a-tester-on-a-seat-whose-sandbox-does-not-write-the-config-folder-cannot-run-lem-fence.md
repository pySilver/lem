---
worth: later
where: src/lem/board/workspaces.py:changed
added: 2026-12-20
---
# A tester on a seat whose sandbox does not write the config folder cannot run lem fence

The tester of the task preserve-quotes-in-handoff (2026-12-20) ran on a seat whose sandbox does
not write `~/.config/lem`. There `lem settings show` and `lem fence` refused with
`workspaces-write`, since each writes `~/.config/lem/workspaces.lock` before its work. The tester
read the settings from the worktree's file and ran the unit file with no fence, so its test run
took no place of the machine's count of the agents' test runs. The polish seat of the same task,
with the same sandbox, ran `lem --repo WORKTREE settings show` with `"ok":true`, so the write is
not needed for each command. Each tester or builder on such a seat pays a refused call, and its
tests run past the count that keeps the machine's load down.
