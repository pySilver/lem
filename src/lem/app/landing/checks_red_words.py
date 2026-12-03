"""What a test of the check of the criteria printed, kept in the task's folder: on the branch
whole, when it fails there, so that its refusal can name the file; on the base its end, always,
which the review reads to judge why the test failed there (`prompts/review.md`, step 7). A
command of `checks.setup` that fails in a fresh worktree is kept whole too, in one file for
each side, so that its refusal can name it. The base's file has one name for each test, and a
side's setup file one name, written again at each run, so that the files of the runs do not
gather; the words are no part of the evidence the review's verdict is bound to
(`green_proof.evidence`).
"""

import os
import tempfile
from typing import IO, TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.red import RedTest

type Tests = tuple[RedTest, ...]
# The folder of the task where a run keeps what its tests printed.
KEPT = "red"
# How many characters of the tip a file's name holds.
SHORT = 12
# How many bytes of the end of what a test printed on the base are kept. A guess (2026-12-03),
# not a measurement: an error that stops a run, or a failed assertion, is at the end.
TAIL = 65536


def kept_files(folder: Path, tip: str, tests: Tests) -> tuple[Path, ...]:
    """For each test, the file of the task's `folder` that keeps what it printed when it fails
    on the branch, named by its criterion, its place among the tests and the tip it ran on."""
    short = tip[:SHORT]
    names = (
        f"criterion-{test.criterion}.{index}-{short}.log"
        for index, test in enumerate(tests, start=1)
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


def tail(folder: Path, test: RedTest, index: int, output: IO[bytes]) -> str:
    """Keep the end of what a test printed on the base in a file of the task's `folder`, named
    by its criterion and its place among the tests, in the place of an earlier run's; give its
    path in that folder."""
    size = output.seek(0, os.SEEK_END)
    output.seek(max(size - TAIL, 0))
    name = f"{KEPT}/criterion-{test.criterion}.{index}-base.log"
    kept = folder / name
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(output.read())
    return name
