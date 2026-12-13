# criteria-note

Read this part when you are a task's session and `lem task show SLUG` gives `board_answer`
("His No on record" of `prompts/session.md`), before you act on the criteria; after it, go
back to `prompts/session.md`.

**His No on record.** His No to the criteria of the standard track, typed in a session, is on
record before a word of the new text (`SKILL_DIR/stages/interview.md`, step 6, its first part).
`board_answer` of `lem task show SLUG` (step 3 of "Read, in this order" of
`SKILL_DIR/prompts/session.md`), when present, is that
No, with `source: session`, which a session before you recorded and did not finish. Its `note` is
his words on what the criteria should say, and it takes that step's change with his note as its
note: his No is on record already, so its first part runs no `--typed`, and the change and the
page that asks again follow, with no decision logged for it. A note that asks for the read ("No,
read them") takes that step's "No, read them" path of its third part: `lem criteria skip SLUG no`
only while a skip of the read still stands (`criteria.skip` is `yes` in the task's `task.json`),
then `--unchanged`, the read, and the page again; a note that changes no criterion (a direction, a
question) takes that step's `--unchanged` in place of the change. A criteria's question that
still waits, on its page or in his Inbox, needs no close of yours: the change puts the criteria
to him again, and the new question takes the older one out.

His No is done when the hold now is the change's, `the criteria wait for the owner: changed from
the owner's note`, or the one of `--unchanged`, `the criteria wait for the owner: the owner's note
changed no criterion` (`board_answer` is absent then). While the hold he answered is still the
task's, the change stopped in the middle: run `lem criteria change SLUG --file
TASK_DIR/criteria-change.md --words "HIS NOTE"` again, which ends it, or first write that file as
the interview's step 6 says when it is not there, or run `lem criteria change SLUG --unchanged`
for a note that changes no criterion, or the read path above for "No, read them"; then ask again
as that step does.
