---
worth: later
where: src/lem/board/counts.py:count_of
added: 2026-12-11
---
# The workspaces page and the open page count what builds by two rules

The same workspace shows two counts of what builds and what is in checks and review, by the page
that shows it. `src/lem/board/counts.py:count_of` counts by the task's status (`building`,
`landing`), which the workspaces page at `/` and the menu of another workspace's page read;
`src/lem/board/pages/spaces.py:current` counts by where the board stands the task
(`found.count("build", "building")`, `found.count("checks")`), which the menu and the sidebar of
the open page read. A task in the state `building` that stands under "Waits for you" counts as
building on `/` and not on its own workspace's page, so the lem workspace says "7 building" in one
place and "6 building" in the other; the same holds for a task in `landing` that stands outside
the checks column. Seen by the interview and by the builders of task
unreachable-board-card-queue-count (2026-12-10), whose decision 9 kept both rules; the queued part
it added counts by status in both places.
