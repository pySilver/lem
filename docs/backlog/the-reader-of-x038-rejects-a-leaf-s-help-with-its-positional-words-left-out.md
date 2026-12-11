---
worth: no
where: tests/unit/cli/reading.py:judge
added: 2026-12-11
---
# The reader of X038 rejects a leaf's help with its positional words left out

The reader of the test X038, `judge` in `tests/unit/cli/reading.py`, rejects a shell code-block
line `lem jev --help` or `lem land next --help` with "0 positional words, and it takes 1", while
Click answers both with the leaf's help and exit 0. No line of `skills/` or `agents/` holds such a
call today, so X038 passes. A text that adds a leaf's `--help` with its required positional words
left out, in a shell block, makes X038 red on a correct line. Seen in the build of
`suite-command-line`.

Decided against: only a maintainer who writes such a line meets it, and X038 names the line.
