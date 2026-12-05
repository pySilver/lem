"""The parts of a merge message as Lem reads them before the send: each picture of the task's
`media/` folder that the owner's Inbox shows in a message's text, by the pair rule and the
Inbox's eight kinds (`model/task/media.py`), and each file it attaches; each checked as the Inbox
checks it (`checked.py`), so the owner reads a `Missing:` line with why for each part that does
not go."""

from typing import TYPE_CHECKING

from lem.addons.inbox import checked
from lem.addons.inbox.parts import Attached, Pair, Part, Pictures
from lem.model.task import media

if TYPE_CHECKING:
    from pathlib import Path

MEDIA = "media"


def pictures(folder: Path) -> Pictures:
    """The pictures of the task's folder `folder` that the Inbox's kinds take, each checked."""
    files = listed(folder)
    pairs = sorted(media.shown_pairs(files, media.INBOX).items())
    others = media.others(files, media.INBOX)
    return Pictures(
        pairs=tuple(pair(folder, name, sides) for name, sides in pairs),
        others=tuple(picture(folder, name) for name in others),
    )


def listed(folder: Path) -> tuple[str, ...]:
    """Each entry under `media/` of `folder`, by its path from it, that no hidden folder or name
    holds: a file, and a folder or another entry that a picture's name may take."""
    root = folder / MEDIA
    if not root.is_dir():
        return ()
    found = (path.relative_to(folder) for path in root.rglob("*"))
    return tuple(path.as_posix() for path in found if not hidden(path.parts))


def hidden(parts: tuple[str, ...]) -> bool:
    """Whether a folder or the name of a path's `parts` is hidden."""
    return any(part.startswith(".") for part in parts)


def pair(folder: Path, name: str, sides: media.Sides) -> Pair:
    """One pair of `folder`, each side checked."""
    before = sides.get(media.BEFORE)
    return Pair(
        name=f"{MEDIA}/{name}",
        after=picture(folder, sides[media.AFTER]),
        before=None if before is None else picture(folder, before),
    )


def picture(folder: Path, name: str) -> Part:
    """The picture `name` of `folder`, or why the Inbox would not show it."""
    path = folder.resolve() / name
    why = checked.unshown(path)
    if why:
        return Part(name=name, why=why)
    return Part(name=name, path=str(path))


def attached(folder: Path, what: str, name: str) -> Attached:
    """The file `name` of the task's folder `folder` as the Inbox checks an attachment, or why
    it is missing."""
    why = checked.unattached(folder, name)
    if why:
        return Attached(what=what, part=Part(name=name, why=why))
    path = (folder.resolve() / name).resolve()
    return Attached(what=what, part=Part(name=name, path=str(path)))
