"""The whole sentences of a message the owner typed, and whether a quote is one of them: the rule
of a typed proof of his word (`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`,
task 1; criteria 2.5 and 5, decisions 17 and 28).

A message splits at each line end, and at a `.`, `!` or `?` (or a run of them) only where a space
or the end of the text follows, so "Keep v1.2 in the export." stays one sentence. It never splits
after a short word that opens with a capital and ends with `.`, a title such as "Dr.", "Mr.",
"Mrs." or "St.", so "Merge it after Dr. Lee says ok." stays one sentence and the quote "Merge it
after Dr." is no sentence of it. A short word is one to three letters: "Mrs." is a title, and
the cost is a split missed after "Yes.", "No." or "OK.", which joins two sentences and refuses a
true quote of one of them, the safe direction (decision 28): the session quotes the two whole,
or asks him again.

A quote and a sentence compare folded: case, the spaces between words, and the end mark do not
count. Lem never reads what a sentence means: the record keeps his whole message beside the quote
(decision 15).
"""

import re

# An end mark of a sentence: a run of `.`, `!` and `?` that a space or the end of the line
# follows.
MARK = re.compile(r"[.!?]+(?=\s|$)")
# A short word that opens with a capital and ends with one `.`, at the end of the text before
# a mark: a title, after which no sentence ends.
TITLE = re.compile(r"(?:^|\s)[A-Z][A-Za-z]{0,2}\.$")
ENDS = ".!?"


def sentences(message: str) -> tuple[str, ...]:
    """The whole sentences of `message`, in order, each as he typed it, with no empty one."""
    return tuple(
        sentence for line in message.splitlines() for sentence in line_sentences(line)
    )


def line_sentences(line: str) -> tuple[str, ...]:
    """The sentences of one line of a message."""
    found: list[str] = []
    start = 0
    for mark in MARK.finditer(line):
        if TITLE.search(line[start : mark.end()]):
            continue
        found.append(line[start : mark.end()])
        start = mark.end()
    found.append(line[start:])
    return tuple(sentence.strip() for sentence in found if sentence.strip())


def folded(text: str) -> str:
    """`text` as a quote compares: in lower case, one space between words, no end mark."""
    return " ".join(text.casefold().split()).rstrip(ENDS).rstrip()


def sentence_of(message: str, quote: str) -> str | None:
    """The sentence of `message` that `quote` is, whole, as he typed it; None when the quote is
    empty or is no whole sentence of the message (a part of one, or more than one)."""
    wanted = folded(quote)
    if not wanted:
        return None
    return next(
        (sentence for sentence in sentences(message) if folded(sentence) == wanted),
        None,
    )
