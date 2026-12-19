"""What a test of the check of the criteria printed, kept in the task's folder: its end on each
side, always, which the review reads to judge whether the test ran on the branch and why it
failed on the base (`prompts/review.md`, step 7); on the branch the whole of it when it fails
there, so that its refusal can name the file, and when it passes there past the end, so that a
read of it sees a skip printed before the end. A command of `checks.setup` that fails in a
fresh worktree is kept whole too, in one file for each side.

All a test printed on the branch, masked line by line (`checks_red_mask`), gives its digest
(`RedTest.branch_digest`), and the branch files take the digest's start in their names
(`tail`), so a record names the files of its own output; each is written whole or not at all,
and the record's writer removes those it does not name (`pruned`). The base end keeps one name.
The files are kept in memory while the run goes on, and written (`End.write`) only when it
ended and its worktrees were removed, just before its record. In each name, the test's place is
its place among the tests of its own criterion (`place_of`): criterion 2's first is `2.1`.
"""

import os
import tempfile
from typing import IO, TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.model.landing import checks_red_mask
from lem.records.base import TaskPath

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from lem.records.red import RedTest

type Tests = tuple[RedTest, ...]
# The folder of the task where a run keeps what its tests printed.
KEPT = "red"
# The side whose files take the digest's start in their names.
BRANCH = "branch"
# Every file of the branch's words, by today's name and by a name with a digest.
BRANCH_FILES = "criterion-*-branch*.log"
# How many characters of the tip, or of the digest, a file's name holds.
SHORT = 12
# How many bytes of the end of what a test printed on a side are kept. A guess,
# not a measurement: an error that stops a run, a failed assertion, or a runner's summary line
# (`1 skipped`, `no tests ran`) is at the end.
TAIL = 65536


class End(msgspec.Struct, frozen=True, kw_only=True):
    """The end of what one test printed on one side, `TAIL` bytes at most, and the name of its
    file in the task's folder, kept in memory until the run ended; on the branch, the digest of
    all it printed, masked, and all of it (`whole`) when it passed there past the end."""

    name: TaskPath
    words: bytes
    digest: str | None = None
    whole: End | None = None

    @classmethod
    def of(cls, name: TaskPath, output: IO[bytes]) -> End:
        """The end of what a test printed in `output`, for the file `name`."""
        size = output.seek(0, os.SEEK_END)
        output.seek(max(size - TAIL, 0))
        return cls(name=name, words=output.read())

    @classmethod
    def branch(
        cls,
        test: RedTest,
        place: int,
        output: IO[bytes],
        places: Sequence[Path],
        *,
        passed: bool,
    ) -> End:
        """The end of what `test` printed on the branch in `output`, by the digest of all of
        it masked with the run's `places`; all of it too when it `passed` past the end."""
        output.seek(0)
        digest = checks_red_mask.digest(output, places)
        end = cls.of(tail(test, place, BRANCH, digest), output)
        whole = None
        if passed and output.tell() > TAIL:
            output.seek(0)
            whole = cls(name=whole_of(test, place, digest), words=output.read())
        return msgspec.structs.replace(end, digest=digest, whole=whole)

    def write(self, folder: Path) -> None:
        """Write the end, and all of it when it is kept, whole or not at all into its file of
        the task's `folder`: once the run ended, just before its record."""
        kept = folder / self.name
        kept.parent.mkdir(parents=True, exist_ok=True)
        files.write_whole(kept, self.words)
        if self.whole is not None:
            self.whole.write(folder)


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


def tail(test: RedTest, place: int, side: str, digest: str | None = None) -> TaskPath:
    """The name in the task's folder of the file that keeps the end of what `test` printed on
    `side`, by its criterion, its `place` among that criterion's tests and, on the branch, the
    start of the `digest` of its output: `red/criterion-2.1-branch-0123456789ab.log`,
    `red/criterion-2.1-base.log`; with no digest, `red/criterion-2.1-branch.log`."""
    if digest is None:
        return named(test, place, side)
    short = digest[:SHORT]
    return named(test, place, f"{side}-{short}")


def whole_of(test: RedTest, place: int, digest: str) -> TaskPath:
    """The name in the task's folder of the file that keeps all that `test` printed on the
    branch when it passed past the end: `red/criterion-2.1-branch-0123456789ab-whole.log`."""
    short = digest[:SHORT]
    return named(test, place, f"{BRANCH}-{short}-whole")


def named(test: RedTest, place: int, ending: str) -> TaskPath:
    """The name in the task's folder of a file of what `test` printed, by its criterion, its
    `place` among that criterion's tests, and the `ending` of its name."""
    return f"{KEPT}/criterion-{test.criterion}.{place}-{ending}.log"


def pruned(folder: Path, tests: Tests) -> None:
    """Remove each file of the branch's words in the task's `folder` that `tests`, those of the
    record just written, do not name, so that the files of earlier runs do not gather."""
    names = (name for test in tests for name in (test.branch_output, test.branch_whole))
    named = {folder / name for name in names if name is not None}
    for found in (folder / KEPT).glob(BRANCH_FILES):
        if found not in named:
            found.unlink(missing_ok=True)
