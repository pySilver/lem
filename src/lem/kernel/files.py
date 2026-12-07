"""A file written whole, a new file that takes a free name, and an artifact published once.

A reader finds the old file or the new one, never a part: the text goes to a temporary file of a
unique name in the same folder, is synced, and replaces the file in one rename, after which the
folder is synced too, so that the rename outlives a cut of the power. A new file takes its name
by a link, which fails when the name is taken, so two writers never take one name. An artifact
that a record cites by its digest is published at a path of its own before the citation, by a
link that only the first writer wins, and is never written again with other bytes: a cut-off
between the two leaves an artifact that nothing cites, never a citation of a changed file.

Under the test entry each writer first passes the fence with the path it writes (`kernel.fence`).
"""

import contextlib
import errno
import hashlib
import os
import tempfile
from pathlib import Path

from lem.kernel import fence
from lem.kernel.errors import Fault

APPEND_MODE = 0o644


def write_whole(path: Path, body: bytes) -> None:
    """Write `body` as `path`, whole or not at all; the folder must exist."""
    fence.inside_test_root(path)
    prefix = f".{path.name}."
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=prefix, delete_on_close=False
    ) as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())
        Path(stream.name).replace(path)
    sync_folder(path.parent)


def write_new(path: Path, body: bytes) -> bool:
    """Write `body` as `path` whole, only while no file has the name: the synced file takes it
    by a link, which fails when the name is taken, so of two writers of one name one wins.
    Whether this write took it; the folder must exist."""
    fence.inside_test_root(path)
    prefix = f".{path.name}."
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=prefix) as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())
        try:
            os.link(stream.name, path)
        except FileExistsError:
            return False
    sync_folder(path.parent)
    return True


def sync_folder(folder: Path) -> None:
    """Sync a folder, so that a rename or a new name in it is on the disk."""
    descriptor = os.open(folder, os.O_RDONLY)
    with contextlib.ExitStack() as stack:
        stack.callback(os.close, descriptor)
        os.fsync(descriptor)


def digest(body: bytes) -> str:
    """The sha256 of `body`, in hex: the name a record cites an artifact by."""
    return hashlib.sha256(body).hexdigest()


def publish(path: Path, body: bytes) -> str:
    """Publish `body` at `path` once, and give its digest. The synced file takes the name by a
    link, which fails when the name is taken, so of two writers one wins; the same bytes again
    are no change, and other bytes at a published path are a fault of the caller, which names
    each body by its round, number or digest."""
    fence.inside_test_root(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    prefix = f".{path.name}."
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=prefix) as stream:
        stream.write(body)
        stream.flush()
        os.fsync(stream.fileno())
        with contextlib.suppress(FileExistsError):
            os.link(stream.name, path)
    sync_folder(path.parent)
    if path.read_bytes() != body:
        raise Fault(f"{path} is published already, with other bytes")
    return digest(body)


def append_frame(path: Path, body: bytes) -> None:
    """Append one framed journal entry in one write, so concurrent writers do not mix bytes."""
    fence.inside_test_root(path)
    frame = b"".join((b"\n", body, b"\n"))
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
    descriptor = os.open(path, flags, APPEND_MODE)
    with contextlib.ExitStack() as stack:
        stack.callback(os.close, descriptor)
        if os.write(descriptor, frame) != len(frame):
            raise OSError(errno.EIO, "incomplete journal append", path)
