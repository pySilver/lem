---
worth: later
where: src/lem/app/tasks/resume.py:completed
added: 2026-12-07
---
# A resume cut after the new record leaves the new task without its handoff

The owner runs `lem task resume gift-note-in-export` on a task dropped at breaker 1.
`goes_on.as_breaker` reads the dropped task's files whole, writes the record of the new task
`gift-note-in-export-2` (`resume_claim.opened`), and only then copies the files into its folder
(`goes_on.placed`): `handoff.md`, `breaker-1.md`, `media/`, the explainer pages and `brief.md`. The
process is cut between those two writes, as by a closed terminal or a killed session. The owner runs
the resume again. `resume.dropped` finds the successor by `resumes.went_on_in` and gives it to
`resume.completed`, which makes its worktree and never copies a file. The new task is held by
breaker 1 with no `handoff.md`, no `breaker-1.md`, no `explainer/breaker-1.html` and no `brief.md`
in its folder, so the fresh lead it opens has nothing to go on from. The files are still in the
dropped task's folder until retention folds it.
