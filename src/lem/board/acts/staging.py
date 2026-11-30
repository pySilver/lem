"""The owner's images of a start, on the disk before any record names them.

Each image is written whole into a folder of this start alone, `incoming/TOKEN/` in the
workspace's state folder, on the same disk as the task folders, before the task's record is
written: a write that fails refuses the start, and no record names a file that is not there.
The state folder is made a folder of this Lem first (`store.guard.writable`), since a folder with
no marker that holds `incoming/` reads as the Lem before's, and no reader of the tasks would take
it again.
When the start made a new task, each file takes its name in the task's `media/` folder by a link,
which writes no data and never replaces a file that is there, before the task's session opens;
then the start's folder goes. The task is on record by then, so the note names each file a link
did not give, or the cause of a link or a sync the disk refused. A start that found its task
again, or was refused, links nothing.
A stop of the server between the record and the links leaves the files whole under `incoming/`,
and nothing sweeps that folder.
"""

import os
import secrets
import shutil
from dataclasses import dataclass
from pathlib import Path

from lem.board.acts.images import Image, unsaved
from lem.kernel import fence, files
from lem.store import guard

INCOMING = "incoming"
MEDIA = "media"
TOKEN_BYTES = 8
# How many hex digits of each file's SHA-256 the ask names.
DIGEST_HEX = 12


@dataclass(frozen=True, slots=True)
class Staged:
    """The folder of a start's images, if it has any, and the name of each with the first hex
    digits of its SHA-256."""

    folder: Path | None = None
    files: tuple[tuple[str, str], ...] = ()

    @property
    def names(self) -> tuple[str, ...]:
        """The name of each file."""
        return tuple(name for name, _digest in self.files)

    @property
    def line(self) -> str:
        """The line of the ask that names each file in the task directory with a digest of
        its bytes; empty for a start with no image."""
        if not self.files:
            return ""
        named = ", ".join(
            f"{MEDIA}/{name} (sha256 {digest})" for name, digest in self.files
        )
        return f"The owner's images, in the task directory: {named}."


NONE = Staged()


def staged(state: Path, images: tuple[Image, ...]) -> Staged:
    """Write each image whole into a new folder of this start under `incoming/`, in a state
    folder of this Lem; refused, with the folder gone, when a write fails, and refused for a
    state folder of the Lem before."""
    if not images:
        return NONE
    folder = state / INCOMING / secrets.token_hex(TOKEN_BYTES)
    try:
        return written(state, folder, images)
    except OSError as error:
        dropped(Staged(folder=folder))
        raise unsaved(error) from error


def written(state: Path, folder: Path, images: tuple[Image, ...]) -> Staged:
    """Make `state` a state folder of this Lem, then make `folder` in it and write each image
    there."""
    guard.writable(state)
    fence.inside_test_root(folder)
    folder.mkdir(parents=True)
    pairs = tuple(
        file_of(folder, number, image) for number, image in enumerate(images, start=1)
    )
    return Staged(folder=folder, files=pairs)


def file_of(folder: Path, number: int, image: Image) -> tuple[str, str]:
    """Write the image as `image-NUMBER.EXT` in `folder`, and give its name and the first
    DIGEST_HEX hex digits of its SHA-256."""
    name = f"image-{number}.{image.suffix}"
    image.upload.file.seek(0)
    body = image.upload.file.read()
    files.write_whole(folder / name, body)
    return name, files.digest(body)[:DIGEST_HEX]


def linked(start: Staged, task: str) -> str:
    """Give each staged file its name in the task's `media/` folder, never over a file that is
    there; the note's sentence that names each file whose name a file of the task holds
    already, or the cause of a disk that refused the folder, a link or the sync, else empty."""
    if start.folder is None:
        return ""
    media = Path(task) / MEDIA
    fence.inside_test_root(media)
    try:
        held = held_of(start.folder, start.names, media)
    except OSError as error:
        cause = error.strerror or str(error)
        names = ", ".join(start.names)
        return (
            f"Lem did not finish the save of {names} in the task's {MEDIA} folder "
            f"({cause}). "
        )
    if not held:
        return ""
    names = ", ".join(held)
    return (
        f"Lem did not save {names} in the task's {MEDIA} folder, which holds a file of "
        "that name already. "
    )


def held_of(folder: Path, names: tuple[str, ...], media: Path) -> list[str]:
    """Make `media`, give each file of `folder` named in `names` its name there by a new link,
    then sync it; the names a file of the task holds already. Any other refusal of the disk is
    raised."""
    media.mkdir(exist_ok=True)
    held: list[str] = []
    for name in names:
        try:
            os.link(folder / name, media / name)
        except FileExistsError:
            held.append(name)
    files.sync_folder(media)
    return held


def dropped(start: Staged) -> None:
    """Remove the start's folder: the files it held are linked, or no task takes them. A
    folder that cannot go stays under `incoming/`, where no reader looks, and the removal
    never refuses: after the record, the start goes on, since its task is on record by then."""
    if start.folder is not None:
        shutil.rmtree(start.folder, ignore_errors=True)
