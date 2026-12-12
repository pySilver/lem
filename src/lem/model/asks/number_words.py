"""A count as the owner's page says it: in words up to ten, in figures above (criteria 1 and 9 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`: "This is large: three parts", "One obstacle
stops criterion 3").
"""

WORDS = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")


def word_of(count: int) -> str:
    """`count` in words up to ten, in figures above: "three", "12"."""
    if 1 <= count <= len(WORDS):
        return WORDS[count - 1]
    return str(count)


def number_of(word: str) -> int | None:
    """The count a word or a figure says, in any case: 3 for "Three" or "3"; None for any
    other word."""
    said = word.strip().casefold()
    if said.isdigit():
        return int(said)
    if said in WORDS:
        return WORDS.index(said) + 1
    return None
