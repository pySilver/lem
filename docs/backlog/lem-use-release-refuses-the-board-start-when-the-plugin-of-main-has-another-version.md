---
worth: later
where: src/lem/cli/use/board.py:ensured
added: 2026-12-12
---
# lem use release refuses the board's start when the plugin of main has another version

`lem use release`, run in a session whose plugin of `main` has another version than the release, ends in a refusal of the board server's start: the session's plugin and the release's app differ, and the start meets the version guard. It needs a version bump on `main` that the release has not reached; the next `lem` command starts the board again.

Seen in the change by review round 2 of task fresh-lem-after-each-merge (2026-12-12) as should 4; the merge agent's read put it over the bar (score 0.76), as one of the first two problems the owner meets after the release that carries the launcher and his `lem use main`.
