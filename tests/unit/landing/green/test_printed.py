"""What counts as a changed output of a criterion's test: criteria 1 and 3 of the task
skipped-test-voids-review. Each row runs one test in two runs of the check of the criteria, each
with places of its own, and reads whether the two branch outputs count as one: by the mask of
each line (`checks_red_mask.masked`), and by the digest the run records on the test
(`RedTest.branch_digest`). Only the time a test took and a folder of the run are masked. A test
that passes and prints more than `checks_red_words.TAIL` bytes keeps its whole output too
(`RedTest.branch_whole`), so that a skip before the kept end is on the reader's page. The two
runs of a row share the task's folder, and the review's brief (`review_proof.told`) gives each
the files of its own output, which the other run does not write over, also when the two mask
the same."""

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, cast
from unittest.mock import Mock

import pytest

from lem.app.landing import checks_red_run, checks_red_words, review_proof
from lem.model.landing import checks_red_mask
from lem.records.red import Inputs, RedTest
from unit.landing.worlds import BASE, TIP

if TYPE_CHECKING:
    from lem.app.landing import frame

# Where a row's output names the branch place of its run, and the system's temporary folder.
PLACE = b"{place}"
TEMPORARY = tempfile.gettempdir().encode()
# A marker that only the branch place holds, so the test passes there and fails on the base.
MARKER = "branch.txt"
# Lines after a summary, more bytes than the run keeps of the end.
FILLER = b"." * 99 + b"\n"
LONG = FILLER * (checks_red_words.TAIL // len(FILLER) + 1)
PYTEST = b"============================= {0} in {1}s =============================\n"
UNITTEST = b"Ran 1 test in {0}s\n\n{1}\n"
LEVEL = (
    b"level unit: collected 1, passed 1, skipped 0, failed 0, in {0} s, budget 150 s\n"
)
# pytest's summary at a width of 80 (`TerminalWriter.sep`): a longer time takes one `=`.
PADDED_FAST = b"=" * 30 + b" 1 passed in 0.01s " + b"=" * 31 + b"\n"
PADDED_SLOW = b"=" * 30 + b" 1 passed in 10.07s " + b"=" * 30 + b"\n"


class Pair(NamedTuple):
    """One test's whole output on the branch in a first run and in a second, each with
    `{place}` for the branch place of its own run, and whether the two count as one output."""

    first: bytes
    second: bytes
    same: bool


PAIRS = [
    pytest.param(
        Pair(
            PYTEST.replace(b"{0}", b"1 passed").replace(b"{1}", b"0.12"),
            PYTEST.replace(b"{0}", b"1 passed").replace(b"{1}", b"0.31"),
            same=True,
        ),
        id="masked-pytest-s-time",
    ),
    pytest.param(
        Pair(
            UNITTEST.replace(b"{0}", b"0.002").replace(b"{1}", b"OK"),
            UNITTEST.replace(b"{0}", b"0.004").replace(b"{1}", b"OK"),
            same=True,
        ),
        id="masked-unittest-s-time",
    ),
    pytest.param(
        Pair(LEVEL.replace(b"{0}", b"2"), LEVEL.replace(b"{0}", b"3"), same=True),
        id="masked-lem-s-runner-s-time",
    ),
    pytest.param(
        Pair(
            b"rootdir: " + PLACE + b"\ncollected 1 item\n",
            b"rootdir: " + PLACE + b"\ncollected 1 item\n",
            same=True,
        ),
        id="masked-the-run-s-place",
    ),
    pytest.param(
        Pair(
            b"basetemp: " + TEMPORARY + b"/lem-test-ab12cd34/repo\n",
            b"basetemp: " + TEMPORARY + b"/lem-test-k9x2m4qp/repo\n",
            same=True,
        ),
        id="masked-a-tempfile-folder",
    ),
    pytest.param(
        Pair(
            UNITTEST.replace(b"{0}", b"0.002").replace(b"{1}", b"OK"),
            UNITTEST.replace(b"{0}", b"0.002").replace(b"{1}", b"OK (skipped=1)"),
            same=False,
        ),
        id="kept-ok-and-a-skip",
    ),
    pytest.param(
        Pair(
            PYTEST.replace(b"{0}", b"1 passed").replace(b"{1}", b"0.12"),
            PYTEST.replace(b"{0}", b"2 passed").replace(b"{1}", b"0.12"),
            same=False,
        ),
        id="kept-one-and-two-passed",
    ),
    pytest.param(
        Pair(
            b"started 2026-12-19T10:00:01Z\n",
            b"started 2026-12-19T10:00:02Z\n",
            same=False,
        ),
        id="kept-two-timestamps",
    ),
    pytest.param(
        Pair(b"timeout 2 s\n", b"timeout 3 s\n", same=False), id="kept-two-timeouts"
    ),
    pytest.param(
        Pair(b"wrote /tmp/seed-41\n", b"wrote /tmp/seed-42\n", same=False),
        id="kept-two-seeds",
    ),
    pytest.param(
        Pair(b"wrote /tmp/ran.log\n", b"wrote /tmp/skipped.log\n", same=False),
        id="kept-two-files-under-tmp",
    ),
    pytest.param(
        Pair(
            UNITTEST.replace(b"{0}", b"0.002").replace(b"{1}", b"OK (skipped=1)")
            + LONG,
            UNITTEST.replace(b"{0}", b"0.002").replace(b"{1}", b"OK") + LONG,
            same=False,
        ),
        id="kept-a-skip-before-the-kept-end",
    ),
    pytest.param(
        Pair(
            PYTEST.replace(b"{0}", b"1 passed").replace(b"{1}", b"0.12") + LONG,
            PYTEST.replace(b"{0}", b"1 passed").replace(b"{1}", b"0.31") + LONG,
            same=True,
        ),
        id="masked-a-time-before-the-kept-end",
    ),
    pytest.param(
        Pair(b"wrote /tmp/seed-1d095fa2\n", b"wrote /tmp/seed-deadbeef\n", same=False),
        id="kept-two-hex-names-under-tmp",
    ),
    pytest.param(
        Pair(
            b"wrote /tmp/fixture-expected\n",
            b"wrote /tmp/fixture-replaced\n",
            same=False,
        ),
        id="kept-two-fixture-names-under-tmp",
    ),
    pytest.param(
        Pair(b"1 retry in 0.1s\n", b"1 retry in 0.3s\n", same=False),
        id="kept-a-time-after-a-word-pytest-does-not-print",
    ),
    pytest.param(
        Pair(PADDED_FAST, PADDED_SLOW, same=True),
        id="masked-pytest-s-padding-of-a-longer-time",
    ),
    pytest.param(
        Pair(
            b"=" * 25 + b" 1 passed, 1 skipped in 0.01s " + b"=" * 25 + b"\n",
            PADDED_SLOW,
            same=False,
        ),
        id="kept-a-skip-in-a-padded-summary",
    ),
]


class Printed(NamedTuple):
    """One run's branch output as the test printed it, the run's two places, its task's
    folder, and the test as the run records it."""

    output: bytes
    places: tuple[Path, Path]
    folder: Path
    test: RedTest


def no_git(_run: checks_red_run.Run, _where: Path, *_args: str) -> None:
    """Stand in for the run's git: the row makes each place itself."""


def printed(root: Path, output: bytes, folder: Path) -> Printed:
    """Run one test that prints `output`, with the branch place in it, in places of its own
    under `root`, on the branch and on the base; then write what the run keeps into the
    task's `folder`, which the two runs of a row share."""
    places = (root / "task.red-tip", root / "task.red-base")
    for place in places:
        place.mkdir(parents=True)
    (places[0] / MARKER).touch()
    words = output.replace(PLACE, str(places[0]).encode())
    source = root / "output.txt"
    source.write_bytes(words)
    command = f"cat '{source}' && test -f {MARKER}"
    run = checks_red_run.Run(
        checkout=root,
        folder=folder,
        found=Inputs(tip=TIP, base=BASE),
        tests=(RedTest(criterion=1, command=command),),
        without=(),
        digest="d1",
        laid=(),
        changed=(),
        kept=(root / "kept.log",),
    )
    heard = run.outcomes(places)
    heard.write(folder)
    [test] = heard.tests
    return Printed(output=words, places=places, folder=folder, test=test)


def masked(seen: Printed) -> list[bytes]:
    """Each line of the run's branch output, masked with the run's places."""
    lines = seen.output.splitlines(keepends=True)
    return [checks_red_mask.masked(line, seen.places) for line in lines]


def read(path: str | None) -> bytes | None:
    """The bytes of the file at `path`, or None for no file."""
    return None if path is None else Path(path).read_bytes()


def given(seen: Printed) -> tuple[bytes | None, bytes | None]:
    """What the review's brief gives its reader of the run's branch output
    (`review_proof.told`): the file of the end, and the file of all of it, read."""
    context = cast("frame.Context", Mock(folder=seen.folder))
    told = review_proof.told(context, seen.test)
    return read(told.branch_printed), read(told.branch_whole)


@pytest.mark.parametrize("pair", PAIRS)
def test_changed_output(
    pair: Pair, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(checks_red_run.Run, "git", no_git)
    folder = tmp_path / "task"
    first = printed(tmp_path / "first", pair.first, folder)
    second = printed(tmp_path / "second", pair.second, folder)
    exits = (first.test.on_branch, first.test.on_base, first.test.problem)
    assert exits == (0, 1, None)
    assert (masked(first) == masked(second)) is pair.same
    digests = (first.test.branch_digest, second.test.branch_digest)
    assert None not in digests
    assert (digests[0] == digests[1]) is pair.same
    for seen in (first, second):
        longer = len(seen.output) > checks_red_words.TAIL
        assert given(seen)[1] == (seen.output if longer else None)
    # Each run's files keep its own words, also when the two outputs count as one.
    ends = [given(seen)[0] for seen in (first, second)]
    assert ends == [seen.output[-checks_red_words.TAIL :] for seen in (first, second)]
