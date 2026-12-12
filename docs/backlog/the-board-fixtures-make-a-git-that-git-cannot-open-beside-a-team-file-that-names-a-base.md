---
worth: no
where: tests/fixtures/board/beside.py:lay
added: 2026-12-10
---
# The board fixtures make a .git that git cannot open beside a team file that names a base

`lay` in `tests/fixtures/board/beside.py` makes the checkout's `.git` with `mkdir` and writes a
team's file with `base = "main"`. Since `show` of the git port raises on a repository git cannot
open, `lem.settings.load.team_of` on the checkout `beside.lay` makes raises `Unanswered`
("refs/heads/main:.lem/settings.toml does not read: fatal: not a git repository"), where it read
the working file before. Its one caller, `afternoon` in `tests/browser/server.py`, runs `git init`
in that checkout right after, so no case of the board's fixtures meets the fault today; a new case
that reads the settings of the checkout before a `git init` would.

Seen by the polish pass of task suite-settings-source (2026-12-10), whose fix of `show` made the
read raise.

Decided against: no case meets it today, and `tests/unit/task/spaces.py::workspace` shows the repair when one does
