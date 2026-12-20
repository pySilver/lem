"""What a test of the check of the criteria printed, kept in the task's folder: its end on each
side, always, which the review reads to judge whether the test ran on the branch and why it
failed on the base (`prompts/review.md`, step 7); on the branch the whole of it when it fails
there, so that its refusal can name the file, and when it passes there past the end, so that a
read of it sees a skip printed before the end. A command of `checks.setup` that fails in a
fresh worktree is kept whole too, in one file for each side.

All a test printed on the branch, masked line by line (`checks_red_mask`), gives its digest
(`RedTest.branch_digest`), and the branch files take the digest's start in their names
(`tail`); the base end and a failed test's whole output take the start of the digest of their
own bytes. So no other bytes take a file's name, and a run never writes over a file that is
there, which a recorded run may name. The files stay in memory while the run goes on, and are
written whole or not at all once it ended and its worktrees were removed, before its record,
whose writer then removes those it does not name (`pruned`). In each name, the test's place is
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
    from collections.abc import Generator, Sequence
    from pathlib import Path

    from lem.records.red import RedTest

type Tests = tuple[RedTest, ...]
# The folder of the task where a run keeps what its tests printed.
KEPT = "red"
# The two sides of a run.
BRANCH = "branch"
BASE = "base"
# Every file of a test's words, of either side or kept whole, by any name a release gave it.
TEST_FILES = "criterion-*.log"
# How many characters of the tip, or of the digest, a file's name holds.
SHORT = 12
# How many bytes of the end of what a test printed on a side are kept. A guess,
# not a measurement: an error that stops a run, a failed assertion, or a runner's summary line
# (`1 skipped`, `no tests ran`) is at the end.
TAIL = 65536


class End(msgspec.Struct, frozen=True, kw_only=True):
    """The end of what one test printed on one side, `TAIL` bytes at most, and the name of its
    file in the task's folder, kept in memory until the run ended; on the branch, the digest of
    all it printed, masked, all of it (`whole`) when it passed there past the end, and all of
    it (`kept`, its name a whole path) when it failed there."""

    name: TaskPath
    words: bytes
    digest: str | None = None
    whole: End | None = None
    kept: End | None = None

    @classmethod
    def of(cls, name: TaskPath, output: IO[bytes]) -> End:
        """The end of what a test printed in `output`, for the file `name`."""
        size = output.seek(0, os.SEEK_END)
        output.seek(max(size - TAIL, 0))
        return cls(name=name, words=output.read())

    @classmethod
    def base(cls, test: RedTest, place: int, output: IO[bytes]) -> End:
        """The end of what `test` printed on the base in `output`, its file named by the digest
        of its own bytes: `red/criterion-2.1-base-0123456789ab.log`."""
        end = cls.of("", output)
        name = tail(test, place, BASE, files.digest(end.words))
        return msgspec.structs.replace(end, name=name)

    @classmethod
    def branch(
        cls,
        test: RedTest,
        place: int,
        output: IO[bytes],
        places: Sequence[Path],
        kept: Path | None,
    ) -> End:
        """The end of what `test` printed on the branch in `output`, by the digest of all of
        it masked with the run's `places`; all of it too when it passed past the end, or, when
        it failed, beside `kept` (`failed_of`)."""
        output.seek(0)
        digest = checks_red_mask.digest(output, places)
        end = cls.of(tail(test, place, BRANCH, digest), output)
        whole = None
        if kept is None and output.tell() > TAIL:
            output.seek(0)
            whole = cls(name=whole_of(test, place, digest), words=output.read())
        failed = None if kept is None else failed_of(kept, output)
        return msgspec.structs.replace(end, digest=digest, whole=whole, kept=failed)

    def written(self, folder: Path) -> Generator[Path]:
        """Write the end, and all of it when it is kept, each whole or not at all into its
        file of the task's `folder`, never over a file that is there, which holds the same
        bytes or a recorded run's (`tail`); give each file made new as soon as it is."""
        ends = (end for end in (self, self.whole, self.kept) if end is not None)
        for end in ends:
            target = folder / end.name
            if not target.exists():
                end.make(target)
                yield target

    def make(self, target: Path) -> None:
        """Write this end alone, whole or not at all, as the file `target`."""
        target.parent.mkdir(parents=True, exist_ok=True)
        files.write_whole(target, self.words)


def place_of(tests: Tests, index: int) -> int:
    """The place of the test at `index` among the tests of its own criterion, from 1."""
    criterion = tests[index].criterion
    before = [test for test in tests[:index] if test.criterion == criterion]
    return len(before) + 1


def kept_files(folder: Path, tip: str, tests: Tests) -> tuple[Path, ...]:
    """For each test, the file of the task's `folder` beside which it keeps what it printed
    when it fails on the branch (`failed_of`), named by its criterion, its place among that
    criterion's tests (`place_of`) and the tip it ran on."""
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
    """Keep all that a command of `checks.setup` that failed printed in `kept`."""
    output.seek(0)
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(output.read())


def failed_of(kept: Path, output: IO[bytes]) -> End:
    """All that a test that failed on the branch printed in `output`, in memory, for the file
    beside `kept` that takes the start of the digest of its bytes, as its refusal names it:
    `red/criterion-2.1-0123456789ab-ba9876543210.log`."""
    output.seek(0)
    words = output.read()
    short = files.digest(words)[:SHORT]
    beside = kept.with_name(f"{kept.stem}-{short}{kept.suffix}")
    return End(name=str(beside), words=words)


def tail(test: RedTest, place: int, side: str, digest: str | None = None) -> TaskPath:
    """The name in the task's folder of the file that keeps the end of what `test` printed on
    `side`, by its criterion, its `place` among that criterion's tests and the start of the
    `digest` of its output, masked on the branch, of the end's bytes on the base:
    `red/criterion-2.1-branch-0123456789ab.log`; with none, `red/criterion-2.1-branch.log`."""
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
    """Remove each file of a test's words in the task's `folder` that `tests`, those of the
    record just written, do not name, by a file of their record or in their problem's words,
    so that the files of earlier runs, and of runs no record kept, do not gather."""
    names = (
        name
        for test in tests
        for name in (test.base_output, test.branch_output, test.branch_whole)
    )
    named = {folder / name for name in names if name is not None}
    problems = " ".join(test.problem or "" for test in tests)
    for found in (folder / KEPT).glob(TEST_FILES):
        if found not in named and str(found) not in problems:
            found.unlink(missing_ok=True)


def undone(made: Sequence[Path]) -> None:
    """Remove each file of `made`, those a run made new before its record was refused."""
    for path in made:
        path.unlink(missing_ok=True)
