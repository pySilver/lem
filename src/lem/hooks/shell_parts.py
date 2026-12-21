"""Cut a shell line into commands with word positions so the fence can prefix each test.
`shlex` with `punctuation_chars=True` drops a newline and treats a quoted semicolon
as a cut (checked 2026-11-30). Cut only outside quotes, skip comments and here-document
bodies, join escaped newlines and keep redirections whole. Then `shlex.split` unquotes
each word. Shell keywords stay words.

A command inside double quotes has quotes and here-documents of its own. A quote in
the body could make the fence read data as commands. So the fence takes no parts
from such a line and misses tests inside it. The reach hook uses `runs`: the quoted
word stays in the outer command, the inner command gets a line of its own, and each
command comes with the child shells it runs in (`Scan`), for its folder.
A line with no live `$(` or backtick, each one escaped by an odd run of backslashes,
holds no code: its escaped marks are plain text, as Bash reads them.
"""

import re
import shlex

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator

# A word: where it starts in the line, and its text, whose quotes `unquoted` takes away.
type Word = tuple[int, str]
type Part = list[Word]
# A simple command, with the shell code inside each of its double-quoted words that holds some.
type Coded = tuple[Part, list[str]]
# Where a command runs: the number of each child shell open around it, outermost first (none in
# the line's own shell), or None from the command that the first mark of a line whose child
# shells do not pair ends on; and the number of the substitution that a `$(` or a backtick right
# after its words opens, 0 for none.
type Scope = tuple[tuple[int, ...] | None, int]
# A simple command of `Scan`, with its code in double quotes and its `Scope`.
type Run = tuple[Part, list[str], Scope]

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
# Shell code inside a double-quoted word, which this scanner does not follow.
QUOTED_CODE = re.compile(r'^".*(?:\$\(|`)', re.DOTALL)
# A double-quoted word with a `$(` or a backtick that no odd run of backslashes right before it
# makes plain text, as Bash reads it.
LIVE = re.compile(r'^"(?:[^\\$`]|\\.|\$(?!\())*(?:\$\(|`)', re.DOTALL)
# The start of a command's output inside a word.
OPENED = "$("
TICK = "`"
# The cuts that start shell code outside quotes.
OPENERS = frozenset((OPENED, TICK))
# The cuts that open a child shell, and the cut that closes a group or a `$(`.
MARKS = frozenset(("(", *OPENERS))
CLOSE = ")"
# Each opener with the cut that closes it.
PAIRS = frozenset((("(", CLOSE), (OPENED, CLOSE), (TICK, TICK)))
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
    hook, through `runs`, reads such a word as one word of its command and its code by the same
    rule (`git commit -m "$(cat <<'EOF' ...)"`), in the folder its command runs in; no code when
    the line holds no live mark (`live`); ValueError for a word whose quote does not close."""
    return [(part, codes) for part, codes, _ in runs(line)]


def runs(line: str) -> list[Run]:
    """The commands of `read`, each with its `Scope`, from the same pass over the tokens."""
    scan = Scan()
    joined = False
    coded = live(line)
    for match in tokens(line):
        kind = match.lastgroup
        if coded and kind == "word" and QUOTED_CODE.match(match.group()):
            scan.code(match.group())
        if kind == "cut":
            scan.cut(match.group())
        elif kind in WORDS:
            scan.grow(match, joined=joined)
        if kind != "join":
            joined = kind in WORDS
    return scan.runs()


class Scan:
    """The commands of a line, each with the child shells it runs in and the substitution its
    words end in (`Scope`). A `(`, an unquoted `$(` or a backtick opens a child shell, and a `)`
    or a backtick closes the one it pairs with (`PAIRS`); a `)` of a `case` pattern can close
    the wrong one, so in a line whose ends do not pair the shells are untold past its first mark."""

    def __init__(self) -> None:
        self.found: list[Coded] = [([], [])]
        self.shells: list[tuple[int, ...]] = [()]
        self.opens = [0]
        self.opened: list[tuple[str, int]] = []
        self.first = 0
        self.paired = True

    def code(self, word: str) -> None:
        """Add the shell code of the double-quoted word `word` to the last command."""
        self.found[-1][1].append(code_of(word))

    def grow(self, match: re.Match[str], *, joined: bool) -> None:
        """Add the text of `match` to the last command, as `grown` says."""
        grown(self.found[-1][0], match, joined=joined)

    def cut(self, cut: str) -> None:
        """End the last command at the cut `cut`, open or close a child shell by it, and start
        the next command in the child shells then open, each named by that command's index."""
        top = self.opened[-1][0] if self.opened else ""
        if (top, cut) in PAIRS:
            self.opened.pop()
        elif cut in MARKS:
            self.open(cut, len(self.found))
        elif cut == CLOSE:
            self.paired = False
        self.found.append(([], []))
        self.shells.append(tuple(shell for _, shell in self.opened))
        self.opens.append(0)

    def open(self, cut: str, shell: int) -> None:
        """Open the child shell `shell` by the cut `cut`, which ends the last command."""
        self.first = self.first or shell
        self.opened.append((cut, shell))
        if cut in OPENERS:
            self.opens[-1] = shell

    def runs(self) -> list[Run]:
        """The commands that have a word, each word unquoted, with its `Scope`; in a line whose
        child shells do not pair, no shells from the command the line's first mark ends on."""
        untold = self.first - 1 if self.first else len(self.found)
        if self.paired and not self.opened:
            untold = len(self.found)
        return [
            (unquoted(part), codes, self.scope(at, untold))
            for at, (part, codes) in enumerate(self.found)
            if part
        ]

    def scope(self, at: int, untold: int) -> Scope:
        """The `Scope` of the command at `at`, with no shells from the command `untold` on."""
        shells = self.shells[at] if at < untold else None
        return shells, self.opens[at]


def live(line: str) -> bool:
    """Whether a token of `line` starts shell code: a `$(` or a backtick outside quotes, or one
    in a double-quoted word with no odd run of backslashes right before it. With none, each
    escaped mark is plain text; with one, each double-quoted word that `QUOTED_CODE` takes gives
    its `code_of`, escaped marks too."""
    return any(map(opens, tokens(line)))


def opens(match: re.Match[str]) -> bool:
    """Whether the token `match` starts shell code, by `live`'s rule."""
    if match.lastgroup == "cut":
        return match.group() in OPENERS
    return match.lastgroup == "word" and bool(LIVE.match(match.group()))


def code_of(word: str) -> str:
    """The shell code inside the double-quoted word `word`: from its first `$(` to its last
    `)`, or each text between two backquotes, a line each."""
    inner = word[1:].removesuffix('"')
    start = inner.find(OPENED)
    if start < 0:
        return "\n".join(inner.split("`")[1::2])
    return closed(inner[start + len(OPENED) :])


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
