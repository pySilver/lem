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
2. Run `lem version`. When its `version` is {release} and its `root` is {root}, these texts are
   those of the Lem this session runs: go on with "Read, in this order" of `prompts/session.md`,
   from its step 2.
3. Otherwise they are not, as after an update of Lem, and the task goes on in a fresh session of
   its phase, which gets the texts of the Lem it runs. No refusal of `lem` gives the steps here,
   since its plugin and its app agree, and {root} may be gone with its release. So take these
   steps, in this order, and run no other `lem` command; SLUG is the `task:` of `session.md`:
   1. Wait until each builder, subagent and test run that this session started has ended, or stop
      it, and start none.
   2. Commit the finished work in the task's worktree; what is not finished goes into the handoff.
   3. Write `handoff.md` in the task directory (`task directory:` in `session.md`), whole, in the
      form of `skills/lem/templates/handoff.md` under the `root` that `lem version` printed: the
      first line `task: SLUG · from PHASE · written: YYYY-MM-DDTHH:MMZ`, PHASE the `phase:` of
      `session.md` and the time UTC now. Under `## Open`, one line for each span that `lem task
      show SLUG` gives with no `end`: its name and job, that its builder ended, and the commit it
      left; the fresh session ends it. Under `## Next step`, the one step the fresh session takes
      first; in the landing, `lem land next SLUG`, then the step it names.
   4. Run `lem session next SLUG --update`; when it refuses, do what its fix says, then run it
      again.
   5. Start the `close` it printed with the `Bash` tool's `run_in_background`, say its `say` in
      one line, and stop.
