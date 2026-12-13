---
worth: later
where: src/lem/hooks/reach_edit.py:free
added: 2026-12-13
---
# A tester's break copy has three answers and the hook refuses edits in a probe

A tester takes the break of a criterion in a probe, as rule 1 of `agents/lem-builder.md` says a
second copy is made (`lem probe add SLUG`, a worktree `.lem/worktrees/SLUG.probe-1`). Its Write
tool call on a file of that probe is refused by Lem's reach rule: `free` in
`src/lem/hooks/reach_edit.py` frees only the task's own worktree and the paths outside the main
checkout, and the refusal says "Make the change in the task's worktree". The tester's own file,
`agents/lem-tester.md`, "The copy", says to make the copy as a clone in the task's folder
(`TASK_DIR/break-copy`), which rule 1 of the builder's file and the docstring of
`src/lem/app/tasks/probes.py` forbid ("never a clone in the task's folder"). So Lem's own texts and
its hook give a writer of a test three answers, and one of them costs it a refused run: task
repair-page-keeps-what-did-not-change, the tester's run 1, 2026-12-13, met the refusal, and its run
2 made the clone in the task's folder.
