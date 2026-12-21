"""A Bash line as the reach hook reads it: each simple command, past its `NAME=value` words, the
wrappers of `wrapper_words` and the shell's own words before a command (`if`, `then`, `do`, `!`,
`{` and the like), with the folder it runs in.

The folder is the event's `cwd`, moved by each `cd` before the command in its own shell: a group,
an unquoted `$(` and a backtick span start in their parent's folder and give it back at their end.
A folder it cannot tell is None (`Folders`), which `reach_git` refuses for a change. A
double-quoted word that holds shell code is one word of its command, and its code is read as a
line of its own (`shell_parts.runs`) from the folder its command starts in, as is the code of
`sh -c`, `bash -c`, `zsh -c` and `eval`. A line the reading cannot split (a quote that does not
close) that names `git`, `gh` or `lem` is refused as not known.
"""

import re

from lem.hooks import reach_gh, reach_git, reach_owner, reach_place, shell_parts
from lem.hooks import wrapper_words as wrappers

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

type Command = tuple[list[str], str | None]
# The program words of a command, none for a `cd`, with the code of its double-quoted words and
# the folder it starts in.
type Placed = tuple[list[str], list[str], str | None]

SHELLS = ("sh", "bash", "zsh", "dash")
COMMAND_OPTION = re.compile(r"-[a-zA-Z]*c[a-zA-Z]*\Z")
SHELL_VALUED = frozenset(("-o", "+o", "-O", "+O", "--rcfile", "--init-file"))
EVAL = "eval"
MOVES = ("cd", "pushd")
# Words before a command that only run it.
RUNS = frozenset(("command", "exec", "nohup"))
# The shell's own words that may stand before a command in its part (`shell_parts` cuts at `;`,
# `&&`, `||` and a new line, so `if git push; then echo; fi` gives the part `if git push`).
RESERVED = frozenset(("if", "then", "else", "elif", "while", "until", "do", "!", "{"))
HOME = "~"
NAMED = re.compile(r"\b(?:git|gh|lem)\b")
UNREAD = (
    "Lem refused this command: Lem cannot read the line (a quote that does not close), and it "
    "names git, gh or lem. Write the command in plain words, and put a long text in a file "
    "(`git commit -F FILE`)."
)


def refusal(
    line: str,
    cwd: str | None,
    task: reach_place.Task | None,
    environ: Mapping[str, str],
) -> str | None:
    """Why the Bash line `line`, run in the folder `cwd`, is refused; None when it goes
    through. OSError when a file of git or git itself does not answer."""
    try:
        found = list(commands(line, cwd))
    except ValueError:
        return UNREAD if NAMED.search(line) else None
    for words, place in found:
        said = one(words, place, task, environ)
        if said:
            return said
    return None


def in_his_name(line: str) -> bool:
    """Whether a command of the Bash line `line` acts in the owner's name; a line that does
    not split is `refusal`'s."""
    try:
        found = list(commands(line, None))
    except ValueError:
        return False
    return any(reach_owner.in_his_name(words) for words, _ in found)


def one(
    words: list[str],
    place: str | None,
    task: reach_place.Task | None,
    environ: Mapping[str, str],
) -> str | None:
    """Why the one command of `words` is refused; None when it goes through."""
    if wrappers.same(words[0], "git"):
        return reach_git.refusal(words[1:], place, task, environ)
    if wrappers.same(words[0], "gh"):
        return reach_gh.refusal(words[1:])
    return None


def commands(line: str, place: str | None) -> Iterator[Command]:
    """Each simple command of `line` with the folder it runs in, starting from `place` and
    moved by each `cd` of its own shell (`Folders`); ValueError when the line does not split."""
    for words, codes, here in Folders(place).placed(line):
        for code in codes:
            yield from commands(code, here)
        if words:
            yield words, here
            yield from inner(words, here)


class Folders:
    """The folder of a line's own shell and of each of its child shells (`shell_parts.Scope`): a
    child starts in its parent's folder, and a `cd` moves its own shell's only. A `cd` that a
    substitution ends moves to that substitution's output, so its shell has no folder once the
    substitution ends. Where the shells do not pair, a `cd` from the command that the line's
    first mark ends on leaves every later command with no folder."""

    def __init__(self, place: str | None) -> None:
        self.of: dict[int, str | None] = {0: place}
        self.waits: dict[int, int] = {}
        self.doubt = False

    def placed(self, line: str) -> Iterator[Placed]:
        """The program words of each command of `line`, none for a `cd`, which moves its shell,
        with the code of its double-quoted words and the folder it starts in."""
        for part, codes, scope in shell_parts.runs(line):
            here = self.enter(scope)
            words = program_words(part)
            if runs(words, MOVES):
                self.move(scope, after(words, words[0]))
                words = []
            yield words, codes, here

    def enter(self, scope: shell_parts.Scope) -> str | None:
        """The folder of the innermost shell of `scope`, past each substitution that ended."""
        shells, _ = scope
        if shells is None:
            return None if self.doubt else self.of[0]
        for ended in self.waits.keys() - set(shells):
            own = self.waits.pop(ended)
            self.of[own] = None
        parent = 0
        for shell in shells:
            self.of.setdefault(shell, self.of[parent])
            parent = shell
        return self.of[parent]

    def move(self, scope: shell_parts.Scope, named: str) -> None:
        """Move the folder of the shell of `scope` to the folder `named`, the home folder for
        none, or to the output of the substitution that ends the `cd`'s words."""
        shells, opens = scope
        if shells is None:
            self.doubt = True
            return
        own = shells[-1] if shells else 0
        if opens:
            self.waits[opens] = own
        else:
            base = self.of[own]
            self.of[own] = reach_place.folder(base, named or HOME)


def inner(words: Sequence[str], place: str | None) -> Iterator[Command]:
    """The commands of the shell code that `words` run: `eval`'s words, and the word after a
    shell's `-c`."""
    if words[0] == EVAL:
        yield from commands(" ".join(words[1:]), place)
    elif runs(words, SHELLS):
        code = shell_code(words[1:])
        if code:
            yield from commands(code, place)


def shell_code(args: Sequence[str]) -> str:
    """The command of a shell's `-c`, alone or among short options such as `-lc`. Words
    after a script name are arguments of the script."""
    rest = iter(args)
    for word in rest:
        if COMMAND_OPTION.fullmatch(word):
            return next(rest, "")
        if word in {"--", "-"} or not word.startswith(("-", "+")):
            break
        if word in SHELL_VALUED:
            next(rest, None)
    return ""


def runs(words: Sequence[str], programs: Sequence[str]) -> bool:
    """Whether `words` run one of `programs`."""
    program = "".join(words[:1])
    return any(wrappers.same(program, name) for name in programs)


def after(words: Sequence[str], word: str) -> str:
    """The word after the first `word` in `words`; an empty one when none follows."""
    at = words.index(word) + 1
    return "".join(words[at : at + 1])


def program_words(part: shell_parts.Part) -> list[str]:
    """The words of `part` from the program they run: past `NAME=value` words, the wrappers
    and the words that only run a command."""
    words = [word for _, word in part]
    at = -1
    moved = 0
    while moved != at:
        at = moved
        moved = past(words, at)
    return words[at:]


def past(words: list[str], at: int) -> int:
    """Where the command at `at` begins past the shell's own words, its `NAME=value` words and
    one wrapper."""
    while at < len(words) and (
        words[at] in RESERVED or wrappers.ASSIGNMENT.match(words[at])
    ):
        at += 1
    at = wrappers.past(words, at)
    word = "".join(words[at : at + 1])
    return at + int(word in RUNS)
