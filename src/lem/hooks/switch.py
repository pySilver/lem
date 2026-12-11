"""The switch that says which Lem this Mac runs, and the places of Lem's own build of `main`.

Lem's home folder (`kernel.paths.home`: `$XDG_CONFIG_HOME/lem`, else `~/.config/lem`) holds:

- `runs`: the switch, one word, `main` or `release`; no file, or any other word, is `release`,
  which every Mac that never ran `lem use main` reads.
- `main/clone/`: Lem's own clone of its repository, never a developer's checkout.
- `main/builds/COMMIT/`: one detached worktree of the clone for each commit, with its own
  `.venv`; its file `built`, the last thing the move writes, says that it is whole.
- `main/current`: the link to the newest whole build, switched in one rename.

The launcher that `lem` and `lem-hook` start first, the hooks, the guard and the board's replace
rule read these places on every start, so this module is written with the standard library only,
and with no `pathlib`, as the rest of `lem.hooks` (the plan fresh-lem-after-each-merge, task 1).
"""

import os
import pwd

from lem.hooks import raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

RUNS = "runs"
MAIN = "main"
RELEASE = "release"
# The folder of the build of `main` in Lem's home folder, and its parts.
CLONE = "clone"
BUILDS = "builds"
CURRENT = "current"
# The mark of a whole build, the last file the move writes into its folder.
BUILT = "built"
# The folder of a build's commands.
COMMANDS = ".venv/bin"
# The variable that names the commit of the build of `main` a task's session started on: its
# launch line writes it (`adapters/claude_launch.py`), the `session-start` hook only where it is
# empty (`hooks/session.py`), and a usage error reads it (`cli/older_words.py`).
STARTED = "LEM_PLUGIN_COMMIT"


def home(environ: Mapping[str, str]) -> str | None:
    """Lem's home folder by the rule of `kernel.paths.home`; None when `XDG_CONFIG_HOME` is a
    relative path, which `kernel.paths.home` refuses, so that a reader here takes the release
    and the release's own command says why."""
    named = environ.get("XDG_CONFIG_HOME", "")
    if not named:
        user = environ.get("HOME") or pwd.getpwuid(os.getuid()).pw_dir
        return f"{user.rstrip('/')}/.config/lem"
    if not named.startswith("/"):
        return None
    return f"{named.rstrip('/')}/lem"


def runs(folder: str) -> str:
    """What the switch of the home folder `folder` says: `main` only when its file holds that
    one word, else `release`."""
    try:
        said = raw.read_bytes(f"{folder}/{RUNS}")
    except OSError:
        return RELEASE
    return MAIN if said.strip() == MAIN.encode() else RELEASE


def main_folder(folder: str) -> str:
    """The folder of the build of `main` in the home folder `folder`."""
    return f"{folder}/{MAIN}"


def builds(folder: str) -> str:
    """The folder of the builds, one for each commit, in the home folder `folder`."""
    return f"{main_folder(folder)}/{BUILDS}"


def build(folder: str, commit: str) -> str:
    """The folder of the build of `commit` in the home folder `folder`."""
    return f"{builds(folder)}/{commit}"


def current(folder: str) -> str:
    """The link to the newest whole build in the home folder `folder`."""
    return f"{main_folder(folder)}/{CURRENT}"


def whole(build_folder: str) -> bool:
    """Whether the build `build_folder` is whole: its mark `built` is there."""
    return os.access(f"{build_folder}/{BUILT}", os.F_OK)


def current_build(folder: str) -> str | None:
    """The real path of the build the link `current` of the home folder `folder` names, when
    that build is whole; None with no link, a link to nothing, or a build with no mark."""
    link = current(folder)
    named = os.path.realpath(link)
    unlinked = os.path.realpath(main_folder(folder))
    if named == f"{unlinked}/{CURRENT}":
        return None
    return named if raw.is_folder(named) and whole(named) else None


def command(build_folder: str, program: str) -> str:
    """The command `program` (`lem` or `lem-hook`) of the build `build_folder`."""
    return f"{build_folder}/{COMMANDS}/{program}"


def build_of(root: str, environ: Mapping[str, str]) -> str | None:
    """The commit of the build of `main` whose folder is `root`, a folder of the app's plugin
    files (`kernel.paths.root`); None when `root` is no folder `main/builds/COMMIT` of the home
    folder of `environ`. Both are compared by their real paths; the mark `built` is not asked
    for, since a process that runs from a build is a build of `main` whatever its mark."""
    folder = home(environ)
    if folder is None:
        return None
    real = os.path.realpath(root)
    if where.parent(real) != os.path.realpath(builds(folder)):
        return None
    return real.rpartition("/")[2] or None


def package_build(package: str, environ: Mapping[str, str]) -> str | None:
    """The commit of the build of `main` whose package folder (`src/lem` of the build) is
    `package`, by the rule of `build_of`; None for any other package folder."""
    real = os.path.realpath(package)
    return build_of(where.parent(where.parent(real)), environ)
