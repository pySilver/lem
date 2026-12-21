"""The folder that the shell runs each command of a test's line in, for the manager's question.

The words are those of each part of the line and of a literal shell wrapper's text
(`test_runs.runs`). A part after a plain `cd DIR`, one word to a folder inside the tree, runs in
DIR, but only in the shell that ran the `cd`: a subshell gives back its folder at its end, and a
wrapper's text moves no part after it. A `cd` that this reading cannot place for certain refuses
the line: any other `cd`, `pushd` or `popd`, one after another word (`env cd`, `CDPATH=x cd`) or
that `command`, `builtin`, `eval` or `exec` runs, one beside a pipe or after `||`, one in a line
with a compound command or a `&`, one after `&&` that a part follows once its list ended, and a
part that sets CDPATH (`export CDPATH=x`), which a later `cd` searches. So
does a part that changes the PATH (`source`, `.`, a word `PATH=`, also behind those four words,
`env -u PATH`, `unset PATH`) or a manager's version variable (`export PYENV_VERSION=x`), or gives
`env` another option than `-u NAME` (`env -i`), since the shell alone can tell which file a word
then runs. A newline right after `&&`, `||` or `|` goes on with the list.
"""

import itertools
import os
import re
import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.hooks import shell_parts, test_runs, wrapper_words
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

type Asked = tuple[str, Path]
# Where a cut of a line starts (`&&`, `|`, `(` and the rest of `shell_parts.TOKEN`), and its text.
type Cut = tuple[int, str]
# Where the part before a part starts, and where that part starts.
type Bound = tuple[int, int]
# A part of a line, the cuts between it and the part before it, and the first cut after its start.
type Placed = tuple[shell_parts.Part, list[str], str | None]

CD = "cd"
CUT = "cut"
# The cuts that open a subshell, and each with the cut that closes it.
OPENS = frozenset(("(", "$(", "`"))
CLOSES = frozenset((("(", ")"), ("$(", ")"), ("`", "`")))
AND = "&&"
NEWLINE = "\n"
# The cuts that end the and-or list of a `cd` after `&&`, past which the shell may not have run it.
ENDS = frozenset((";", NEWLINE, "||"))
PIPE = "|"
# The cuts after which the shell reads on past a newline, as part of the same list.
GOES_ON = frozenset((AND, "||", PIPE))
# The cuts before a `cd` that leave open whether, or in which shell, it runs.
LOOSE = frozenset((PIPE, "||"))
BACKGROUND = "&"
# The words that open or close a compound command at the head of a part.
COMPOUNDS = frozenset(
    (
        "{",
        "}",
        "!",
        "if",
        "then",
        "elif",
        "else",
        "fi",
        "while",
        "until",
        "for",
        "select",
        "do",
        "done",
        "case",
        "esac",
        "function",
    )
)
# What makes the folder of a `cd` unknown before the shell runs it.
UNKNOWN = frozenset("$`")
# The words besides `cd` that move the folder of their shell, and those that may change its PATH.
MOVES = frozenset(("pushd", "popd"))
SOURCES = frozenset(("source", "."))
SETS_PATH = re.compile(r"PATH\+?=")
PATH = "PATH"
# A word that sets the folders a later plain `cd` searches, alone or after `export` and its kin.
SETS_CDPATH = re.compile(r"CDPATH\+?=")
# The shell's words that run the words after them as a command, in the same shell or in place of it.
RUNNERS = frozenset(("command", "builtin", "eval", "exec"))
# The refusal's why and fix for an option before the command that no wrapper reads past, and for
# a change of a variable that picks a tool's version: each with the word, the line and its folder.
OPTION_SAID = (
    (
        "`{word}` in `{line}`, run in {start}, is an option before the command that Lem does "
        "not read, so only the shell can tell which file the command runs"
    ),
    "unset a variable with `env -u NAME` and give no other option before the command",
)
VERSION_SAID = (
    (
        "`{line}`, run in {start}, changes `{word}`, a variable that picks a tool's version, "
        "and Lem asks for that version with the session's environment as it is, so only the "
        "shell can tell which file the command runs"
    ),
    (
        "run the command with no change of `{word}`, and set the tool's version in the "
        "project's version file, such as `.python-version`"
    ),
)


class Opened(msgspec.Struct):
    """A shell open at a point of the line: the cut that opened it (none for the line's own),
    its folder, and a `cd` after `&&` in it, with whether the list of that `cd` has ended."""

    opener: str
    here: Path
    maybe: str = ""
    ended: bool = False


class Shell:
    """The folder of the line's shell and of each subshell open at a point of the line; with
    `loose`, the line holds a compound command or a `&`, and no `cd` in it can be placed."""

    def __init__(self, line: str, here: Path, root: Path, *, loose: bool) -> None:
        self.line = line
        self.start = here
        self.opened = [Opened("", here)]
        self.root = root
        self.loose = loose

    @property
    def here(self) -> Path:
        """The folder of the shell that runs the next part."""
        return self.opened[-1].here

    def place(self, row: Placed) -> Path | None:
        """The folder the part of `row` runs in; None for a `cd`, which moves the folder of
        its shell; Refusal `worker-tool` where this reading cannot place it, or for a part that
        may change the PATH."""
        part, before, after = row
        for cut in before:
            self.cut(cut)
        self.unended()
        run = moving(test_runs.words_of(part), self)
        if run[:1] != [CD]:
            return self.here
        self.cd(run[1:], before[-1:], after)
        return None

    def unended(self) -> None:
        """Refusal `worker-tool` past the ended list of a `cd` after `&&`, in the shell of the
        next part or in any shell around it, which the shell may not have moved."""
        ended = next((shell for shell in self.opened if shell.ended), None)
        if ended is not None:
            raise self.unplaced(ended.maybe)

    def cut(self, cut: str) -> None:
        """Open a subshell, close the last one, or end the list of a `cd` after `&&`."""
        top = self.opened[-1]
        if (top.opener, cut) in CLOSES:
            self.opened.pop()
        elif cut in OPENS:
            self.opened.append(Opened(cut, top.here))
        elif cut in ENDS:
            top.ended = bool(top.maybe)

    def cd(self, args: list[str], before: list[str], after: str | None) -> None:
        """Move the folder of the shell that runs `cd ARGS` between the cut `before`, none at
        a line's start, and `after`; Refusal `worker-tool` where this reading cannot place it."""
        said = shlex.join((CD, *args))
        if self.loose or LOOSE.intersection(before) or after == PIPE:
            raise self.unplaced(said)
        top = self.opened[-1]
        folder = moved(args, top.here, self.root)
        if folder is None:
            raise self.unplaced(said)
        if before == [AND]:
            top.maybe = said
        top.here = folder

    def unplaced(self, cd: str) -> Refusal:
        """The refusal of a line whose `cd` moves the parts after it into a folder that only the
        shell can tell as it runs the line."""
        return Refusal(
            "worker-tool",
            f"`{cd}` in `{self.line}`, run in {self.start}, moves the parts after it into a "
            "folder that only the shell can tell as it runs the line",
            "run the part in each folder as its own command",
        )


def moving(words: list[str], shell: Shell) -> list[str]:
    """`words` from the command they run on, past a compound command's words; Refusal
    `worker-tool` for `pushd` or `popd`, for a `cd` after another word or handed on by a word
    of `RUNNERS` (each blank-split word of theirs, `eval`'s quoted text too), for a part that
    sets CDPATH, and for one that `changing` refuses."""
    plain = list(itertools.dropwhile(COMPOUNDS.__contains__, words))
    run = test_runs.program(plain)
    named = run[:1]
    if RUNNERS.intersection(named):
        named = " ".join(run).split()
    behind = CD in named and named != plain[:1]
    if behind or MOVES.intersection(named):
        raise shell.unplaced(shlex.join(run))
    if any(map(SETS_CDPATH.match, (*words, *named))):
        raise shell.unplaced(shlex.join(words))
    changing(words, plain, named, shell)
    return run


def changing(
    words: list[str], plain: list[str], named: list[str], shell: Shell
) -> None:
    """Refusal `worker-tool` for a part whose words change the environment of its command, or
    the PATH of the parts after it, where only the shell can tell which file a word then runs:
    a word that `wrapper_words.unread` names in `plain`, its words past a compound command's,
    and `source`, `.` or a word that sets the PATH among `words` or the words `named`."""
    unread = wrapper_words.unread(plain)
    if unread is not None and unread != PATH:
        said = OPTION_SAID if unread.startswith(wrapper_words.OPTION) else VERSION_SAID
        why, fix = (
            text.format(word=unread, line=shell.line, start=shell.start)
            for text in said
        )
        raise Refusal("worker-tool", why, fix)
    sets_path = any(map(SETS_PATH.match, (*words, *named)))
    if unread is None and SOURCES.isdisjoint(named) and not sets_path:
        return
    raise Refusal(
        "worker-tool",
        f"`{shlex.join(words)}` in `{shell.line}`, run in {shell.start}, may change the PATH "
        "of the parts after it, and only the shell can tell which file their words then run",
        "name each command by its path, such as `.venv/bin/pytest` for the project's "
        "virtual environment, in place of a change of the PATH in the line",
    )


def asked(command: Sequence[str], start: Path, root: Path) -> Iterator[Asked]:
    """Each command word of `command`, with the folder its part runs in. One word is a line for
    the shell, as the run gives it to `/bin/sh -c`; more are the program's own words."""
    single = len(command) == 1
    line = command[0] if single else shlex.join(command)
    return iter(walked(line, start, root, outer=True))


def walked(line: str, here: Path, root: Path, *, outer: bool) -> list[Asked]:
    """The command word of each part of `line` that is no `cd`, with its folder from `here`;
    with `outer`, also those of a literal shell wrapper's text, from the wrapper's folder."""
    words: list[Asked] = []
    for part, folder in folders(line, here, root):
        run = test_runs.program(test_runs.words_of(part))
        if run:
            words.append((run[0], folder))
        text = wrapped(line, part) if outer else None
        if text is not None:
            words.extend(walked(text, folder, root, outer=False))
    return words


def folders(
    line: str, here: Path, root: Path
) -> Iterator[tuple[shell_parts.Part, Path]]:
    """Each part of `line` that is no `cd`, with the folder the shell runs it in from `here`;
    Refusal `worker-tool` for a `cd` that this reading cannot place, or a change of the PATH."""
    rows = placed(line)
    shell = Shell(line, here, root, loose=compound(line, rows))
    for row in rows:
        folder = shell.place(row)
        if folder is not None:
            yield row[0], folder


def placed(line: str) -> list[Placed]:
    """Each part of `line` with the cuts before it and the first cut after its start; none when
    a quote does not close."""
    try:
        found = shell_parts.parts(line)
    except ValueError:
        return []
    cuts = cuts_of(line)
    rows = zip(found, bounds_of(found), strict=True)
    return [around(cuts, part, bound) for part, bound in rows]


def bounds_of(found: list[shell_parts.Part]) -> Iterator[Bound]:
    """Where the part before each of `found` starts, and where that part starts."""
    starts = [part[0][0] for part in found]
    return itertools.pairwise((-1, *starts))


def cuts_of(line: str) -> list[Cut]:
    """Each cut of `line`, with where it starts, in their order; a newline after `&&`, `||` or
    `|` with no word between them, a comment's too, is none, since the list goes on past it."""
    cuts: list[Cut] = []
    worded = False
    for match in shell_parts.tokens(line):
        cut = match.group() if match.lastgroup == CUT else None
        if cut is not None and not goes_on(cuts, cut, worded=worded):
            cuts.append((match.start(), cut))
        if cut is not None or match.lastgroup in shell_parts.WORDS:
            worded = cut is None
    return cuts


def goes_on(cuts: list[Cut], cut: str, *, worded: bool) -> bool:
    """Whether `cut` is a newline that goes on with the list of the last of `cuts`, an `&&`,
    `||` or `|` with no word after it (`worded`)."""
    last = cuts[-1][1] if cuts else None
    return cut == NEWLINE and not worded and last in GOES_ON


def around(cuts: list[Cut], part: shell_parts.Part, bound: Bound) -> Placed:
    """`part`, which starts at the end of `bound`, with the cuts of `bound` before it and the
    first cut after its start; None at the end of the line."""
    low, high = bound
    before = [cut for at, cut in cuts if low < at < high]
    return (
        part,
        before,
        next((cut for at, cut in cuts if at > high), None),
    )


def compound(line: str, rows: list[Placed]) -> bool:
    """Whether `line` holds a compound command or a list that `&` runs in a subshell of its
    own, in which the shell alone can tell the folder a `cd` moves."""
    words = (test_runs.words_of(part) for part, _, _ in rows)
    heads = {run[0] for run in map(test_runs.program, words) if run}
    cuts = {cut for _, cut in cuts_of(line)}
    return BACKGROUND in cuts or not COMPOUNDS.isdisjoint(heads)


def wrapped(line: str, part: shell_parts.Part) -> str | None:
    """The command text of the literal shell wrapper that `part` of `line` runs; None when it
    runs none, or its text is opaque (`test_runs.text_parts`)."""
    words = test_runs.words_of(part)
    at = len(words) - len(test_runs.program(words))
    text = test_runs.command_text(line, part, at)
    return None if text is None or test_runs.OPAQUE.search(text) else text


def moved(args: list[str], here: Path, root: Path) -> Path | None:
    """The folder a plain `cd DIR` moves to from `here`, by the path as the shell keeps it (`..`
    takes back a link's own name); None for any other `cd`, or a DIR that is no folder inside the
    tree `root`, where only the shell can tell the folder."""
    if len(args) != 1:
        return None
    named = args[0]
    if named.startswith("-") or UNKNOWN.intersection(named):
        return None
    target = Path(os.path.normpath(here / named))
    inside = target.resolve().is_relative_to(root)
    return target if target.is_dir() and inside else None
