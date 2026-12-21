---
worth: later
where: src/lem/board/workspaces.py:changed
added: 2026-12-21
---
# In a worker's seat lem fence lem rules and lem path rulings refuse with workspaces-write

In the task resume-codex-after-update on 2026-12-21, the builders of tasks 2 and 3 ran in a
worker's seat (`lem seat run`). Rule 4 of `agents/lem-builder.md` tells each builder to run its
tests as `lem fence -- COMMAND`, and rule 2 to read the rules its brief names. In the seat,
`lem fence`, `lem rules` and `lem path rulings` each refused with `workspaces-write`: the seat's
sandbox does not let them write `~/.config/lem/workspaces.lock`, which `changed` takes before it
puts the checkout on the list of workspaces (reports `02-board-advice.md` and `03-docs.md` of the
task). The builders ran their tests bare, outside the fence, which holds the machine's load, and
the writer read `docs/rulings/rulings.md` of the worktree in place of the two commands. The lead
then told the polish pass's agent to run its tests bare too. Each task whose settings name a worker
seat meets the same refusals. The pictures a seat cannot take are the item
`docs/backlog/a-builder-on-a-seat-cannot-take-a-picture-of-the-product.md`.
