---
worth: no
where: src/lem/store/guard.py:writable
added: 2026-11-30
---
# A state folder whose gitignore cannot be written skips the bookkeeping after a good look

`kept` in `src/lem/board/duties/forge_look.py` calls `guard.writable` of
`src/lem/store/guard.py` before the write of `forge.json`, outside the write's handler. When the
state folder's `.gitignore` cannot be written, `guard.writable` raises: after a good look the
duty then skips `observed`, the bookkeeping of each pull request merged or closed on GitHub, and a
failed look becomes a duty failure in place of a failed look on record.

Raised in the plan talk of task board-looks-at-open-pull-requests (2026-11-30), not argued.

Decided against: nobody saw it happen, and the board shows the duty's failure
