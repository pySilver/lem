"""The owner's pictures of a new task, as `lem task open --image PATH` takes them from the session
he asked in: a path he pasted, or the file his agent's harness keeps for a picture he pasted.

Each file is read whole before anything is written, so that a path Lem cannot read refuses the
open and leaves no task. The ask then ends with one line that names each picture in the task's
folder by `media/image-NUMBER` and its own extension, with the first DIGEST_HEX hex digits of its
SHA-256; the same pictures again give the same line, so that the open again is a retry. Once the
task is on record each file is published in its `media/` folder (`files.publish`: the same bytes
again are no change, other bytes under the name are kept and named); a disk that refuses the save
is said in the open's note, since the task is on record by then.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel import files
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.opening import Asked

MEDIA = "media"
# How many hex digits of each file's SHA-256 the ask names (`board/acts/staging.py` on 0.4.5).
DIGEST_HEX = 12
# An extension Lem keeps on a picture's name; any other leaves the name with none.
SUFFIX = re.compile(r"\.[a-z0-9]{1,12}")


class Picture(Frozen, frozen=True, kw_only=True):
    """A picture of the owner's: its name in the task's `media/` folder, and its bytes."""

    name: str
    body: bytes


def read(paths: tuple[str, ...]) -> tuple[Picture, ...]:
    """Each file `paths` names, in order, as `image-NUMBER` with its own extension; refused for
    a path Lem cannot read as a file."""
    return tuple(
        picture_of(Path(path), number) for number, path in enumerate(paths, start=1)
    )


def picture_of(path: Path, number: int) -> Picture:
    """The picture at `path`, the `number`th of the open."""
    try:
        body = path.read_bytes()
    except OSError as error:
        cause = error.strerror or str(error)
        raise Refusal(
            "image",
            f"--image {str(path)!r} is no file Lem can read ({cause})",
            "give the path of the picture's file, or leave the picture out and say so",
        ) from error
    suffix = path.suffix.lower()
    kept = suffix if SUFFIX.fullmatch(suffix) else ""
    return Picture(name=f"image-{number}{kept}", body=body)


def named_of(picture: Picture) -> str:
    """The picture's path in the task's folder, with the first hex digits of its SHA-256."""
    digest = files.digest(picture.body)[:DIGEST_HEX]
    return f"{MEDIA}/{picture.name} (sha256 {digest})"


def asked_with(asked: Asked, pictures: tuple[Picture, ...]) -> Asked:
    """The open `asked` with the line of the ask that names each picture in the task's folder
    with a digest of its bytes; `asked` as it is with no picture."""
    if not pictures:
        return asked
    named = ", ".join(map(named_of, pictures))
    return replace(
        asked, pictures=f"The owner's images, in the task directory: {named}."
    )


def saved(folder: str, pictures: tuple[Picture, ...]) -> str | None:
    """Publish each picture in the `media/` folder of the task's folder `folder`; the note that
    names each one a file of that name with other bytes holds, or the cause of a disk that
    refused the save, else None."""
    if not pictures:
        return None
    media = Path(folder) / MEDIA
    try:
        held = [one.name for one in pictures if not kept(media, one)]
    except OSError as error:
        cause = error.strerror or str(error)
        names = ", ".join(one.name for one in pictures)
        return f"Lem did not finish the save of {names} in the task's {MEDIA} folder ({cause})."
    if not held:
        return None
    names = ", ".join(held)
    return (
        f"Lem did not save {names} in the task's {MEDIA} folder, which holds another file "
        "of that name already."
    )


def kept(media: Path, picture: Picture) -> bool:
    """Publish the picture in `media`; False when another file of its name holds other
    bytes."""
    try:
        files.publish(media / picture.name, picture.body)
    except Fault:
        return False
    return True
