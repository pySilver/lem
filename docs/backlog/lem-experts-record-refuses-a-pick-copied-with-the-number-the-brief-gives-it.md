---
worth: later
where: src/lem/addons/experts/brief.py:options
added: 2026-12-13
---
# lem experts record refuses a pick copied with the number the brief gives it

`lem experts brief` writes the options of a question as a numbered list under "The options, word
for word" (`1. Keep: ...`, `2. ...`, `3. Cover: ...`). An expert that copies the line it sees
answers with `3. Cover: ...` as its pick, and `lem experts record` refuses the answer with
`expert-pick`, "'3. Cover: ...' is not an option of the brief", and the fix "copy an option word
for word" (`parsed` in `src/lem/addons/experts/record.py`). In the task
task-overlaps-finds-the-same-file-by-its-worktree-path (2026-12-13), Codex answered that way twice
on criterion 3, so its pick is not in the record, and the lead's decision on that criterion rests
on the other experts only.
