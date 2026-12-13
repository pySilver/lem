---
worth: later
where: src/lem/hooks/reach_bash.py:commands
added: 2026-12-13
---
# The reach rule reads the -- of cd -- FOLDER as the folder

From the task's worktree, cd -- /w/repo && git commit -m x goes through in either case: after() takes --, the folder WORKTREE/-- does not exist, checkout_of gives None and kind_of says OUTSIDE, while the shell commits in the main checkout.

Seen outside the change by review round 1 of task the-reach-rule-recognizes-the-checkout-in-either-case (2026-12-13); the base commit has it.
