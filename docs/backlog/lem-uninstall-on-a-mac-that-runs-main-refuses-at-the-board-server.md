---
worth: later
where: src/lem/board/stopping.py:stop
added: 2026-12-12
---
# lem uninstall on a Mac that runs main refuses at the board server

On a Mac that runs Lem's own build of `main`, `lem uninstall` refuses at the board server's stop: the server runs from the build, not the release that uninstalls. The refusal names the process and its fix, and a second run finishes.

Seen in the change by review round 2 of task fresh-lem-after-each-merge (2026-12-12) as should 12; the merge agent's read put it over the bar (score 0.74), as one of the first two problems the owner meets after the release that carries the launcher and his `lem use main`.
