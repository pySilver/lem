---
worth: later
where: src/lem/model/task/outcome.py:outcome_of
added: 2026-11-30
---
# A task whose outcome is only a Today and After story gets the ask's first words as its first line

On the standard track from a complete request, step 3 of `skills/lem/stages/new.md` asks for the
story of `prompts/writing.md` under `## Outcome` in `task.md`, in place of one or two sentences.
The `task.md` of `probe-folder-stays-off-workspaces` (2026-11-30) holds only that story under
`## Outcome`: the label "Today:", five numbered steps, the label "After:" and five numbered steps.
`outcome_of` quotes no line of a numbered story and no paragraph of a few words such as "Today:",
so it returns None,
and the task's first line of `lem task read` falls back to the first words of the ask. That
task's first line said `fix: "from the maintaining session, on the owner's yes of 2026-11-30"`,
which tells the owner nothing of what the task does.
