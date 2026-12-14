"""The parts of the update's plan (`plan.py`): one step, an install left, a step for the owner to
take by hand, and the steps and installs left of one kind of install.
"""

import shlex
from typing import Literal

import msgspec

from lem.hooks import versions
from lem.model.update.facts import readable

type Check = Literal["app", "market", "claude", "codex", "exit"]
type Top = tuple[int, ...]

MARKET = ("claude", "plugin", "marketplace", "update", "lem")
PLUGIN = tuple(versions.PLUGIN_UPDATE.split())
APP = tuple(versions.APP_UPDATE.split())


class Step(msgspec.Struct, frozen=True, kw_only=True):
    """One command of the update: its words, the install it brings to the target in the owner's
    words, what the update reads after it (the app's release, the release the marketplace
    names, the Claude install's, Codex's list, or the exit alone), the folder it runs in (None:
    the home folder) and the scope of a Claude install."""

    argv: tuple[str, ...]
    name: str
    check: Check
    folder: str | None = None
    scope: str | None = None

    @property
    def line(self) -> str:
        """The command as one line."""
        return shlex.join(self.argv)

    @property
    def typed(self) -> str:
        """The command as the owner types it, in its folder when it has one."""
        if self.folder is None:
            return self.line
        return f"cd {shlex.quote(self.folder)} && {self.line}"


class Left(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """An install the update leaves as it is: which, why, and the command that updates it by
    hand, when there is one."""

    name: str
    why: str
    command: str | None = None


class Hand(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """A step for the owner to take by hand: what it is, and its command, when it has one."""

    said: str
    command: str | None = None


class Part(msgspec.Struct, frozen=True, kw_only=True):
    """The steps of one kind of install, and its installs left."""

    steps: tuple[Step, ...] = ()
    left: tuple[Left, ...] = ()


def top_of(target: str) -> Top:
    """The release `target` as numbers; none for one of another form."""
    return readable(target) or ()


def is_behind(version: str | None, top: Top) -> bool:
    """Whether the release `version` is older than `top`; one that does not read is none."""
    return (readable(version) or ()) < top


def unreadable(version: str | None) -> str:
    """Why a version is no release, in the owner's words."""
    said = version or "none"
    return f"its version cannot be read ({said})"
