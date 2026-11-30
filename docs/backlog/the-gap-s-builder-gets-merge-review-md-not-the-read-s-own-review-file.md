---
worth: later
where: src/lem/app/landing/gap.py:opened
added: 2026-11-30
---
# The gap's builder gets merge-review.md, not the read's own review file

`gap.opened` returns `review=str(context.folder / REVIEW)`, the task's `merge-review.md`.
`mergeread.act` writes the read's own file (`read.review`), then the record, then `merge-review.md`.
A stop between the record and the last write leaves the gap's read on record while
`merge-review.md` is absent or holds an older read. `lem land gap` then takes the task's one gap
round and gives the builder that file. The builder still has the gap's sentence in `why`. The fix:
`context.folder / (read.review or REVIEW)`, and "The close of a gap" in
`skills/lem/prompts/landing.md` names the brief's path, not `merge-review.md`.

Found by review 2 of the task merge-agent-merges-careful-change, finding 4.
