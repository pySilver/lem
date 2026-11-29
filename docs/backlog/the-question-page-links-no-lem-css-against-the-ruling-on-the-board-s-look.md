---
worth: later
where: src/lem/cli/ask/html.py:frame
added: 2026-11-28
---
# The question page links no lem.css, against the ruling on the board's look

The ruling "A page for the owner has the board's look" (2026-11-14) says every page links
`skills/lem/assets/lem.css`. The question page that `lem ask` writes does not: `frame` inlines
`skills/lem-ask/runtime/ask.css`, and its colors come from the agterm theme. A card the owner
answers in agterm then has other colors than the board and the hand-over page beside it. The task
board-views-tight-like-linear (2026-11-27) copied lem.css's scale into ask.css by hand (its
decision 5), so the two files can drift apart again.
