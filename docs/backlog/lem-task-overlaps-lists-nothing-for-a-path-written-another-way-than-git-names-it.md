---
worth: later
where: src/lem/model/task/overlap.py:common
added: 2026-12-11
---
# lem task overlaps lists nothing for a path written another way than git names it

From `/tmp`, `lem --repo WORKTREE task overlaps owner-word-and-builder-reach-held-in-code
skills/lem/SKILL.md` lists two open tasks that change `skills/lem/SKILL.md`
(codex-can-drive-a-task and tests-only-for-a-break-worth-catching, with their lines). The same
call with `./skills/lem/SKILL.md`, or with the file's absolute path in the worktree, prints
`{"ok":true,"result":[]}`: no task, and no refusal. A PATH that is not a path of the repository
as git names it meets nothing, so an agent that writes the path another way reads that no other
open task changes the file, and does not shape its change to keep clear of the other.

Seen by the polish pass of task owner-word-and-builder-reach-held-in-code (2026-12-11), from a
builder's report.
