---
worth: no
where: src/lem/model/task/holds.py:park_refusal
added: 2026-11-28
---
# A ready task cannot be parked

On the Mac mini, in the workspace `two-mac-trial`, the task `two-mac-jump` was `ready`, and its
landing could not reach GitHub. The owner wanted to put it aside. `lem task park two-mac-jump`
refuses a task in `ready` ("its build is done: its landing goes on, or the owner drops it"), so
the owner dropped it, with the line "the owner stopped the trial here: the landing cannot reach
GitHub and has no checks, and a ready task cannot be parked".

Decided against: the refusal is the stated rule of `park_refusal` and of `stages/park.md`, and its fix names the drop, which keeps the branch for `/lem resume`.
