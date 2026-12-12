"""The words of a command after its program, read as options and the words that are none, for the
reach hook's rules of git and gh.

A word that starts with `-` is an option: `--name=value` carries its value, an option of the
valued set takes the next word as its value (`-X POST`), a short one of that set may hold its
value in the same word (`-XPOST`), and any other option has none. After `--` no word is an
option. A word that is no option comes with an empty name.
"""

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

type Option = tuple[str, str]

DASH = "-"
LONG = "--"
# The length of a short option's name, as `-X`.
SHORT = 2


def options(words: Sequence[str], valued: frozenset[str]) -> Iterator[Option]:
    """Each of `words` as an option and its value, or with an empty name for a word that is no
    option."""
    rest = iter(words)
    for word in rest:
        if word == LONG:
            yield from (("", left) for left in rest)
            return
        yield option(word, rest, valued)


def option(word: str, rest: Iterator[str], valued: frozenset[str]) -> Option:
    """The option `word` and its value, taken from `rest` when the option takes the next word;
    an empty name for a word that is no option."""
    if not word.startswith(DASH) or word == DASH:
        return "", word
    name, equal, given = word.partition("=")
    if equal and word.startswith(LONG):
        return name, given
    if word in valued:
        return word, next(rest, "")
    short = word[:SHORT]
    if not word.startswith(LONG) and short in valued:
        return short, word[SHORT:]
    return word, ""


def plain(words: Sequence[str], valued: frozenset[str]) -> list[str]:
    """The words of `words` that are no option and no option's value."""
    return [word for name, word in options(words, valued) if not name]


def named(words: Sequence[str], valued: frozenset[str]) -> set[str]:
    """The names of the options in `words`."""
    return {name for name, _ in options(words, valued) if name}
