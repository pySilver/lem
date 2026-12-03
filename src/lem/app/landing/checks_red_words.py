"""What a test of the check of the criteria printed, kept in the task's folder: on the branch
whole, when it fails there, so that its refusal can name the file; on the base its end, always,
in a file named by the digest of those words, which the review reads to judge why the test
failed there (`prompts/review.md`, step 7).

A name made from the words makes the file's path a fact of them: the digest of a test's evidence
(`green_proof.evidence`) holds that path, so a run whose words differ is other evidence.
"""

import os
import tempfile
from typing import IO, TYPE_CHECKING

from lem.kernel import files

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.red import RedTest

type Tests = tuple[RedTest, ...]
# The folder of the task where a run keeps what its tests printed.
KEPT = "red"
# How many characters of the tip, and of the digest of the base's words, a file's name holds.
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


def printed() -> IO[bytes]:
    """A file of its own for what one command prints: never a pipe, which a process the
    command left behind would hold open."""
    return tempfile.TemporaryFile()


def whole(kept: Path, output: IO[bytes]) -> None:
    """Keep all that a test printed on the branch in `kept`."""
    output.seek(0)
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(output.read())


def tail(folder: Path, test: RedTest, index: int, output: IO[bytes]) -> str:
    """Keep the end of what a test printed on the base in a file of the task's `folder`, named
    by its criterion, its place among the tests and the digest of those words; give its path
    in that folder."""
    size = output.seek(0, os.SEEK_END)
    output.seek(max(size - TAIL, 0))
    words = output.read()
    short = files.digest(words)[:SHORT]
    name = f"{KEPT}/criterion-{test.criterion}.{index}-base-{short}.log"
    kept = folder / name
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(words)
    return name
