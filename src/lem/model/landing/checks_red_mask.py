"""Which differences of a test's output count: the mask of one line, and the digest of a whole
output masked line by line, which the run of the criteria's tests records on each test for its
branch side (`RedTest.branch_digest`).

The mask replaces only what changes from run to run while the test does the same: the time the
test took, in the forms that known runners print it (pytest's summary, unittest's `Ran N tests
in`, the time of a level of Lem's own runner before its budget), and a temporary folder of the
run: the run's own places, then a name that `tempfile` or pytest makes under the system's
temporary folder. The places go first, since they lie under that folder too. Every other
difference stays (a count, a skip, a timestamp, a seed, a port, another time or file), so an
output that changes in a way the mask does not know costs one read of it, never a false match.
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
# pytest's summary, `1 passed, 2 skipped in 0.12s` with `(0:01:01)` past a minute; unittest's
# `Ran 1 test in 0.002s`, the whole line; and a level of Lem's runner, `in 2 s, budget 150 s`.
PYTEST = re.compile(
    rb"(\d+ [a-z]+(?:, \d+ [a-z]+)* in )\d+(?:\.\d+)?s(?: \(\d+:\d{2}:\d{2}\))?(?![\w.])"
)
UNITTEST = re.compile(rb"\A(Ran \d+ tests? in )\d+(?:\.\d+)?s(?=\r?\n?\Z)")
LEVEL = re.compile(rb"(\bin )\d+( s, (?:budget \d+ s|no budget))")
# A name `tempfile` makes (`tmp` and eight random characters, or a prefix that ends in `-` or
# `_` and eight of them with a letter among them), or pytest's `pytest-of-USER/pytest-N`.
NAMES = (
    rb"(?:tmp[a-z0-9_]{8}"
    rb"|[\w.-]*[-_](?=[a-z0-9_]{0,7}[a-z])[a-z0-9_]{8}"
    rb"|pytest-of-[^/\s]+/pytest-\d+)"
    rb"(?![\w.-])"
)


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
    """A name `tempfile` or pytest makes under `system`, the system's temporary folder in each
    spelling, or under one of `ROOTS`."""
    named = sorted(spellings(system), key=len, reverse=True)
    escaped = [re.escape(each) for each in named]
    roots = b"|".join([*escaped, *ROOTS])
    return re.compile(b"".join((b"(?:", roots, b")/", NAMES)))


def masked(line: bytes, places: Sequence[Path]) -> bytes:
    """One line of a test's output with the time the test took and each temporary folder of
    its run replaced: the run's `places` first, then the time, then a name of a temporary
    folder under the system's own."""
    for place in places_of(tuple(places)):
        line = line.replace(place, PLACE)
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
