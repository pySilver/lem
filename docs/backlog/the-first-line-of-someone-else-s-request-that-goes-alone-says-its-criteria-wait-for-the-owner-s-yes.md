---
worth: later
where: src/lem/model/task/first_steps.py:lead
added: 2026-12-07
---
# The first line of someone else's request that goes alone says its criteria wait for the owner's yes

A request that someone else wrote, read with `--someone-else`, whose path is the standard track
with no interview, and whose task goes alone by the owner's word (`mode: "alone"`): the task
review-must-fix-on-a-criterion of 2026-12-07. Its first line, which `lem task read` composes
through `lead` in `src/lem/model/task/first_steps.py`, says "a lead writes acceptance criteria, the
personas read them, and they wait for your yes." (`READ_YES`, chosen whenever
`line.shape.someone_else` is true). In that task nothing waited for the owner: `lem criteria
approve --alone` froze the criteria, and the task ran to its pull request. The fast track's `fast`
in the same file reads the approvals and says "Nothing waits for you but the pull request" in that
case; `lead` reads neither the approvals nor the task's mode, so the owner reads a wait for his yes
that never comes.
