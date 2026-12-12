"""The command's environment, sent to the round's runner in the overlay over a named pipe
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2, and the plan's decision 9).

agterm starts the overlay's program with agterm's own environment, whose `PATH` finds none of
`revmux`, `claude` and `codex`, and which holds none of the shell's names of keys and gateways
(`probe-overlay.md` of the task, part 4). So the command sends its whole environment, as one
record of names and values, over a pipe (`os.mkfifo`, mode 0600, in a new private folder of
`tempfile`): a pipe holds no data on disk, and a value on a command line shows in the process
list, so no value is in a file or an argument. The command writes it once the runner's claim is
there, and its open waits no longer than its bound; the runner reads it right after its claim, as
long. Both open without blocking, so neither side waits past its bound for the other: a runner
that reads no whole record in time writes a failed round with its own words, and the command,
which removes the pipe and its folder once it wrote or gave up, waits on for that end.
"""

import contextlib
import errno
import os
import time
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

NAME = "environment"
MODE = 0o600
# The wait between two tries of an open or a read of the pipe, in seconds (a guess).
STEP = 0.1
CHUNK = 65536
WRITER = os.O_WRONLY | os.O_NONBLOCK
READER = os.O_RDONLY | os.O_NONBLOCK


class Environment(msgspec.Struct, frozen=True, kw_only=True):
    """The command's environment: each name with its value."""

    variables: dict[str, str]


def made(folder: Path) -> Path:
    """A new pipe in the private folder `folder`."""
    pipe = folder / NAME
    os.mkfifo(pipe, MODE)
    return pipe


def removed(pipe: Path) -> None:
    """Remove the pipe and its folder."""
    with contextlib.suppress(OSError):
        pipe.unlink(missing_ok=True)
        pipe.parent.rmdir()


def sent(pipe: Path, environ: Mapping[str, str], bound: float) -> None:
    """Write `environ` into the pipe once a reader opened it, if one does in `bound` seconds. A
    record that does not reach the runner whole is the runner's to tell: it writes a failed round
    with its own words."""
    descriptor = writer(pipe, time.monotonic() + bound)
    if descriptor is None:
        return
    os.set_blocking(descriptor, True)
    record = msgspec.json.encode(Environment(variables=dict(environ)))
    with contextlib.suppress(OSError), os.fdopen(descriptor, "wb") as stream:
        stream.write(record)


def writer(pipe: Path, deadline: float) -> int | None:
    """The pipe opened for writing once a reader has it open, None at `deadline`."""
    while True:
        try:
            return os.open(pipe, WRITER)
        except OSError as error:
            if error.errno != errno.ENXIO or time.monotonic() >= deadline:
                return None
        time.sleep(STEP)


def received(pipe: Path, bound: float) -> Environment | str:
    """The environment the command wrote into the pipe; why when none came whole in `bound`
    seconds."""
    try:
        descriptor = os.open(pipe, READER)
    except OSError as error:
        return f"the environment's pipe did not open: {error}"
    with os.fdopen(descriptor, "rb", buffering=0) as stream:
        read = whole(stream.fileno(), time.monotonic() + bound)
    if read is None:
        return f"no environment came from the command in {bound} s"
    try:
        return msgspec.json.decode(read, type=Environment)
    except msgspec.DecodeError as error:
        return f"the environment from the command does not read whole: {error}"


def whole(descriptor: int, deadline: float) -> bytes | None:
    """All the pipe gives until its writer closed it, None when it gave nothing whole by
    `deadline`."""
    chunks: list[bytes] = []
    while time.monotonic() < deadline:
        chunk = piece(descriptor)
        if chunk:
            chunks.append(chunk)
        elif chunk is not None and chunks:
            return b"".join(chunks)
        else:
            time.sleep(STEP)
    return None


def piece(descriptor: int) -> bytes | None:
    """One read of the pipe: its bytes; none with no writer yet or after the writer closed it;
    None while a writer has it open and wrote nothing more."""
    try:
        return os.read(descriptor, CHUNK)
    except BlockingIOError:
        return None
