---
worth: later
where: src/lem/model/task/outcome.py:outcome_of
added: 2026-12-06
---
# A remark after the outcome story is quoted as the task's outcome

The `## Outcome` of the task criteria-note-survives-go-alone holds a Today and After story, then,
after a blank line, one sentence of prose: "His "busy" instead of "go alone" at step 3 ends the
same way." `outcome_of` takes the first sentence of prose under `## Outcome` before it looks at
the story, so the task's first line (`lem task read`, its `say`, and the board) quotes that side
remark, and not the last step of the After run, "The task goes on alone with the changed
criteria." A reader of the first line sees a sentence that names no outcome and points to a step
he cannot see there.
