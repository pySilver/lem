---
worth: no
where: src/lem/app/sessions/wait_ends.py:companion_end
added: 2026-12-10
---
# The end of a brainstorm's companion tells the session to read the plan's talk

The owner answers "Brainstorm first" in the task gift-notes-in-export. The task's session opens
the companion `gift-notes-in-export · brainstorm` and waits with
`lem session wait gift-notes-in-export --event decision --companion ID`. The owner closes the
companion before he picks a way. The wait ends with `"gone": true`, and its `say` reads "the
companion ID of gift-notes-in-export is gone before the status came, and the task is shaping:
read the plan's talk before anything else". A brainstorm has no plan talk: the step that
`skills/lem/stages/brainstorm.md` gives (open the companion again, or ask the owner after a second
close) is the right one, and the `say` names another.

Decided against: only the task's session reads the line, and its stage gives it the right step.
