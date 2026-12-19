"""Which differences of a test's output count: the mask of one line, and the digest of a whole
output masked line by line, which the run of the criteria's tests records on each test for its
branch side (`RedTest.branch_digest`).

The mask replaces only what changes from run to run while the test does the same: the time the
test took, in the forms that known runners print it (pytest's summary with its own outcome words,
and the `=` padding that a longer time narrows; unittest's `Ran N tests in`; the time of a level
of Lem's own runner before its budget), and a temporary folder of the run: the run's own places,
then a name that `tempfile`, Lem's test entry or pytest makes under the system's temporary
folder. The places go first, since they lie under that folder too. Every other difference stays
(a count, a skip, a timestamp, a seed, a port, another time, word or file), so an output that
changes in a way the mask does not know costs one read of it, never a false match.
"""

import functools
import hashlib
import re
import tempfile
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

PLACE = b"<place>"
TEMPORARY = b"<temporary>"
PRIVATE = b"/private"
PRIVATE_FOLDER = b"/private/"
# What stands for a time each runner printed, its words before and after kept.
BEFORE_TIME = rb"\1<time>"
AROUND_TIME = rb"\1<time>\2"
# The folders a system keeps its temporary files in, other than `tempfile.gettempdir()`, as
# patterns: macOS gives each user a folder under `/var/folders`, reached through `/private` too.
ROOTS = (rb"(?:/private)?/tmp", rb"(?:/private)?/var/folders/[^/\s]+/[^/\s]+/T")
# pytest's summary, `1 passed, 2 skipped in 0.12s` with `(0:01:01)` past a minute: only the
# outcome words of pytest's terminal reporter, so that `1 retry in 0.1s` stays.
WORD = (
    rb"(?:x?failed|x?passed|skipped|deselected|warnings?|errors?"
    rb"|subtests (?:passed|failed|skipped))"
)
SUMMARY = b"".join((rb"((?:\d+ ", WORD, rb"(?:, \d+ ", WORD, rb")*|no tests ran) in )"))
TOOK = rb"\d+(?:\.\d+)?s(?: \(\d+:\d{2}:\d{2}\))?"
# The whole line, padded with `=` to the terminal's width, which a longer time narrows: one `=`
# on each side stands for the padding.
PADDED = re.compile(b"".join((rb"\A=+ ", SUMMARY, TOOK, rb" =+(?=\r?\n?\Z)")))
PADDING = rb"= \1<time> ="
PYTEST = re.compile(b"".join((SUMMARY, TOOK, rb"(?![\w.])")))
# unittest's `Ran 1 test in 0.002s`, the whole line; a level of Lem's runner, `in 2 s, budget
# 150 s`.
UNITTEST = re.compile(rb"\A(Ran \d+ tests? in )\d+(?:\.\d+)?s(?=\r?\n?\Z)")
LEVEL = re.compile(rb"(\bin )\d+( s, (?:budget \d+ s|no budget))")
# Only the names Lem and pytest are known to make: `tempfile`'s own `tmp` and eight random
# characters, `lem-test-` and eight (the folder of `tests/__main__.py`), and pytest's
# `pytest-of-USER/pytest-N`. Any other prefix stays, so `seed-1d095fa2` costs one read.
NAMES = rb"(?:(?:tmp|lem-test-)[a-z0-9_]{8}|pytest-of-[^/\s]+/pytest-\d+)(?![\w.-])"


def spellings(path: bytes) -> tuple[bytes, ...]:
    """`path` as it is, and as macOS spells it through `/private` or without it."""
    if path.startswith(PRIVATE_FOLDER):
        return (path, path.removeprefix(PRIVATE))
    if path.startswith((b"/tmp/", b"/var/")) or path == b"/tmp":
        return (path, b"".join((PRIVATE, path)))
    return (path,)


@functools.cache
def places_of(places: tuple[Path, ...]) -> tuple[bytes, ...]:
    """Each spelling of the run's places, the longest first, so that no place replaces a part
    of a longer one."""
    spelled = {each for place in places for each in spellings(bytes(place))}
    return tuple(sorted(spelled, key=len, reverse=True))


@functools.cache
def temporary(system: bytes) -> re.Pattern[bytes]:
    """A name of `NAMES` under `system`, the system's temporary folder in each spelling, or
    under one of `ROOTS`."""
    named = sorted(spellings(system), key=len, reverse=True)
    escaped = [re.escape(each) for each in named]
    roots = b"|".join([*escaped, *ROOTS])
    return re.compile(b"".join((b"(?:", roots, b")/", NAMES)))


def masked(line: bytes, places: Sequence[Path]) -> bytes:
    """One line of a test's output with the time the test took and each temporary folder of
    its run replaced: the run's `places` first, then the time and pytest's padding around it,
    then a name of a temporary folder under the system's own."""
    for place in places_of(tuple(places)):
        line = line.replace(place, PLACE)
    line = PADDED.sub(PADDING, line)
    line = PYTEST.sub(BEFORE_TIME, line)
    line = UNITTEST.sub(BEFORE_TIME, line)
    line = LEVEL.sub(AROUND_TIME, line)
    return temporary(tempfile.gettempdirb()).sub(TEMPORARY, line)


def digest(lines: Iterable[bytes], places: Sequence[Path]) -> str:
    """The sha256, in hex, of a whole output given line by line, each line masked."""
    hashed = hashlib.sha256()
    for line in lines:
        hashed.update(masked(line, places))
    return hashed.hexdigest()
