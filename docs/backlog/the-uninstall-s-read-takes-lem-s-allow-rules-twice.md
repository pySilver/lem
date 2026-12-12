---
worth: no
where: src/lem/cli/uninstall/found.py:gathered
added: 2026-12-11
---
# The uninstall's read takes Lem's allow rules twice

In `src/lem/cli/uninstall/found.py`, `gathered` calls `rules.own(seen)` twice: once for the
`rules=` of the `Found` it returns, and once inside the lambda that reads `holders` through
`report.tried`. Each call reads the Claude Code settings again. On one run of `lem uninstall` the
two reads give the same rules, so the list the owner reads and the files Lem cleans agree.

Decided against: a second read, not a wrong result.
