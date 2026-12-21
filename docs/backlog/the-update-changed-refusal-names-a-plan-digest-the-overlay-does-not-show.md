---
worth: later
where: src/lem/cli/update/attempt.py:bound
added: 2026-12-21
---

# The update-changed refusal names a plan digest that the overlay does not show

The owner opens Update on the board and sees "Update to 0.4.38" with three commands. Before he
clicks, he installs Lem in Codex in a terminal, so a fourth command becomes due. He clicks, and
`lem update --to 0.4.38 --plan DIGEST` refuses with `update-changed`: "the update now goes to Lem
0.4.38 with the plan 3f2a…, not the one the owner confirmed". The overlay shows that line over the
new body with its own button. Nothing in the overlay shows a plan digest, so the line names a
value the owner cannot match to anything, and it does not say in plain words what changed (here:
one more command). The words should say what changed, for example the commands that came or went.

Seen by the polish pass of the task show-the-latest-update, and by the newcomer persona in its
read of that task's criteria.
