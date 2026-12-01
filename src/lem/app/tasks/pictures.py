"""The owner's pictures of a new task, as `lem task open --image PATH` takes them from the session
he asked in: a picture he gave with his ask, as a path he pasted or as the file his agent's
harness keeps for a picture he pasted.

The rules are those of the board's start in Lem 0.4.6 (`board/acts/images.py` there), since the
board shows each file of `media/`, also through the tailnet door: at most IMAGES_MAX pictures,
each a regular file and not a link (the open does not follow one), of at most IMAGE_MEGABYTES,
and a PNG, JPEG, GIF or WebP by its first bytes, never by its name. Each is read whole before
anything is written: any other file is the refusal `image`, with what is wrong, and no task opens.
Lem names each `media/image-NUMBER` with the extension of its format.

The ask ends with one line that names each picture with the first DIGEST_HEX hex digits of its
SHA-256, so that the same pictures again give the same ask and the open again is a retry. A new
task's pictures are published in its folder before its record cites them (`files.publish`: the
same bytes again are no change), so a disk that refuses one leaves no task, and the same open
again completes it; an open found again publishes them after, and says a name that holds other
bytes.
"""

import os
import stat
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.task.pictures import HEAD, SUFFIXES, TAKES, format_of
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.opening import Asked

MEDIA = "media"
# How many hex digits of each file's SHA-256 the ask names (`board/acts/staging.py` on 0.4.6).
DIGEST_HEX = 12
# The most pictures an open takes, and the megabytes of one (`board/acts/images.py` on 0.4.6).
IMAGES_MAX = 10
IMAGE_MEGABYTES = 20
IMAGE_BYTES = IMAGE_MEGABYTES * 1024 * 1024
WHY = "--image {0!s} is no picture Lem takes: {1}"
FIX = f"give only a picture the owner gave with his ask: a {TAKES} of at most {IMAGE_MEGABYTES} MB"


class Picture(Frozen, frozen=True, kw_only=True):
    """A picture of the owner's: its name in the task's `media/` folder, and its bytes."""

    name: str
    body: bytes


def with_pictures(asked: Asked) -> Asked:
    """The open `asked` with the pictures its `--image` paths name, each read whole; refused
    for more than IMAGES_MAX and for any path that is no picture by the rules above."""
    if len(asked.images) > IMAGES_MAX:
        why = f"an open takes at most {IMAGES_MAX} pictures, and this one has {len(asked.images)}"
        raise Refusal("image", why, "leave out the ones the task can do without")
    found = (
        picture_of(Path(path), number) for number, path in enumerate(asked.images, 1)
    )
    return replace(asked, pictures=tuple(found))


def picture_of(path: Path, number: int) -> Picture:
    """The picture at `path`, the `number`th of the open, read through no link."""
    body, regular = read_of(path)
    kind = format_of(body[:HEAD])
    cause = problem_of(body, kind, regular=regular)
    if cause is not None or kind is None:
        raise Refusal("image", WHY.format(path, cause or TAKES), FIX)
    return Picture(name=f"image-{number}.{SUFFIXES[kind]}", body=body)


def read_of(path: Path) -> tuple[bytes, bool]:
    """The first IMAGE_BYTES and one of the file at `path`, opened through no link, and whether
    it is a regular file (no bytes for one that is not, which is not read: a pipe would wait);
    refused for a path that does not open, a link among them."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as error:
        raise Refusal(
            "image", WHY.format(path, error.strerror or str(error)), FIX
        ) from error
    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        return b"", False
    with os.fdopen(descriptor, "rb") as stream:
        return stream.read(IMAGE_BYTES + 1), True


def problem_of(body: bytes, kind: str | None, *, regular: bool) -> str | None:
    """What is wrong with a file of `body`, whose first bytes name the format `kind`, or None
    for a picture the open takes."""
    if not regular:
        return "it is no regular file"
    if len(body) > IMAGE_BYTES:
        return f"it is over the {IMAGE_MEGABYTES} MB a picture may have"
    if kind is None:
        return f"its first bytes name no {TAKES}"
    return None


def line(pictures: tuple[Picture, ...]) -> str:
    """The line of the ask that names each picture in the task's folder with a digest of its
    bytes."""
    named = ", ".join(
        f"{MEDIA}/{one.name} (sha256 {digest_of(one)})" for one in pictures
    )
    return f"The owner's images, in the task directory: {named}."


def digest_of(picture: Picture) -> str:
    """The first DIGEST_HEX hex digits of the picture's SHA-256."""
    return files.digest(picture.body)[:DIGEST_HEX]
