---
worth: no
where: src/lem/hooks/precompact.py:instructions
added: 2026-12-11
---
# A compaction during a here shape sums up the owner's whole session as the task's handoff

The owner works on a README fix in a session, then types `/lem new auto release on merge` there
and answers `here`. During the interview Claude Code compacts the session at its limit. The
`PreCompact` hook finds the task by the agterm session and its pane (`hooks/here.py`) and prints
`instructions` of `src/lem/hooks/precompact.py`: the summary is "the handoff of task
auto-release-on-merge" under its five headings, so his README work from before the shape is
summed up under the task's headings too.

Decided against: his work stays in the summary, only under the task's headings, and only a
compaction inside the shape meets it.
