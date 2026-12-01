task: SLUG · from PHASE · written: YYYY-MM-DDTHH:MMZ

<!--
The handoff of a task's session: what the agent that leaves knows and the next one needs. Four
readers share this form: the fresh agent of the next phase, the fresh agent of the same phase
after the owner's "hand off" or an update of Lem (`lem session next SLUG --same` or `--update`),
the summary of a compaction (the PreCompact hook gives it these five headings) and `lem task
resume`. A fresh agent reads the record first (`lem task show SLUG`), then this file: the task's
state block is the truth; this file says how the work stands inside it, and a reader follows the
state where this file is older. Inside a phase, "Next step" is the step the fresh agent takes
first (in the landing, `lem land next SLUG`), "Open" names each span the record still has open,
that its builder ended and the commit it left, and "Changed files" says which files are not
committed yet. Link a plan, a record or a
commit by its path or its id, and copy none of their text. PHASE is shape, build, land or fast,
the phase that ends, or for a hand-over inside a phase the phase the task is in; the time is UTC.
`lem session handoff SLUG --check` refuses a file without each part, and `lem session next` checks
it before it opens the next session. Remove these comments, and replace each line in capitals.
-->

## Settled

- WHAT IS DECIDED OR DONE, ONE ITEM EACH, WITH ITS PATH, ITS RECORD OR ITS COMMIT.

## Open

- WHAT IS NOT SETTLED YET, ONE ITEM EACH, OR "none".

## Next step

THE ONE STEP THE NEXT AGENT TAKES FIRST.

## Failed

- WHAT WAS TRIED AND DID NOT WORK, AND WHY, ONE ITEM EACH, OR "none".

## Changed files

<!-- Each file this session changed, one line each: its path from the repository root in backticks, a colon, and its status (added, changed, deleted, renamed from OLD, committed in SHA, not committed). "none" when it changed no file. -->

- `PATH/FROM/THE/ROOT`: STATUS
