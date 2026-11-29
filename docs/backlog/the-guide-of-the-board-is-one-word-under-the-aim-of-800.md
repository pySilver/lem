---
worth: no
where: docs/board.md
added: 2026-11-30
---
# The guide of the board is one word under the aim of 800

After task board-card-opens-at-once, `docs/board.md` has 799 source words, one under the aim of
800 words for a page of the docs. The next sentence that a change adds to the page puts it over
the aim, and `test_the_backlog_lists_guides_over_the_aim_with_their_source_word_counts` of
`tests/unit/guides/` then fails until the page is cut or a backlog item lists it.

Decided against: nothing is wrong today, and the test tells the next change that adds a sentence.
