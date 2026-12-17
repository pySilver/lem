task: SLUG · from PHASE · written: YYYY-MM-DDTHH:MMZ

<!--
The task's session keeps this file whole, with the reasons, limits still in force and failed
attempts the next agent needs. On recovery read `lem task show SLUG` and `lem decisions list SLUG`
first. The record wins every conflict, whatever the dates. Inside a phase, "Next step" is the
step the fresh agent takes first (in the landing, `lem land next SLUG`). In "Open" name each
open span. At a hand-over say that its builder ended and give the commit it left.
Link a plan, a record or a commit by path or id, and copy none of their text. PHASE is shape,
build, land or fast, the phase you are in or the one that ends. Give the time now in UTC.
`lem session handoff SLUG --check` and `lem session next` accept an older form without Constraints.
Remove these comments, and replace each line in capitals. Write "none" for an empty part.
-->

## Settled

- WHAT IS DECIDED OR DONE, BY PATH, DECISION NUMBER OR COMMIT. GIVE A LOCAL CHOICE WITH ITS REASON.

## Constraints

- EACH LIMIT STILL IN FORCE, IN ONE LINE.

## Open

- WHAT IS NOT SETTLED YET, ONE ITEM EACH, OR "none".

## Next step

THE ONE STEP THE NEXT AGENT TAKES FIRST.

## Failed

- EACH ATTEMPT ANOTHER AGENT COULD REPEAT AND WHY IT FAILED, TOGETHER IN THE FIRST SENTENCE.

## Changed files

<!-- Each file not committed yet, one line each: its path in backticks, a colon and its status (added, changed, deleted, renamed from OLD); then the committed work on one line, by its commits; "none" when this session changed no file. -->

- `PATH/FROM/THE/ROOT`: STATUS
- the committed work: SHA
