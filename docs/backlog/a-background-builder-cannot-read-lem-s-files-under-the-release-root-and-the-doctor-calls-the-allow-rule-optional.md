---
worth: later
where: src/lem/cli/doctor/reads.py
added: 2026-12-18
---
# A background builder cannot read Lem's files under the release root, and the doctor calls the allow rule optional

In the task retro-waits-for-owner-reply on 2026-12-18, Claude Code refused the Read tool of two
background builders on files under the root that `lem version` prints
(`/opt/homebrew/opt/lem/libexec/lib/python3.14/site-packages/lem/data`). The fast-track builder, a
Claude worker of `lem seat run`, could not read `skills/lem/prompts/small.md` there, nor the
project's `.lem/lessons.md`: it followed the worktree's copy and skipped the lessons. The polish
pass, a lem-builder that the task's session started with the Agent tool, could not read
`skills/lem/prompts/landing.md` and `landing-polish.md` there: "Permission for this tool use was
denied ... this session has no approval surface ... Path is outside allowed working directories".
It read the worktree's copies, which exist only because the repository is Lem itself; in any other
repository a builder has no copy of the files its brief names.

`lem doctor` on that Mac shows the row "reads of Lem's files" as `found: false` with `need:
optional`, and its `without_it` says "Claude Code asks permission to read a Lem file outside the
working directories". A background builder has nobody to ask: the read is refused, and the builder
goes on without the prompt its brief names, or with another copy of it.
