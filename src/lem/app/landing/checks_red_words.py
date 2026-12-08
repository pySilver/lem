"""What a test of the check of the criteria printed, kept in the task's folder: its end on each
side, always, which the review reads to judge whether the test ran on the branch and why it
failed on the base (`prompts/review.md`, step 7); and on the branch the whole of it, when it
fails there, so that its refusal can name the file. A command of `checks.setup` that fails in a
fresh worktree is kept whole too, in one file for each side, so that its refusal can name it.

Each side's end of each test has one name (`tail`), and a side's setup file one name, written
again at each run, so that the files of the runs do not gather. The ends are kept in memory
while the run goes on, and written (`End.write`) only when it ended and its worktrees were
removed, just before its record: a run that was stopped or refused on the way writes none, so
the files beside a record are those of the last run that ended. In each name, the test's place
is its place among the tests of its own criterion (`place_of`): the first test of criterion 2
is `criterion-2.1`, whatever criterion 1 holds. The words are no part of the evidence the
review's verdict is bound to (`green_proof.evidence`).
"""

import os
import tempfile
from typing import IO, TYPE_CHECKING

import msgspec

from lem.records.base import TaskPath

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.red import RedTest

type Tests = tuple[RedTest, ...]
# The folder of the task where a run keeps what its tests printed.
KEPT = "red"
# How many characters of the tip a file's name holds.
SHORT = 12
# How many bytes of the end of what a test printed on a side are kept. A guess (2026-12-03),
# not a measurement: an error that stops a run, a failed assertion, or a runner's summary line
# (`1 skipped`, `no tests ran`) is at the end.
TAIL = 65536


class End(msgspec.Struct, frozen=True, kw_only=True):
    """The end of what one test printed on one side, `TAIL` bytes at most, and the name of its
    file in the task's folder, kept in memory until the run ended."""

    name: TaskPath
    words: bytes

    @classmethod
    def of(cls, name: TaskPath, output: IO[bytes]) -> End:
        """The end of what a test printed in `output`, for the file `name`."""
        size = output.seek(0, os.SEEK_END)
        output.seek(max(size - TAIL, 0))
        return cls(name=name, words=output.read())

    def write(self, folder: Path) -> None:
        """Write the end into its file of the task's `folder`, in the place of an earlier
        run's: once the run ended, just before its record."""
        kept = folder / self.name
        kept.parent.mkdir(parents=True, exist_ok=True)
        kept.write_bytes(self.words)


def place_of(tests: Tests, index: int) -> int:
    """The place of the test at `index` among the tests of its own criterion, from 1."""
    criterion = tests[index].criterion
    before = [test for test in tests[:index] if test.criterion == criterion]
    return len(before) + 1


def kept_files(folder: Path, tip: str, tests: Tests) -> tuple[Path, ...]:
    """For each test, the file of the task's `folder` that keeps what it printed when it fails
    on the branch, named by its criterion, its place among that criterion's tests
    (`place_of`) and the tip it ran on."""
    short = tip[:SHORT]
    names = (
        f"criterion-{test.criterion}.{place_of(tests, index)}-{short}.log"
        for index, test in enumerate(tests)
    )
    return tuple(folder / KEPT / name for name in names)


def setup_file(folder: Path, side: str) -> Path:
    """The file of the task's `folder` that keeps what a command of `checks.setup` printed when
    it failed in the fresh worktree of `side`."""
    return folder / KEPT / f"setup-{side}.log"


def printed() -> IO[bytes]:
    """A file of its own for what one command prints: never a pipe, which a process the
    command left behind would hold open."""
    return tempfile.TemporaryFile()


def whole(kept: Path, output: IO[bytes]) -> None:
    """Keep all that a command printed in `kept`: a test that failed on the branch, or a
    command of `checks.setup` that failed."""
    output.seek(0)
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(output.read())


def tail(test: RedTest, place: int, side: str) -> TaskPath:
    """The name in the task's folder of the file that keeps the end of what `test` printed on
    `side`, by its criterion and its `place` among that criterion's tests:
    `red/criterion-2.1-branch.log`, `red/criterion-2.1-base.log`."""
    return f"{KEPT}/criterion-{test.criterion}.{place}-{side}.log"
