---
worth: no
where: tests/browser/today/taps.json
added: 2026-12-04
---
# The keys of the board's browser case files name the counts of the afternoon

`tests/browser/today/taps.json` and `tests/browser/today/marks.json` name the counts of the
board's afternoon of example tasks in their keys, such as `activity|mbar|a|4 tasks wait for you:
open the list`. A change of the fixtures that changes a count renames each such key by hand:
questions-on-plannotator renamed every "5 tasks wait for you" key to "4 tasks wait for you" when
the card pages left the afternoon. Seen by the builder of its task 1.
Decided against: only a builder who changes the afternoon meets it, and the browser cases name each key that differs
