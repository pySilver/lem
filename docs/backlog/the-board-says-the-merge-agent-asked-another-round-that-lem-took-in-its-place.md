---
worth: later
where: src/lem/board/views/activity/tell_merge.py:moved
added: 2026-12-03
---
# The board says the merge agent asked another round that Lem took in its place

Task A's tip T is proposed, and origin's base moved from X to Y. Lem briefs a merge agent on T and
Y, and the agent answers twice with words but with no call on the base (no `Base:` line). By its
own rule, Lem records the second answer as another round, with the problem as its `why`. The
task's activity on the board then reads "The merge agent read the task and the moved base Y needs
another round of the checks", as if the agent had asked for that round. Only a read with
`no_answer` gets the `UNRECORDED` line, which says that Lem took the round in doubt
(`src/lem/model/landing/merge_said.py`). The owner reads a call the agent did not make.
