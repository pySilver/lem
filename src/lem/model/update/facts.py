"""The facts of this Mac that the update of Lem plans from (`model/update/plan.py`): Lem's app,
each install of Lem's plugin in Claude Code's list, and Lem in Codex, as `app/update/installs.py`
reads them at one moment.

A fact holds what was read, and the rule judges it: a version is the words that were read (a
manifest that does not read is named, `hooks/versions.version_of`), and the rule takes it as a
release only when it is numbers joined by dots.
"""

import msgspec

# The scopes of a Claude Code install for the user, whose folder is the home folder.
FOR_USER = frozenset(("user", "managed"))


class App(msgspec.Struct, frozen=True, kw_only=True):
    """Lem's app: its release, whether it is a Homebrew keg, and its command `lem`."""

    version: str
    keg: bool
    command: str


class Claude(msgspec.Struct, frozen=True, kw_only=True):
    """One install of `lem@lem` in Claude Code's list: its scope; the folder its update runs in,
    the home folder for the user, else its project; whether that folder is there; its version
    as read, None when neither its folder's manifest nor its row names one; and why its
    marketplace's source is not Lem's own GitHub repository, None when it is."""

    scope: str
    folder: str
    there: bool
    version: str | None
    other: str | None = None

    @property
    def name(self) -> str:
        """The install in the owner's words."""
        if self.scope in FOR_USER:
            return "lem@lem for the user"
        if self.scope == "local":
            return f"lem@lem in {self.folder}, for the user alone"
        return f"lem@lem in {self.folder}"


class Codex(msgspec.Struct, frozen=True, kw_only=True):
    """Lem in Codex, which has a `codex` program: whether Codex lists `lem@lem` as installed and
    its version; whether it lists a marketplace `lem`; why the source of either is not Lem's own
    GitHub repository, None when it is; and whether the mark of a half-done update of Codex
    stands (`codex-half.json`)."""

    listed: bool = False
    version: str | None = None
    market: bool = False
    other: str | None = None
    half: bool = False


class Mac(msgspec.Struct, frozen=True, kw_only=True):
    """The facts of this Mac: the app, each install of `lem@lem` in Claude Code's list, and Lem
    in Codex, None with no `codex` program."""

    app: App
    claude: tuple[Claude, ...] = ()
    codex: Codex | None = None


def readable(version: str | None) -> tuple[int, ...] | None:
    """`0.4.32` as (0, 4, 32); None for no version or one of another form."""
    if not version:
        return None
    parts = version.split(".")
    if not all(part.isdigit() for part in parts):
        return None
    return tuple(int(part) for part in parts)
