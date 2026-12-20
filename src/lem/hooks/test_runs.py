"""Which parts of a shell line are test runs, and the same line with `lem fence -- ` before each.

A part is a test run when its words, past leading `NAME=value` words and the wrapper words
`timeout N`, `time` and `env NAME=VALUE` (`wrapper_words.py`), begin with the words of an entry
of `[checks] tests`, or when it is one literal shell wrapper (`bash`, `sh` or `zsh`, an option
word with `c`, and a command text with no `$`, backtick or here-document) and a part of its text
is one by the same rule. The entry's first word also matches an absolute path that ends in `/`
and that word, and the same word after `./`, since a builder writes both. A part that runs `lem`
(`lem fence -- TEST`, `lem serial -- TEST`) is none: each takes its place itself.

The line offered back is the agent's own, read by its own shell as before: `cd DIR && TEST |
tail -5` comes back as `cd DIR && lem fence -- TEST | tail -5`, `timeout 900 TEST` as `lem
fence -- timeout 900 TEST` and `bash -c 'TEST' 2>&1` as `lem fence -- bash -c 'TEST' 2>&1`, the
fence before the wrapper, so its wait for a place is no part of the time limit.
"""

import itertools
import re
import shlex

from lem.hooks import shell_parts, wrapper_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

type Entry = tuple[str, ...]

FENCE = "lem fence -- "
SHELLS = ("bash", "sh", "zsh")
# The option of a shell that runs the next word as its command text, alone or among others.
COMMAND_OPTION = re.compile(r"-[a-zA-Z]*c[a-zA-Z]*")
# The raw command text of a shell up to a redirection glued to it, where bash ends the word too:
# single-quoted pieces, double-quoted pieces, escapes and plain characters, which a gap, a cut,
# `<`, `>` or `&` ends.
GLUED = re.compile(
    r'(?:\'[^\']*\'|"(?:[^"\\]|\\.)*"|\\.|[^\s\'"\\;&|()<>`])+', re.DOTALL
)
# A shell, the option that names its command text, and that text.
SHELL_WORDS = 3
# What makes a command text opaque: a variable, a command's output, a here-document.
OPAQUE = re.compile(r"[$`]|<<")


def entries_of(listed: object) -> tuple[Entry, ...]:
    """The words of each entry of a `[checks] tests` list; TypeError for a list of another
    form, which the settings refuse."""
    if not isinstance(listed, list):
        raise TypeError(f"[checks] tests is {listed!r}, not a list")
    entries = (shlex.split(entry) for entry in listed if isinstance(entry, str))
    return tuple(tuple(words) for words in entries if words)


def offered(line: str, entries: Sequence[Entry]) -> str | None:
    """`line` with `lem fence -- ` before each test run in it; None when it holds none."""
    found = (test_start(line, part, entries) for part in shell_parts.parts(line))
    starts = [at for at in found if at is not None]
    return fenced(line, starts) if starts else None


def fenced(line: str, starts: Sequence[int]) -> str:
    """`line` with `lem fence -- ` put at each of `starts`, in their order."""
    bounds = itertools.pairwise((0, *starts, len(line)))
    return FENCE.join(line[start:end] for start, end in bounds)


def test_start(
    line: str, part: shell_parts.Part, entries: Sequence[Entry]
) -> int | None:
    """Where in `line` `lem fence -- ` goes before the test run `part` starts, past its
    `NAME=value` words and before a wrapper that runs it; None when `part` is no test run."""
    run = runs(line, part)
    if not any(begins(words, entry) for words in run for entry in entries):
        return None
    return part[len(assigned(words_of(part)))][0]


def commands(line: str) -> list[list[str]]:
    """The words of each command that `line` runs, from its program on (`runs`); ValueError
    for a word of `line` whose quote does not close."""
    return [words for part in shell_parts.parts(line) for words in runs(line, part)]


def runs(line: str, part: shell_parts.Part) -> list[list[str]]:
    """The commands that `part` of `line` runs, each from its program on, past its `NAME=value`
    words and the wrappers of `wrapper_words`: its own words first, then, for a literal shell
    wrapper, those of each part of its text, read through no second shell wrapper."""
    words = words_of(part)
    at = wrapper_words.past(words, len(assigned(words)))
    inner = (program(words_of(each)) for each in text_parts(line, part, at))
    return [words[at:], *inner]


def text_parts(line: str, part: shell_parts.Part, at: int) -> list[shell_parts.Part]:
    """The parts of the command text of the literal shell wrapper that starts at the word `at` of
    `part`; none when it is no such wrapper, or its text is opaque or does not read."""
    text = command_text(line, part, at)
    if text is None or OPAQUE.search(text):
        return []
    try:
        return shell_parts.parts(text)
    except ValueError:
        return []


def command_text(line: str, part: shell_parts.Part, at: int) -> str | None:
    """The command text of the shell at the word `at` of `part` in `line`, without a redirection
    glued to it; None when the words there are no shell, its `-c` and a text."""
    head = words_of(part[at : at + SHELL_WORDS])
    if len(head) < SHELL_WORDS or not COMMAND_OPTION.fullmatch(head[1]):
        return None
    if not any(wrapper_words.same(head[0], name) for name in SHELLS):
        return None
    glued = GLUED.match(line, part[at + 2][0])
    return shell_parts.value_of(glued.group()) if glued else None


def words_of(part: shell_parts.Part) -> list[str]:
    """The words of `part`, without their places in the line."""
    return [word for _, word in part]


def program(words: list[str]) -> list[str]:
    """`words` from the program they run, past their `NAME=value` words and the wrappers."""
    return words[wrapper_words.past(words, len(assigned(words))) :]


def assigned(words: list[str]) -> list[str]:
    """The `NAME=value` words that `words` begin with."""
    return list(itertools.takewhile(wrapper_words.ASSIGNMENT.match, words))


def begins(words: list[str], entry: Entry) -> bool:
    """Whether `words` begin with the words of `entry`."""
    first, *rest = entry
    head = words[: len(entry)]
    if len(head) < len(entry):
        return False
    named = wrapper_words.same(head[0], first)
    return named and head[1:] == rest
