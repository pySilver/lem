---
worth: no
where: src/lem/board/views/artifacts/listing.py:entry_of
added: 2026-12-11
---
# The proposal's details have no place of their own on the Artifacts tab

A task proposed with the short body writes two files in its folder: the body
`pr-1-DIGEST.md`, which the record cites as `Proposed.text`, and the details
`pr-details-1-DIGEST.md`, which it cites as `Proposed.details`. On the board's Artifacts tab,
`listing.entry_of` gives the spot "Pull request text" of the section "Pull request" only to the
path that equals `Proposed.text`. The details file goes through `scratch.place`, matches no rule,
and `scratch.loose` lists it among the working files at the top of the folder. The owner who
looks for the whole text the merge agent read (the request, the criteria, the checks, the notes
and each decision's story) finds it under the working files, not beside the body.
Decided against: the file is on the tab with its name, and the board's own tabs show the criteria, the checks and the decisions
