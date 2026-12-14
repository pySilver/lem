"""The update's steps of Lem's plugin in Claude Code (`plan.py`): `claude plugin marketplace update
lem` when a plugin step follows, then `claude plugin update lem@lem --scope S` for each install
behind the target, the user's first, then each project's in the order of Claude Code's list, in
that project's folder.

The folder check comes first: a project whose folder is gone is left with those words. Then the
source: an install whose marketplace's source is not Lem's own GitHub repository is left with the
command that updates it by hand. Then the version: one that cannot be read is left the same way.
"""

import shlex
from functools import partial

from lem.model.update.facts import FOR_USER, Claude, readable
from lem.model.update.steps import (
    MARKET,
    PLUGIN,
    Left,
    Part,
    Step,
    Top,
    is_behind,
    unreadable,
)

MARKET_LINE = shlex.join(MARKET)
MARKET_STEP = Step(argv=MARKET, name="Lem's marketplace in Claude Code", check="market")


def scoped(install: Claude) -> tuple[str, ...]:
    """The words of the update of the Claude install `install`."""
    return (*PLUGIN, "--scope", install.scope)


def by_hand(install: Claude) -> str:
    """The command that updates the Claude install `install` by hand, in its folder."""
    update = shlex.join(scoped(install))
    line = f"{MARKET_LINE} && {update}"
    if install.scope in FOR_USER:
        return line
    return f"cd {shlex.quote(install.folder)} && {line}"


def left_of(install: Claude) -> Left | None:
    """Why the update leaves the Claude install `install`: its folder is gone, its source is
    not Lem's, or its version cannot be read; None when the update takes it."""
    name = install.name
    if not install.there:
        return Left(name=name, why=f"its folder {install.folder} is gone")
    if install.other is not None:
        return Left(name=name, why=install.other, command=by_hand(install))
    if readable(install.version) is None:
        why = unreadable(install.version)
        return Left(name=name, why=why, command=by_hand(install))
    return None


def step_of(install: Claude) -> Step:
    """The update of the Claude install `install`, in its project's folder for a project."""
    folder = None if install.scope in FOR_USER else install.folder
    return Step(
        argv=scoped(install),
        name=install.name,
        check="claude",
        folder=folder,
        scope=install.scope,
    )


def order_of(install: Claude) -> bool:
    """The place of a Claude install's step: the user's first, then each project's in the
    order of Claude Code's list (the sort keeps it)."""
    return install.scope not in FOR_USER


def takes(install: Claude, top: Top) -> bool:
    """Whether the update takes the Claude install `install` to `top`: it is not left, and it
    is behind."""
    return left_of(install) is None and is_behind(install.version, top)


def claude_part(installs: tuple[Claude, ...], top: Top) -> Part:
    """The marketplace's update and the steps of the Claude installs behind `top`, and the
    Claude installs left."""
    ordered = sorted(installs, key=order_of)
    left = tuple(filter(None, map(left_of, ordered)))
    taken = filter(partial(takes, top=top), ordered)
    behind = tuple(map(step_of, taken))
    if not behind:
        return Part(left=left)
    return Part(steps=(MARKET_STEP, *behind), left=left)
