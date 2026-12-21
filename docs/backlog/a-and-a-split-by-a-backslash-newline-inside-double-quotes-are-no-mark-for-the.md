---
worth: later
where: src/lem/hooks/shell_parts.py:QUOTED_CODE
added: 2026-12-21
---
# a $ and a ( split by a backslash-newline inside double quotes are no mark for the hook

a builder who writes echo "$\, a new line, then (git push)": the hook reads only echo, at the base and at the tip, and /bin/bash 3.2 runs the push (AHIDDEN4B for an inert form), while zsh, the shell of this Mac's sessions, prints the text; it takes a mark split over two lines

Seen outside the change by review round 4 of task read-escaped-code-marks (2026-12-21); the base commit has it.
