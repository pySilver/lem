"""Cut a shell line into commands with word positions so the fence can prefix each test.
`shlex` with `punctuation_chars=True` drops a newline and treats a quoted semicolon
as a cut (checked 2026-11-30). Cut only outside quotes, skip comments and here-document
bodies, join escaped newlines and keep redirections whole. Then `shlex.split` unquotes
each word. Shell keywords stay words.

A command inside double quotes has quotes and here-documents of its own. A quote in
the body could make the fence read data as commands. So the fence takes no parts
from such a line and misses tests inside it. The reach hook uses `read`: the quoted
word stays in the outer command and the inner command gets a line of its own.
"""

import re
import shlex
from bisect import bisect
from itertools import pairwise

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator

# A word: where it starts in the line, and its text, whose quotes `unquoted` takes away.
type Word = tuple[int, str]
type Part = list[Word]
# A simple command, with the shell code inside each of its double-quoted words that holds some.
type Coded = tuple[Part, list[str]]

# One token of the line, by the first group that matches at its place: a backslash before a new
# line, the start of a here-document with its word (`end`), the text of a word, a cut, a comment,
# a gap between two words, and a `#` inside a word.
TOKEN = re.compile(
    r"""
    (?P<join>\\\n)
  | (?P<here>(?<!<)<<(?!<)-?[^\S\n]*(?P<end>(?:'[^']*'|"(?:[^"\\]|\\.)*"|\\.|[^\s'"\\;&|()`<>])+))
  | (?P<word>[<>]&?|&>|'[^']*'?|"(?:[^"\\]|\\.)*"?|\\.?|\$(?!\()|[^\s'"\\;&|()`$\#<>]+)
  | (?P<cut>&&|\|\||\$\(|[;&|()`\n])
  | (?P<note>(?<![^\s;&|()`])\#[^\n]*)
  | (?P<gap>[^\S\n]+)
  | (?P<hash>\#)
    """,
    re.VERBOSE | re.DOTALL,
)
# The groups whose text is part of a word.
WORDS = frozenset(("word", "hash", "here"))
# The start of a here-document whose body keeps its leading tabs out of its end line.
DASHED = "<<-"
# Shell code inside a double-quoted word, which this scanner does not follow: a `$(` or a
# backtick with no odd run of backslashes right before it, as Bash reads it.
QUOTED_CODE = re.compile(r'^"(?:[^\\$`]|\\.|\$(?!\())*(?:\$\(|`)', re.DOTALL)
# Inside a double-quoted word, a backslash with the character it escapes, or a live mark of code.
MARKS = re.compile(r"\\.|(?P<mark>\$\(|`)", re.DOTALL)
# The start of a command's output inside a word.
OPENED = "$("
# A piece of a word: a single-quoted text, a double-quoted text, a backslash with its
# character, or other text.
PIECES = re.compile(r'\'[^\']*\'?|"(?:[^"\\]|\\.)*"?|\\.?|[^\'"\\]+', re.DOTALL)
# Inside a double-quoted text, a backslash with the character it escapes: the first group keeps
# both, and the second is a `$` or a backquote, whose backslash Bash takes away and `shlex` keeps.
ESCAPED = re.compile(r"(\\[^$`])|\\([$`])", re.DOTALL)


def parts(line: str) -> list[Part]:
    """The simple commands of `line`, each with at least one word; none when a double-quoted
    word holds shell code; ValueError for a word whose quote does not close."""
    found = read(line)
    if any(codes for _, codes in found):
        return []
    return [part for part, _ in found]


def read(line: str) -> list[Coded]:
    """The simple commands of `line`, each with at least one word, and with the shell code
    inside each of its double-quoted words that holds some, each a line of its own: the reach
    hook reads such a word as one word of its command (`git commit -m "$(cat <<'EOF' ...)"`) and
    its code by the same rule, in the folder its command runs in; ValueError for a word whose
    quote does not close."""
    found: list[Coded] = [([], [])]
    joined = False
    for match in tokens(line):
        kind = match.lastgroup
        if kind == "word" and QUOTED_CODE.match(match.group()):
            found[-1][1].extend(code_of(match.group()))
        if kind == "cut":
            found.append(([], []))
        elif kind in WORDS:
            grown(found[-1][0], match, joined=joined)
        if kind != "join":
            joined = kind in WORDS
    return kept(found)


def kept(found: list[Coded]) -> list[Coded]:
    """The commands of `found` that have a word, each word unquoted."""
    return [(unquoted(part), codes) for part, codes in found if part]


def code_of(word: str) -> list[str]:
    """The shell code of the live marks of the double-quoted word `word`, each a line of its own,
    since Bash runs each in a subshell of its own: from its first live `$(` outside every
    backquote span to its last `)`, and each text between two live backquotes outside that
    text. A mark inside a span or inside the `$(...)` text is read when that text is read."""
    inner = word[1:].removesuffix('"')
    ticks = live(inner, "`")
    # A `$(` with an odd number of live backquotes before it is inside a span.
    starts = live(inner, OPENED)
    opened = [at for at in starts if not bisect(ticks, at) % 2]
    if not opened:
        return spans(inner, ticks)
    return around(inner, ticks, opened[0])


def live(inner: str, mark: str) -> list[int]:
    """Where `mark` starts in `inner` with no odd run of backslashes right before it."""
    marks = MARKS.finditer(inner)
    return [found.start() for found in marks if found["mark"] == mark]


def around(inner: str, ticks: list[int], start: int) -> list[str]:
    """The code of `inner` whose `$(` is at `start`: the text of each pair of `ticks` outside
    it, then the text of the `$(...)` itself."""
    body = start + len(OPENED)
    code = closed(inner[body:])
    end = body + len(code)
    outside = [at for at in ticks if not start < at < end]
    return [*spans(inner, outside), code]


def spans(inner: str, ticks: list[int]) -> list[str]:
    """The texts of `inner` between the backquotes at `ticks`, the first and the second, the
    third and the fourth; a last one with no end runs to the end of `inner`."""
    edges = pairwise((-1, *ticks, len(inner)))
    texts = [inner[after + 1 : before] for after, before in edges]
    return texts[1::2]


def closed(code: str) -> str:
    """`code` up to its last `)`, which closes the `$(` before it; all of it with none."""
    head, end, _ = code.rpartition(")")
    return head if end else code


def tokens(line: str) -> Iterator[re.Match[str]]:
    """The tokens of `line` in their order, past the body of each here-document."""
    ends: list[re.Pattern[str]] = []
    at = 0
    while True:
        match = TOKEN.search(line, at)
        if match is None:
            return
        yield match
        at = match.end()
        if match.lastgroup == "here":
            ends.append(end_line(match))
        elif match.group() == "\n" and ends:
            at = past_bodies(line, at, ends)
            ends.clear()


def end_line(match: re.Match[str]) -> re.Pattern[str]:
    """The line that ends the body of the here-document `match` starts."""
    tabs = r"\t*" if match.group().startswith(DASHED) else ""
    word = re.escape(value_of(match.group("end")))
    return re.compile(rf"^{tabs}{word}$", re.MULTILINE)


def past_bodies(line: str, at: int, ends: list[re.Pattern[str]]) -> int:
    """Where `line` goes on after the bodies that start at `at`, one for each of `ends` in
    their order; its end when a body has no end line."""
    for end in ends:
        found = end.search(line, at)
        if found is None:
            return len(line)
        at = min(found.end() + 1, len(line))
    return at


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
    """The word `raw` as the shell gives it to the command: `shlex` unquotes it once a `$` or a
    backquote inside double quotes has lost the backslash before it, as in Bash."""
    bared = "".join(map(bare, PIECES.findall(raw)))
    return "".join(shlex.split(bared))


def bare(piece: str) -> str:
    """The piece `piece` of a word, with no backslash before a `$` or a backquote when it is a
    double-quoted text."""
    if piece.startswith('"'):
        return ESCAPED.sub(r"\1\2", piece)
    return piece
