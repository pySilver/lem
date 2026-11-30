---
worth: later
where: src/lem/board/views/frame/new_task.py:new_task
added: 2026-11-30
---

# The New task draft of a joined board names the workspace and not the host

The New task overlay gives its draft part the id `nt-draft-WORKSPACE`, its file input
`nt-images-WORKSPACE` and its box `nt-words-WORKSPACE`, with no host in any of them. The draft
part is `data-turbo-permanent`, so Turbo keeps the part whose id matches across a visit, while the
form around it, with its action, comes from the new page. On a joined board, the owner types "Add
the gift note to the CSV export" and pastes an image in the overlay of the workspace `shop` on the
machine `mac`, then follows the switcher to the workspace `shop` on the joined machine `mini`. The
two boards share one address and the ids match, so the overlay on `mini` shows the words and the
image typed for `mac`, and Start there opens the task in the repository of `mini`. The status part
already names the host in its id (`live-HOST-WORKSPACE`, `src/lem/board/views/frame/status.py`).
