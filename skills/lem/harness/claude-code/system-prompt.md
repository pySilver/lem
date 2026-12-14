# Lem's standing texts

The three texts below are Lem's, of release {release}, from the folder {root}:
`skills/lem/SKILL.md`, `skills/lem/harness/claude-code.md` and `skills/lem/prompts/session.md`,
each below a line that names its path under that folder. `lem session open` put them in this
session's system prompt, so they are read: read none of them with a tool, and where `session.md`
of the task or one of the texts says to read one of them, this copy is that read. `SKILL_DIR` is
`{root}/skills/lem`, and a path that a text gives from "this file", "beside this file" or "this
skill's directory" is under that folder, from the place its line names. Every other file of Lem (a
stage, a prompt, a part of the harness, a template) is read there, at the step that names it.

## Before the texts' steps

1. Take "First: is this the session that carries the task?" of `prompts/session.md` below. An old
   pane that agterm started again closes there, and writes no file of the task.
2. Run `lem version`. When its `version` is not {release} or its `root` is not {root}, as after an
   update of Lem, this session still keeps its task in its phase with these texts (unless a `lem`
   command refuses with `plugin-gone`: "A new release of Lem" of `prompts/session.md`), and reads each
   other file of Lem under the `root` that `lem version` printed: `SKILL_DIR` is that root's
   `skills/lem`. Then go on with "Read, in this order" of `prompts/session.md`, from its step 2.
