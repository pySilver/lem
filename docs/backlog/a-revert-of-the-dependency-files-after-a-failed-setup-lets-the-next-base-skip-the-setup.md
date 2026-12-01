---
worth: later
where: src/lem/app/landing/base_setup.py:settled
added: 2026-12-01
---
# A revert of the dependency files after a failed setup lets the next base skip the setup

After a setup of `lem land base` that ran and failed, or was cut, the landing keeps
`landing.setup_due`. When origin's base then reverts the dependency files before the next
`lem land base`, `base_setup.settled` finds no dependency file in the diff from `setup_due` to
the new base, clears `setup_due` and records the move with no setup. The worktree keeps the
environment the failed setup left, which is neither the old one nor the new one, against
criterion 3 of the task rebase-with-new-lock-runs-setup.

The fix review 2 of that task named: after a setup that ran and failed or was cut, the next
`base` runs the setup whatever the diff says.

Review round 2 of pull request 123 found it as a must-fix and confirmed it with a throwaway test
(2026-11-30). The stage reviews nothing after the second round, so the request went on not green,
and the owner merged it with this case open. Three cheap nits of the same review are in the pull
request's "Left open": an unreachable first branch of `base_setup.forked`, the name
`setup_due.unmarked`, which `base_kept.unmarked` already has for another act, and the fix line of
the refusal `setup`, which reads as a statement.
