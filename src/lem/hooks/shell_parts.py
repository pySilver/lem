"""A shell line cut into its simple commands, each a list of words with where it starts in the line.

The load fence asks whether a part of an agent's Bash line starts a test run, and puts `lem fence
-- ` before that part. `shlex` cannot cut the line: with `punctuation_chars=True` it drops a new
line between two commands and gives a quoted `';'` the same token as a cut (both checked on
2026-11-30). So this scanner follows the shell's quotes (`'...'`, `"..."`, a backslash) and cuts
only at an unquoted `&&`, `||`, `;`, `&`, `|`, `(`, `)`, `$(`, a backquote and a new line. An
unquoted `#` that starts a word drops the rest of its line, as bash does: `echo ready # ; TEST`
runs no TEST. The `&` of a redirection (`2>&1`, `&>log`) is no cut, and a backslash
before a new line joins two lines. Each word is then unquoted with `shlex.split`.

It knows no keyword, group or other syntax of the shell: `if`, `{` and `!` stay words of their
part.
"""

import re
import shlex

# A word: where it starts in the line, and its text, whose quotes `unquoted` takes away.
type Word = tuple[int, str]
type Part = list[Word]

# One token of the line, by the first group that matches at its place: a backslash before a new
# line, the text of a word, a cut, a comment, a gap between two words, and a `#` inside a word.
TOKEN = re.compile(
    r"""
    (?P<join>\\\n)
  | (?P<word>[<>]&?|&>|'[^']*'?|"(?:[^"\\]|\\.)*"?|\\.?|\$(?!\()|[^\s'"\\;&|()`$\#<>]+)
  | (?P<cut>&&|\|\||\$\(|[;&|()`\n])
  | (?P<note>(?<![^\s;&|()`])\#[^\n]*)
  | (?P<gap>[^\S\n]+)
  | (?P<hash>\#)
    """,
    re.VERBOSE | re.DOTALL,
)
# The groups whose text is part of a word.
WORDS = frozenset(("word", "hash"))


def parts(line: str) -> list[Part]:
    """The simple commands of `line`, each with at least one word; ValueError for a word whose
    quote does not close."""
    found: list[Part] = [[]]
    joined = False
    for match in TOKEN.finditer(line):
        kind = match.lastgroup
        if kind == "cut":
            found.append([])
        elif kind in WORDS:
            grown(found[-1], match, joined=joined)
        if kind != "join":
            joined = kind in WORDS
    return [unquoted(part) for part in found if part]


def grown(part: Part, match: re.Match[str], *, joined: bool) -> None:
    """Add the text of `match` to `part`: to its last word when no gap came between them, else
    as a new word."""
    if joined and part:
        at, raw = part.pop()
        part.append((at, f"{raw}{match.group()}"))
    else:
        part.append((match.start(), match.group()))


def unquoted(part: Part) -> Part:
    """The words of `part` as the shell gives them to the command, their quotes taken away."""
    return [(at, value_of(raw)) for at, raw in part]


def value_of(raw: str) -> str:
    """The word `raw` as the shell gives it to the command."""
    return "".join(shlex.split(raw))
