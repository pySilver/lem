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
from types import MappingProxyType

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator

# A word: where it starts in the line, and its text, whose quotes `unquoted` takes away.
type Word = tuple[int, str]
type Part = list[Word]
# A simple command, with the shell code inside each of its double-quoted words that holds some.
type Coded = tuple[Part, list[str]]
type Matches = Iterator[re.Match[str]]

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
TICK = "`"
BRACKET = "("
# What the code after a `$(` opens and ends, by the token that does it: a bracket and a
# backquote span.
OPENS = MappingProxyType({OPENED: BRACKET, BRACKET: BRACKET, TICK: TICK})
ENDS = MappingProxyType({")": BRACKET, TICK: TICK})
# In the code after a `$(`, the tokens that may hide a `)` the line's tokens take for its end:
# a `case`, whose patterns end in a `)`, a `$'...'`, whose backslash escapes a quote, and a
# `${...}` with more than plain text, such as `${x:-)}`. Lem does not follow them. A backslash
# before a new line, which the shell takes away before it reads the word, may split each of them.
DOUBTED = re.compile(
    r"c(?:\\\n)*a(?:\\\n)*s(?:\\\n)*e(?![^\s'\"\\;&|()`$#<>])"
    r"|\$(?:\\\n)*(?:'|\{(?![^{}()'\"`\\$\s]*\}))"
)
UNENDED = "a $(...) inside double quotes whose end Lem cannot tell"
# By its first match from a place after a `$(`: the text up to the last `)`, or to the end with
# none.
SPANNED = re.compile(r".*(?=\))|.*", re.DOTALL)
CUT = "cut"
# A piece of a word: a single-quoted text, a double-quoted text, a backslash with its
# character, or other text.
PIECES = re.compile(r'\'[^\']*\'?|"(?:[^"\\]|\\.)*"?|\\.?|[^\'"\\]+', re.DOTALL)
# Inside a double-quoted text, a backslash with the character it escapes: the first group keeps
# both, and the second is a `$` or a backquote, whose backslash Bash takes away and `shlex` keeps.
ESCAPED = re.compile(r"(\\[^$`])|\\([$`])", re.DOTALL)


def parts(line: str) -> list[Part]:
    """The simple commands of `line`, each with at least one word; none when a double-quoted
    word holds shell code; ValueError for a word whose quote does not close, or whose `$(...)`
    Lem cannot end."""
    found = read(line)
    if any(codes for _, codes in found):
        return []
    return [part for part, _ in found]


def read(line: str) -> list[Coded]:
    """The simple commands of `line`, each with at least one word, and with the shell code
    inside each of its double-quoted words that holds some, each a line of its own: the reach
    hook reads such a word as one word of its command (`git commit -m "$(cat <<'EOF' ...)"`) and
    its code by the same rule, in the folder its command runs in; ValueError as `parts` says."""
    found: list[Coded] = [([], [])]
    joined = False
    opened = False
    for match in tokens(line):
        kind = match.lastgroup
        if kind == "word" and QUOTED_CODE.match(match.group()):
            opened = code_of(match, found[-1][1], opened=opened)
        if kind == CUT:
            found.append(([], []))
        elif kind in WORDS:
            grown(found[-1][0], match, joined=joined)
        if kind != "join":
            joined = kind in WORDS
    return kept(found)


def kept(found: list[Coded]) -> list[Coded]:
    """The commands of `found` that have a word, each word unquoted."""
    return [(unquoted(part), codes) for part, codes in found if part]


def code_of(word: re.Match[str], codes: list[str], *, opened: bool) -> bool:
    """Add to `codes` the code of each live mark of the double-quoted token `word`, a line each:
    a `$(...)` to the `)` that closes it, a backquote span to its end. Once a mark of the line ran
    to its token's end (`opened`), an inner double quote may have cut it, so the text from the
    first live `$(` to the last `)` is a line too. Whether `opened`, or a mark ran to the end."""
    inner = word.group()[1:].removesuffix('"')
    mark = next(live_after(inner, 0, (OPENED,)), None)
    if opened and mark:
        codes.extend(SPANNED.findall(inner, mark.end())[:1])
    at = 0
    while True:
        mark = next(live_after(inner, at, (OPENED, TICK)), None)
        if mark is None:
            return opened or at > len(inner)
        end = ended(inner, mark)
        codes.append(inner[mark.end() : end])
        at = end + 1


def live_after(inner: str, at: int, marks: tuple[str, ...]) -> Matches:
    """Each of `marks` in `inner` from `at` on with no odd run of backslashes right before it."""
    return (found for found in MARKS.finditer(inner, at) if found["mark"] in marks)


def ended(inner: str, mark: re.Match[str]) -> int:
    """Where the code that the live mark `mark` of `inner` starts ends: at the `)` that closes
    its `$(`, or at the next live backquote; at the end of `inner` with none."""
    body = mark.end()
    if mark["mark"] == OPENED:
        return body + closing(inner[body:])
    tick = next(live_after(inner, body, (TICK,)), None)
    return tick.start() if tick else len(inner)


def closing(code: str) -> int:
    """Where the `)` that closes the `$(` before `code` stands in it, as Bash finds it: past
    quotes, comments, here-document bodies, backquote spans and inner brackets; the end of
    `code` with none, all read as code; ValueError as `followed` says."""
    opened: list[str] = []
    for match in tokens(code):
        if match.lastgroup == CUT and match.group() == ")" and not opened:
            return match.start()
        followed(opened, match)
    return len(code)


def followed(opened: list[str], match: re.Match[str]) -> None:
    """Follow the token `match` of the code after a `$(` in `opened`, what is open at it, the
    last opened last; inside a backquote span only its end counts. ValueError at a token where
    `DOUBTED` starts, since Lem cannot tell where that code ends."""
    text = match.group()
    if DOUBTED.match(match.string, match.start()):
        raise ValueError(UNENDED)
    top = opened[-1] if opened else ""
    if ENDS.get(text) == top:
        opened.pop()
    elif top != TICK and text in OPENS:
        opened.append(OPENS[text])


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
