"""Which parts of a shell line are test runs, and the same line with `lem fence -- ` before each.

A part is a test run when its words, past leading `NAME=value` words and the wrapper words
`timeout N`, `time` and `env NAME=VALUE` (`wrapper_words.py`), begin with the words of an entry
of `[checks] tests`; the entry's first word also matches an absolute path that ends in `/`
and that word, and the same word after `./`, since a builder writes both. A part that begins with
`lem fence` is never one. A part that begins with `lem serial` (with `--repo DIR` before `serial`
or not, and its `--`) is read past those words and the wrappers after them, so a serial test
that a builder runs through `lem serial`, as its standing rules say, is a test run too; the fence
then goes outside the lock, `lem fence -- lem serial -- TEST`, so the test waits for its place
with no serial lock held, and a landing that reaches its serial suite takes the lock at once
(the owner's pick, 2026-11-30). A part that begins with `lem serial -- lem fence` is no test run:
`lem serial` takes the place there before its lock (`app/landing/checks_serial.py`).

The line offered back is the agent's own, read by its own shell as before: `cd DIR && TEST |
tail -5` comes back as `cd DIR && lem fence -- TEST | tail -5`, and `timeout 900 lem serial --
TEST` as `lem fence -- timeout 900 lem serial -- TEST`, the fence before the wrapper, so its wait
for a place is no part of the time limit.
"""

import itertools
import shlex

from lem.hooks import shell_parts, wrapper_words

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Sequence

type Entry = tuple[str, ...]

FENCE = "lem fence -- "
# The root option of `lem` that names a repository, as `lem --repo DIR` or `lem --repo=DIR`.
REPO = "--repo"
REPO_IS = f"{REPO}="
END = "--"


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
    `NAME=value` words and before a wrapper or a `lem serial` that runs it; None when `part` is
    no test run."""
    words = [word for _, word in part]
    first = len(list(itertools.takewhile(wrapper_words.ASSIGNMENT.match, words)))
    at = wrapper_words.past(words, first)
    called = lem_call(words, at)
    if called is not None and called[0] == "serial":
        at = called[1]
        if words[at : at + 1] == [END]:
            at += 1
        at = wrapper_words.past(words, at)
        called = lem_call(words, at)
    if called is not None and called[0] == "fence":
        return None
    if not any(begins(words[at:], entry) for entry in entries):
        return None
    return part[first][0]


def lem_call(words: list[str], at: int) -> tuple[str, int] | None:
    """The noun of the call `lem [--repo DIR] NOUN` that starts at `at`, and the index of the
    word after it; None when the words there are no such call."""
    first = "".join(words[at : at + 1])
    if not wrapper_words.same(first, "lem"):
        return None
    tail = words[at + 1 :]
    if tail[:1] == [REPO]:
        tail = tail[2:]
    elif "".join(tail[:1]).startswith(REPO_IS):
        tail = tail[1:]
    noun = "".join(tail[:1])
    if not noun:
        return None
    return noun, len(words) - len(tail) + 1


def begins(words: list[str], entry: Entry) -> bool:
    """Whether `words` begin with the words of `entry`."""
    first, *rest = entry
    head = words[: len(entry)]
    if len(head) < len(entry):
        return False
    named = wrapper_words.same(head[0], first)
    return named and head[1:] == rest
