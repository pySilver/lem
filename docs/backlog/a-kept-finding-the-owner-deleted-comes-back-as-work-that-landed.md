---
worth: later
where: src/lem/addons/proposals/review_again.py:line_of
added: 2026-12-15
---

# A kept finding the owner deleted comes back as work that landed

The owner keeps a finding of a review, and his Keep writes its item, for example
`docs/backlog/proposal-retro-2026-12-14-1.md`. Later he deletes that file himself, as
`stages/status.md` tells a session he does, and no task ever starts from it. The next review
finds the same defect again, and its verdict names the kept proposal in `again`.
`review_again.came_back_of` then writes the line of `line_of`: "It came back after the work from
"TITLE" landed; the owner kept it as NAME." `landed_of` finds no landed task for the item, so the
line carries no task slug, but it still tells the owner in his Inbox that work landed, which is
false. Seen by the polish pass of the task backlog-counts-only-its-folder.
