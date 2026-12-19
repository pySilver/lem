---
worth: later
where: src/lem/model/decisions/first_settings.py:quote
added: 2026-12-19
---
# His words beside "Keep all three" do not stop a kept "not careful"

The first settings of a task go to the owner as one group with "Keep all three" (PR 446).
`first_settings.quote` reads only the selected labels. In the review of PR 446 (2026-12-19), a
probe: he picks "Keep all three", writes "but careful please" in the other field and the note "Make
it careful.". `lem decisions log --chose "not careful" --reply ID` is proved, and `--chose
"careful"` is refused. `skills/lem/stages/interview.md` step 2 says "Use no note as a labeled
choice", but not what the session does with a note that goes against a kept guess: the task can
run with his full review lost, and nothing shows it.
