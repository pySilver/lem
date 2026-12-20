"""The machine's main checkouts, in the order they came, in `workspaces.json` in Lem's home
folder. A worktree resolves to its checkout first, so a task registers its checkout, but a clone
inside another checkout's `.lem` is skipped; `lem serve add` adds one by hand. A failed write is
refused: a workspace not on the list gets no duties of the server.

The server drops a path that is no longer a folder and keeps a folder without `.lem`; every
command in a checkout registers it again (`cli/listing.py`). A read changes nothing.

An address name is the folder's name in lowercase, each character outside letters, digits,
dots, underscores and hyphens a hyphen; names alike are numbered in the list's order, so only an
earlier one that leaves can change a name.
"""

import re
from pathlib import Path

import msgspec

from lem.kernel import files, folders, locks
from lem.kernel.errors import Refusal
from lem.store import places

WORKSPACES = "workspaces.json"
DEMO = "demo"
LOCK = "workspaces.lock"
# The folder of Lem in a repository; a checkout below one is no workspace of the owner's.
LEM = ".lem"
# The server's own words in its addresses, which no workspace may be named. `push` and `sw.js`
# are no address of the server, and stay here so that a workspace named `push-2` keeps its name.
RESERVED = ("api", "assets", "push", "manifest.webmanifest", "sw.js")
OTHER = re.compile(r"[^a-z0-9._-]+")

type Names = tuple[tuple[str, str], ...]


def listed(home: Path) -> tuple[str, ...]:
    """The main checkouts in the list, in its order; none when there is no list."""
    path = home / WORKSPACES
    try:
        return msgspec.json.decode(path.read_bytes(), type=tuple[str, ...])
    except FileNotFoundError:
        return ()
    except msgspec.DecodeError as error:
        raise Refusal(
            "workspaces",
            f"{path} is no list of workspaces: {error}",
            f"remove {path}, and run lem board in each repository",
        ) from error


def noted(home: Path, folder: Path) -> places.Workspace | None:
    """Put the main checkout of the workspace `folder` is in on the list, unless it is there,
    it has a folder named `.lem` among its parent folders (a throwaway clone that a task made in
    its own folder), or its state folder holds example tasks (`lem board --demo`);
    `lem serve add` still adds either by hand. None when the folder is in no workspace, which a
    machine's server needs none of. A home folder of Lem 0.3 is refused before any write."""
    try:
        space = places.workspace(folder)
    except Refusal:
        return None
    checkout = space.checkout.resolve()
    if LEM not in checkout.parent.parts and not (space.state / DEMO).is_file():
        changed(home, str(checkout), add=True)
    return space


def changed(home: Path, path: str, *, add: bool) -> bool:
    """An existing checkout needs only a read. For a change, read again under the lock
    so a concurrent registration stays on the list."""
    try:
        return registered(folders.home_marked(home), path, add=add)
    except OSError as error:
        target = home / WORKSPACES
        raise Refusal(
            "workspaces-write",
            f"the list of workspaces {target} could not be written: {error}",
            f"make {home} writable for the owner, then run the command again",
        ) from error


def registered(home: Path, path: str, *, add: bool) -> bool:
    """Put `path` on the list or take it out. Return whether the list changed."""
    if add and path in listed(home):
        return False
    with locks.held(home / LOCK):
        before = listed(home)
        if (path in before) == add:
            return False
        others = (one for one in before if one != path)
        after = (*before, path) if add else tuple(others)
        files.write_whole(home / WORKSPACES, msgspec.json.encode(after))
    return True


def word(text: str) -> str:
    """`text` as a word of an address: lower case, and `-` for every other character."""
    return OTHER.sub("-", text.lower()).strip("-")


def free(stem: str, taken: set[str]) -> str:
    """`stem`, else the first of `stem-2`, `stem-3` that is not taken."""
    number = 1
    name = stem
    while name in taken:
        number += 1
        name = f"{stem}-{number}"
    return name


def named(paths: tuple[str, ...], host: str) -> Names:
    """Each path of the list with its name, the first of a name first; the server's words
    and the machine's name are taken."""
    taken = {*RESERVED, host}
    names: list[tuple[str, str]] = []
    for path in paths:
        name = free(word(Path(path).name) or "workspace", taken)
        taken.add(name)
        names.append((name, path))
    return tuple(names)


def found(home: Path, host: str, name: str) -> places.Workspace | None:
    """The workspace of the name `name`, while its checkout still has Lem set up."""
    path = dict(named(listed(home), host)).get(name)
    if path is None or not (Path(path) / ".lem").is_dir():
        return None
    checkout = Path(path)
    return places.Workspace(
        checkout=checkout, lem=checkout / ".lem", state=checkout / places.STATE
    )
