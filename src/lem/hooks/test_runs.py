"""Which parts of a shell line are test runs, and the same line with `lem fence -- ` before each.

A part is a test run when its words, past leading `NAME=value` words and the wrapper words
`timeout N`, `time` and `env NAME=VALUE` (`wrapper_words.py`), begin with the words of an entry
of `[checks] tests`; the entry's first word also matches an absolute path that ends in `/`
and that word, and the same word after `./`, since a builder writes both. A part that runs `lem`
(`lem fence -- TEST`, `lem serial -- TEST`) is none: each takes its place itself.

The line offered back is the agent's own, read by its own shell as before: `cd DIR && TEST |
tail -5` comes back as `cd DIR && lem fence -- TEST | tail -5`, and `timeout 900 TEST` as `lem
fence -- timeout 900 TEST`, the fence before the wrapper, so its wait for a place is no part of
the time limit.
"""

import itertools
import shlex

from lem.hooks import shell_parts, wrapper_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

type Entry = tuple[str, ...]

FENCE = "lem fence -- "


def entries_of(listed: object) -> tuple[Entry, ...]:
    """The words of each entry of a `[checks] tests` list; TypeError for a list of another
    form, which the settings refuse."""
    if not isinstance(listed, list):
        raise TypeError(f"[checks] tests is {listed!r}, not a list")
    entries = (shlex.split(entry) for entry in listed if isinstance(entry, str))
    return tuple(tuple(words) for words in entries if words)


def offered(line: str, entries: Sequence[Entry]) -> str | None:
    """`line` with `lem fence -- ` before each test run in it; None when it holds none."""
    found = (test_start(part, entries) for part in shell_parts.parts(line))
    starts = [at for at in found if at is not None]
    return fenced(line, starts) if starts else None


def fenced(line: str, starts: Sequence[int]) -> str:
    """`line` with `lem fence -- ` put at each of `starts`, in their order."""
    bounds = itertools.pairwise((0, *starts, len(line)))
    return FENCE.join(line[start:end] for start, end in bounds)


def test_start(part: shell_parts.Part, entries: Sequence[Entry]) -> int | None:
    """Where in the line `lem fence -- ` goes before the test run `part` starts, past its
    `NAME=value` words and before a wrapper that runs it; None when `part` is no test run."""
    words = [word for _, word in part]
    first = len(list(itertools.takewhile(wrapper_words.ASSIGNMENT.match, words)))
    at = wrapper_words.past(words, first)
    if not any(begins(words[at:], entry) for entry in entries):
        return None
    return part[first][0]


def begins(words: list[str], entry: Entry) -> bool:
    """Whether `words` begin with the words of `entry`."""
    first, *rest = entry
    head = words[: len(entry)]
    if len(head) < len(entry):
        return False
    named = wrapper_words.same(head[0], first)
    return named and head[1:] == rest
