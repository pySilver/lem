"""The local pictures of an ask's Markdown, and its text once each names its copy.

A picture is `![ALT](PATH)` or `<img src="PATH">`; a web address (`https://`, `http://`, `//`)
and a `data:` address are no file of the session's. A local path is relative to the file's own
folder, or absolute (`cli/ask/images.py::attach` of Lem 0.4.19). The stored copy of the ask names
each picture by the absolute path of its copy in the ask's folder, so the Inbox, every page
opened from the copy and a later session show the same picture after the source is gone.
"""

from functools import partial
from pathlib import PurePath
from typing import TYPE_CHECKING

from lem.model.asks.reading import PICTURE

if TYPE_CHECKING:
    import re
    from collections.abc import Mapping

REMOTE = ("http://", "https://", "//", "data:")
PATH = "path"
SOURCE = "src"


def path_of(found: re.Match[str]) -> str:
    """The path of the picture `found`."""
    return found[PATH] or found[SOURCE]


def local(path: str) -> bool:
    """Whether `path` names a file of the session's, not an address on the web."""
    return not path.startswith(REMOTE)


def named(text: str) -> tuple[str, ...]:
    """Each local picture path of `text`, once, in its order."""
    found = map(path_of, PICTURE.finditer(text))
    return tuple(dict.fromkeys(filter(local, found)))


def resolved(path: str, folder: PurePath) -> PurePath:
    """The picture `path` as a path: absolute as it is, else in the file's `folder`."""
    given = PurePath(path)
    return given if given.is_absolute() else folder / given


def copied(found: re.Match[str], copies: Mapping[str, str]) -> str:
    """The picture `found`, its path replaced by its copy when `copies` names one."""
    group = PATH if found[PATH] else SOURCE
    path = found[group]
    head = found.string[found.start() : found.start(group)]
    tail = found.string[found.end(group) : found.end()]
    return f"{head}{copies.get(path, path)}{tail}"


def moved(text: str, copies: Mapping[str, str]) -> str:
    """`text` with each local picture path that `copies` names replaced by its copy."""
    return PICTURE.sub(partial(copied, copies=copies), text)
