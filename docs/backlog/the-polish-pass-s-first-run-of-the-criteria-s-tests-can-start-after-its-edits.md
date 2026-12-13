---
worth: no
where: skills/lem/prompts/landing-polish.md
added: 2026-12-13
---
# The polish pass's first run of the criteria's tests can start after its edits

the prompt asks for the first run before the first commit, not before the first edit, so a pass that edits first, or while that run waits at the gate, runs both runs on edited code; the base commit has the same words

Seen outside the change by review round 1 of task build-checks-only-what-changed (2026-12-13); the base commit has it.

Decided against: lem land polish --done runs the criteria's tests itself in fresh worktrees and again at the pass's start, so no verdict rests on the pass's own first run
