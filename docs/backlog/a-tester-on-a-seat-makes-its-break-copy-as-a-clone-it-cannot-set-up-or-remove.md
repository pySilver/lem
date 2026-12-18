---
worth: later
where: src/lem/adapters/seat_command.py
added: 2026-12-18
---
# A tester on a seat makes its break copy as a clone it cannot set up or remove

In the build of retro-waits-for-owner-reply on 2026-12-18, the tester ran on `lem seat run`, a
Claude worker whose sandbox writes only the worktree, its git folder and the task directory. For
criterion 5 it broke the code in a throwaway copy, as rule 2 of the tester's rules asks: a
`git clone` of the branch into the task directory (`break-copy`), not a probe of
`lem probe add SLUG`, which `prompts/session.md` names as the one way to a second copy.

`uv sync --locked` in the copy was refused the network (files.pythonhosted.org), so the tester
copied the worktree's `.venv` and pointed its editable path at the copy's `src`: the copy did not
run `checks.setup`. After the check, its `rm -rf` of the copy was refused for want of an approval
that a worker on a seat cannot get, and the copy stayed until the lead removed it
(`reports/tests-after.md` in the task directory, "What I did not verify").

A clone in a task directory held the board's task panel on "Loading" for 6 to 22 s (0888170ed,
2026-12-12). Every tester on a seat that writes a break check meets the same three refusals, so
each such task leaves a copy for its lead, or for nobody when the lead does not read that line.
