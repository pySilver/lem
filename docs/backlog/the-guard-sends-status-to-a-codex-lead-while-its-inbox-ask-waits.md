---
worth: no
where: src/lem/app/sessions/guard_due.py:due
added: 2026-12-11
---
# The guard sends status to a Codex lead while its Inbox ask waits

In the trial of 2026-12-11 on the Mac mini, with every seat of pySilver/lem-scratch on Codex, the
board server's guard of a stopped session sent `lem: SLUG status` into a Codex lead's session
while an Inbox ask of that lead waited for the owner (the build report of the task
codex-can-drive-a-task). A Codex rollout gives the guard no readable signs
(`adapters/codex_rollout.py`, `signs`, always `read=False`), so the guard's unread clock runs while
the lead waits on the owner, and each status wake is a turn of the lead with nothing to do. The
cause is read in the code, not run.

Decided against: it costs a few short turns of a waiting lead, as the hold of
`a-hold-that-a-maintaining-session-relays-reads-as-a-stopped-session-to-the-guard.md` does
