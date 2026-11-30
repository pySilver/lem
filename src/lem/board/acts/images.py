"""The New task overlay's form, as the start act takes it: the owner's words (`words`), the view
under the overlay (`in`) and up to ten images (`images`), posted as `multipart/form-data` and
read by Starlette's form parser.

An image's format comes from its first bytes (`taskfiles.format_of`), never from the name or the
type the upload carries, and Lem names its file. A file part with no name and no bytes is what a
browser sends for an empty file input, and is no image. Each check refuses with one line before
anything is written: the size the request says, the parse, the words (`starting.named`), each
image's format, their count and each image's size, which the parser holds only for the fields
that are no file. A disk that refuses a file the parser spools refuses the start as a failed
save of the images does.
"""

import re
from dataclasses import dataclass
from pathlib import PurePath
from typing import TYPE_CHECKING

from starlette.datastructures import FormData, UploadFile
from starlette.exceptions import HTTPException
from starlette.requests import ClientDisconnect

from lem.board import taskfiles
from lem.board.acts import starting
from lem.board.acts.given import FIELDS, FORM_BYTES, Given
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from starlette.requests import Request

MULTIPART = "multipart/form-data"
FIELD = "images"
# The most images a start takes, and the megabytes of one image and of the whole request (the
# lead's choice: a phone's screenshot or photo as JPEG is a few megabytes, an unmeasured
# estimate).
IMAGES_MAX = 10
MEGABYTE = 1024 * 1024
IMAGE_MEGABYTES = 20
REQUEST_MEGABYTES = 64
TAKES = "PNG, JPEG, GIF or WebP"
# The subtypes of a content type that name no format.
GENERIC = frozenset(("octet-stream", "plain"))
# A format's name, as a type or an extension gives it.
NAME = re.compile(r"[a-z0-9]{1,12}")
THIS_FILE = "This file"


@dataclass(frozen=True, slots=True)
class Image:
    """An image of the form, and the extension of its format."""

    upload: UploadFile
    suffix: str


@dataclass(frozen=True, slots=True)
class Posted:
    """The overlay's form, parsed; `close` removes the files the parser spooled."""

    form: FormData

    @property
    def given(self) -> Given:
        """The words and the view of the form; a field the form leaves out is empty."""
        words = self.form.get("words")
        under = self.form.get("in")
        return Given(
            words=words if isinstance(words, str) else "",
            under=under if isinstance(under, str) else "",
        )

    def images(self) -> tuple[Image, ...]:
        """The images of the form, in the order it sent them; refused for words with no plain
        letter or digit first, then for a format the board does not take, for more than
        IMAGES_MAX and for one over its size."""
        starting.named(self.given.words)
        uploads = [
            one
            for one in self.form.getlist(FIELD)
            if isinstance(one, UploadFile) and (one.filename or one.size)
        ]
        found = tuple(map(image_of, uploads))
        if len(found) > IMAGES_MAX:
            why = f"A start takes at most {IMAGES_MAX} images, and this one has {len(found)}"
            raise Refusal(
                "images-count", why, "remove the ones the task can do without"
            )
        for number, image in enumerate(found, start=1):
            if (image.upload.size or 0) > IMAGE_MEGABYTES * MEGABYTE:
                why = (
                    f"Image {number} is over the {IMAGE_MEGABYTES} MB an image may have"
                )
                raise Refusal("image-size", why, "send a smaller copy of it")
        return found

    async def close(self) -> None:
        """Close the form's files."""
        await self.form.close()


def posted(request: Request) -> bool:
    """Whether the request posts a multipart form, as the overlay does."""
    kind = request.headers.get("content-type", "")
    return kind.partition(";")[0].strip().lower() == MULTIPART


async def form_of(request: Request) -> Posted:
    """The request's form, parsed; refused for a request that says no size or is over its
    size, for a body the parser cannot read, which Starlette raises as a 400, and for a disk
    that refuses a file the parser spools. The caller closes the form."""
    length = request.headers.get("content-length", "")
    if not length.isdigit() or int(length) > REQUEST_MEGABYTES * MEGABYTE:
        why = f"This start says no size, or it is over the {REQUEST_MEGABYTES} MB a start takes"
        raise Refusal("start-size", why, "send fewer or smaller images")
    try:
        form = await request.form(
            max_files=IMAGES_MAX + 1,
            max_fields=FIELDS,
            max_part_size=FORM_BYTES,
        )
    except (HTTPException, ClientDisconnect) as error:
        why = "The board could not read the form of this start"
        fix = (
            f"send the words and at most {IMAGES_MAX} images of at most "
            f"{IMAGE_MEGABYTES} MB each"
        )
        raise Refusal("start-form", why, fix) from error
    except OSError as error:
        raise unsaved(error) from error
    return Posted(form=form)


def unsaved(error: OSError) -> Refusal:
    """The refusal of a start whose images the disk did not take, while the form is read or
    while they are staged (`staging.staged`)."""
    cause = error.strerror or str(error)
    why = f"The images did not save on this Mac ({cause}), and nothing started"
    return Refusal(
        "images-saved", why, "free some disk space, and start the task again"
    )


def image_of(upload: UploadFile) -> Image:
    """The image of an upload, by its first bytes; refused for another format, which the line
    names."""
    head = upload.file.read(taskfiles.HEAD)
    upload.file.seek(0)
    kind = taskfiles.format_of(head)
    if kind is None:
        why = f"{format_named(upload, head)} is no image the board takes"
        raise Refusal("image-format", why, TAKES)
    return Image(upload=upload, suffix=taskfiles.SUFFIXES[kind])


def format_named(upload: UploadFile, head: bytes) -> str:
    """The name of a file's format for the refusal: from its first bytes, its type or its
    extension, in that order, else "This file"."""
    kind = (upload.content_type or "").partition(";")[0]
    subtype = kind.rpartition("/")[2].partition("+")[0]
    suffix = PurePath(upload.filename or "").suffix.removeprefix(".")
    named = (
        found.upper()
        for found in (subtype.strip().lower().removeprefix("x-"), suffix.lower())
        if found not in GENERIC and NAME.fullmatch(found)
    )
    return taskfiles.other_format(head) or next(named, THIS_FILE)
