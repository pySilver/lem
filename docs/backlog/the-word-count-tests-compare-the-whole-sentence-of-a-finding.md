---
worth: no
where: tests/unit/texts/test_word_counts.py
added: 2026-12-11
---
# The word count tests compare the whole sentence of a finding

The tests of `tests/unit/texts/test_word_counts.py` for a text one word past its ceiling, for a
text with no limit and for a limit whose file is gone compare the whole sentence of each finding,
word for word: "skills/lem/stages/nap.md has 833 words, over its ceiling of 832, two times its soft
limit of 416: remove words from the file: ...". A change of a message's wording in `tests/words.py`
that keeps its rule turns them red. They test the words of a message, which rule 5 of "The rules
of a test" in `agents/lem-tester.md` asks a test not to do. Seen in the build of
`suite-command-line`.

Decided against: only a maintainer who rewords a message meets it, and the red names the case.
