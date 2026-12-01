"""The owner's pictures of an open (`pictures.py`) in the task's `media/` folder: each published
once (`files.publish`: the same bytes again are no change), and a name that holds other bytes
kept as it is and named. A new task's pictures go there before its record cites them, so that a
disk that refuses one leaves no task (`first`); an open found again puts them there after, and
says what it could not save (`saved`).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.tasks.pictures import MEDIA
from lem.kernel import files
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from lem.app.tasks.pictures import Picture

UNSAVED = "free some disk space, and run the same open again"


def first(folder: Path, pictures: tuple[Picture, ...]) -> None:
    """Publish a new task's pictures in its folder `folder` before its record; refused, with no
    record written, when one does not save."""
    unsaved = saved(str(folder), pictures)
    if unsaved is not None:
        raise Refusal("image", f"{unsaved} No task opened.", UNSAVED)


def saved(folder: str, pictures: tuple[Picture, ...]) -> str | None:
    """Publish each picture in the `media/` folder of the task's folder `folder`; the note that
    names each one a file of that name with other bytes holds, or the cause of a disk that
    refused the save, else None."""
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
