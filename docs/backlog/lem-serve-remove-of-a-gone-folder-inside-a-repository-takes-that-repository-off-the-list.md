---
worth: later
where: src/lem/board/editing.py:checkout_of
added: 2026-11-30
---
# lem serve remove of a gone folder inside a repository takes that repository off the list

On 2026-11-30, in the plan talk of `settings-careful-agent-and-built-file`, a throwaway clone at
`.lem/state/tasks/settings-careful-agent-and-built-file/settings-probe` of Lem's main checkout
stood on the owner's list of workspaces, and was then removed. `lem serve remove` of that path
took Lem's main checkout, `/Users/Silver/Projects/GitHub/lem`, off `workspaces.json`, and left
the dead entry of the clone on it. `checkout_of` in `src/lem/board/editing.py` calls
`places.workspace`, whose `places.checkout_of` walks up from the gone folder to the first `.git`
above it, so the gone clone resolves to the checkout around it; its own fallback, the path the
folder had, runs only when that walk is refused. The module's docstring says that "a repository
that is gone is still taken out by the path it had", which holds only for a gone folder in no
other repository.

While the real checkout is off the list, the board server runs no duty for it (its look at
GitHub, the merge, the wakes), until a later `lem` command there puts it back. The defender put it
back with `lem serve add`. No command takes a dead entry inside a repository off the list; the
board server's duties do, at their next tick (`cleared` and `dropped` in
`src/lem/board/duties/runner.py`), so a `lem serve remove` of it is not needed.
