---
worth: later
where: src/lem/hooks/reach_place.py:kind_of
added: 2026-12-13
---
# A git change aimed at a folder of the main checkout that does not exist yet goes through

mkdir -p /w/repo/newdir && git -C /w/repo/newdir commit -m x goes through in either case: the hook reads the line before mkdir runs, checkout_of gives None for the missing folder, kind_of says OUTSIDE, and git then commits in the main checkout.

Seen outside the change by review round 1 of task the-reach-rule-recognizes-the-checkout-in-either-case (2026-12-13); the base commit has it.
