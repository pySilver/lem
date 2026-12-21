"""The folder that the shell runs each command of a test's line in, for the manager's question.

The words are those of each part of the line and of a literal shell wrapper's text
(`test_runs.runs`). A part after a literal `cd DIR` inside the tree runs in DIR, but only in the
shell that ran the `cd`: a subshell `( ... )`, `$( ... )` or between backquotes gives back the
folder it started in at its end, and a `cd` beside a pipe, or before a `&`, runs in a subshell of
its own and moves nothing. A wrapper's text starts in the wrapper's folder and moves no part
after it. A `cd` that only a branch of the line runs (after `then`, `else` or `do`) leaves the
folder of every later part unknown, so the line is refused.
"""

import itertools
import shlex
from typing import TYPE_CHECKING

from lem.hooks import shell_parts, test_runs
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

type Asked = tuple[str, Path]
# Where the test starts and the tree under test, which a `cd` may not leave.
type Tree = tuple[Path, Path]
# The cut that opened a subshell (none for the line's own shell), and the folder it is in.
type Opened = tuple[str, Path]
# Where a cut of a line starts (`&&`, `|`, `(` and the rest of `shell_parts.TOKEN`), and its text.
type Cut = tuple[int, str]
# Where the part before a part starts, and where that part starts.
type Bound = tuple[int, int]
# A part of a line, the cuts between it and the part before it, and whether a `cd` in it runs
# in the line's own shell.
type Placed = tuple[shell_parts.Part, list[str], bool]

CD = "cd"
CUT = "cut"
# The cuts that open a subshell, and each with the cut that closes it.
OPENS = frozenset(("(", "$(", "`"))
CLOSES = frozenset((("(", ")"), ("$(", ")"), ("`", "`")))
PIPE = "|"
# The cuts after a command that run it in a subshell of its own.
OWN_SHELL = frozenset((PIPE, "&"))
# The words before a `cd` that run it in the line's shell each time the shell gets there, and
# those after which only a branch of the line runs it.
GROUPS = frozenset(("{", "!", "if", "while", "until"))
BRANCHES = frozenset(("then", "elif", "else", "do"))
LEADS = GROUPS | BRANCHES
# What makes the folder of a `cd` unknown before the shell runs it.
UNKNOWN = frozenset("$`")


class Shell:
    """The folder of the line's shell and of each subshell open at a point of the line."""

    def __init__(self, here: Path, tree: Tree) -> None:
        self.opened: list[Opened] = [("", here)]
        self.tree = tree

    @property
    def here(self) -> Path:
        """The folder of the shell that runs the next part."""
        return self.opened[-1][1]

    def cuts(self, cuts: list[str]) -> None:
        """Open a subshell in the folder of its shell, or close the last one, at each of `cuts`."""
        for cut in cuts:
            if (self.opened[-1][0], cut) in CLOSES:
                self.opened.pop()
            elif cut in OPENS:
                self.opened.append((cut, self.here))

    def cd(self, args: list[str]) -> None:
        """Move the folder of the shell that runs `cd ARGS`."""
        opener, here = self.opened.pop()
        self.opened.append((opener, moved(args, here, self.tree)))


def asked(command: Sequence[str], start: Path, root: Path) -> Iterator[Asked]:
    """Each command word of `command`, with the folder its part runs in. One word is a line for
    the shell, as the run gives it to `/bin/sh -c`; more are the program's own words."""
    single = len(command) == 1
    line = command[0] if single else shlex.join(command)
    return iter(walked(line, start, (start, root), outer=True))


def walked(line: str, here: Path, tree: Tree, *, outer: bool) -> list[Asked]:
    """The command word of each part of `line` that is no `cd`, with its folder from `here`;
    with `outer`, also those of a literal shell wrapper's text, from the wrapper's folder."""
    words: list[Asked] = []
    for part, folder in folders(line, here, tree):
        run = test_runs.program(test_runs.words_of(part))
        if run:
            words.append((run[0], folder))
        text = wrapped(line, part) if outer else None
        if text is not None:
            words.extend(walked(text, folder, tree, outer=False))
    return words


def folders(
    line: str, here: Path, tree: Tree
) -> Iterator[tuple[shell_parts.Part, Path]]:
    """Each part of `line` that is no `cd`, with the folder the shell runs it in from `here`."""
    shell = Shell(here, tree)
    for part, before, alone in placed(line):
        shell.cuts(before)
        args = cd_args(test_runs.program(test_runs.words_of(part)), shell.here)
        if args is None:
            yield part, shell.here
        elif alone:
            shell.cd(args)


def placed(line: str) -> list[Placed]:
    """Each part of `line` with the cuts before it, and whether a `cd` there runs in the line's
    shell; none when a quote does not close."""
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
    """Each cut of `line`, with where it starts, in their order."""
    matches = shell_parts.tokens(line)
    return [
        (match.start(), match.group()) for match in matches if match.lastgroup == CUT
    ]


def around(cuts: list[Cut], part: shell_parts.Part, bound: Bound) -> Placed:
    """`part`, which starts at the end of `bound`, with the cuts of `bound` before it."""
    low, high = bound
    before = [cut for at, cut in cuts if low < at < high]
    return part, before, alone(before, next_cut(cuts, high))


def next_cut(cuts: list[Cut], high: int) -> str | None:
    """The first of `cuts` after `high`; None at the end of the line."""
    return next((cut for at, cut in cuts if at > high), None)


def alone(before: list[str], after: str | None) -> bool:
    """Whether a `cd` between the cuts `before` and `after` runs in the line's own shell: no
    pipe on either side, and no `&` after it."""
    piped = before[-1:] == [PIPE]
    return not piped and after not in OWN_SHELL


def cd_args(run: list[str], here: Path) -> list[str] | None:
    """The words after `cd` when `run` is a `cd`, past `{`, `!`, `if` and the like; None for
    another command; Refusal `worker-tool` for a `cd` that only a branch of the line runs."""
    lead = list(itertools.takewhile(LEADS.__contains__, run))
    rest = run[len(lead) :]
    if rest[:1] != [CD]:
        return None
    if BRANCHES.intersection(lead):
        raise Refusal(
            "worker-tool",
            f"the parts after `{shlex.join(rest)}` in {here} run in a folder that only the "
            "branch the shell takes can tell",
            "run the part in each folder as its own command",
        )
    return rest[1:]


def wrapped(line: str, part: shell_parts.Part) -> str | None:
    """The command text of the literal shell wrapper that `part` of `line` runs; None when it
    runs none, or its text is opaque (`test_runs.text_parts`)."""
    words = test_runs.words_of(part)
    at = len(words) - len(test_runs.program(words))
    text = test_runs.command_text(line, part, at)
    return None if text is None or test_runs.OPAQUE.search(text) else text


def moved(args: list[str], here: Path, tree: Tree) -> Path:
    """The folder `cd ARGS` moves to from `here`; the start when the shell alone can tell it,
    or when it is outside the tree."""
    start, root = tree
    if len(args) != 1 or UNKNOWN.intersection(args[0]):
        return start
    target = (here / args[0]).resolve()
    return target if target.is_dir() and target.is_relative_to(root) else start
