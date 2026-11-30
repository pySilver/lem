---
worth: no
where: src/lem/app/landing/review_facts.py:gathered
added: 2026-11-30
---
# The reviewer's list of base items misses an item added to the base after the fork point

Task A forks from `main` at X. Another task merges into `main` at Y and adds the item
`docs/backlog/foo.md`. A's checks pass on X, origin is at Y with no conflict, so A stays on X and
its review runs. `review_facts.gathered` reads the base's backlog files at the merge base X
(`propose_seen.span`), so `foo.md` is not in the reviewer's list of the items on the base, and the
reviewer can file a second item for the same defect. The list is right again after the next
rebase.
Decided against: the worst case is a second item for one defect, which a reader of the backlog sees at once
